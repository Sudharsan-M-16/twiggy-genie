"""Validate the complete v1 release before opening a write transaction."""

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from sqlalchemy import update
from sqlalchemy.dialects.postgresql import insert

from . import db
from .policy import ORIGINS, Profile, travel
from .seed import Dish, Restaurant


def require(test, where):
    if not test:
        raise ValueError(f"Invalid organizer data at {where}")


def classify(kind, jain, labels):
    require(
        type(jain) is bool
        and isinstance(labels, list)
        and set(labels)
        <= set("egg shellfish dairy tree_nut peanut soy gluten".split()),
        "safety fields",
    )
    require(
        kind in ("veg", "egg", "nonveg")
        and (not jain or kind == "veg")
        and (
            kind == "nonveg"
            or ("shellfish" not in labels and ("egg" in labels) == (kind == "egg"))
        ),
        "contradictory diet",
    )
    return "jain" if jain else "meat" if kind == "nonveg" else kind


def read_catalogue(root: Path):
    paths = list(root.rglob("restaurants.json"))
    require(len(paths) == 1, "release root")
    base = paths[0].parent
    hashes = {
        name: hashlib.sha256((base / name).read_bytes()).hexdigest()
        for name in (
            "restaurants.json",
            "restaurants.csv",
            "dishes.json",
            "dishes.csv",
            "README.md",
            "intents.json",
        )
    }
    data = {}
    for key, count in [("restaurants", 120), ("dishes", 3000)]:
        rows = json.loads((base / (key + ".json")).read_text())
        with (base / (key + ".csv")).open(newline="") as f:
            mirror = list(csv.DictReader(f))
        require(len(rows) == len(mirror) == count, key)
        seen = set()
        data[key] = []
        for i, (row, other) in enumerate(zip(rows, mirror, strict=True), 1):
            where = f"{key}.json:{i}"
            require(
                {
                    k: ";".join(v) if isinstance(v, list) else str(v)
                    for k, v in row.items()
                }
                == other,
                where + " CSV mismatch",
            )
            r = row.copy()
            require(
                r["id"] not in seen
                and type(r["rating"]) in (float, int)
                and 0 <= r["rating"] <= 5,
                where,
            )
            seen.add(r["id"])
            if key == "restaurants":
                hours = r.pop("open_hours")
                band = r.pop("price_band")
                require(
                    re.fullmatch(
                        r"(?:[01]\d|2[0-3]):[0-5]\d-(?:[01]\d|2[0-3]):[0-5]\d", hours
                    )
                    and type(band) is int
                    and 1 <= band <= 4
                    and r["city"] in ORIGINS,
                    where,
                )
                r["lon"] = r.pop("lng")
                item = Restaurant.model_validate(r, strict=True).model_dump()
                require(travel(r["city"], r["lat"], r["lon"]) < 300, where)
                item.update(open_hours=hours, price_band=band)
            else:
                require(type(r["price"]) is int, where)
                r.update(
                    price=r["price"] * 100,
                    kind=classify(
                        r.pop("veg_type"), r.pop("jain_friendly"), r["allergens"]
                    ),
                    spice=r.pop("spice_level"),
                    prep=r.pop("prep_minutes"),
                    available=True,
                )
                rating = r.pop("rating")
                item = Dish.model_validate(r, strict=True).model_dump()
                item["dish_rating"] = rating
            item["source"] = f"official-v1:INR:{hashes[key + '.json']}:{where}"
            data[key].append(item)
        require(
            seen
            == {
                ("R%03d" if count == 120 else "D%04d") % n for n in range(1, count + 1)
            },
            key + " ids",
        )
    rs, ds = data.values()
    require(
        Counter(d["restaurant_id"] for d in ds) == {r["id"]: 25 for r in rs}, "links"
    )
    require(set(r["city"] for r in rs) == set(ORIGINS), "cities")
    cases = json.loads((base / "intents.json").read_text())
    require(
        len(cases) == 40 and {x["id"] for x in cases} == set(range(1, 41)), "intent ids"
    )
    for x in cases:
        Profile.model_validate({"budget": 500} | x["profile"])
        require(
            isinstance(x["text"], str)
            and x["text"].strip()
            and isinstance(x["expect"], dict),
            x["id"],
        )
    return data, dict(
        sha256=hashes,
        cities=len(ORIGINS),
        restaurants=len(rs),
        dishes=len(ds),
        intents=len(cases),
        closed=sum(not r["is_open"] for r in rs),
        extra_description_text=sum(
            not r["description"].endswith("cooked fresh.") for r in rs
        ),
        spice_zero=sum(d["spice"] == 0 for d in ds),
        classes=dict(Counter(d["kind"] for d in ds)),
    )


def install(data):
    with db.database().begin() as conn:
        for table in [db.restaurants, db.dishes]:
            rows = data[table.name]
            if table is db.restaurants:
                conn.execute(
                    update(table)
                    .where(table.c.source.like("synthetic-%"))
                    .values(is_open=False)
                )
            for start in range(0, len(rows), 250):
                stmt = insert(table).values(rows[start : start + 250])
                conn.execute(
                    stmt.on_conflict_do_update(
                        index_elements=["id"],
                        set_={
                            c.name: stmt.excluded[c.name]
                            for c in table.c
                            if c.name != "id"
                        },
                    )
                )


if __name__ == "__main__":
    if "--stdin" in sys.argv:
        install(json.load(sys.stdin))
        sys.exit()
    data, report = read_catalogue(Path("data/official"))
    if "--install" in sys.argv:
        install(data)
    if "--export" in sys.argv:
        print(json.dumps(data))
    else:
        print(json.dumps(report, indent=2))

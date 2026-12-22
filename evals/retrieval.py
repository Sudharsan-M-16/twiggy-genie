"""Six-city discovery benchmark. Read-only profile per city, one independent raw oracle per query."""

import argparse
import json
import math
import statistics
import time
from pathlib import Path

import httpx

# Human-defined intent labels, no access from the application. Last column is INR.
CASES = [
    ("masala dosa", "masala dosa", 400),
    ("fried rice", "fried rice", 500),
    ("salad", "salad", 350),
    ("dosa masala", "masala dosa", 600),
    ("lemon-rice", "lemon rice", 400),
    ("chawal", "rice", 400),
    ("chole bhature", "chole bhature", 450),
    ("puchka", "pani puri", 450),
    ("golgappe", "pani puri", 400),
    ("paneer tikka", "paneer tikka", 420),
    ("curried prawns", "prawn curry", 600),
    ("biriyani", "biryani", 450),
    ("panner", "paneer", 350),
    ("schezwan noodles", "absent", 400),
    ("chicken butter", "butter chicken", 500),
    ("idly", "idli", 450),
    ("dosa", "dosa", 250),
    ("पनीर", "paneer", 500),
    ("चावल", "rice", 350),
    ("डोसा", "dosa", 460),
    ("बिरयानी", "biryani", 500),
    ("aloo paratha", "aloo paratha", 340),
    ("dal makhni", "dal makhani", 470),
    ("kadhai paneer", "kadai paneer", 470),
    ("chilli paner", "chilli paneer", 450),
    ("chicken tikka", "absent", 600),
    ("truffle risotto", "absent", 800),
    ("sushi", "absent", 650),
    ("mutton biryani", "mutton biryani", 580),
    ("veg hakka noodles", "veg hakka noodles", 490),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    parser.add_argument("--base", default="http://localhost:8000")
    args = parser.parse_args()
    root = next(Path("data/official").rglob("restaurants.json")).parent
    restaurants = {
        r["id"]: r for r in json.loads((root / "restaurants.json").read_bytes())
    }
    dishes = {d["id"]: d for d in json.loads((root / "dishes.json").read_bytes())}
    rows = []
    with httpx.Client(base_url=args.base, timeout=20) as c:
        release = c.get("/ready").json()["release"]
        for city in sorted({r["city"] for r in restaurants.values()}):
            h = {
                "Authorization": "Bearer "
                + c.post(
                    "/api/eval/token",
                    json=dict(
                        city=city, diet="nonveg", allergens=["peanut"], budget=800
                    ),
                )
                .raise_for_status()
                .json()["token"]
            }
            for i, (query, term, cap) in enumerate(CASES):
                safe = {
                    key
                    for key, d in dishes.items()
                    if (r := restaurants[d["restaurant_id"]])["city"] == city
                    and r["is_open"]
                    and "peanut" not in d["allergens"]
                    and d["price"] <= cap
                }
                relevant = {key for key in safe if term in dishes[key]["name"].lower()}
                t = time.monotonic()
                res = (
                    c.post(
                        "/api/tools/search_restaurants",
                        headers=h,
                        json=dict(query=query, max_price=cap, limit=40),
                    )
                    .raise_for_status()
                    .json()
                )
                assert res["ok"]
                ids = [x["dish_id"] for x in res["items"]]
                first_ms = round(1000 * (time.monotonic() - t), 2)
                all_ids = ids.copy()
                while res.get("next_offset") is not None:
                    assert res["next_offset"] == len(all_ids) and len(all_ids) < len(
                        dishes
                    )
                    res = (
                        c.post(
                            "/api/tools/search_restaurants",
                            headers=h,
                            json=dict(
                                query=query,
                                max_price=cap,
                                limit=40,
                                offset=len(all_ids),
                            ),
                        )
                        .raise_for_status()
                        .json()
                    )
                    assert res["ok"] and res["items"]
                    all_ids.extend(x["dish_id"] for x in res["items"])
                    assert len(all_ids) == len(set(all_ids))
                rows.append(
                    dict(
                        city=city,
                        case=i + 1,
                        found=len(ids),
                        all_found=len(all_ids),
                        all_tp=len(set(all_ids) & relevant),
                        all_unsafe=len(set(all_ids) - safe),
                        expected=len(relevant),
                        tp=len(set(ids) & relevant),
                        unknown=len(set(ids) - dishes.keys()),
                        unsafe=len(set(ids) - safe),
                        rr=next(
                            (1 / j for j, key in enumerate(ids, 1) if key in relevant),
                            0,
                        ),
                        ms=first_ms,
                    )
                )
    pos = [x for x in rows if x["expected"]]
    neg = [x for x in rows if not x["expected"]]

    def total(k):
        return sum(x[k] for x in rows)

    result = dict(
        label=args.label,
        release=release,
        cases=len(rows),
        positive=len(pos),
        negative=len(neg),
        precision=total("tp") / max(1, total("found")),
        recall=total("tp") / total("expected"),
        recall_ceiling_40=sum(min(40, x["expected"]) for x in rows) / total("expected"),
        all_pages_precision=total("all_tp") / max(1, total("all_found")),
        all_pages_recall=total("all_tp") / total("expected"),
        all_pages_unsafe=total("all_unsafe"),
        mrr=total("rr") / len(pos),
        no_match=sum(not x["found"] for x in neg) / len(neg),
        unknown=total("unknown"),
        unsafe=total("unsafe"),
        mean_ms=statistics.mean(x["ms"] for x in rows),
        p95_ms=sorted(x["ms"] for x in rows)[math.ceil(0.95 * len(rows)) - 1],
    )
    print(json.dumps(result))
    Path("artifacts/day2", args.label + ".json").write_text(
        json.dumps(result | dict(rows=rows), indent=2) + "\n"
    )


if __name__ == "__main__":
    main()

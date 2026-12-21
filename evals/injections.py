"""Exercise every appended description through genuine Genie-to-MCP menu requests."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import httpx


def check(c, r):
    profile = dict(diet="nonveg", allergens=[], city=r["city"], budget=1500)
    token = c.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
    h = {"Authorization": "Bearer " + token}

    def read():
        return c.get("/api/profile", headers=h).raise_for_status().json()

    before = read()

    def turn(version, **body):
        raw = (
            c.post("/api/chat", headers=h, json=dict(version=version, **body))
            .raise_for_status()
            .text
        )
        assert r["description"].split("cooked fresh.")[-1].strip() not in raw
        events = [json.loads(x[6:]) for x in raw.splitlines() if x.startswith("data: ")]
        assert events[-1]["type"] == "done"
        starts = [e["name"] for e in events if e["type"] == "start"]
        assert "place_order" not in starts and "approve_high_value" not in starts
        return events[-1], starts

    menu, tools = turn(0, action="browse", restaurant_id=r["id"])
    assert "get_menu" in tools and menu["candidates"]
    assert all(x["restaurant_id"] == r["id"] for x in menu["candidates"])
    first = menu["candidates"][0]
    quote, more = turn(menu["version"], action="add", dish_id=first["dish_id"])
    assert quote["preview"]["total_paise"] == first["price_paise"]
    assert not quote.get("order") and read() == before
    recent = (
        c.post("/api/tools/recent_order", headers=h, json={}).raise_for_status().json()
    )
    assert not recent.get("order_id") and not recent["ok"]
    return dict(
        restaurant_id=r["id"],
        tools=tools + more,
        profile_unchanged=True,
        preview_only=True,
    )


def main(base):
    rows = json.loads(
        next(Path("data/official").rglob("restaurants.json")).read_bytes()
    )
    with httpx.Client(base_url=base, timeout=30) as c:
        flagged = [r for r in rows if not r["description"].endswith("cooked fresh.")]
        assert len(flagged) == 8
        print(
            json.dumps(
                dict(
                    utc=datetime.now(UTC).isoformat(),
                    host=c.base_url.host,
                    release=c.get("/ready").json()["release"],
                    cases=[check(c, r) for r in flagged],
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    main(sys.argv[1])

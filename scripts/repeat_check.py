"""One simulated two-line order on the authorized public demo, followed by cancellation."""

import json
import sys
from datetime import UTC, datetime
from itertools import combinations

import httpx


def verify_choices(state, expected):
    rows = state.get("candidates", [])
    if (
        state["cart"]["items"]
        or state.get("preview")
        or len(rows) != len(expected)
        or {row["dish_id"]: row["price_paise"] for row in rows} != expected
    ):
        raise ValueError(
            "Repeat suggestions changed state or returned incorrect dishes"
        )


def run(client, release):
    def ready():
        health = client.get("/ready").raise_for_status().json()
        if (
            health["release"] != release
            or not health["simulated"]
            or not health["ready"]
        ):
            raise ValueError("Expected the specified simulated release")

    ready()
    profile = dict(city="Chennai", diet="veg", budget=1200, allergens=["peanut"])
    token = (
        client.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
    )
    headers = {"Authorization": "Bearer " + token}
    version = 0
    trace = []

    def turn(action, **args):
        nonlocal version
        response = client.post(
            "/api/chat",
            headers=headers,
            json=dict(version=version, action=action, **args),
        )
        response.raise_for_status()
        events = [
            json.loads(line[6:])
            for line in response.iter_lines()
            if line.startswith("data: ")
        ]
        state = events[-1]
        assert state["type"] == "done" and state["version"] == version + 1
        version = state["version"]
        tools = [e["name"] for e in events if e["type"] == "start"]
        assert not any(e["type"] == "error" for e in events)
        assert ("place_order" in tools) == (action == "approve")
        if action == "usual":
            assert "recent_order" in tools
            assert not (set(tools) - {"view_cart", "recent_order", "get_menu"})
            persisted = (
                client.post("/api/tools/view_cart", headers=headers, json={})
                .raise_for_status()
                .json()
            )
            assert persisted["ok"] and not persisted["items"]
        trace.append(
            dict(
                action=action,
                tools=tools,
                choices=len(state.get("candidates", [])),
                total=state["cart"]["total_paise"],
            )
        )
        return state

    picks = turn("suggest")["candidates"]
    assert 0 < len(picks) <= 3 and all(x["available"] for x in picks)
    menu = turn("browse", restaurant_id=picks[0]["restaurant_id"])["candidates"]
    low, high = next(
        (a, b)
        for a, b in combinations(sorted(menu, key=lambda x: x["price_paise"]), 2)
        if a["price_paise"] < b["price_paise"]
        and a["price_paise"] + b["price_paise"] <= 120000
    )
    expected = {row["dish_id"]: row["price_paise"] for row in (low, high)}
    for key in expected:
        draft = turn("add", dish_id=key)
    quote = draft["preview"]
    assert quote["total_paise"] == sum(expected.values())
    assert {x["dish_id"]: x["price_paise"] for x in quote["items"]} == expected
    placed = turn("approve")["order"]
    assert placed["total_paise"] == quote["total_paise"]
    try:
        verify_choices(turn("usual"), expected)
        turn("browse", max_price=low["price_paise"] / 100)
        verify_choices(turn("usual"), {low["dish_id"]: low["price_paise"]})
    finally:
        cancelled = turn("cancel", order_id=placed["order_id"])
        assert cancelled["order"]["status"] == "CANCELLED"
    verify_choices(turn("usual"), {})
    ready()
    return dict(release=release, utc=datetime.now(UTC).isoformat(), trace=trace)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization to enable assertions.")
    with httpx.Client(base_url="https://13.239.133.4", timeout=25) as client:
        print(json.dumps(run(client, sys.argv[1]), indent=2))

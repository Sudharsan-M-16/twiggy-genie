"""Compare empty history and a cross-kitchen refusal on the simulated demo."""

import json
import sys
from datetime import UTC, datetime

import httpx


def run(client, release):
    def ready():
        state = client.get("/ready").raise_for_status().json()
        assert state["simulated"] and state["release"] == release and state["ready"]

    ready()
    profile = dict(city="Chennai", diet="veg", budget=1200, allergens=[])
    token = (
        client.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
    )
    headers = {"Authorization": "Bearer " + token}
    trace = []

    def turn(action, **args):
        response = client.post(
            "/api/chat",
            headers=headers,
            json=dict(version=len(trace), action=action, **args),
        ).raise_for_status()
        events = [
            json.loads(line[6:])
            for line in response.text.splitlines()
            if line.startswith("data: ")
        ]
        state = events[-1]
        assert state["type"] == "done" and state["version"] == len(trace) + 1
        tools = [e["name"] for e in events if e["type"] == "start"]
        assert "place_order" not in tools
        cart = (
            client.post("/api/tools/view_cart", headers=headers, json={})
            .raise_for_status()
            .json()
        )
        assert cart["items"] == state["cart"]["items"]
        trace.append(
            dict(
                action=action,
                tools=tools,
                reply=state["history"][-1]["reply"],
                dishes=[x["dish_id"] for x in cart["items"]],
                preview=bool(state["preview"]),
            )
        )
        return state

    empty = turn("track")
    assert not empty.get("order") and not empty["preview"]
    candidates = turn("browse", query="Sprouts Chaat")["candidates"]
    first = candidates[0]
    other = next(x for x in candidates if x["restaurant_id"] != first["restaurant_id"])
    initial = turn("add", dish_id=first["dish_id"])
    assert initial["preview"]
    blocked = turn("add", dish_id=other["dish_id"])
    assert (
        blocked["cart"]["items"] == initial["cart"]["items"] and not blocked["preview"]
    )
    assert not turn("remove", dish_id=first["dish_id"])["cart"]["items"]
    assert (
        turn("add", dish_id=other["dish_id"])["preview"]["items"][0]["dish_id"]
        == other["dish_id"]
    )
    turn("remove", dish_id=other["dish_id"])
    ready()
    return dict(
        utc=datetime.now(UTC).isoformat(),
        release=release,
        trace=trace,
        recovery_guidance="one restaurant" in trace[3]["reply"].lower()
        and "no orders yet" in trace[0]["reply"].lower(),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    with httpx.Client(base_url="https://13.239.133.4", timeout=15) as client:
        print(json.dumps(run(client, sys.argv[1]), indent=2))

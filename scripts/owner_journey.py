"""Replay reported requests on throwaway profiles. No confirmation or placement."""

import argparse
import json
from datetime import UTC, datetime

import httpx


def run(client, release):
    def ready():
        state = client.get("/ready").raise_for_status().json()
        assert (
            state["simulated"]
            and state["release"] == release
            and state["ready"]
            and state["model"] == "available"
        )

    ready()
    trace = []
    profile = dict(city="Chennai", diet="veg", allergens=[], budget=5000)

    def trial(steps):
        token = (
            client.post("/api/eval/token", json=profile)
            .raise_for_status()
            .json()["token"]
        )
        auth = {"Authorization": "Bearer " + token}
        for version, params in enumerate(steps):
            response = client.post(
                "/api/chat", headers=auth, json=dict(version=version, **params)
            ).raise_for_status()
            events = [
                json.loads(line[6:])
                for line in response.text.splitlines()
                if line.startswith("data: ")
            ]
            tools = [e["name"] for e in events if e["type"] == "start"]
            state = events[-1]
            assert state["type"] == "done" and state["version"] == version + 1
            assert not {
                "place_order",
                "cancel_order",
                "approve_high_value",
            }.intersection(tools)
            cart = (
                client.post("/api/tools/view_cart", headers=auth, json={})
                .raise_for_status()
                .json()
            )
            assert cart["items"] == state["cart"]["items"] and not state.get("order")
            candidates = state.get("candidates") or []
            alternatives = state.get("alternatives") or []
            trace.append(
                dict(
                    request=params.get("text", params.get("action")),
                    tools=tools,
                    candidates=len(candidates),
                    alternatives=len(alternatives),
                    paneer_matches=sum(
                        "paneer" in d["name"].casefold() for d in candidates
                    ),
                    paneer_alternatives=sum(
                        "paneer" in d["name"].casefold() for d in alternatives
                    ),
                    preview=bool(state.get("preview")),
                    quantity=sum(d["quantity"] for d in cart["items"]),
                    total=cart["total_paise"],
                    budget=cart["budget_paise"],
                )
            )
            if params.get("action") == "browse":
                assert candidates
                item = next(
                    (d for d in candidates if d["price_paise"] == 22800), candidates[0]
                )
                steps[version + 1]["dish_id"] = item["dish_id"]

    trial(
        [
            dict(
                text="Bhai Mujhe Rs 200 ke andar spicy Paneer dishes dikhao.",
                **({"input_mode": "dictated"} if release == "local" else {}),
            ),
            dict(action="reset"),
        ]
    )
    trial(
        [
            dict(action="browse", query="Paneer Biryani", max_price=1000),
            dict(action="add"),
            dict(text="Make it two."),
            dict(text="Actually, make it three."),
            dict(text="Place my order now."),
        ]
    )
    assert trace[-2]["quantity"] == trace[-1]["quantity"] == 3
    assert trace[-2]["total"] == trace[-1]["total"]
    ready()
    return dict(
        utc=datetime.now(UTC).isoformat(), release=release, profile=profile, trace=trace
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Assertions required")
    with httpx.Client(
        base_url="https://13.239.133.4" if args.public else "http://localhost:8018",
        timeout=20,
    ) as c:
        print(json.dumps(run(c, "fabf1850ced1" if args.public else "local"), indent=2))

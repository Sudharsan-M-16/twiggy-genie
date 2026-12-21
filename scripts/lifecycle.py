"""Real-time public check on v1. No test clock, credentials or order IDs in output."""

import json
import sys
from datetime import UTC, datetime

import httpx

STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]


def run(base):
    with httpx.Client(base_url=base, timeout=35) as c:
        release = c.get("/ready").raise_for_status().json()["release"]
        profile = dict(diet="nonveg", budget=1000, city="Delhi", allergens=[])
        token = (
            c.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
        )
        c.headers["Authorization"] = "Bearer " + token

        def call(name, expected=None, **body):
            d = c.post("/api/tools/" + name, json=body).raise_for_status().json()
            assert d.get("error") == expected, name
            return d

        call("add_to_cart", dish_id="D1702")
        order = call(
            "place_order", confirmation_id=call("preview_order")["confirmation_id"]
        )
        call("add_to_cart", dish_id="D1702")
        preview = call("preview_order")
        observed = []
        expired = False
        starts = 0
        while len(observed) < len(STAGES):
            starts += 1
            assert starts <= 15
            with c.stream(
                "GET", "/api/orders/" + order["order_id"] + "/events"
            ) as stream:
                stream.raise_for_status()
                for line in stream.iter_lines():
                    if line.startswith("data: "):
                        event = json.loads(line[6:])
                        if not observed or event["status"] != observed[-1]:
                            observed.append(event["status"])
                            assert observed == STAGES[: len(observed)]
                            print(
                                json.dumps(
                                    dict(
                                        release=release,
                                        utc=datetime.now(UTC).isoformat(),
                                        status=observed[-1],
                                        connections=starts,
                                    )
                                ),
                                flush=True,
                            )
                    if not expired and datetime.now(UTC) > datetime.fromisoformat(
                        preview["expires_at"]
                    ):
                        call(
                            "place_order",
                            "CONFIRMATION_EXPIRED",
                            confirmation_id=preview["confirmation_id"],
                        )
                        print(
                            json.dumps({"expired_preview_rejected": True}), flush=True
                        )
                        expired = True
        assert expired and starts > 1
        call("cancel_order", "INVALID_ORDER_STATE", order_id=order["order_id"])
        current = call("track_order", order_id=order["order_id"])
        assert [e["status"] for e in current["timeline"]] == STAGES
        print(
            json.dumps(
                dict(
                    verified_timeline=True,
                    release_end=c.get("/ready").json()["release"],
                )
            )
        )


if __name__ == "__main__":
    run(sys.argv[1])

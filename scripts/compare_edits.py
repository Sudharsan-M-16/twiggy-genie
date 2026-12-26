"""Two same-revision writes on one disposable simulated cart. Never place an order."""

import asyncio
import json
import sys
from datetime import UTC, datetime

import httpx

from scripts.smoke import client

BASE = "https://13.239.133.4"


def verify(previous, dish, outcomes, state):
    winners = [q for q, error in outcomes if error is None]
    errors = [error for _, error in outcomes if error is not None]
    lines = state["items"]
    if (
        len(winners) != 1
        or errors != ["CART_CONFLICT"]
        or state["revision"] != previous + 1
        or len(lines) != 1
        or lines[0]["dish_id"] != dish
        or lines[0]["quantity"] != winners[0]
    ):
        raise ValueError("Lost edit, unexpected refusal or inconsistent persisted cart")
    return winners[0]


async def run(revision):
    async with httpx.AsyncClient(base_url=BASE) as http:

        async def check():
            ready = (await http.get("/ready")).raise_for_status().json()
            if not (
                ready["ready"] and ready["simulated"] and ready["release"] == revision
            ):
                raise ValueError("Unexpected release or unavailable demo")

        await check()
        async with client(BASE, budget=1500) as session:
            await session.initialize()

            async def call(name, **args):
                result = await session.call_tool(name, args)
                data = result.structuredContent
                if data is None or result.isError != bool(data.get("error")):
                    raise ValueError(
                        "Missing structured result or inconsistent error flag"
                    )
                if result.isError and name != "update_cart_item":
                    raise ValueError(f"{name} failed")
                return data

            choices = await call("search_restaurants", veg=True, max_price=300)
            dish = choices["items"][0]["dish_id"]
            await call("add_to_cart", dish_id=dish, quantity=1)
            try:
                previous = (await call("view_cart"))["revision"]

                async def edit(q):
                    result = await call(
                        "update_cart_item",
                        dish_id=dish,
                        quantity=q,
                        expected_revision=previous,
                    )
                    return q, result.get("error")

                outcomes = await asyncio.gather(edit(2), edit(3))
                state = await call("view_cart")
                winner = verify(previous, dish, outcomes, state)
            finally:
                await call("clear_cart")
            if (await call("view_cart"))["items"]:
                raise ValueError("Demo cart not cleared")
        await check()
    return dict(
        utc=datetime.now(UTC).isoformat(),
        release=revision,
        previous=previous,
        outcomes=outcomes,
        persisted=winner,
        revision=state["revision"],
        cleared=True,
    )


if __name__ == "__main__":
    print(json.dumps(asyncio.run(run(sys.argv[1])), indent=2))

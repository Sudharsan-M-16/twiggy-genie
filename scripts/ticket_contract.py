"""Five local baskets × three independent MCP invariants. No remote option."""

import asyncio
import json

from smoke import client


async def call(session, tool, refusal=None, **kwargs):
    result = await session.call_tool(tool, kwargs)
    data = result.structuredContent
    assert data and result.isError == bool(refusal) and data.get("error") == refusal, (
        tool
    )
    return data


async def run():
    base = "http://127.0.0.1:8000"
    for index, filters in enumerate(
        [
            {"max_spice": 2},
            {"max_eta_minutes": 45},
            {"min_rating": 4},
            {"allergens_to_exclude": ["milk"]},
            {"diet": "jain"},
        ]
    ):
        async with client(base, 1800) as a, client(base, 1800) as b:
            await a.initialize()
            await b.initialize()
            result = await call(a, "search_restaurants", max_price=550, **filters)
            row = result["items"][index % len(result["items"])]
            dish = row["dish_id"]
            before = await call(a, "add_to_cart", dish_id=dish)
            assert before["total_paise"] == row["price_paise"]
            token = (await call(a, "preview_order"))["confirmation_id"]
            await call(b, "place_order", "CONFIRMATION_REQUIRED", confirmation_id=token)
            assert not (await call(b, "view_cart"))["items"]
            print(
                json.dumps([filters, "foreign refusal and empty peer cart", True]),
                flush=True,
            )
            quantity = 2 + index % 2
            await call(a, "update_cart_item", dish_id=dish, quantity=quantity)
            await call(a, "place_order", "CART_CHANGED", confirmation_id=token)
            cart = await call(a, "view_cart")
            assert len(cart["items"]) == 1 and cart["items"][0]["dish_id"] == dish
            assert cart["total_paise"] == quantity * row["price_paise"]
            print(
                json.dumps([filters, "stale refusal and revised total", True]),
                flush=True,
            )
            after = await call(a, "remove_from_cart", dish_id=dish)
            assert after["total_paise"] == 0 and not after["items"]
            missing = await call(
                a, "search_restaurants", query="nonexistent-fixture-042", **filters
            )
            assert not missing["items"] and not (await call(a, "view_cart"))["items"]
            print(json.dumps([filters, "empty search after removal", True]), flush=True)


if __name__ == "__main__":
    asyncio.run(run())

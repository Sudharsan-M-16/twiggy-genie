"""Discover MCP schemas or cross-check a live menu without printing credentials."""

import argparse
import asyncio
import json

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def example(session):
    """Read only. Carry filters from discovery into the menu lookup."""

    async def read(name, arguments):
        result = await session.call_tool(name, arguments)
        data = result.structuredContent
        if result.isError or not data or data.get("ok") is not True:
            raise ValueError(f"{name} failed")
        return data

    async def empty_cart():
        cart = await read("view_cart", {})
        if (
            cart.get("items") != []
            or cart.get("total_paise") != 0
            or type(cart.get("revision")) is not int
        ):
            raise ValueError("Expected an empty demo cart")
        return cart["revision"]

    before = await empty_cart()
    filters = {"veg": True, "allergens_to_exclude": ["peanut"], "max_price": 500}
    search = await read("search_restaurants", filters | {"limit": 1})
    if not search.get("items"):
        raise ValueError("No eligible dish for this example")
    dish = search["items"][0]
    menu = await read(
        "get_menu", filters | {"restaurant_id": dish["restaurant_id"], "limit": 40}
    )
    if dish not in menu.get("items", []):
        raise ValueError("The first search result differs from the menu")
    if await empty_cart() != before:
        raise ValueError("Cart revision changed")
    return {
        "dish": dish["name"],
        "price_paise": dish["price_paise"],
        "empty_cart": True,
    }


async def discover(base, *, demo=False):
    async with httpx.AsyncClient(timeout=20) as http:
        response = await http.post(
            base + "/api/eval/token",
            json=dict(diet="veg", city="Chennai", allergens=["peanuts"], budget=500),
        )
        response.raise_for_status()
        http.headers["Authorization"] = "Bearer " + response.json()["token"]
        async with (
            streamable_http_client(base + "/mcp", http_client=http) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            info = await session.initialize()
            tools = (await session.list_tools()).tools
            if not tools or any(t.outputSchema != tools[0].outputSchema for t in tools):
                raise ValueError("Expected tools with a shared result schema")
            report = dict(protocol=info.protocolVersion)
            if demo:
                report.update(tools=len(tools), example=await example(session))
            else:
                report.update(
                    inputs={t.name: t.inputSchema for t in tools},
                    shared_output=tools[0].outputSchema,
                )
            print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", nargs="?", default="http://127.0.0.1:8000")
    parser.add_argument(
        "--example",
        action="store_true",
        help="Check a dish against its menu and verify an unchanged empty cart.",
    )
    args = parser.parse_args()
    asyncio.run(discover(args.base.rstrip("/"), demo=args.example))

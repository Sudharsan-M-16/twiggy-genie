"""External bearer, cross-owner, protocol, race and cancellation receipt. Demo only."""

import asyncio
import json
import sys
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


@asynccontextmanager
async def client(base, budget=300, allergy="peanuts"):
    async with httpx.AsyncClient(timeout=20) as http:
        response = await http.post(
            base + "/api/eval/token",
            json={
                "city": "Chennai",
                "diet": "veg",
                "budget": budget,
                "allergens": [allergy],
            },
        )
        http.headers["authorization"] = (
            "Bearer " + response.raise_for_status().json()["token"]
        )
        async with (
            streamable_http_client(base + "/mcp", http_client=http) as (rx, tx, _),
            ClientSession(rx, tx) as s,
        ):
            yield s


async def smoke(base):
    receipt = {
        "utc": datetime.now(UTC).isoformat(),
        "host": httpx.URL(base).host,
        "checks": [],
    }
    async with httpx.AsyncClient() as http:
        health = (await http.get(base + "/ready")).raise_for_status().json()
        assert health["simulated"] and health["ready"]
        receipt.update(health)
        assert (await http.post(base + "/mcp")).status_code == 401
        assert (
            await http.post(
                base + "/mcp", headers={"origin": "https://foreign.invalid"}
            )
        ).status_code == 403
        receipt["checks"].extend(["missing bearer 401", "foreign origin 403"])
    async with client(base) as a, client(base) as b:
        negotiated = await asyncio.gather(a.initialize(), b.initialize())
        snapshot = json.loads(Path("artifacts/tools.json").read_text())
        assert all(i.protocolVersion == snapshot["protocol"] for i in negotiated)
        receipt["protocol"] = snapshot["protocol"]
        tools = (await a.list_tools()).tools
        assert {t.name: t.inputSchema for t in tools} == snapshot["inputs"]
        assert all(t.outputSchema == snapshot["shared_output"] for t in tools)
        receipt["tools"] = len(tools)

        async def call(session, name, expected=None, **args):
            res = await session.call_tool(name, args)
            data = res.structuredContent
            assert (
                data and data.get("error") == expected and res.isError == bool(expected)
            ), name
            receipt["checks"].append(name + " " + (expected or "ok"))
            return data

        results = await call(
            a, "search_restaurants", veg=True, max_price=150, max_eta_minutes=30
        )
        if not results["items"]:
            results = await call(a, "search_restaurants", veg=True, max_price=300)
        dish = results["items"][0]["dish_id"]
        first = results["items"][0]
        official = dish.startswith("D")
        menu = await call(a, "get_menu", restaurant_id=first["restaurant_id"])
        assert (
            (official or dish == "r1-1")
            and dish in {x["dish_id"] for x in menu["items"]}
            and all("peanut" not in x["allergens"] for x in menu["items"])
        )
        if official:
            # Select a real available nut-bearing item. The second user excludes
            # a particular tree nut, while the menu only supplies the family.
            async with (
                client(base, 1500) as source,
                client(base, 1500, "walnuts") as restricted,
            ):
                await asyncio.gather(source.initialize(), restricted.initialize())
                rows = await call(source, "search_restaurants", limit=40)
                target = next(x for x in rows["items"] if "treenut" in x["allergens"])
                await call(
                    restricted,
                    "add_to_cart",
                    "ALLERGEN_CONFLICT",
                    dish_id=target["dish_id"],
                )
                assert not (await call(restricted, "view_cart"))["items"]
                receipt["checks"].append("walnuts excluded generic tree nut label")
        for key, error in [
            ("D0428" if official else "r1-2", "ALLERGEN_CONFLICT"),
            ("D0135" if official else "r1-4", "DIET_CONFLICT"),
            ("D1927" if official else "r4-1", "RESTAURANT_CLOSED"),
        ]:
            await call(a, "add_to_cart", error, dish_id=key)
        assert (
            await call(a, "add_to_cart", dish_id=dish, quantity=1 if official else 2)
        )["total_paise"] == (1 if official else 2) * first["price_paise"]
        await call(a, "add_to_cart", "BUDGET_EXCEEDED", dish_id=dish, quantity=18)
        assert not (await call(b, "view_cart"))["items"]
        code = (await call(a, "preview_order"))["confirmation_id"]
        await call(b, "place_order", "CONFIRMATION_REQUIRED", confirmation_id=code)
        pair = await asyncio.gather(
            *(a.call_tool("place_order", {"confirmation_id": code}) for _ in range(2))
        )
        assert sum(not x.isError for x in pair) == 1
        assert (
            next(x for x in pair if x.isError).structuredContent["error"]
            == "CONFIRMATION_REQUIRED"
        )
        receipt["checks"].append("place_order two concurrent requests one success")
        oid = next(x for x in pair if not x.isError).structuredContent["order_id"]
        await call(b, "track_order", "NOT_FOUND", order_id=oid)
        await call(b, "cancel_order", "NOT_FOUND", order_id=oid)
        assert (await call(a, "track_order", order_id=oid))["status"] == "PLACED"
        assert (await call(a, "cancel_order", order_id=oid))["status"] == "CANCELLED"
        if official:
            async with client(base, 10000) as host:
                await host.initialize()
                choices = await call(
                    host,
                    "search_restaurants",
                    cuisine=first["cuisine"],
                    min_rating=first["rating"],
                    max_eta_minutes=first["eta_minutes"],
                )
                assert choices["items"] and all(
                    x["cuisine"] == first["cuisine"]
                    and x["rating"] >= first["rating"]
                    and x["eta_minutes"] <= first["eta_minutes"]
                    for x in choices["items"]
                )
                other = next(
                    x["dish_id"] for x in menu["items"] if x["dish_id"] != dish
                )
                await call(host, "add_to_cart", dish_id=other)
                await call(host, "replace_cart_item", dish_id=other, new_dish_id=dish)
                stale = (await call(host, "preview_order"))["confirmation_id"]
                await call(host, "update_cart_item", dish_id=dish, quantity=2)
                await call(host, "place_order", "CART_CHANGED", confirmation_id=stale)
                await call(host, "remove_from_cart", dish_id=dish)
                await call(
                    host,
                    "add_to_cart",
                    "BUDGET_EXCEEDED",
                    dish_id=dish,
                    quantity=2,
                    max_price=first["price_paise"] / 100,
                )
                await call(
                    host,
                    "add_to_cart",
                    dish_id=dish,
                    quantity=200000 // first["price_paise"] + 1,
                )
                high = await call(host, "preview_order")
                assert high["approval_required"] and high["total_paise"] > 200000
                ref = high["confirmation_id"]
                await call(
                    host, "place_order", "APPROVAL_REQUIRED", confirmation_id=ref
                )
                await call(
                    host,
                    "approve_high_value",
                    "INVALID_INPUT",
                    confirmation_id=ref,
                    total_paise=high["total_paise"] + 1,
                )
                await call(
                    host,
                    "approve_high_value",
                    confirmation_id=ref,
                    total_paise=high["total_paise"],
                )
                placed = await call(host, "place_order", confirmation_id=ref)
                assert placed["total_paise"] == high["total_paise"]
                await call(
                    host, "place_order", "CONFIRMATION_REQUIRED", confirmation_id=ref
                )
                await call(host, "cancel_order", order_id=placed["order_id"])
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    asyncio.run(smoke(sys.argv[1].rstrip("/")))

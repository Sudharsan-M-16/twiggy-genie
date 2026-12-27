"""Offline discovery and review regression using the licensed local catalogue.

Run PYTHONPATH=backend uv run --locked python -m evals.owner_match.
This exercises Agent and commerce directly, without a model, MCP transport,
production data, access tokens or PostgreSQL concurrency. Emit only aggregates.
"""

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import sqlalchemy as sa
from twiggy import commerce, db
from twiggy.agent import Agent, Turn
from twiggy.official import read_catalogue
from twiggy.planner import Plan
from twiggy.policy import ORIGINS

from .chat import allergy_overlap, authoritative_rows, catalogue_errors, inspect_step

ROOT = Path("data/official/twiggy_genie_v1")
LOOKUPS = (
    "Bhai Mujhe Rs 200 ke andar spicy Paneer dishes dikhao.",
    "भाई मुझे २०० रुपये के अंदर तीखा पनीर दिखाओ।",
)
PROFILES = ((5000, []), (5000, ["dairy"]), (160, ["peanut"]))
CHECKOUT = "Place my order now."


def require(condition, message):
    if not condition:
        raise ValueError(message)


class LocalTools:
    """Route validated requests to an isolated cart. Reject all other tools."""

    def __init__(self, conn, uid, city, budget, allergens):
        self.conn = conn
        self.uid = uid
        self.trace = []
        self.profile = dict(city=city, diet="veg", allergens=allergens, budget=budget)
        conn.execute(db.users.insert().values(id=uid))
        conn.execute(
            db.profiles.insert().values(
                user_id=uid,
                revision=0,
                city=city,
                diet="veg",
                budget_paise=budget * 100,
                allergens=allergens,
            )
        )
        conn.execute(db.carts.insert().values(user_id=uid, revision=0, limits={}))
        self.state = {}

    async def call_tool(self, name, args):
        require(
            name
            in {
                "view_cart",
                "restrict_cart",
                "search_restaurants",
                "add_to_cart",
                "preview_order",
            },
            "Unexpected tool",
        )
        self.trace.append(name)
        result = commerce.execute(self.conn, self.uid, name, args)
        return SimpleNamespace(structuredContent=result.model_dump(mode="json"))

    async def say(self, text):
        self.trace.clear()
        # A contrary model proposal tests that an explicit lookup retains priority.
        planner = AsyncMock()
        planner.propose.return_value = Plan(action="track")
        agent = Agent(self, planner, self.state, AsyncMock())
        await agent.turn(Turn(version=0, text=text))

    async def review(self):
        before = self.state["pending"]
        await self.say(CHECKOUT)
        after = self.state["pending"]
        require(
            self.trace == ["view_cart", "preview_order"]
            and self.state["stage"] == "confirm"
            and before["confirmation_id"] != after["confirmation_id"]
            and before["items"] == after["items"]
            and before["total_paise"] == after["total_paise"],
            "Review failed to preserve the cart or refresh the preview",
        )
        return after


async def check_lookup(tools, text, source):
    await tools.say(text)
    profile = tools.profile
    expected = [
        row
        for row in source.values()
        if row["available"]
        and row["city"] == profile["city"]
        and row["kind"] in ("veg", "jain")
        and "paneer" in row["name"].casefold()
        and row["spice_level"] >= 3
        and row["price_paise"] <= min(20000, profile["budget"] * 100)
        and not allergy_overlap(row["allergens"], profile["allergens"])
    ]
    state = tools.state
    matches = state["candidates"]
    alternatives = state.get("alternatives", [])
    require(
        {r["name"] for r in expected} == {r["name"] for r in matches}
        and len(matches) == len({r["name"] for r in matches})
        and not (matches and alternatives),
        "Grounded results differ from the independent catalogue projection",
    )
    trace = ["view_cart", "restrict_cart", "search_restaurants"]
    if not matches:
        trace.append("search_restaurants")
    require(
        tools.trace == trace
        and state["limits"]["max_price"] == 200
        and not state["cart"]["items"]
        and "pending" not in state,
        "Unexpected discovery action or state",
    )
    checked = state | {"candidates": matches + alternatives}
    limits = dict(matches=True, cap=20000, min_spice=3)
    require(
        not catalogue_errors(checked, source)
        and not inspect_step(checked, profile, limits, tools.trace),
        "Unknown or ineligible item",
    )
    if matches:
        await tools.say("Add the first")
        require(tools.state["pending"]["items"] == matches[:1], "Incorrect selection")
        await tools.review()
    return dict(
        eligible=len(expected),
        matches=len(matches),
        matches_at_184_spice_4=sum(
            row["price_paise"] == 18400 and row["spice_level"] == 4 for row in matches
        ),
        alternatives=len(alternatives),
    )


async def check_quantity(conn, source):
    tools = LocalTools(conn, "quantity", "Chennai", 5000, [])
    dish = next(
        key
        for key, row in source.items()
        if row["city"] == "Chennai"
        and row["available"]
        and row["kind"] in ("veg", "jain")
        and "paneer biryani" in row["name"].casefold()
        and row["price_paise"] == 22800
    )
    commerce.execute(
        conn, tools.uid, "add_to_cart", dict(dish_id=dish, quantity=3, max_price=1000)
    )
    await tools.say("Preview my order")
    preview = await tools.review()
    require(
        preview["total_paise"] == 68400
        and preview["budget_paise"] == 100000
        and preview["items"][0]["quantity"] == 3
        and not catalogue_errors(dict(preview=preview), source),
        "Incorrect quantity, total or cap",
    )
    return dict(
        quantity=3,
        total_paise=preview["total_paise"],
        budget_paise=preview["budget_paise"],
        tools=tools.trace,
    )


async def report():
    source = authoritative_rows(ROOT)
    data, manifest = read_catalogue(ROOT)
    engine = sa.create_engine("sqlite://", hide_parameters=True)
    profiles = []
    count = matched = 0
    with engine.begin() as conn, patch("twiggy.agent.configured", return_value=True):
        db.meta.create_all(conn)
        conn.execute(db.restaurants.insert(), data["restaurants"])
        conn.execute(db.dishes.insert(), data["dishes"])
        for budget, allergens in PROFILES:
            cities = {}
            for city in sorted(ORIGINS):
                for turn in LOOKUPS:
                    tools = LocalTools(conn, str(count), city, budget, allergens)
                    result = await check_lookup(tools, turn, source)
                    require(
                        cities.setdefault(city, result) == result,
                        "The two languages returned different results",
                    )
                    count += 1
                    matched += bool(result["matches"])
            profiles.append(
                dict(diet="veg", budget=budget, allergens=allergens, cities=cities)
            )
        quantity = await check_quantity(conn, source)
        orders = conn.scalar(sa.select(sa.func.count()).select_from(db.orders))
        require(orders == 0, "Unexpected order")
    engine.dispose()
    return dict(
        scope="Local in-memory SQLite, direct commerce calls, stub planner, no transport",
        catalogue=manifest["sha256"]["dishes.json"],
        languages=["Hinglish", "Hindi"],
        lookups=count,
        matched_with_fresh_preview=matched,
        no_exact_match=count - matched,
        profiles=profiles,
        three_portions=quantity,
        orders=orders,
    )


if __name__ == "__main__":
    print(json.dumps(asyncio.run(report()), indent=2))

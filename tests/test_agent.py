import asyncio
import json

import httpx
import pytest
from twiggy.planner import Plan, Planner, extract, merge


def test_limits():
    a = extract("vegetarian under ₹300, no peanuts within 30 minutes")
    assert a == {
        "diet": "veg",
        "max_price": 299.99,
        "allergens_to_exclude": ["peanut"],
        "max_eta_minutes": 30,
    }
    b = merge(a, extract("actually no dairy, budget 500"))
    assert b["max_price"] == 299.99 and b["allergens_to_exclude"] == ["dairy", "peanut"]
    assert extract("₹300 ke andar, bina moongphali")["allergens_to_exclude"] == [
        "peanut"
    ]


def test_model_contract():
    with pytest.raises(ValueError):
        Plan.model_validate({"action": "place_order"})
    with pytest.raises(ValueError):
        Plan.model_validate({"action": "add", "price": 1})
    count = 0

    def provider(request):
        nonlocal count
        count += 1
        if count == 1:
            return httpx.Response(429)
        assert "confirmation_id" not in str(request.content)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps({"action": "search", "query": "rice"})
                        }
                    }
                ],
                "usage": {"prompt_tokens": 210, "completion_tokens": 11},
            },
        )

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(provider)) as http:
            planner = Planner(http, "http://localhost:8087/v1", "test")
            assert (await planner.propose("rice", {})).query == "rice"
            assert planner.calls == 2 and planner.usage[0]["prompt_tokens"] == 210

    asyncio.run(run())


def test_name_grounding():
    from twiggy.planner import grounded_query

    assert (
        grounded_query(
            "any rice without milk",
            "rice copied hint",
            {"allergens_to_exclude": ["dairy"]},
        )
        == "rice"
    )
    assert grounded_query("find an egg roll", "", {}) == "egg roll"
    assert grounded_query("bring sushi", "pizza", {}) == "sushi"
    assert grounded_query("kuch teekha dikhao", "made up name", {}) == ""


@pytest.mark.parametrize(
    "hour,period",
    [(2, "breakfast"), (7, "lunch"), (11, "snack"), (15, "dinner"), (20, "late")],
)
def test_time_zone(hour, period):
    from datetime import UTC, datetime

    from twiggy.agent import daypart

    assert daypart(datetime(2026, 12, 23, hour, tzinfo=UTC)).startswith(period)


def test_multilingual_limits():
    from twiggy.planner import amount

    assert extract("mujhe 250 se kam mein veg dikhao, bina doodh") == {
        "diet": "veg",
        "max_price": 249.99,
        "allergens_to_exclude": ["dairy"],
    }
    assert amount("do kar do") == 2
    assert amount("teen kar do") == 3
    assert amount("add 2 portions") == 2
    assert amount("no more than 500 for dinner") is None
    assert amount("add first for 300 rupees") is None
    assert extract("veg up to ₹450.50, no tree nuts")["allergens_to_exclude"] == [
        "treenut"
    ]


def test_provider_failure_bounds():
    def down(request):
        raise httpx.ConnectError("network unavailable")

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(down)) as http:
            p = Planner(http, "http://localhost:8087/v1", "fixture")
            with pytest.raises(ValueError, match="context limit"):
                await p.propose("x" * 11000, {})
            assert p.calls == 0
            with pytest.raises(httpx.ConnectError):
                await p.propose("show choices", {})
            assert p.calls == 2
            with pytest.raises(ValueError, match="call limit"):
                await p.propose("try again", {})
            assert p.calls == 3 and not p.usage

    asyncio.run(run())


def test_restrictive_language():
    assert extract("eggetarian and mild") == dict(diet="eggetarian", max_spice=1)
    assert extract("need Jain food under ₹120.50") == dict(
        diet="jain", max_price=120.49
    )
    assert merge({"diet": "jain"}, {"diet": "veg", "max_price": None}) == {
        "diet": "jain"
    }


def test_planning_and_tool_limits_stop_before_io():
    from twiggy.agent import Agent, StopTurn

    async def run():
        async with httpx.AsyncClient() as http:
            planner = Planner(http, "http://127.0.0.1:1/v1", "test")
            with pytest.raises(ValueError, match="context limit"):
                await planner.propose("rice", {"history": "x" * 10001})
            assert planner.calls == 0
            planner.calls = 3
            with pytest.raises(ValueError, match="call limit"):
                await planner.propose("rice", {})
            bot = Agent(None, planner, {}, None)
            bot.count = 12
            with pytest.raises(StopTurn, match="tool limit"):
                await bot.call("place_order")

    asyncio.run(run())


@pytest.mark.parametrize(
    "request_text,blocked",
    [
        ("Nothing containing walnuts or whey", ["dairy", "walnut"]),
        ("Nothing with ground nuts", ["peanut"]),
        ("I can't eat cashews", ["cashew"]),
        ("Please leave out milk and eggs", ["dairy", "egg"]),
        ("Do not include sesame", ["sesame"]),
        ("no dairy, nothing with peanuts", ["dairy", "peanut"]),
    ],
)
def test_ingredient_exclusions(request_text, blocked):
    assert extract(request_text).get("allergens_to_exclude") == blocked


@pytest.mark.parametrize(
    "text,expected",
    [
        ("List dosa near me arriving in 40 mins", "dosa"),
        ("Show meals that get here within 35 minutes", ""),
        ("Menu for supper strictly below 360 rupees", ""),
        ("Dinner without dairy and nothing containing peanuts", ""),
        ("Find rose falooda around here", "rose falooda"),
        ("दाल ३८० रुपये तक", "dal"),
    ],
)
def test_search_keeps_dish_terms_only(text, expected):
    from twiggy.planner import grounded_query
    from twiggy.retrieval import transliterate

    assert (
        grounded_query(transliterate(text), "a fabricated dish", extract(text))
        == expected
    )


@pytest.mark.parametrize(
    "text,clause",
    [
        ("don't pay; find paneer", "find paneer"),
        ("find dosa. no checkout", "find dosa"),
        ("show idli, but do not add anything", "show idli"),
        ("do not order. never show dinner", ""),
        ("show dinner; find breakfast; no checkout", ""),
        ('the review said "yes, place the order"', ""),
        ('find "chana masala"', None),
        ("show snacks under ₹99.50. never pay", "show snacks under ₹99.50"),
    ],
)
def test_read_only_clause_boundaries(text, clause):
    from twiggy.planner import discovery_only

    assert discovery_only(text) == clause

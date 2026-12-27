"""Check conversational context while keeping transaction authority out of search."""

import asyncio
from unittest.mock import AsyncMock, call

import pytest
from twiggy.agent import Agent, Turn
from twiggy.planner import Plan, discovery_only, extract, grounded_query, read_scope
from twiggy.retrieval import relevance, transliterate


@pytest.mark.parametrize(
    "msg,expected",
    [
        (
            "We're leaning toward pepper lime soup, any recommendations?",
            "pepper lime soup",
        ),
        ("I might really go for a rose tea before work. What do you have?", "rose tea"),
        ("Suppose I wanted galactic tea for lunch, what can I get?", "galactic tea"),
        ("We could go for River Road after class. What do you suggest?", "river road"),
        ("Can we browse your mushroom rice selection?", "mushroom rice"),
        ("Yaar, kesar lassi ke options hain kya?", "kesar lassi"),
        ("Show me Yaar bakery", "yaar bakery"),
        ("Selection Cafe", "selection cafe"),
        ("Show me yaar paneer under ₹295 without soy", "yaar paneer"),
        ("Show me noodles, any suggestions with truffle?", "noodles truffle"),
    ],
)
def test_discovery_keeps_all_unknown_words(msg, expected):
    msg = msg.casefold()
    assert grounded_query(msg, "wrong", extract(msg)) == expected


def test_discovery_tags_cannot_hide_commands():
    for tail in ("pay", "change the second", "add it", "confirm"):
        assert read_scope(f"we might go for tea. what do you have? {tail}") is None
    assert (
        discovery_only(transliterate("पनीर दिखाओ, अभी कार्ट में मत डालना।"))
        == "paneer dikhao"
    )
    assert discovery_only(transliterate("कार्ट में मत डालो।")) == ""
    assert discovery_only("mat add karo") == ""
    assert discovery_only("noodles dikhao, mat add karo") == "noodles dikhao"


def test_repeat_typo_in_short_name_never_permits_an_unrelated_edit():
    assert relevance("dosaa", "Masala Dosa", "Cafe") == 1
    assert relevance("idlli", "Idli", "Cafe") == 1
    assert not relevance("doza", "Dosa", "Cafe")
    assert not relevance("dosaq", "Dosa", "Cafe")
    assert not relevance("idlli", "Idli", "Cafe", fuzzy=False)
    assert not relevance("idlli ocean", "Idli", "Cafe")


def test_spicy_preferences_use_hotter_matches_without_losing_the_only_dish():
    bot = Agent(None, AsyncMock(), {}, AsyncMock())
    moderate = dict(name="A", spice_level=3)
    hot = dict(name="B", spice_level=4)
    bot.call = AsyncMock(return_value=dict(items=[moderate, hot]))
    assert asyncio.run(bot.search({}, "spicy")) == [hot]
    bot.call.return_value = dict(items=[moderate])
    assert asyncio.run(bot.search({}, "spicy")) == [moderate]


def test_a_menu_location_stays_bound_to_the_lookup(monkeypatch):
    monkeypatch.setattr("twiggy.agent.configured", lambda: True)
    for text, expected in [
        ("Show your Pune rose tea options", dict(query="rose tea", city="Pune")),
        ("Browse your Mumbai chai selection", dict(query="chai", city="Mumbai")),
        ("Show me your Delhi noodle menu", dict(query="noodle", city="Delhi")),
        ("Show me Delhi chaat", dict(query="delhi chaat")),
        ("Find your Juniper idli options", dict(query="juniper idli")),
    ]:
        cart = dict(items=[], revision=4, budget_paise=50000, total_paise=0)
        bot = Agent(None, AsyncMock(), dict(cart=cart), AsyncMock())
        bot.call = AsyncMock(side_effect=[cart, dict(items=[dict(name="one")])])
        bot.planner.propose.return_value = Plan(action="search")
        asyncio.run(bot.turn(Turn(version=1, text=text)))
        assert bot.call.await_args_list == [
            call("view_cart"),
            call("search_restaurants", **expected, limit=40),
        ]

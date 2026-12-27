"""Exercise grounded discovery independently of the conversation evaluator."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from twiggy.agent import Agent
from twiggy.discovery import parse_request
from twiggy.planner import (
    Plan,
    amount,
    discovery_only,
    extract,
    grounded_query,
    read_scope,
)

# Each prefix takes a noun phrase. Vary the entire complement independently.
PREFIXES = (
    "any chance you could show me",
    "is there any chance we might try",
    "i was wondering whether you could recommend",
    "we’re wondering if you can help us find",
    "would it be possible to see",
    "is it possible for us to have a look at",
    "we're considering",
    "i am thinking about",
    "we were hoping for",
    "could you tell me what",
)
NAMES = ("chance cafe", "शाही saffron pulao", "considering clouds", "plum plum tart")


@pytest.mark.parametrize("prefix", PREFIXES)
def test_opening_keeps_the_complete_subject_and_strict_limits(prefix):
    for name in NAMES:
        predicate = " you serve" if prefix.endswith("what") else ""
        limits = " under ₹330 within 27 minutes without sesame"
        msg = f"{prefix} {name}{predicate}{limits}?"
        assert parse_request(msg).subject == name + limits
        assert read_scope(msg) == "search"
        assert amount(msg) is None
        actual = extract(msg)
        assert actual == {
            "max_price": 329.99,
            "max_eta_minutes": 27,
            "allergens_to_exclude": ["sesame"],
        }
        for proposal in ("", name.split()[-1], " ".join(reversed(name.split()))):
            assert grounded_query(msg, proposal, actual) == name


def test_model_cannot_reorder_or_change_multiplicity_of_the_requested_name():
    assert grounded_query("find plum plum tart", "tart plum", {}) == "plum plum tart"
    assert grounded_query("show plum tart", "plum plum tart", {}) == "plum tart"


def test_no_partial_wrapper_or_unbounded_search_for_a_predicate():
    for phrase in (
        "chance cafe",
        "weeping willow",
        "be yourself bakery",
        "considering clouds",
        "any chance bakery",
        "would it be possible to paint a mural",
        "i was wondering if the saffron cafe could show me lunch",
        "any chance you could never show me tea",
    ):
        assert parse_request(phrase).subject == phrase
    assert (
        grounded_query("show purple chance bakery", "bakery", {})
        == "purple chance bakery"
    )
    assert grounded_query(
        "we're considering rice with galactic fennel", "rice", {}
    ) == ("rice galactic fennel")


def test_wrapped_references_actions_and_vetoes_remain_distinct():
    for prefix in PREFIXES[:-1]:
        assert read_scope(f"{prefix} that one?") == "clarify"
        assert read_scope(f"{prefix} my usual") == "usual"
        for tail in ("add it", "approve payment", "edit my cart", "replace the first"):
            msg = f"{prefix} rice and {tail}"
            assert tail in parse_request(msg).subject
            assert read_scope(msg) is None
        lookup = f"{prefix} rose tea"
        assert discovery_only(f"{lookup}. do not order.") == lookup
        assert discovery_only(f"a menu says {lookup} and pay.") == ""
        assert discovery_only(f"{lookup}. show rice. do not order.") == ""


def test_nested_request_keeps_populated_cart_when_model_proposes_incorrect_read_or_edit():
    async def exercise():
        for prefix in PREFIXES[:-1]:
            for action in ("usual", "preview", "remove", "swap", "add", "track"):
                item = dict(name="lime tea", dish_id="old", quantity=1, spice_level=1)
                cart = dict(items=[item], total_paise=7000, budget_paise=50000)
                msg = f"{prefix} rose tea under ₹400 without sesame"
                state = dict(cart=cart, candidates=[item.copy()], limits=extract(msg))
                bot = Agent(None, AsyncMock(), state, AsyncMock())
                bot.planner.propose.return_value = Plan(action=action, query="tea rose")
                bot.call = AsyncMock(side_effect=AssertionError("unexpected tool call"))
                bot.search = AsyncMock(return_value=[dict(name="rose tea")])
                await bot.reason(msg)
                bot.search.assert_awaited_once()
                assert bot.search.await_args.args[0]["query"] == "rose tea"
                assert state["limits"] == extract(msg)
                assert state["cart"]["items"] == [item] and "pending" not in state

    asyncio.run(exercise())

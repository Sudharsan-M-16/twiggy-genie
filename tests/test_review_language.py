"""Order requests are not approval. Discovery still needs a grounded subject."""

import asyncio
from unittest.mock import AsyncMock, call

import pytest
from twiggy.agent import Agent, Turn
from twiggy.planner import Plan, extract, grounded_query
from twiggy.retrieval import transliterate


def diner(monkeypatch, *, empty=False):
    monkeypatch.setattr("twiggy.agent.configured", lambda: True)
    line = dict(name="Mint rice", dish_id="rice", spice_level=1, quantity=1)
    cart = dict(
        items=[] if empty else [line],
        budget_paise=500000,
        total_paise=0 if empty else 210000,
        revision=3,
    )
    state = dict(cart=cart, candidates=[line])
    if not empty:
        state.update(pending=dict(confirmation_id="old", revision=3), stage="extra")
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.planner.propose.return_value = Plan(action="add")
    bot.call = AsyncMock(
        return_value=cart | dict(confirmation_id="fresh", approval_required=True)
    )
    return bot


@pytest.mark.parametrize(
    "message",
    [
        "Place my order now.",
        "Please place the order!",
        "Can you place this order?",
        "Please  place  my  order.",
        "Check out, please.",
        "Abhi mera order place karo.",
        "Order kar do",
        "Mera order review karo",
        "Abhi order preview kar do",
        "ऑर्डर रिव्यू करो।",
        "मेरा ऑर्डर अभी प्लेस कर दो।",
        "ऑर्डर कर दीजिए।",
    ],
)
def test_checkout_reopens_review_even_with_prior_extra_consent_stage(
    monkeypatch, message
):
    bot = diner(monkeypatch)
    reply = asyncio.run(bot.turn(Turn(version=1, text=message)))
    assert bot.call.await_args_list == [call("view_cart"), call("preview_order")]
    bot.planner.propose.assert_not_awaited()
    assert bot.s["pending"]["confirmation_id"] == "fresh"
    assert bot.s["stage"] == "confirm" and "₹2,000" in reply and "?" in reply

    # Only a new explicit decision can reach the extra approval step.
    asyncio.run(bot.turn(Turn(version=2, text="yes")))
    assert bot.s["stage"] == "extra"
    assert bot.call.await_args_list[-1:] == [call("view_cart")]
    assert bot.call.await_count == 3


def test_checkout_without_cart_is_not_a_search(monkeypatch):
    bot = diner(monkeypatch, empty=True)
    reply = asyncio.run(bot.turn(Turn(version=1, text="Place my order now.")))
    assert "empty" in reply and "pending" not in bot.s
    bot.call.assert_awaited_once_with("view_cart")


@pytest.mark.parametrize(
    "message",
    [
        "Do not place my order now.",
        'The menu said "place my order now."',
        "Mera order place mat karo",
        "मेरा ऑर्डर मत करो।",
        "“ऑर्डर कर दो”",
        "Yes, place my order and add the first.",
        "Add the first then place my order.",
        "Place   my order and add the first.",
        "Order place karo aur pehla add karo",
        "मेरा ऑर्डर   मत करो और पहला जोड़ो।",
    ],
)
def test_veto_quotes_or_additional_edits_grant_no_authority(monkeypatch, message):
    bot = diner(monkeypatch)
    asyncio.run(bot.turn(Turn(version=1, text=message)))
    bot.call.assert_awaited_once_with("view_cart")
    assert "pending" not in bot.s and "stage" not in bot.s


def test_checkout_modifier_tightens_before_clarification(monkeypatch):
    bot = diner(monkeypatch)
    reply = asyncio.run(
        bot.turn(Turn(version=1, text="Place my order only under ₹900, no peanuts"))
    )
    assert bot.call.await_args_list == [
        call("view_cart"),
        call("restrict_cart", max_price=899.99, allergens_to_exclude=["peanut"]),
    ]
    assert "pending" not in bot.s and reply.count("?") == 1


@pytest.mark.parametrize(
    "message,expected",
    [
        ("Bhai Mujhe Rs 200 ke andar spicy Paneer dishes dikhao.", "options"),
        ("भाई मुझे २०० रुपये के अंदर तीखा पनीर दिखाओ।", "options"),
    ],
)
def test_addressed_request_keeps_the_food_budget_and_heat(
    monkeypatch, message, expected
):
    bot = diner(monkeypatch, empty=True)
    bot.call.return_value = {
        "items": [
            dict(name="Mint paneer", spice_level=1),
            dict(name="Pepper paneer", spice_level=4),
        ]
    }
    reply = asyncio.run(bot.turn(Turn(version=1, text=message)))
    assert bot.call.await_args_list == [
        call("view_cart"),
        call("restrict_cart", max_price=200),
        call("search_restaurants", query="paneer", max_price=200, limit=40),
    ]
    assert expected in reply
    assert bot.s["candidates"] == [dict(name="Pepper paneer", spice_level=4)]
    assert "alternatives" not in bot.s


def test_address_is_not_a_global_stopword():
    for text, name in [
        ("Bhai, show me Juniper paneer under ₹300 without soy", "juniper paneer"),
        ("Bhai, mujhe shahi paneer dikhao", "shahi paneer"),
        ("Bhai cafe", "bhai cafe"),
        ("Show me Bhai special dosa", "bhai special dosa"),
        ("Bhai special dosa dikhao", "bhai special dosa"),
    ]:
        msg = transliterate(text).casefold()
        assert grounded_query(msg, "paneer", extract(msg)) == name


def test_meal_context_is_not_part_of_the_dish():
    for text, food in [
        ("Recommend wild garlic soup for our lunch break", "wild garlic soup"),
        ("Find thalii for two friends to pick from", "thalii"),
        ("Show a few mushroom dosa choices", "mushroom dosa"),
        ("Show a few mushroom dosa with basil", "few mushroom dosa basil"),
        ("Show me Friends Cafe", "friends cafe"),
        ("List tea break cafe", "tea break cafe"),
    ]:
        assert grounded_query(text.lower(), "", extract(text)) == food


def test_budget_revision_is_not_a_quantity_or_dish_change():
    from twiggy.planner import BUDGET_FOLLOWUP

    for verb in ("make it", "make that", "keep it"):
        phrase = f"{verb} below ₹345"
        assert BUDGET_FOLLOWUP.fullmatch(phrase)
        assert extract(phrase) == {"max_price": 344.99}
    for phrase in (
        "make it 2",
        "make it three",
        "make it below 345 and add",
        "make it under ₹350 with soy",
    ):
        assert not BUDGET_FOLLOWUP.fullmatch(phrase)


@pytest.mark.parametrize("dish", ["truffle poha", "yuzu rice", "ginger soup"])
def test_conversational_markers_do_not_remove_unknown_ingredients(dish):
    from twiggy.planner import discovery_only

    for text in (
        f"yaar mujhe {dish} dikhao",
        f"what could you recommend if we wanted {dish}?",
        f"what would you suggest if i felt like some {dish}?",
        f"{dish} dikhao bhai, bas dekhna hai",
    ):
        assert grounded_query(discovery_only(text) or text, "", extract(text)) == dish
    assert grounded_query(f"yaar {dish} cafe", "", {}) == f"yaar {dish} cafe"
    assert grounded_query("find salt if desired", "", {}) == "salt if desired"


def test_only_an_explicit_lookback_can_repeat_a_budgeted_lookup():
    from twiggy.planner import BUDGET_FOLLOWUP

    for text in (
        "same dish but below ₹287",
        "keep the same search under ₹410",
        "these options within 320",
    ):
        assert BUDGET_FOLLOWUP.fullmatch(text)
    for text in (
        "that dish and change rice under ₹250",
        "same dish except nuts under ₹250",
        "keep the same search and buy 2",
    ):
        assert not BUDGET_FOLLOWUP.fullmatch(text)


def test_read_only_request_can_disambiguate_an_informal_address():
    from twiggy.planner import discovery_only

    for lead in ("bhai", "yaar"):
        # With a separate veto, chahiye is a request to see options only.
        for dish in ("truffle rice", "rose chai", "lemon idli"):
            msg = f"{lead} {dish} chahiye, order mat karna"
            assert discovery_only(msg) == f"{dish} chahiye"
        assert (
            discovery_only(f"{lead} cafe dikhao, order mat karna")
            == f"{lead} cafe dikhao"
        )
        assert (
            discovery_only(f"show me {lead} cafe, order mat karna")
            == f"show me {lead} cafe"
        )


@pytest.mark.parametrize("address", ["Bhai", "Yaar", "भाई"])
@pytest.mark.parametrize("dish", ["methi paratha", "apple rose chaat", "spicy paneer"])
def test_address_needs_both_a_bound_and_request_predicate(address, dish):
    for phrase in ("256 rupaye se kam mein", "under ₹310", "Rs 410 ke andar"):
        text = transliterate(f"{address} {phrase} {dish} dikhao").casefold()
        assert grounded_query(text, "", extract(text)) == dish.removeprefix("spicy ")
    text = f"{address} 54 bakery".casefold()
    assert grounded_query(text, "", {}).endswith("bakery")
    assert grounded_query(text, "", {}).split()[0] == address.casefold()


@pytest.mark.parametrize(
    "text",
    [
        "this time below ₹351 please",
        "for now keep it under ₹380",
        "this time under ₹390, no peanuts",
        "below ₹329, without soy",
        "no dairy, under ₹401 please",
        "under ₹398, vegetarian only",
    ],
)
def test_price_change_retains_subject_and_all_prior_limits(monkeypatch, text):
    monkeypatch.setattr("twiggy.agent.configured", lambda: True)
    menu = dict(params=dict(query="arbi masala", city="Delhi"), spice="any")
    cart = dict(items=[], total_paise=0, budget_paise=29500, revision=4)
    state = dict(
        discovery=menu,
        cart=cart,
        limits=dict(max_price=295, allergens_to_exclude=["egg"]),
        servings=2,
    )
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.call = AsyncMock(
        return_value={"items": [dict(name="Arbi masala", spice_level=1)]}
    )
    bot.planner.propose.side_effect = AssertionError(
        "Should only rerun the previous search"
    )
    asyncio.run(bot.turn(Turn(version=2, text=text)))
    assert bot.call.await_args_list[-1].args == ("search_restaurants",)
    kw = bot.call.await_args_list[-1].kwargs
    assert (kw["query"], kw["city"], kw["max_price"]) == (
        "arbi masala",
        "Delhi",
        147.50,
    )
    assert set(kw["allergens_to_exclude"]) == {
        "egg",
        *extract(text).get("allergens_to_exclude", []),
    }
    if "vegetarian" in text:
        assert kw["diet"] == "veg"
    assert state["servings"] == 2 and state["discovery"] == menu


def test_compound_refinement_rejects_unparsed_clauses():
    from twiggy.planner import price_refinement

    for text in (
        "under ₹300, no truffle",
        "under ₹300, no soy on the first",
        "no peanuts, order the first under ₹300",
        "under ₹300, instead show pasta",
        "no peanuts, under ₹300, make it three",
        "under 30 minutes",
        "make it 2",
        "under ₹310 for each guest",
        "below ₹310, not vegetarian",
        "no peanuts, but place it",
        "no soy, this time find paneer below ₹400",
    ):
        assert not price_refinement(text, extract(text)), text

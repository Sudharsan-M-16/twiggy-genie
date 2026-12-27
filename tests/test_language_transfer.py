"""Order requests are not approval. Discovery still needs a grounded subject."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from twiggy.agent import Agent, Turn
from twiggy.planner import extract, grounded_query
from twiggy.retrieval import transliterate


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


@pytest.mark.parametrize(
    "food",
    [
        "sweet corn soup",
        "saffron garlic rice",
        "kesar rose tea",
        "methi paratha",
        "sugar apple salad",
    ],
)
def test_polite_envelopes_preserve_all_food_tokens(food):
    from twiggy.planner import read_scope

    for head, tail in [
        ("maybe some ", " for lunch?"),
        ("perhaps a few ", " choices please"),
        ("if possible, could you show me ", "?"),
        ("i'd like to see ", " if possible"),
        ("what might we get if we wanted ", "?"),
        ("what could i have if i felt like ", "?"),
        ("mujhe koi ", " mil sakti hai kya?"),
        ("bhai mujhe koi ", " dikhao"),
    ]:
        msg = head + food + tail
        assert grounded_query(msg, "tea", extract(msg)) == food, msg
        assert read_scope(msg) == "search", msg


@pytest.mark.parametrize(
    "text",
    [
        "if possible, order some tea",
        "maybe add a dosa",
        "what could we get if we wanted to place our order",
        "show paneer and place the order if possible",
        "mujhe koi paneer order karo",
    ],
)
def test_polite_language_does_not_hide_transaction_words(text):
    from twiggy.planner import read_scope

    assert read_scope(text) is None


def test_possible_or_conditional_is_not_a_global_stopword():
    for text, name in [
        ("show me maybe cafe", "maybe cafe"),
        ("show me koi tea", "koi tea"),
        ("find lemon pasta if available with basil", "lemon pasta if available basil"),
        ("maybe bakery", "maybe bakery"),
    ]:
        assert grounded_query(text, "", {}) == name


@pytest.mark.parametrize(
    "subject",
    ["mushroom rolls", "wild garlic noodles", "potato parathas", "coconut buns"],
)
def test_scope_only_modifiers_leave_the_full_dish(subject):
    for text in [
        f"would you recommend a few {subject} for a quick bite?",
        f"maybe we could browse your {subject} selection",
        f"perhaps i might try {subject} for my late breakfast",
        f"list some {subject} for our early lunch",
    ]:
        assert grounded_query(text, "", extract(text)) == subject, text


def test_modifiers_are_not_global_stopwords():
    for term in (
        "few fellows cafe",
        "a few mushroom dosa with basil",
        "maybe tea",
        "our bakery",
        "late breakfast bakery",
    ):
        assert " ".join(grounded_query("find " + term, "", {}).split()) == {
            "a few mushroom dosa with basil": "few mushroom dosa basil",
            "late breakfast bakery": "bakery",
        }.get(term, term)


@pytest.mark.parametrize(
    "reminder", ["abhi sirf dekhna hai", "bas dekhna hai", "sirf dekhna hai"]
)
def test_browsing_limits_can_never_grant_a_cart_edit(reminder):
    from twiggy.planner import discovery_only

    assert discovery_only(reminder) == ""
    for msg in (
        f"{reminder}, veg options dikhao 400 ke andar",
        f"veg options dikhao 400 ke andar, {reminder}",
    ):
        clause = discovery_only(msg)
        assert clause == "veg options dikhao 400 ke andar"
        assert extract(msg) == {"diet": "veg", "max_price": 400}
        assert grounded_query(clause, "", extract(msg)) == ""
    assert discovery_only(f"{reminder}, add two") == ""
    assert discovery_only(f"buy that. {reminder}") == ""

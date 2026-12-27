"""Search context can survive a restriction, never a new request or edit."""

from itertools import permutations

import pytest
from twiggy.planner import extract, grounded_query, price_refinement
from twiggy.retrieval import transliterate


def test_constraint_order_and_punctuation_do_not_lose_the_subject():
    for order in permutations(("below ₹397", "no dairy", "vegetarian only")):
        for separator in (" ", ", ", " and ", " aur "):
            msg = separator.join(order)
            limits = extract(msg)
            assert limits == dict(
                max_price=396.99, allergens_to_exclude=["dairy"], diet="veg"
            )
            assert price_refinement(msg, limits), msg


def test_full_coverage_is_required_before_reusing_a_subject():
    for unexpected in (
        "buy two",
        "without truffle",
        "undo",
        "show us tea",
        "unless",
        "for 2",
        "except curry",
        "no dairy or pizza",
        "30 minutes",
        "more",
        "vegan",
    ):
        for order in permutations(("under ₹399", "without egg", unexpected)):
            text = " ".join(order)
            assert not price_refinement(text, extract(text)), text


@pytest.mark.parametrize(
    "raw",
    [
        "Below ₹345 without soy",
        "Limit that to below 321 rupees and skip wheat please",
        "No sesame under ₹429",
        "Keep it under ₹318, avoid eggs",
        "अब 390 रुपये से कम बिना सोया",
        "Ab 390 rupaye se kam bina soy",
        "Under ₹399 without soy and dairy",
        "Without tree nuts and milk under ₹340",
    ],
)
def test_scope_can_be_implied_between_adjacent_constraints(raw):
    text = transliterate(raw.casefold())
    limits = extract(text)
    assert "max_price" in limits and "allergens_to_exclude" in limits
    assert price_refinement(text, limits)


def test_prompted_preference_only_strips_the_framing():
    for food in ("lime pickle", "carrot halwa", "wild fennel noodles"):
        for opening in ("thinking of", "considering", "leaning towards"):
            msg = f"{opening} {food} after work, what do you suggest?"
            assert grounded_query(msg, "", extract(msg)) == food
    assert grounded_query("thinking cafe", "", {}) == "thinking cafe"

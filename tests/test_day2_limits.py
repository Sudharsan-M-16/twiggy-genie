"""Multilingual restrictions, negation and corrected references."""

import pytest
from twiggy.planner import amount, extract, position
from twiggy.policy import conflict


@pytest.mark.parametrize(
    "message",
    [
        "No dairy or peanuts, please",
        "Mujhe doodh aur mungfali nahi chahiye",
        "दूध और मूंगफली के बिना खाना दिखाओ",
        "Please skip milk and groundnuts",
    ],
)
def test_exclusions_reach_policy(message):
    exclusions = extract(message).get("allergens_to_exclude", [])
    for allergen in ("dairy", "peanut"):
        assert conflict("veg", [allergen], "veg", exclusions) == "ALLERGEN_CONFLICT"


def test_positive_ingredient_is_not_an_exclusion():
    assert extract("egg fried rice without soy")["allergens_to_exclude"] == ["soy"]


def test_corrected_reference():
    assert position("add the second one, not the first") == 2


def test_negated_quantity():
    assert amount("don't make it three") is None


def test_quantity_correction():
    assert amount("make it two, actually make it three") == 3


def test_hindi_quantity():
    assert amount("इसे दो कर दो") == 2


def test_polite_cap_is_not_a_dish():
    from twiggy.planner import grounded_query

    msg = "Could you find vegetarian food up to Rs 275?"
    assert extract(msg)["max_price"] == 275
    assert grounded_query(msg, "", extract(msg)) == ""

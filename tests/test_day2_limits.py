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


@pytest.mark.parametrize(
    "label", ["walnuts", "pecans", "pistachios", "hazelnuts", "macadamias"]
)
def test_specific_nut_exclusions_block_generic_labels(label):
    from twiggy.policy import allergens

    limits = extract(f"rice without {label}")
    assert (
        conflict("veg", ["tree_nut"], "veg", limits["allergens_to_exclude"])
        == "ALLERGEN_CONFLICT"
    )
    assert (
        conflict("veg", [label], "veg", allergens(["tree nuts"])) == "ALLERGEN_CONFLICT"
    )
    assert conflict("veg", ["tree_nut"], "veg", [label]) == "ALLERGEN_CONFLICT"


def test_plural_and_compound_allergens():
    assert "peanut" in extract("no peanut butter")["allergens_to_exclude"]
    assert "treenut" in extract("no tree nuts")["allergens_to_exclude"]
    assert "gluten" in extract("gluten-free")["allergens_to_exclude"]
    assert "dairy" in extract("no whey")["allergens_to_exclude"]


@pytest.mark.parametrize(
    "message,query",
    [
        ("Actually I'm allergic to groundnuts and milk. Show me safe options", ""),
        ("Veg chahiye, zyada se zyada 350 rupaye, bina doodh", ""),
        ("मुझे शाकाहारी खाना दिखाओ, मूंगफली नहीं चाहिए", ""),
        ("I can spend at most 325 rupees on lunch", ""),
        ("Now only mild food within that amount", ""),
        ("I can spend 290 rupees on paneer tikka", "paneer tikka"),
        ("Show blackcurrant dosa without peanuts", "blackcurrant dosa"),
    ],
)
def test_constraint_language_preserves_food(message, query):
    from twiggy.planner import grounded_query

    assert grounded_query(message, "rice", extract(message)) == query


def test_fractional_currency_suffix():
    assert extract("under 300.50 rupees")["max_price"] == 300.49
    assert extract("299.99 rupaye")["max_price"] == 299.99


def test_pair_edit():
    assert amount("Can you make that a pair?") == 2
    assert amount("make it a pair or three") is None
    assert amount("don't make it a pair") is None


def test_followup_and_strict_cap():
    from twiggy.planner import grounded_query

    msg = "Also avoid milk"
    assert grounded_query(msg, "milk", extract(msg)) == ""
    assert extract("300 rupaye se kam")["max_price"] == 299.99
    assert extract("₹1,250.50 se kam")["max_price"] == 1250.49


def test_generic_nut_metadata():
    for exclusion in ("peanut", "treenut", "cashew"):
        assert conflict("veg", ["nuts"], "veg", [exclusion]) == "ALLERGEN_CONFLICT"


@pytest.mark.parametrize(
    ("phrase", "expected"),
    [
        ("Dosa without milk or tree nuts please", "dosa"),
        ("Exclude peanuts too", ""),
        ("No whey either", ""),
        ("Egg rice without soy", "egg rice"),
        ("Peanut chikki", "peanut chikki"),
        ("Find tea without ground nuts", "tea"),
    ],
)
def test_exclusion_syntax_is_not_food(phrase, expected):
    from twiggy.planner import grounded_query

    assert grounded_query(phrase, "", extract(phrase)) == expected


@pytest.mark.parametrize(
    "phrase,query",
    [
        ("Any lunch that takes at most 55 minutes?", ""),
        ("Find dosa that takes 42 mins", "dosa"),
        ("Which noodles take less than 35 minutes?", "noodles"),
    ],
)
def test_delivery_verbs_do_not_become_food(phrase, query):
    from twiggy.planner import grounded_query

    assert grounded_query(phrase, "", extract(phrase)) == query

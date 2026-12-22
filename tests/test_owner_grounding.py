"""Owner discovery requests without relying on model-supplied restrictions."""

from twiggy.planner import amount, extract, grounded_query
from twiggy.retrieval import transliterate


def test_hinglish_currency_is_a_limit_not_a_dish():
    msg = "Mujhe 300 rupaye ke andar spicy veg khana chahiye."
    limits = extract(msg)
    assert limits.get("max_price") == 300
    assert limits.get("diet") == "veg"
    assert grounded_query(msg, "", limits) == ""


def test_hindi_request_with_danda_has_no_dish_name():
    msg = transliterate("मुझे बिना दूध वाला शाकाहारी खाना चाहिए।")
    limits = extract(msg)
    assert limits.get("diet") == "veg"
    assert limits.get("allergens_to_exclude") == ["dairy"]
    assert grounded_query(msg, "", limits) == ""


def test_groundnut_transliteration_reaches_exclusion():
    msg = "Mujhe moongfali se allergy hai, veg khana chahiye"
    assert extract(msg).get("allergens_to_exclude") == ["peanut"]


def test_quantity_choice_needs_clarification():
    assert amount("make it two or three") is None


def test_substitutes_prioritize_choice_over_portion_variants():
    from twiggy.agent import diverse_options

    rows = [
        dict(name=name, restaurant_id=venue)
        for name, venue in [
            ("Rice", "a"),
            ("Rice (Large)", "a"),
            ("Dosa", "a"),
            ("Dosa (Combo)", "b"),
            ("Idli", "c"),
        ]
    ]
    assert [x["restaurant_id"] for x in diverse_options(rows)] == ["a", "b", "c"]
    assert len(diverse_options(rows[:2])) == 1

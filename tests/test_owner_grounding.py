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


def test_model_cannot_drop_food_modifiers():
    assert (
        grounded_query("find mushroom fried rice", "rice", {}) == "mushroom fried rice"
    )
    assert grounded_query("chicken biryani for two", "chicken", {}) == "chicken biryani"


def test_visible_order_is_a_subset_not_a_new_catalogue():
    from twiggy.agent import visible_candidates

    rows = [{"dish_id": id} for id in ("a", "b", "c")]
    assert visible_candidates(rows, None) == rows
    assert visible_candidates(rows, ["b", "c"]) == rows[1:]
    for ids in ([], ["a", "a"], ["a", "foreign"], ["c", "b"]):
        assert visible_candidates(rows, ids) == []


def test_discourse_marker_does_not_replace_a_named_food():
    msg = "Now show me some veg options without soy"
    assert grounded_query(msg, "vegetarian", extract(msg)) == ""
    assert (
        grounded_query("now find pumpkin masala dosa", "dosa", {})
        == "pumpkin masala dosa"
    )


def test_plural_request_nouns_do_not_hide_modifiers():
    assert grounded_query("Show mild meals", "meals", {}) == ""
    assert grounded_query("Show mild paneer meals", "meals", {}) == "paneer"

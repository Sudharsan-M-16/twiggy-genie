import pytest
from twiggy.planner import discovery_only, extract, grounded_query
from twiggy.retrieval import transliterate


@pytest.mark.parametrize(
    ("request_text", "food"),
    [
        ("Aaj ka veg paneer tikka dikha do", "paneer tikka"),
        ("आज का paneer dikhao", "paneer"),
        ("मक्के का पराठा दिखाओ", "मक्के का पराठा"),
        ("I want to browse paratha", "paratha"),
        ("We need to view mushroom soup", "mushroom soup"),
        ("Idli dikha do, bas dekhna hai", "idli"),
        ("पनीर के व्यंजन दिखाओ", "paneer"),
        ("मशरूम के व्यंजन दिखाओ", "मशरूम"),
        ("unicorn ke kebab dikha do", "unicorn kebab"),
        ("We want to see saffron noodles", "saffron noodles"),
    ],
)
def test_food_span_after_discovery_predicate(request_text, food):
    text = transliterate(request_text.casefold())
    assert grounded_query(
        discovery_only(text) or text, "", extract(text)
    ) == transliterate(food)

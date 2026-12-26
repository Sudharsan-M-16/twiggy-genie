"""Exercise the external-client example without importing the server."""

import asyncio
from types import SimpleNamespace

import pytest

from scripts import discover


def run(change=None):
    item = dict(dish_id="d", name="Thali", restaurant_id="r", price_paise=29000)
    basket = dict(items=[], total_paise=0, revision=1)
    replies = [
        basket,
        {"items": [item]},
        {"items": [item]},
        basket,
    ]
    if change:
        index, fields = change
        replies[index] = replies[index] | fields
    calls = []

    async def request(name, arguments):
        calls.append((name, arguments))
        reply = {"ok": True, "private": "do not print"} | replies.pop(0)
        return SimpleNamespace(isError=False, structuredContent=reply)

    summary = asyncio.run(discover.example(SimpleNamespace(call_tool=request)))
    assert [name for name, _ in calls] == [
        "view_cart",
        "search_restaurants",
        "get_menu",
        "view_cart",
    ]
    assert calls[2][1] == calls[1][1] | {"restaurant_id": "r", "limit": 40}
    return summary


def test_example_matches_menu_and_leaves_the_cart_alone():
    assert run() == {"dish": "Thali", "price_paise": 29000, "empty_cart": True}


@pytest.mark.parametrize(
    "fault",
    [
        (0, {"items": [{"dish_id": "preexisting"}]}),
        (1, {"ok": False, "error": "INVALID_INPUT"}),
        (1, {"items": []}),
        (2, {"items": [{"dish_id": "d", "restaurant_id": "r", "price_paise": 28000}]}),
        (3, {"revision": 2}),
        (3, {"total_paise": 29000}),
    ],
)
def test_example_never_reports_partial_success(fault):
    with pytest.raises(ValueError):
        run(fault)

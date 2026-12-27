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
    if "ऑर्डर" in message:
        assert "ऑर्डर" in reply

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
        ("भाई मुझे २०० रुपये के अंदर तीखा पनीर दिखाओ।", "व्यंजन"),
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


def test_hindi_dictation_needs_button_and_never_commits(monkeypatch):
    bot = diner(monkeypatch)
    asyncio.run(bot.turn(Turn(version=1, text="ऑर्डर कर दो।", input_mode="dictated")))
    reply = asyncio.run(bot.turn(Turn(version=2, text="हाँ", input_mode="dictated")))
    assert "बटन" in reply and bot.s["stage"] == "confirm"
    assert bot.call.await_args_list == [
        call("view_cart"),
        call("preview_order"),
        call("view_cart"),
    ]


def test_hindi_no_match_keeps_budget_and_separate_alternatives(monkeypatch):
    bot = diner(monkeypatch, empty=True)
    bot.s["cart"]["budget_paise"] = 30000
    bot.call.side_effect = [
        bot.s["cart"],
        bot.s["cart"],
        {"items": []},
        {
            "items": [
                dict(name="Rice", restaurant_id="r", price_paise=15000, eta_minutes=12)
            ]
        },
    ]
    reply = asyncio.run(
        bot.turn(Turn(version=0, text="मुझे ३०० रुपये के अंदर जैन शाही टोफू दिखाओ।"))
    )
    assert bot.s["limits"] == {"max_price": 300, "diet": "jain"}
    assert not bot.s["candidates"] and bot.s["alternatives"][0]["name"] == "Rice"
    assert "₹300" in reply and "विकल्प" in reply and reply.count("?") == 1


@pytest.mark.parametrize("subject", ["we", "I", "you"])
@pytest.mark.parametrize("action", ["check out", "place our order", "review the order"])
def test_modal_checkout_remains_preview_only(subject, action, monkeypatch):
    bot = diner(monkeypatch)
    asyncio.run(bot.turn(Turn(version=1, text=f"Can {subject} {action} now?")))
    assert bot.call.await_args_list == [call("view_cart"), call("preview_order")]
    assert bot.s["stage"] == "confirm"


def test_hindi_voice_hint_preserves_roman_draft_checkout_and_consent(monkeypatch):
    bot = diner(monkeypatch)
    voice = {"input_mode": "dictated", "voice_locale": "hi-IN"}
    review = asyncio.run(bot.turn(Turn(version=1, text="Place my order now.", **voice)))
    assert "ऑर्डर" in review and bot.s["stage"] == "confirm"
    reply = asyncio.run(bot.turn(Turn(version=2, text="haan", **voice)))
    assert "बटन" in reply and bot.s["stage"] == "confirm"
    assert bot.call.await_args_list == [
        call("view_cart"),
        call("preview_order"),
        call("view_cart"),
    ]
    # A subsequent English recording should not inherit Hindi output.
    reply = asyncio.run(
        bot.turn(
            Turn(version=3, text="no", input_mode="dictated", voice_locale="en-IN")
        )
    )
    assert "No order placed" in reply and "pending" not in bot.s


@pytest.mark.parametrize(
    "fields",
    [
        {"text": "yes", "voice_locale": "hi-IN"},
        {"action": "approve", "voice_locale": "hi-IN", "input_mode": "dictated"},
        {"action": "extra", "voice_locale": "hi-IN"},
        {"text": "yes", "voice_locale": "bad", "input_mode": "dictated"},
    ],
)
def test_voice_hint_is_only_metadata_for_a_dictated_message(fields):
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Turn(version=1, **fields)

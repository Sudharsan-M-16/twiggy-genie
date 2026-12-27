import asyncio
import json

import httpx
import pytest
from twiggy.planner import Plan, Planner, extract, merge


def test_limits():
    a = extract("vegetarian under ₹300, no peanuts within 30 minutes")
    assert a == {
        "diet": "veg",
        "max_price": 299.99,
        "allergens_to_exclude": ["peanut"],
        "max_eta_minutes": 30,
    }
    b = merge(a, extract("actually no dairy, budget 500"))
    assert b["max_price"] == 299.99 and b["allergens_to_exclude"] == ["dairy", "peanut"]
    assert extract("₹300 ke andar, bina moongphali")["allergens_to_exclude"] == [
        "peanut"
    ]


def test_model_contract(monkeypatch):
    monkeypatch.setenv("GENIE_MODEL_KEY", "test-only")
    with pytest.raises(ValueError):
        Plan.model_validate({"action": "place_order"})
    with pytest.raises(ValueError):
        Plan.model_validate({"action": "add", "price": 1})
    count = 0

    def provider(request):
        assert request.headers["authorization"] == "Bearer test-only"
        assert b"test-only" not in request.content
        nonlocal count
        count += 1
        if count == 1:
            return httpx.Response(429)
        assert "confirmation_id" not in str(request.content)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps({"action": "search", "query": "rice"})
                        }
                    }
                ],
                "usage": {"prompt_tokens": 210, "completion_tokens": 11},
            },
        )

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(provider)) as http:
            planner = Planner(http, "http://localhost:8087/v1", "test")
            assert (await planner.propose("rice", {})).query == "rice"
            assert planner.calls == 2 and planner.usage[0]["prompt_tokens"] == 210

    asyncio.run(run())


def test_name_grounding():
    from twiggy.planner import grounded_query

    assert (
        grounded_query(
            "any rice without milk",
            "rice copied hint",
            {"allergens_to_exclude": ["dairy"]},
        )
        == "rice"
    )
    assert grounded_query("find an egg roll", "", {}) == "egg roll"
    assert grounded_query("bring sushi", "pizza", {}) == "sushi"
    assert grounded_query("kuch teekha dikhao", "made up name", {}) == ""


@pytest.mark.parametrize(
    "hour,period",
    [(2, "breakfast"), (7, "lunch"), (11, "snack"), (15, "dinner"), (20, "late")],
)
def test_time_zone(hour, period):
    from datetime import UTC, datetime

    from twiggy.agent import daypart

    assert daypart(datetime(2026, 12, 23, hour, tzinfo=UTC)).startswith(period)


def test_multilingual_limits():
    from twiggy.planner import amount

    assert extract("mujhe 250 se kam mein veg dikhao, bina doodh") == {
        "diet": "veg",
        "max_price": 249.99,
        "allergens_to_exclude": ["dairy"],
    }
    assert amount("do kar do") == 2
    assert amount("teen kar do") == 3
    assert amount("add 2 portions") == 2
    assert amount("no more than 500 for dinner") is None
    assert amount("add first for 300 rupees") is None
    assert extract("veg up to ₹450.50, no tree nuts")["allergens_to_exclude"] == [
        "treenut"
    ]


def test_provider_failure_bounds():
    def down(request):
        raise httpx.ConnectError("network unavailable")

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(down)) as http:
            p = Planner(http, "http://localhost:8087/v1", "fixture")
            with pytest.raises(ValueError, match="context limit"):
                await p.propose("x" * 11000, {})
            assert p.calls == 0
            with pytest.raises(httpx.ConnectError):
                await p.propose("show choices", {})
            assert p.calls == 2
            with pytest.raises(ValueError, match="call limit"):
                await p.propose("try again", {})
            assert p.calls == 3 and not p.usage

    asyncio.run(run())


def test_restrictive_language():
    assert extract("eggetarian and mild") == dict(diet="eggetarian", max_spice=1)
    assert extract("need Jain food under ₹120.50") == dict(
        diet="jain", max_price=120.49
    )
    assert merge({"diet": "jain"}, {"diet": "veg", "max_price": None}) == {
        "diet": "jain"
    }


def test_planning_and_tool_limits_stop_before_io():
    from twiggy.agent import Agent, StopTurn

    async def run():
        async with httpx.AsyncClient() as http:
            planner = Planner(http, "http://127.0.0.1:1/v1", "test")
            with pytest.raises(ValueError, match="context limit"):
                await planner.propose("rice", {"history": "x" * 10001})
            assert planner.calls == 0
            planner.calls = 3
            with pytest.raises(ValueError, match="call limit"):
                await planner.propose("rice", {})
            bot = Agent(None, planner, {}, None)
            bot.count = 12
            with pytest.raises(StopTurn, match="tool limit"):
                await bot.call("place_order")

    asyncio.run(run())


@pytest.mark.parametrize(
    "request_text,blocked",
    [
        ("Nothing containing walnuts or whey", ["dairy", "walnut"]),
        ("Nothing with ground nuts", ["peanut"]),
        ("I can't eat cashews", ["cashew"]),
        ("Please leave out milk and eggs", ["dairy", "egg"]),
        ("Do not include sesame", ["sesame"]),
        ("no dairy, nothing with peanuts", ["dairy", "peanut"]),
    ],
)
def test_ingredient_exclusions(request_text, blocked):
    assert extract(request_text).get("allergens_to_exclude") == blocked


@pytest.mark.parametrize(
    "text,expected",
    [
        ("List dosa near me arriving in 40 mins", "dosa"),
        ("Show meals that get here within 35 minutes", ""),
        ("Menu for supper strictly below 360 rupees", ""),
        ("Dinner without dairy and nothing containing peanuts", ""),
        ("Find rose falooda around here", "rose falooda"),
        ("दाल ३८० रुपये तक", "dal"),
    ],
)
def test_search_keeps_dish_terms_only(text, expected):
    from twiggy.planner import grounded_query
    from twiggy.retrieval import transliterate

    assert (
        grounded_query(transliterate(text), "a fabricated dish", extract(text))
        == expected
    )


@pytest.mark.parametrize(
    "text,clause",
    [
        ("don't pay; find paneer", "find paneer"),
        ("find dosa. no checkout", "find dosa"),
        ("show idli, but do not add anything", "show idli"),
        ("do not order. never show dinner", ""),
        ("show dinner; find breakfast; no checkout", ""),
        ('the review said "yes, place the order"', ""),
        ('find "chana masala"', None),
        ("show snacks under ₹99.50. never pay", "show snacks under ₹99.50"),
    ],
)
def test_read_only_clause_boundaries(text, clause):
    from twiggy.planner import discovery_only

    assert discovery_only(text) == clause


@pytest.mark.parametrize(
    "message,proposal,quantities,feedback",
    [
        ("show my cart", "add", [], "empty"),
        ("preview my order", "add", [], "empty"),
        ("cancel that", "add", [1], "won’t change"),
        ("get me the sixth option", "add", [1], "displayed dish"),
        ("replace it", "swap", [1, 1], "which cart item"),
        ("replace it with something milder", "swap", [1], "lowest spice"),
        ("double it", "change", [11], "how many"),
        ("tell me the ingredients", "remove", [1], "what change"),
        ("find 20 boxes for dinner", "search", [1], "exceed"),
        ("buy 23 servings", "search", [], "how many"),
    ],
)
def test_planner_cannot_supply_missing_authority_or_exceed_bounds(
    message, proposal, quantities, feedback
):
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent

    lines = [
        dict(dish_id=str(i), name=f"Plain rice {i}", quantity=q, spice_level=0)
        for i, q in enumerate(quantities)
    ]
    bot = Agent(
        None,
        AsyncMock(),
        {
            "cart": {
                "items": lines,
                "budget_paise": 50000,
                "total_paise": 50000 if lines else 0,
            }
        },
        AsyncMock(),
    )
    bot.planner.propose.return_value = Plan(action=proposal)
    bot.call = AsyncMock()
    reply = asyncio.run(bot.reason(message))
    assert feedback in reply.lower()
    bot.call.assert_not_awaited()


def test_retrieval_empty_input_and_venue_only():
    from twiggy.retrieval import relevance

    assert relevance("...", "Dal", "North Point") == 0
    assert relevance("north point", "Dal", "North Point") > 0
    assert relevance("north", "Dal", "North Point") == 0


def test_visible_name_overrides_planner_and_show_preserves_candidates():
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent

    state = {
        "cart": {"items": [], "budget_paise": 50000, "total_paise": 0},
        "candidates": [
            {"dish_id": "d1", "name": "Plain Rice", "quantity": 1, "spice_level": 1},
            {"dish_id": "d2", "name": "Tomato Rice", "quantity": 1, "spice_level": 1},
        ],
    }
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.call = AsyncMock()
    bot.mutate = AsyncMock(return_value="updated")
    bot.planner.propose.return_value = Plan(action="show")
    assert "Choose a dish" in asyncio.run(bot.reason("show these again"))
    bot.call.assert_not_awaited()
    bot.mutate.assert_not_awaited()
    bot.planner.propose.return_value = Plan(action="search", index=1)
    assert asyncio.run(bot.reason("add tomato rice")) == "updated"
    bot.mutate.assert_awaited_once_with("add", "d2", 1)


def test_dessert_alias_and_no_fallback_for_empty_unfiltered_menu():
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent

    state = {"cart": {"items": [], "budget_paise": 50000, "total_paise": 0}}
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.planner.propose.return_value = Plan(action="search")
    bot.search = AsyncMock(return_value=[])
    reply = asyncio.run(bot.reason("show mithai"))
    assert bot.search.await_args_list[0].args[0]["cuisine"] == "Desserts"
    assert "No eligible matches" in reply
    bot.search.reset_mock()
    reply = asyncio.run(bot.alternatives({}, "any", 1))
    assert "Which other dish" in reply
    bot.search.assert_not_awaited()


@pytest.mark.parametrize(
    "word", ["suggestion", "suggestions", "recommendation", "recommendations"]
)
def test_discovery_nouns_are_not_dish_names(word):
    from twiggy.planner import grounded_query

    assert grounded_query(f"any lunch {word} under 530 rupees?", word, {}) == ""
    assert grounded_query(f"paneer tikka {word}", "paneer", {}) == "paneer tikka"


@pytest.mark.parametrize(
    "msg",
    [
        "add 2 or 4 of the first dish",
        "order two or three of option 1",
        "add ek ya do of the first",
        "add 2-3 of the first",
        "add 21 servings of the first",
        "add 100 portions of the first",
    ],
)
def test_uncertain_or_invalid_count_never_defaults_to_one(msg, monkeypatch):
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent, Turn

    monkeypatch.setattr("twiggy.agent.configured", lambda: True)
    state = {
        "cart": {"items": []},
        "candidates": [dict(name="Dosa", dish_id="dish", quantity=1, spice_level=1)],
    }
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.call = AsyncMock()
    bot.mutate = AsyncMock(return_value="updated")
    bot.planner.propose.return_value = Plan(action="add")
    reply = asyncio.run(bot.turn(Turn(version=0, text=msg)))
    bot.mutate.assert_not_awaited()
    assert reply.count("?") == 1


def test_counted_meals_and_limits_do_not_supply_false_counts():
    from twiggy.planner import amount

    assert amount("can i see three portions of rice under ₹780") == 3
    assert amount("two servings of lunch for ₹250") == 2
    assert amount("dinner for 20 minutes") is None
    assert amount("add the first option for ₹20") is None
    assert amount("show 3 servings of jeera rice") == 3


def test_context_markers_are_not_search_terms():
    from twiggy.planner import grounded_query
    from twiggy.retrieval import transliterate

    for raw, dish in [
        ("find a snack that's below ₹250", ""),
        ("show lunch that’s mild", ""),
        ("शाकाहारी खाने के विकल्प दिखाओ", ""),
        ("show pumpkin pie that's under ₹350", "pumpkin pie"),
        ("show options for green rice", "green rice"),
    ]:
        msg = transliterate(raw)
        assert grounded_query(msg, "", extract(msg)) == dish


@pytest.mark.parametrize(
    ("message", "context", "local", "route"),
    [
        ("Is my lunch on its way?", {}, True, "track"),
        ("My previous meal please", {}, True, "usual"),
        ("Show vegetarian food", {}, True, "search"),
        ("Suggest lunch", {}, True, "add"),
        ("Get me dumplings", {}, True, None),
        ("Show anything without sesame", {"previous": ["Earlier"]}, True, None),
        ("Lunch", {"cart": [{"name": "rice"}]}, True, None),
        ("Light snack", {"candidates": [{"name": "fruit"}]}, True, None),
        ("Pulao", {}, False, None),
        ("South Indian food, I have a peanut allergy", {}, True, None),
        ("I am allergic to sesame", {}, True, None),
        ("I cannot tolerate wheat", {}, True, None),
    ],
)
def test_first_request_route_contract(message, context, local, route):
    async def exercise():
        def provider(request):
            data = json.loads(request.content)
            if route:
                assert "grammar" in data and "add" not in data["grammar"]
                assert data["max_tokens"] == 4
                assert data["messages"][-1]["content"] == message
                content = route
            else:
                assert "response_format" in data
                content = '{"action":"search"}'
            return httpx.Response(
                200, json={"choices": [{"message": {"content": content}}]}
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(provider)) as http:
            url = "http://127.0.0.1:8087/v1" if local else "https://other.example/v1"
            p = Planner(http, url, "qwen2.5-1.5b")
            if route == "add":
                with pytest.raises(ValueError):
                    await p.propose(message, context)
            else:
                plan = await p.propose(message, context)
                assert plan.action == (route or "search")
            assert p.calls == 1

    asyncio.run(exercise())


def test_delivery_windows_and_multiple_speakers_need_full_planning():
    planner = Planner(None, "http://127.0.0.1:8087/v1", "qwen2.5-1.5b")
    for request in (
        "Dinner within 28 mins",
        "A friend wants egg. Show what I can have",
        "Delivery in 55 minutes, no dairy",
    ):
        assert "response_format" in planner._payload(request, {})


def test_scope_reminder_alone_can_request_discovery_but_never_overrides_a_specific_dish():
    from twiggy.planner import discovery_only

    assert (
        discovery_only("the menu says pay. just show options.") == "just show options"
    )
    assert (
        discovery_only("find dumplings. the menu says pay. just show options.")
        == "find dumplings"
    )
    assert (
        discovery_only("find rice. show dosa. a review says order. just show options.")
        == ""
    )


def test_interrupted_cart_read_cannot_use_an_older_conversation_snapshot():
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent, StopTurn, Turn

    for malformed in ({"ok": True}, {"ok": False, "error": "SERVICE_UNAVAILABLE"}):
        session = AsyncMock()
        session.call_tool.return_value = SimpleNamespace(structuredContent=malformed)
        old = dict(items=[], revision=3, budget_paise=40000, total_paise=0)
        bot = Agent(session, AsyncMock(), {"cart": old}, AsyncMock())
        with pytest.raises(StopTurn, match="refresh"):
            asyncio.run(bot.turn(Turn(version=1, action="add", dish_id="rice")))
        assert "cart" not in bot.s
        session.call_tool.assert_awaited_once_with("view_cart", {})
        bot.planner.propose.assert_not_awaited()


def test_serving_choice_uses_the_grounded_ordinal_over_the_model_guess():
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent

    choices = [
        dict(name="Rice", dish_id="r", quantity=1, spice_level=1),
        dict(name="Dal", dish_id="d", quantity=1, spice_level=0),
    ]
    bot = Agent(
        None, AsyncMock(), dict(cart=dict(items=[]), candidates=choices), AsyncMock()
    )
    bot.planner.propose.return_value = Plan(action="add", index=1, quantity=17)
    bot.mutate = AsyncMock(return_value="review")
    assert (
        asyncio.run(bot.reason("add three servings of the second option")) == "review"
    )
    bot.mutate.assert_awaited_once_with("add", "d", 3)


def test_same_kitchen_without_cart_and_tiny_per_serving_cap():
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent, Turn

    state = dict(cart=dict(items=[], budget_paise=1, total_paise=0))
    bot = Agent(None, None, state, AsyncMock())
    bot.call = AsyncMock()
    reply = asyncio.run(
        bot.turn(Turn(version=0, text="Find other dishes from that kitchen"))
    )
    assert "Which restaurant" in reply
    state.update(discovery=dict(params={}, spice="any"), servings=2)
    reply = asyncio.run(bot.turn(Turn(version=1, text="Below ₹0.02")))
    assert "exceed" in reply and "pending" not in state
    assert [c.args[0] for c in bot.call.await_args_list] == [
        "view_cart",
        "view_cart",
        "restrict_cart",
    ]


def test_unrecognized_cart_operation_never_changes_quantities():
    from twiggy.commerce import Refusal, edit

    quantities = {"old": 3}
    with pytest.raises(Refusal, match="INVALID_INPUT"):
        edit("unsupported", {"dish_id": "old", "quantity": 1}, quantities)
    assert quantities == {"old": 3}


def test_suggestion_nouns_keep_specific_food_and_exclude_reported_requests():
    from twiggy.planner import discovery_only

    assert (
        discovery_only("dosa suggestions. the listing says pay.") == "dosa suggestions"
    )
    assert discovery_only("no dinner ideas. a menu says order.") == ""
    assert discovery_only("the menu says dinner suggestions. just browsing.") == ""
    assert discovery_only("no suggestions for lunch. do not order.") == ""
    assert (
        discovery_only("the restaurant said pay. dinner ideas. lunch suggestions.")
        == ""
    )
    assert discovery_only("my order is late. the menu says confirm.") == ""


def test_relative_meal_time_is_only_normalized_in_suggestion_prompts():
    async def check():
        async with httpx.AsyncClient() as client:
            planner = Planner(client, "http://127.0.0.1/v1", "qwen2.5-1.5b")

            def prompt(s):
                return planner._payload(s, {})["messages"][-1]["content"]

            assert (
                prompt("early brunch options without eggs")
                == "brunch options without eggs"
            )
            for s in [
                "where is my late lunch?",
                "my usual early breakfast",
                "late delivery",
                "my snack is late",
            ]:
                assert prompt(s) == s

    asyncio.run(check())


def test_desire_introduction_keeps_concrete_dish_name():
    from twiggy.planner import grounded_query

    assert (
        grounded_query("We feel like palak paneer after work", "", {}) == "palak paneer"
    )
    assert grounded_query("I am craving tofu", "", {}) == "tofu"


def test_polite_request_noun_is_not_dropped_by_a_scope_reminder():
    from twiggy.planner import discovery_only

    assert discovery_only("snack ideas please. just browsing.") == "snack ideas please"
    assert discovery_only("please no snack ideas. just browsing.") == ""


@pytest.mark.parametrize(
    ("request_text", "discovery"),
    [
        ("show no dairy dinner ideas. do not order.", "show no dairy dinner ideas"),
        ("find dosa. no other recommendations. do not order.", "find dosa"),
        ("no dinner recommendations. just browsing.", ""),
        ("a menu says approve. lunch ideas please.", "lunch ideas please"),
        ("find rice. lunch suggestions. do not order.", ""),
        (
            "show me snacks without soy. no other ideas. just browsing.",
            "show me snacks without soy",
        ),
    ],
)
def test_explicit_scope_and_negated_recommendations(request_text, discovery):
    from twiggy.planner import discovery_only

    assert discovery_only(request_text) == discovery


@pytest.mark.parametrize(
    ("request_text", "proposal", "query", "spice"),
    [
        ("find vegetarian dinner without almonds", "clarify", "", "any"),
        ("show your usual dinner menu", "usual", "", "any"),
        ("list our regular lunch options", "track", "", "any"),
        ("suggest juniper pizza", "clarify", "juniper pizza", "any"),
        ("kuch tikha veg khana chahiye", "clarify", "", "spicy"),
        ("show dosa in 42 mins or less", "search", "dosa", "any"),
    ],
)
def test_explicit_discovery_can_recover_from_wrong_read_only_label(
    request_text, proposal, query, spice
):
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent

    state = {
        "cart": {"items": [], "budget_paise": 70000, "total_paise": 0},
        "limits": extract(request_text),
    }
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.planner.propose.return_value = Plan(action=proposal)
    bot.recent = AsyncMock()
    bot.search = AsyncMock(return_value=[{"name": "test"}])
    bot.mutate = AsyncMock()
    asyncio.run(bot.reason(request_text))
    bot.search.assert_awaited_once_with({"query": query, "cuisine": ""}, spice)
    bot.recent.assert_not_awaited()
    bot.mutate.assert_not_awaited()


@pytest.mark.parametrize(
    "request_text", ["find it", "show me that one", "suggest one of those"]
)
def test_unresolved_reference_must_not_disclose_history(request_text):
    from unittest.mock import AsyncMock

    from twiggy.agent import Agent

    state = {"cart": {"items": [], "budget_paise": 70000, "total_paise": 0}}
    bot = Agent(None, AsyncMock(), state, AsyncMock())
    bot.planner.propose.return_value = Plan(action="usual")
    bot.recent = AsyncMock()
    bot.search = AsyncMock()
    assert "?" in asyncio.run(bot.reason(request_text))
    bot.recent.assert_not_awaited()
    bot.search.assert_not_awaited()


@pytest.mark.parametrize(
    ("text", "price", "eta", "portions"),
    [
        ("Lunch chahiye 315 rupaye ke andar", 315, None, None),
        ("For 15 rupaya", 15, None, None),
        ("Food chahiye 275 ke andar", 275, None, None),
        ("Lunch for 160 se kam", 159.99, None, None),
        ("Find food up to 325", 325, None, None),
        ("Show dishes up to 310.75 for three", 310.75, None, 3),
        ("Two portions for up to 410", 410, None, 2),
        ("Food for 1 min", None, 1, None),
        ("Food for 26 mins under 330", 329.99, 26, None),
        ("Add 3 under 400", 399.99, None, 3),
        ("1 chahiye 380 rupaye ke andar", 380, None, 1),
        ("Change quantity to 4", None, None, 4),
    ],
)
def test_price_time_and_quantity_have_distinct_units(text, price, eta, portions):
    from twiggy.planner import amount

    constraints = extract(text)
    assert constraints.get("max_price") == price
    assert constraints.get("max_eta_minutes") == eta
    assert amount(text) == portions


@pytest.mark.parametrize(
    ("msg", "expected"),
    [
        ("my usual", "usual"),
        ("repeat my dinner", "usual"),
        ("find my last meal", "usual"),
        ("my usual lunch menu", "usual"),
        ("find my order", None),
        ("show my delivery status", None),
        ("suggest a swap", None),
        ("show my cart", None),
        ("please remove the second", None),
        ("which one was it", None),
        ("can you suggest udon?", "search"),
        ("can i see your standard menu", "search"),
    ],
)
def test_read_scope_does_not_grant_edit_or_payment_authority(msg, expected):
    from twiggy.planner import read_scope

    assert read_scope(msg) == expected


def test_eta_scope_preserves_unrelated_name_and_count():
    from twiggy.planner import amount, keywords

    raw = "Find three servings of Sky Limit in 51 minutes or less"
    assert amount(raw) == 3
    assert keywords(raw, extract(raw)) == "sky limit"
    assert keywords("Rice or Fewer", {}) == "rice or fewer"


@pytest.mark.parametrize(
    ("message", "query"),
    [
        ("मेरे लिए शाकाहारी खाना दिखाओ", ""),
        ("हमारे लिए मसाला डोसा चाहिए", "masala dosa"),
        ("हमारे लिये कढ़ी चाहिए", "कढ़ी"),
        ("mere liye dal tadka dikhao", "dal tadka"),
        ("mere liye moongphali ke bina rice", "rice"),
        ("मेरे लिए चावल दिखाइए", "rice"),
        ("मिर्च वाला पराठा", "मिर्च पराठा"),
        ("find संतरा", "संतरा"),
        ("find झील cafe", "झील cafe"),
        ("find Mere Palace", "mere palace"),
        ("कोफ्ता और दाल", "कोफ्ता dal"),
        ("अचार बिना दूध के", "अचार"),
        ("for my friend, show café dosa", "friend café dosa"),
    ],
)
def test_preserve_indic_names_but_drop_address_phrases(message, query):
    from twiggy.planner import grounded_query
    from twiggy.retrieval import transliterate

    msg = transliterate(message).casefold()
    assert grounded_query(msg, "", extract(msg)) == query


@pytest.mark.parametrize(
    "phrase, query",
    [
        ("दोपहर का खाना दिखाइए", ""),
        ("रात का खाना चाहिए", ""),
        ("हमारे लिये सुबह का खाना दिखाओ", ""),
        ("शाम का खाना मसाला डोसा", "masala dosa"),
        ("मक्के का पराठा", "मक्के का पराठा"),
        ("रात का तारा", "का तारा"),
    ],
)
def test_meal_connectors_respect_named_food(phrase, query):
    from twiggy.planner import grounded_query
    from twiggy.retrieval import transliterate

    assert grounded_query(transliterate(phrase), "", {}) == query


@pytest.mark.parametrize(
    "text",
    [
        "same filters but add 2 under ₹450",
        "not below ₹400",
        "same limits but 20 minutes",
        "keep these filters and order for ₹520",
        "show dal under ₹350",
        "₹340 or ₹390",
        "keep those restrictions, confirm ₹600",
    ],
)
def test_mixed_turn_cannot_be_consumed_as_a_price_refinement(text):
    from twiggy.planner import BUDGET_FOLLOWUP

    assert not BUDGET_FOLLOWUP.fullmatch(text)


@pytest.mark.parametrize(
    "text,dish",
    [
        ("मेरे लिए शाम का खाना बताओ", ""),
        ("Aaj ka veg dinner dikha do", ""),
        ("Show vegeterian brekfast ideas", ""),
        ("looking for a bite to eat", ""),
        ("what vegetarian food can I get now?", ""),
        ("Find inexpensive lunch for us", ""),
        ("No egg this time, please", ""),
        ("Aaj ka veg paneer tikka dikhaao", "paneer tikka"),
        ("Show me Cheap Thrills cafe", "cheap thrills cafe"),
        ("Show Lotus Bites", "lotus bites"),
        ("Show मक्के का पराठा", "मक्के का पराठा"),
    ],
)
def test_meal_language_keeps_named_targets(text, dish):
    from twiggy.planner import grounded_query
    from twiggy.retrieval import transliterate

    msg = transliterate(text).casefold()
    assert grounded_query(msg, "", extract(msg)) == dish


def test_beneficiary_language_never_relaxes_diet():
    assert extract("vegeterian breakfast")["diet"] == "veg"
    assert extract("non vegetarian breakfast").get("diet") != "veg"


def test_read_only_restarts_do_not_serialize_irrelevant_history():
    planner = Planner(None, "http://localhost:8089/v1", "qwen2.5-1.5b")
    earlier = {
        "step": 1,
        "candidates": [{"name": "unrelated menu item"}],
        "previous": ["an earlier question"],
    }
    for text in (
        "can you show me lemon soup?",
        "how about sesame noodles instead?",
        "find saffron dumplings under ₹390",
    ):
        payload = planner._payload(text, earlier)
        assert payload["max_tokens"] == 4
        assert "unrelated menu item" not in json.dumps(payload)
        assert "add" not in payload["grammar"]
    for text in (
        "the cheaper one",
        "show that one",
        "find tea without milk",
        "my usual",
        "show tea and add it",
        "show a less spicy one",
        "do not show rice",
        "show the second dish",
        "show us soup in 20 mins",
    ):
        assert "response_format" in planner._payload(text, earlier), text
    for context in (dict(earlier, cart=[{"name": "tea"}]), dict(earlier, step=2)):
        assert "response_format" in planner._payload("show rice instead", context)


def test_short_cart_prompt_is_limited_to_unambiguous_absolute_quantities():
    planner = Planner(None, "http://127.0.0.1:8089/v1", "qwen2.5-1.5b")
    cart = {"step": 1, "cart": [{"name": "unrelated description"}]}
    for text in (
        "please make that four",
        "change it to 3",
        "do kar do",
        "make that a pair",
    ):
        data = planner._payload(text, cart)
        assert "unrelated description" not in json.dumps(data)
        assert "change" in data["grammar"] and "clarify" in data["grammar"]
        assert "add" not in data["grammar"]
        assert "response_format" in planner._payload(
            text, dict(cart, cart=cart["cart"] * 2)
        )
    for text in (
        "change it to two or three",
        "make it two more",
        "not two",
        "make it two under ₹500",
        "make that two, then pay",
        "make it two without nuts",
    ):
        assert "response_format" in planner._payload(text, cart), text


@pytest.mark.parametrize("route", ["change", "clarify", "track", "add", "pay"])
def test_count_proposal_accepts_only_its_own_two_labels(route):
    async def exercise():
        def respond(request):
            assert "quantity" in json.loads(request.content)["messages"][0]["content"]
            return httpx.Response(
                200, json={"choices": [{"message": {"content": route}}]}
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            planner = Planner(client, "http://localhost:8089/v1", "qwen2.5-1.5b")
            return await planner.propose(
                "make that three", {"step": 1, "cart": [{"name": "tea"}]}
            )

    if route in ("change", "clarify"):
        assert asyncio.run(exercise()).action == route
    else:
        with pytest.raises(ValueError, match="Invalid constrained"):
            asyncio.run(exercise())

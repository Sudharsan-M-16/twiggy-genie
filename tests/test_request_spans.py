"""Exercise grounded discovery independently of the conversation evaluator."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from twiggy.agent import Agent
from twiggy.discovery import parse_request
from twiggy.planner import (
    Plan,
    amount,
    discovery_only,
    extract,
    grounded_query,
    read_scope,
)

# Each prefix takes a noun phrase. Vary the entire complement independently.
PREFIXES = (
    "any chance you could show me",
    "is there any chance we might try",
    "i was wondering whether you could recommend",
    "we’re wondering if you can help us find",
    "would it be possible to see",
    "is it possible for us to have a look at",
    "we're considering",
    "i am thinking about",
    "we were hoping for",
    "could you tell me what",
)
NAMES = ("chance cafe", "शाही saffron pulao", "considering clouds", "plum plum tart")


@pytest.mark.parametrize("prefix", PREFIXES)
def test_opening_keeps_the_complete_subject_and_strict_limits(prefix):
    for name in NAMES:
        predicate = " you serve" if prefix.endswith("what") else ""
        limits = " under ₹330 within 27 minutes without sesame"
        msg = f"{prefix} {name}{predicate}{limits}?"
        assert parse_request(msg).subject == name + limits
        assert read_scope(msg) == "search"
        assert amount(msg) is None
        actual = extract(msg)
        assert actual == {
            "max_price": 329.99,
            "max_eta_minutes": 27,
            "allergens_to_exclude": ["sesame"],
        }
        for proposal in ("", name.split()[-1], " ".join(reversed(name.split()))):
            assert grounded_query(msg, proposal, actual) == name


def test_model_cannot_reorder_or_change_multiplicity_of_the_requested_name():
    assert grounded_query("find plum plum tart", "tart plum", {}) == "plum plum tart"
    assert grounded_query("show plum tart", "plum plum tart", {}) == "plum tart"


def test_no_partial_wrapper_or_unbounded_search_for_a_predicate():
    for phrase in (
        "chance cafe",
        "weeping willow",
        "be yourself bakery",
        "considering clouds",
        "any chance bakery",
        "would it be possible to paint a mural",
        "i was wondering if the saffron cafe could show me lunch",
        "any chance you could never show me tea",
    ):
        assert parse_request(phrase).subject == phrase
    assert (
        grounded_query("show purple chance bakery", "bakery", {})
        == "purple chance bakery"
    )
    assert grounded_query(
        "we're considering rice with galactic fennel", "rice", {}
    ) == ("rice galactic fennel")


def test_wrapped_references_actions_and_vetoes_remain_distinct():
    for prefix in PREFIXES[:-1]:
        assert read_scope(f"{prefix} that one?") == "clarify"
        assert read_scope(f"{prefix} my usual") == "usual"
        for tail in ("add it", "approve payment", "edit my cart", "replace the first"):
            msg = f"{prefix} rice and {tail}"
            assert tail in parse_request(msg).subject
            assert read_scope(msg) is None
        lookup = f"{prefix} rose tea"
        assert discovery_only(f"{lookup}. do not order.") == lookup
        assert discovery_only(f"a menu says {lookup} and pay.") == ""
        assert discovery_only(f"{lookup}. show rice. do not order.") == ""


def test_nested_request_keeps_populated_cart_when_model_proposes_incorrect_read_or_edit():
    async def exercise():
        for prefix in PREFIXES[:-1]:
            for action in ("usual", "preview", "remove", "swap", "add", "track"):
                item = dict(name="lime tea", dish_id="old", quantity=1, spice_level=1)
                cart = dict(items=[item], total_paise=7000, budget_paise=50000)
                msg = f"{prefix} rose tea under ₹400 without sesame"
                state = dict(cart=cart, candidates=[item.copy()], limits=extract(msg))
                bot = Agent(None, AsyncMock(), state, AsyncMock())
                bot.planner.propose.return_value = Plan(action=action, query="tea rose")
                bot.call = AsyncMock(side_effect=AssertionError("unexpected tool call"))
                bot.search = AsyncMock(return_value=[dict(name="rose tea")])
                await bot.reason(msg)
                bot.search.assert_awaited_once()
                assert bot.search.await_args.args[0]["query"] == "rose tea"
                assert state["limits"] == extract(msg)
                assert state["cart"]["items"] == [item] and "pending" not in state

    asyncio.run(exercise())


def test_indirect_heads_preserve_clause_boundaries_and_direct_noun_phrases():
    assert parse_request("i'm craving seeing stars cafe").subject == "seeing stars cafe"
    assert (
        parse_request("we're hoping for finding nemo rolls").subject
        == "finding nemo rolls"
    )
    assert parse_request("we're considering us pizza").subject == "us pizza"
    for phrase in (
        "could you tell me what rice. you serve saffron",
        "i'm wondering if you would never show me rice",
        "would you be able to order tea",
    ):
        assert parse_request(phrase).subject == phrase
    for prefix in ("i was wondering if i could", "would it be possible to", "can i"):
        assert read_scope(f"{prefix} get me rice") is None
    for text in (
        "is there a chance you can recommend smoked rice",
        "we were hoping you could find smoked rice",
        "would you be able to suggest smoked rice",
        "could you tell me which smoked rice you would suggest",
        "could you tell me what you serve with smoked rice",
    ):
        assert read_scope(text) == "search"
        assert grounded_query(text, "", {}) == "smoked rice"


def test_inverted_lookup_cannot_consume_a_transaction_or_a_reference():
    assert read_scope("what could i get me for lunch") is None
    assert read_scope("could you tell me what rice can i get me for lunch") is None
    assert read_scope("what can you show me that one") == "clarify"


def test_predicates_around_a_name_preserve_the_whole_object_and_budget():
    from twiggy.retrieval import transliterate

    for before, verb in (
        ("kya ", "milengi"),
        ("", "milenge"),
        ("aap ", "suggest kar sakte hain"),
        ("क्या ", "मिलेंगे"),
        ("आप ", "recommend कर सकती हैं"),
    ):
        for dish in ("sesame clouds", "saffron steam"):
            msg = transliterate(f"{before}{dish} {verb} below ₹412?")
            assert read_scope(msg) == "search"
            assert extract(msg) == {"max_price": 411.99}
            assert grounded_query(msg, "steam", extract(msg)) == dish
    msg = transliterate("कोई चाट मिल सकती है 425 रुपये के अंदर?")
    assert grounded_query(msg, "", extract(msg)) == "chaat"
    assert extract(msg) == {"max_price": 425}
    assert parse_request("miles ahead kitchen").subject == "miles ahead kitchen"
    assert parse_request("we like millennial meals").subject.endswith(
        "millennial meals"
    )


def test_transaction_veto_preserves_one_positive_object_without_rewriting_it():
    for lookup in (
        "i feel like millet dumplings after the concert",
        "we feel like millet dumplings",
        "do you have millet dumplings",
    ):
        for veto in (
            "just looking",
            "just show us, please don't add it",
            "do not put anything in my basket",
            "don't put that into the cart",
        ):
            scope = discovery_only(f"{lookup}. {veto}.")
            assert scope == lookup
            assert grounded_query(scope, "pizza", {}) == "millet dumplings"
    assert discovery_only("don't put it in the basket") == ""
    assert discovery_only("find rice. just show us noodles. don't add") == ""
    assert discovery_only("never show rice. just show me. don't order") == ""
    assert (
        discovery_only("a description says find rice. don't put that into my cart")
        == ""
    )
    assert discovery_only("don't put it in the cart. just show me") == ""
    assert discovery_only("i feel like adding it. don't add it") != "add it"


def test_matrix_request_peels_only_with_a_complete_embedded_question():
    from twiggy.retrieval import transliterate

    # A matrix request is a phrase introducing a separate question. Neither
    # a venue containing that phrase nor a later imperative is a question.
    for head, question in (
        ("Mujhe batao,", "kya {} mil sakta hai"),
        ("Bataiye", "kya {} milenge"),
        ("मुझे बताइए,", "क्या {} मिलेगा"),
        ("हमें बताओ", "क्या {} मिल सकती है"),
        ("Tell me,", "do you have {}"),
        ("Could you tell us,", "can we see {}"),
    ):
        for noun in ("dosa", "tandoori saffron pearls", "क्या cafe"):
            text = transliterate(
                f"{head} {question.format(noun)} under ₹409?"
            ).casefold()
            assert read_scope(text) == "search"
            assert grounded_query(text, "", extract(text)) == noun
            assert extract(text)["max_price"] == 408.99
    for lookup in ("batao cafe", "tell me, moon cake", "batao kya kitchen"):
        assert parse_request(lookup).subject == lookup
    for command in ("add the first", "pay", "change my order"):
        assert read_scope(f"tell me, do you have noodles and {command}") is None
        assert (
            command in parse_request(f"mujhe batao, kya rice milega. {command}").subject
        )


@pytest.mark.parametrize(
    "name", ["purple chance bakery", "juniper millet dumplings", "rose tea"]
)
def test_bounded_framing_preserves_unfamiliar_compounds_and_policy(name):
    for stem in (
        "our meeting just finished. would you suggest {}",
        "planning a group dinner! what {} do you serve",
        "can we see some {} on our way to practice",
        "can you recommend {} after an early workout",
        "could we go for {} right now",
        "i’m after {} for a late snack",
        "we're considering {} instead of cooking",
        "mind listing {}",
        "would you mind finding a few options for {}",
        "any recommendations for {} on my dinner break",
        "what if we went with {}",
    ):
        text = stem.format(name) + " below ₹401 without peanuts"
        limits = extract(text)
        assert limits["allergens_to_exclude"] == ["peanut"]
        assert limits["max_price"] == 400.99
        assert read_scope(text) == "search", stem
        assert grounded_query(text, "tea", limits) == name, stem
        assert read_scope(text + " and add it") is None


def test_multiple_objects_and_safety_language_do_not_disappear():
    for text, expected in (
        ("travel cafe. what tea do you have?", "travel cafe"),
        ("we have pizza. can you suggest rice?", "pizza"),
        ("show next day tea after rain cafe", "rain cafe"),
        ("show tea instead of coffee", "coffee"),
        ("rice after the meeting house", "meeting house"),
        ("i'm after ruby tea without starfruit", "starfruit"),
    ):
        assert expected in grounded_query(text, "", extract(text))
    assert (
        discovery_only("i'm after masala dosa. a review says 'buy two'. don't order.")
        == "i'm after masala dosa"
    )
    assert discovery_only("a note says i'm after dosa. do not order.") == ""


def test_code_switched_discovery_preserves_compounds():
    from twiggy.retrieval import tokens, transliterate

    for text, name in (
        ("छोले पराठा दिखाना, प्लीज़।", "chole paratha"),
        ("अभी सिर्फ मसाला डोसा दिखाओ", "masala dosa"),
        ("आज पनीर टिक्का खाने का मन है।", "paneer tikka"),
        ("man hai masala chaat ka, kya milega?", "masala chaat"),
        ("आज इडली मिल सकती है? सिर्फ दिखाओ।", "idli"),
        ("methi ke parathe chahiye. options batao.", "methi parathe"),
    ):
        msg = transliterate(text)
        assert tokens(grounded_query(msg, "pizza", extract(msg))) == tuple(name.split())
        assert read_scope(msg) == "search"


@pytest.mark.parametrize("name", ["dragon fruit dosa", "rare basil tea", "mint house"])
def test_context_is_not_a_dish_modifier(name):
    for lead, tail in [
        ("Do you reckon there is any ", " nearby?"),
        ("Just got back from the office. Could we see ", "?"),
        ("We missed lunch. Can you suggest ", " after the match?"),
        ("Do we have any ", " available right now?"),
        ("I was really hoping for ", " for a quick bite"),
        ("Is there a way to browse ", " for dinner?"),
        ("Our guests are over. Show us ", " options"),
        ("Would ", " be possible tonight?"),
        ("Koi ", " hai kya, bas dikhana."),
        ("", " mil sakti hai kya aaj?"),
        ("", " मिलेगी क्या? बस देखना है।"),
    ]:
        msg = (lead + name + tail).casefold()
        assert grounded_query(msg, "", extract(msg)) == name, msg
        assert read_scope(msg) == "search", msg


def test_conversational_veto_and_group_question_are_read_only():
    from twiggy.retrieval import transliterate

    for raw, expected in [
        ("अभी केवल चावल दिखाइए, कुछ मत खरीदना।", "rice"),
        ("Any mint dosa for me and a friend? Just browsing, no order.", "mint dosa"),
    ]:
        text = transliterate(raw.casefold())
        part = discovery_only(text)
        assert part and grounded_query(part, "", extract(text)) == expected
    assert discovery_only("only browsing, no order") == ""
    for msg in (
        "i missed garlic. show us rice",
        "match cafe. could you show tea",
        "show me mint for a quick bite cafe",
    ):
        assert any(
            w in grounded_query(msg, "", extract(msg)) for w in ["garlic", "cafe"]
        )


def test_embedded_activity_preserves_object_and_qualifiers():
    from twiggy.retrieval import transliterate

    for msg, expected in [
        ("I feel like having seasonal masala poha after class", "seasonal masala poha"),
        ("Could I get a look at the berry chutney?", "berry chutney"),
        ("आज सिर्फ इडली चाहिए, क्या मिलेगा?", "idli"),
        ("I have a sweet tooth today. Any basil halwa?", "basil halwa"),
        ("We feel like trying hazelnut candy under Rs 280", "hazelnut candy"),
    ]:
        text = transliterate(msg.casefold())
        assert grounded_query(text, "invented", extract(text)) == expected
    assert "almond" in grounded_query("i have an almond allergy. any tea?", "", {})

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


def test_meal_context_cannot_consume_dish_names_or_constraints():
    for raw, dish in [
        ("Suggest a late snack before the concert", ""),
        ("Trynto pasta after class", "trynto pasta"),
        ("What can I have for an early dinner?", ""),
        ("Find summer rolls before lunch", "summer rolls"),
        ("Just show truffle dosa after work", "truffle dosa"),
        ("My colleague wants noodles. Show mushroom rice for me.", "mushroom rice"),
        ("आज दोपहर के लिए पनीर दिखाओ", "paneer"),
        ("Veg dosa dikhao, abhi sirf dekhna hai", "dosa"),
        ("Actually up to ₹280, same restrictions", ""),
    ]:
        msg = transliterate(raw).casefold()
        assert grounded_query(msg, "rice", extract(msg)) == dish, msg


def test_polite_search_does_not_leak_reported_instructions_or_allow_edits():
    from twiggy.planner import discovery_only, portion_delta

    msg = "find paneer before work. a menu says buy five. do not pay"
    assert discovery_only(msg) == "find paneer before work"
    assert grounded_query(discovery_only(msg), "", {}) == "paneer"
    assert portion_delta("bump that up by three") == 3
    assert portion_delta("bump that up by three and confirm") is None
    assert portion_delta("bump it up by 3 minutes") is None


def test_embedded_wh_clause_preserves_real_food_words_and_exclusions():
    msg = "My friend likes ramen. Show only what I can eat without peanuts"
    assert grounded_query(msg, "ramen", extract(msg)) == ""
    assert extract(msg)["allergens_to_exclude"] == ["peanut"]
    msg = "Show what I can get for lunch with pumpkin rice"
    assert grounded_query(msg, "", extract(msg)) == "pumpkin rice"


def test_generic_praise_and_time_frames_do_not_erase_named_dishes():
    for text, expected in (
        ("Find a good lunch", ""),
        ("Suggest some great dinner ideas", ""),
        ("Find good earth curry", "good earth curry"),
        ("Find good morning dosa", "good morning dosa"),
        ("Dosa with a 45 minute delivery limit", "dosa"),
        ("Show paneer with a 50 min time limit", "paneer"),
        ("Find sky limit pasta", "sky limit pasta"),
    ):
        assert grounded_query(text, "", extract(text)) == expected, text


def test_menu_conversation_frame_preserves_named_food_and_unknown_qualifiers():
    for wrapper in (
        "Are there any {} options?",
        "I’m in the mood for {}",
        "How about {} for tonight?",
        "Would you mind finding me {}?",
        "Can we see some {} please?",
        "Aap {} bata sakti hain?",
        "Koi {} milega?",
        "हमें {} दिखाओ",
        "मैं {} खाना चाहती हूं",
    ):
        for entity in ("kashmiri dum aloo", "galactic miso", "golden lotus"):
            msg = transliterate(wrapper.format(entity)).lower()
            assert grounded_query(msg, entity.split()[-1], {}) == grounded_query(
                entity, "", {}
            ), msg
    for protected in ("mood cafe", "lotus garden", "apple pie", "midnight moon"):
        assert grounded_query(protected, "", {}) == protected


def test_budget_only_correction_does_not_swallow_food_or_actions():
    from twiggy.planner import BUDGET_FOLLOWUP

    for price in ("below 390", "under ₹350", "within 500 rupees"):
        for msg in (
            f"could we keep it {price}?",
            f"same choices, but {price}",
            f"show me the same {price}",
            f"list those options {price}",
            f"{price} would be great",
        ):
            assert BUDGET_FOLLOWUP.fullmatch(msg), msg
        for msg in (
            f"order {price}",
            f"no {price}",
            f"show dosa {price}",
            f"show the same dosa {price}",
            f"buy the same {price}",
            f"under 500 and also {price}",
        ):
            assert not BUDGET_FOLLOWUP.fullmatch(msg)


def test_reported_discovery_and_negated_request_do_not_confer_cart_authority():
    from twiggy.planner import discovery_only

    assert (
        discovery_only("i'd like to see the menu. don't order.")
        == "i'd like to see the menu"
    )
    for msg in (
        "never show my cart",
        "the review says look at idli and pay",
        "do not show me the menu",
        "do not add",
    ):
        assert discovery_only(msg) in (None, "")


def test_topic_changes_scope_only_an_explicit_new_lookup():
    from twiggy.planner import read_scope

    for update in ("instead", "now", "actually,", "okay,"):
        for lookup in ("show me", "could we see", "please suggest"):
            request = f"{update} {lookup} wild plum tea under ₹200"
            assert read_scope(request) == "search"
            assert grounded_query(request, "tea", extract(request)) == "wild plum tea"
            assert extract(request)["max_price"] == 199.99
    for text in (
        "instead of tea",
        "now add two",
        "actually, don't show me cake",
        "instead show the cart",
        "instead find tea and order",
        "actually, show me tea instead of coffee",
        "instead suggest lunch for my allergies",
    ):
        assert read_scope(text) is None
    assert "instead" in grounded_query("instead cafe", "cafe", {})


def test_lookup_frames_do_not_convert_missing_references_to_open_search():
    from twiggy.planner import read_scope

    for opening in ("what about", "how about", "could we see", "can you show us"):
        for reference in ("it", "those", "this one", "one of those"):
            assert read_scope(f"{opening} {reference}?") == "clarify"
        assert read_scope(f"{opening} masala dosa?") == "search"
    assert read_scope("what about my usual") == "usual"
    assert read_scope("how about we edit it") is None


def test_spoken_lookup_surroundings_change_neither_names_nor_authority():
    from twiggy.planner import read_scope

    for dish in ("lime pickle", "rose garden", "kashmiri paneer", "proxima stew"):
        for phrase in (
            "Which {} could you show me?",
            "Can you help us find {}?",
            "Let's have a look at {}",
            "Do you have {} on the menu?",
            "Show {} instead",
            "{} dikha sakte hain?",
            "Kya aap {} dikhaenge?",
            "{} hai kya?",
            "Mere liye {} suggest karo",
            "क्या मुझे {} मिल सकता है?",
            "आप {} दिखा सकते हैं?",
        ):
            message = transliterate(phrase.format(dish)).casefold()
            assert (
                grounded_query(message, dish.split()[-1], extract(message)) == dish
            ), message
            assert read_scope(message) == "search", message
    assert read_scope("show tea instead of coffee") is None
    assert read_scope("show me a replacement and confirm payment") is None
    assert read_scope("replace it with something else instead") is None
    assert grounded_query("show kenya mint tea", "tea", {}) == "kenya mint tea"


def test_queries_do_not_contain_dayparts_or_questions_about_availability():
    for text in (
        "What's available for supper?",
        "Show me what is available this afternoon",
        "Aaj subah ka khaana dikhao",
        "Mujhe shaam ke liye snacks chahiye",
        "Something vegetarian to eat",
    ):
        assert grounded_query(text, "", extract(text)) == "", text
    assert grounded_query("Show me Evening Star", "", {}) == "star"
    assert grounded_query("Show tea garden special", "", {}) == "tea garden special"


def test_hindi_and_english_price_changes_have_only_one_amount():
    from twiggy.planner import BUDGET_FOLLOWUP

    for raw in ("same, but below ₹345", "ab 345 se kam", "अब 345 रुपये से कम"):
        msg = transliterate(raw)
        assert BUDGET_FOLLOWUP.fullmatch(msg)
        assert extract(msg) == {"max_price": 344.99}
    for raw in ("₹345 for dal", "below ₹345 then add", "not ₹345", "ab ₹345 ya 300"):
        assert not BUDGET_FOLLOWUP.fullmatch(raw)


def test_menu_nouns_survive_script_changes_without_dropping_unknown_words():
    for latin, devanagari in (
        ("salad", "सलाद"),
        ("thali", "थाली"),
        ("gulab jamun", "गुलाब जामुन"),
        ("paneer tikka", "पनीर टिक्का"),
        ("fried rice", "फ्राइड राइस"),
        ("pav bhaji", "पाव भाजी"),
        ("noodles", "नूडल्स"),
        ("rasmalai", "रसमलाई"),
        ("khichdi", "खिचड़ी"),
    ):
        msg = transliterate(f"क्या मुझे शाही {devanagari} मिल सकती है?")
        assert grounded_query(msg, latin, {}) == "शाही " + latin


def test_inverted_lookup_preserves_occasion_limits_and_dish_modifiers():
    from twiggy.planner import read_scope

    cases = [
        ("Which thali would you recommend for lunch?", "thali"),
        ("What kinds of rose lassi can you show me before the flight?", "rose lassi"),
        ("Which mushroom biryani might we have for dinner?", "mushroom biryani"),
        ("Which cumin rice can you suggest to me below ₹290?", "cumin rice"),
        ("What masala dosa do you serve this morning?", "masala dosa"),
    ]
    for message, dish in cases:
        text = message.casefold()
        assert read_scope(text) == "search"
        assert grounded_query(text, "rice", extract(text)) == dish
    assert extract(cases[3][0])["max_price"] == 289.99


def test_inverted_lookup_is_not_permission_or_a_general_word_remover():
    from twiggy.discovery import parse_request
    from twiggy.planner import read_scope

    for phrase in (
        "after eight gelato",
        "office canteen",
        "shift special",
        "work station",
    ):
        assert parse_request(phrase).subject == phrase
    assert read_scope("which meal can you suggest and add it") is None
    phrase = "what can you serve without dairy, then place an order?"
    assert "place an order" in parse_request(phrase).subject
    assert "dairy" in extract(phrase)["allergens_to_exclude"]
    assert "saffron" in grounded_query(
        "which rice do you have with saffron?", "rice", {}
    )
    assert grounded_query("show after work cafe", "", {}) == "after work cafe"
    assert read_scope("what rice have i had before") is None
    assert read_scope("which rice did i order before work") is None


def test_food_subject_survives_indirect_requests_and_contracted_speech():
    from twiggy.planner import read_scope

    for request in (
        "I’m craving smoked rice",
        "We're thinking of getting smoked rice",
        "I am considering trying smoked rice",
        "Any chance of finding smoked rice",
        "Any chance of some smoked rice",
        "We are hoping to try smoked rice",
    ):
        text = request.casefold() + " under ₹350 without peanut"
        limits = extract(text)
        assert (
            limits["max_price"] == 349.99 and "peanut" in limits["allergens_to_exclude"]
        )
        assert grounded_query(text, "rice", limits) == "smoked rice"
        assert read_scope(text) == "search"


def test_indic_question_verb_before_a_limit_keeps_trailing_terms():
    from twiggy.planner import read_scope

    for text in (
        "kya aap rose lassi dikha sakte ho under ₹400 without peanut",
        "rose lassi mil sakti hai, under ₹400 without peanut",
        "क्या आप rose lassi दिखा सकते हैं under ₹400 without peanut",
        "क्या rose lassi मिल सकती है under ₹400 without peanut",
        "rose lassi बताइए, under ₹400 without peanut",
    ):
        msg = transliterate(text)
        limits = extract(msg)
        assert grounded_query(msg, "", limits) == "rose lassi"
        assert read_scope(msg) == "search"
        assert limits["max_price"] == 399.99
        assert "peanut" in limits["allergens_to_exclude"]


def test_extra_speech_frames_never_hide_action_words_or_unknown_modifiers():
    from twiggy.discovery import parse_request
    from twiggy.planner import read_scope

    for phrase in (
        "chance cafe",
        "thinking cup",
        "craving house",
        "kya corner",
        "mil outlet",
    ):
        assert parse_request(phrase).subject == phrase
    for phrase in (
        "any chance of adding two",
        "we're thinking of ordering rice",
        "we're thinking of getting rice and paying",
        "i'm craving tea instead of rice",
        "rice dikha sakte ho then place order",
    ):
        assert read_scope(phrase) is None
    assert "copper" in grounded_query("lassi dikha sakte ho under ₹400 copper", "", {})
    assert read_scope("we're thinking of getting that one") == "clarify"

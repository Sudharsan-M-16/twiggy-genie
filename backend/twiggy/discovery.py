"""Recognize speech around food names, without interpreting any cart operation."""

import re
from typing import NamedTuple


class Request(NamedTuple):
    subject: str
    explicit: bool


_MODAL = r"(?:can|could|would|may|might)"
_VERB = r"(?:see|(?:have |take |get )?a look at|look at|browse|view|find|show|suggest|recommend|list)"
_PROGRESSIVE = r"(?:i(?: am| was|['’]m)|we(?: are| were|['’]re))"
# The same lookup predicates can occur under a modal or an infinitive.
# "Get me" remains transaction language and must reach the full planner.
_LOOKUP = rf"(?:please )?(?:help (?:me|us) (?:to )?)?{_VERB}(?: (?:me|us))?"
_DINER = rf"(?:{_LOOKUP}|get(?! me\b)|try|have|eat|go for)"
# A form of address only belongs here if a request head follows. Keep
# names like "Bhai Cafe" intact when they are the subject of a lookup.
_LEAD = re.compile(
    r"^(?:(?:instead|actually|now|okay|bhai|भाई|yaar|यार),? )?(?:please )?"
)
# Select a complement by its grammatical head. A finite clause ("if you
# could ...") or infinitive ("possible to ...") needs its own predicate.
# A preference can take a noun phrase directly, with no intervening verb.
_EMBEDDED = re.compile(
    r"(?:(?:is there )?(?:any|a) chance(?: that)?"
    rf"|(?:{_PROGRESSIVE} wondering|i wonder|we wonder) (?:if|whether)"
    rf"|{_PROGRESSIVE} hoping(?: that)?"
    rf"|(?:{_MODAL} you )?tell (?:me|us)(?: if| whether)?|do you (?:think|reckon|believe|know)) "
)
_FINITE = re.compile(
    rf"(?:you {_MODAL} {_LOOKUP}|(?:i|we) {_MODAL} {_DINER}"
    r"|you (?:have|serve)|there (?:is|are))\b"
)
_INFINITIVE = re.compile(
    rf"(?:(?:is there|do we have) (?:a|any) way|(?:is it|{_MODAL} it be) possible(?: for (?:me|us|you))?"
    rf"|{_MODAL} (?:you|i|we) be able|{_PROGRESSIVE} hoping|(?:i|we)(?:['’]d| would) (?:like|love)|(?:i|we) (?:want|need)) to "
)
_PREDICATE = re.compile(rf"{_DINER}\b")
_PREFERENCE = re.compile(
    rf"(?:(?:i|we) feel like(?: (?:having|trying|seeing|getting|eating))?|{_PROGRESSIVE} (?:(?:really|kinda|quite|kind of|sort of) )?(?:craving|after|(?:in the mood|looking|hoping) for)"
    rf"|(?:{_PROGRESSIVE} (?:thinking (?:of|about)|leaning towards?|considering)"
    r"|(?:is there )?(?:any|a) chance of)"
    r"(?: (?:finding|seeing|having|trying|getting|browsing|some))?)\b"
)
# In a conditional recommendation, peel both the question and the
# preference verb together. A bare "if" can be a restriction.
_CONDITIONAL = re.compile(
    rf"^(?:what|which) {_MODAL} (?:you {_LOOKUP}|(?:i|we) {_DINER}) if (?:i|we) "
    r"(?:wanted|preferred|felt like|were craving|were looking for) (?=\S)"
)
_OPEN = re.compile(
    rf"(?:(?:{_MODAL} (?:i|we|you) |let (?:me|us) |let['’]?s )?{_LOOKUP}\b"
    r"|(?:maybe|perhaps)(?= (?:some |a few |an? ))"
    r"|(?:i|we) (?:can|could|might) (?:really )?go for\b"
    r"|(?:what if|suppose) (?:we|i) (?:wanted|chose|tried)\b"
    rf"|{_MODAL} (?:i|we) {_DINER}\b"
    rf"|{_MODAL} (?:i|we) trouble you (?:to {_LOOKUP}|for)\b"
    r"|what if (?:we|i) (?:went with|tried|had)\b"
    r"|(?:any |a few |some )?(?:(?:good|great) )?(?:suggestions?|recommendations?|options?) for\b"
    r"|anything (?:good|nice) for\b"
    r"|(?:(?:would|do) you )?mind (?:finding|showing|listing|suggesting|recommending)(?: (?:me|us))?\b"
    rf"|(?:what|which) {_MODAL} you {_LOOKUP}\b"
    r"|(?:is|are) there\b|(?:do (?:you|we) (?:have|serve)|have you got|how about|what about)\b"
    r"|(?:i|we)(?:['’]d| would) (?:like|love)\b"
    r"|(?:(?:kya|क्या) )?(?:aap|koi|mujhe|हमें|मैं|हम|हमे|आप|कोई)(?= |$))"
)
# A request to report a question has no food object of its own. Strip only
# one level, and only when its complement proves to be a separate lookup.
_REPORT_INTRO = re.compile(
    rf"^(?:(?:{_MODAL} you )?tell (?:me|us)|"
    r"(?:(?:mujhe|hamein|humein|हमें|हमे) )?(?:batao|bataiye|बताओ|बताइए|बताइये)),? +"
)
_QUESTION = re.compile(r"^(?:what|which) (?:(?:sorts?|kinds?|types?) of )?")
# A question can insert its predicate between the dish and qualifiers.
# Keep both sides, including unknown modifiers, restrictions and action verbs.
_INVERSION = re.compile(
    rf" (?:{_MODAL} you {_VERB}(?: (?:to )?(?:me|us))?"
    rf"|{_MODAL} (?:i|we) {_DINER}"
    rf"|you {_MODAL} {_LOOKUP}|(?:do )?you (?:serve|have)|(?:is |are )?on (?:your |the )?menu)(?= |$)"
)
_ENGLISH_END = re.compile(
    rf" (?:{_MODAL} you {_VERB}(?: me| us)?|do you (?:serve|have)|(?:is |are )?on (?:your |the )?menu)$"
)
_AVAILABILITY = re.compile(
    r"^(?:(?:what|which)(?:['’]s| is| are) |(?:is|are) )?(?:available|on (?:the |your )?menu)(?= |$)"
)
# A Hindi verb can occur before a second phrase. Consume only the verb,
# never the following budget, ingredients, qualifications or commands.
_HINDI_VERB = re.compile(
    r" (?:"
    # A borrowed verb can take the light verb kar before the modal.
    # Do not remove standalone kar, which may introduce a cart action.
    r"(?:mil|dikha|bata|मिल|दिखा|बता|(?:suggest|recommend|show|list)(?: kar)?) "
    r"(?:sakt[aei] (?:hai|hain|ho)|(?:सकता|सकती|सकते) (?:है|हैं|हो)|jayeg[ai]|kar(?:na|o))"
    r"|(?:चाहता|चाहती|चाहते) (?:हूँ|हूं|हैं)"
    r"|(?:dikha|bata|दिखा|बता) (?:do|दो|dijiye|दीजिए)"
    r"|chahiye|dikh(?:aiye|aenge|ao|ana)|बताइए|दिखाना|मिलेगा|मिलेगी|मिलेंगे|मिलेंगी|milen?g[aei]"
    r"|(?:khane|khaane) (?:ka|का) (?:mann? hai|मन है)"
    r"|(?:hai|hain) kya|है क्या)(?: kya| क्या)?(?=$|[ ,.!?])"
)
_CLAUSE_END = re.compile(r"[!?;]|\.(?!\d)|\b(?:then|but)\b")
_POLITE = re.compile(r"(?:,? (?:please|प्लीज़?))?[.!?]*$")

# Separate *typed* situation clauses from the food object. Never discard
# arbitrary text either side of a punctuation mark. Policy and purchase
# verbs are checked against the complete turn in the agent.
_EVENT = (
    r"(?:(?:the|my|our|an?|your) )?(?:(?:early|late|morning|evening) )?"
    r"(?:work|class|train|flight|movie|concert|meeting|gym|lunch|dinner|shift|practice|office|workout|match|game|exam|lecture|library)"
)
OCCASION = re.compile(
    rf"\b(?:(?:before|after|on (?:my|our|the) way (?:to|from)) {_EVENT}"
    r"|for (?:my|our|the) (?:(?:early|late) )?(?:breakfast|brunch|dinner|lunch)(?! break)"
    r"|(?:on|for|during) (?:my|our|a|the) (?:lunch|dinner|tea|coffee) break|right now|instead of cooking)"
    r"(?=$|[,.!?]| (?:under|below|with|without|for|today|tonight|please)\b)",
    re.I,
)
_SCENE = re.compile(
    rf"^(?:{_EVENT} (?:just )?(?:finished|ended|is over)"
    r"|(?:(?:i am|we are) )?planning (?:a |our )?(?:(?:group|team|family) )?(?:lunch|dinner|breakfast|meal)"
    r"|(?:we|i) have (?:friends|guests|family) (?:coming|over)"
    r"|(?:my|our) (?:friends|guests|parents) (?:are|came) (?:here|over)"
    r"|(?:i|we) have a sweet tooth(?: today| tonight)?"
    r"|(?:i|we) (?:skipped|missed) (?:breakfast|lunch|dinner)"
    rf"|(?:(?:i|we) )?(?:just )?(?:got (?:out of|back from)|left|finished) {_EVENT})"
    r"[.!?] +"
)
# A trailing question with no object can complete an earlier request. Only
# consume a closed predicate after punctuation, never a qualifier or command.
_QUESTION_TAG = re.compile(
    rf"[,;.!?] +(?:(?:what|which) (?:do you (?:serve|have|suggest|recommend)"
    rf"|{_MODAL} (?:i|we) (?:get|have|try)|{_MODAL} you (?:suggest|recommend))"
    r"|any (?:recommendations|suggestions|ideas))$"
)
_FOOTER = re.compile(
    r"[.!?] +(?:(?:i|we)(?:['’]ll| will) (?:decide|choose) later"
    r"|(?:abhi |अभी )?(?:sirf |सिर्फ |bas |बस )?(?:options )?"
    r"(?:dikhao|batao|बताओ|देखना है|dekhna hai))$"
)
# The genitive marker in a name (e.g. makke ka paratha) stays in the
# subject. Only consume an outer pair that wraps the entire request.
_DESIRE = re.compile(r"^mann? hai (.+) ka(?:,? kya (?:mil sakt[aei] hai|mileg[ai]))?$")


# Predicate complements can surround the requested object. Only consume
# a complete predicate at the boundary. Never skip arbitrary unknown words.
_POSSIBILITY = re.compile(
    rf"^{_MODAL} ([^.,!?;]+) be (?:possible|available)(?: (?:now|today|tonight))?$"
)
_PURPOSE = re.compile(
    r" (?:for (?:a (?:quick |light )?bite|(?:me|myself) and (?:a|my) (?:friend|guest|colleague|partner))"
    # Only remove a bounded beneficiary, preserving the number in the raw turn.
    r"|for (?:two|three|four|five|six|[2-9]|1[0-9]|20) (?:friends|guests|colleagues|diners)"
    r"(?: to (?:pick|choose|select) from)?)$"
)
_HINDI_TAIL = re.compile(
    r"^(?:aaj|आज|abhi|अभी|(?:क्या|kya) (?:मिलेगा|मिलेगी|मिलेंगे|milega|milegi)|(?:bas|sirf|केवल|बस) (?:dikhana|dikhao|batana|batao|दिखाना|दिखाओ))$"
)


def _inversion(text: str) -> str | None:
    question = _QUESTION.match(text)
    if not question:
        return None
    stop = _CLAUSE_END.search(text, question.end())
    # Include the space before a predicate with no intervening noun.
    predicate = _INVERSION.search(
        text, question.end() - 1, stop.start() if stop else len(text)
    )
    if not predicate:
        return None
    food = text[question.end() : predicate.start()]
    return (food + text[predicate.end() :]).strip()


def _opening(text: str) -> Request:
    """Only consume a lead-in together with its complete complement."""
    start = _LEAD.match(text)
    pos = start.end() if start else 0
    if head := _CONDITIONAL.match(text):
        return Request(text[head.end() :], True)
    if head := _INFINITIVE.match(text, pos):
        predicate = _PREDICATE.match(text, head.end())
    elif nominal := _PREFERENCE.match(text, pos):
        predicate = nominal
    elif head := _EMBEDDED.match(text, pos):
        if (subject := _inversion(text[head.end() :])) is not None:
            return Request(subject, True)
        predicate = _FINITE.match(text, head.end())
    else:
        predicate = _OPEN.match(text, pos)
    if not predicate:
        return Request(text, False)
    subject = text[predicate.end() :].strip()
    subject = re.sub(r"^instead (?!of )", "", subject)
    return Request(subject.removesuffix(" instead").strip(), True)


def parse_request(text: str) -> Request:
    """Peel bounded speech frames, never free-form text within the subject.

    Detect inversion from both ends, e.g. "what ... can you suggest".
    Keep unknown nouns for matching and leave policy extraction on the raw
    request. The result can only suggest a read operation.
    """
    text = " ".join(text.casefold().replace("।", ".").split())
    text = _POLITE.sub("", text).strip()
    # Resolve just one outer courtesy clause and only when the remainder
    # is a request. Never drop a conditional ingredient or unknown modifier.
    text, question = _QUESTION_TAG.subn("", _FOOTER.sub("", text))
    # A trailing recommendation question licenses an omitted subject in
    # “thinking of …”. A standalone name such as “Considering Clouds” stays.
    if question and _PREFERENCE.match("i am " + text):
        text = "i am " + text
    polite = re.sub(
        r"^(?:if possible|if you can|maybe|perhaps),? +|,? +(?:if possible|if you can)$",
        "",
        text,
        count=1,
    )
    if polite != text:
        # "We could browse" has modal and subject in the opposite order
        # from "could we browse". Require an explicit dining predicate.
        reported = _FINITE.match(polite)
        if reported and polite.startswith(("we ", "i ")):
            text = "show " + polite[reported.end() :].strip()
        elif _opening(polite).explicit:
            text = polite
    if scene := _SCENE.match(text):
        clause = text[scene.end() :]
        if (
            _opening(clause).explicit
            or _inversion(clause) is not None
            or clause.startswith("any ")
        ):
            text = clause
    if desire := _DESIRE.fullmatch(text):
        return Request(desire[1], True)
    if intro := _REPORT_INTRO.match(text):
        clause = text[intro.end() :]
        # A Hindi question can put its verb after the food. Leave the
        # question word for the single verb pass below, preserving names.
        if re.match(r"^(?:kya|क्या) ", clause):
            first = _CLAUSE_END.split(clause, maxsplit=1)[0]
            if _HINDI_VERB.search(first):
                text = clause
        elif _OPEN.match(clause):
            text = clause
    # Strip scheduling adjuncts before parsing an inverted question.
    # Keep a bare occasion for the normal planner if there is no object.
    text = OCCASION.sub(" ", text).strip() or text
    if modal := _POSSIBILITY.fullmatch(text):
        return Request(modal[1], True)
    original = text
    text, opening = _opening(text)
    if opening or text.startswith("any "):
        text = _PURPOSE.sub("", text)
        if opening:
            text = text.removesuffix(" available")
            # An indefinite plural under a lookup is an assortment, not
            # a request for a particular quantity. Never erase bare "few".
            if re.fullmatch(r"a few [a-z][a-z ]*s", text):
                text = text.removeprefix("a few ")
            if text.startswith("your ") and text.endswith(" selection"):
                text = text.removesuffix(" selection") + " options"
    if (subject := _inversion(text)) is not None:
        return Request(subject, True)
    verb = _HINDI_VERB.search(text)
    if verb:
        # Require both a comma and a Hindi predicate for informal address.
        food = re.sub(
            r"^(?:(?:kya|क्या) )?(?:(?:abhi|अभी|(?:aaj|आज|today)(?: (?:ka|का))?) )?(?:(?:sirf|सिर्फ|केवल|keval) )?",
            "",
            text[: verb.start()].removeprefix("yaar, "),
        )
        # Strip a generic category only immediately before a search predicate.
        food = re.sub(r" (?:ke|के) (?:व्यंजन|vyanjan|dishes|options)$", "", food)
        # An indefinite pronoun belongs to the request when bracketed
        # by a Hindi beneficiary and verb. Preserve names in other slots.
        if opening and re.search(
            r"(?:mujhe|हमें|humein) $", original[: len(original) - len(text)]
        ):
            food = re.sub(r"^(?:koi|कोई) (?=\S)", "", food)
        rest = text[verb.end() :].lstrip(" ,")
        # In post-verbal position these are forms of address. Never strip
        # an unqualified name at the start of a menu or venue query.
        rest = re.sub(r"^(?:bhai|भाई|yaar|यार)(?:, *|$)", "", rest)
        if re.fullmatch(r"(?:abhi )?(?:bas|sirf) dekhna hai", rest):
            rest = ""
        if _HINDI_TAIL.fullmatch(rest):
            rest = ""
        return Request(f"{food} {rest}".strip(), True)
    end = _ENGLISH_END.search(text)
    if end:
        text = _QUESTION.sub("", text[: end.start()])
    availability = _AVAILABILITY.match(text)
    if availability:
        text = text[availability.end() :].strip()
    return Request(text, bool(opening or end or availability))

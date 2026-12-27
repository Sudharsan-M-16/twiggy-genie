"""Recognize speech around food names, without interpreting any cart operation."""

import re
from typing import NamedTuple


class Request(NamedTuple):
    subject: str
    explicit: bool


_MODAL = r"(?:can|could|would|may)"
_VERB = r"(?:see|(?:have |take )?a look at|look at|browse|view|find|show|suggest|recommend|list)"
# Restrict auxiliaries and request complements to a clause opening. The same
# words can be part of an unfamiliar restaurant or dish name elsewhere.
_PROGRESSIVE = r"(?:i(?: am| was|['’]m)|we(?: are| were|['’]re))"
_LOOKING = r"(?:finding|seeing|having|trying|getting|browsing)"
_INDIRECT = (
    rf"(?:{_PROGRESSIVE} (?:craving|(?:in the mood|looking) for"
    rf"|(?:thinking (?:of|about)|considering) {_LOOKING}|hoping to (?:{_VERB}|get|try|have))"
    rf"|(?:is there )?any chance of (?:{_LOOKING}|some)|(?:would|could) (?:i|we) try)"
)
# Strip a topic marker only together with a request verb. "Instead of tea"
# must still reach the substitution guard, including in a nonempty cart.
_OPEN = re.compile(
    r"^(?:(?:instead|actually|now|okay),? )?(?:please )?(?:"
    rf"(?:{_MODAL} (?:i|we|you) |let (?:me|us) |let['’]?s )?(?:please )?"
    rf"(?:help (?:me|us) (?:to )?)?{_VERB}\b"
    rf"|(?:i|we)(?:['’]d| would) (?:like|love) to {_VERB}\b"
    r"|(?:would|do) you mind (?:finding|showing|listing|suggesting|recommending)\b"
    rf"|(?:what|which) {_MODAL} you {_VERB}\b"
    r"|(?:is|are) there\b|(?:do you (?:have|serve)|have you got|how about|what about)\b"
    r"|(?:i|we)(?:['’]d| would) (?:like|love)\b"
    rf"|{_INDIRECT}\b"
    r"|(?:(?:kya|क्या) )?(?:aap|koi|mujhe|हमें|मैं|हम|हमे|आप|कोई)(?= |$))"
)
_QUESTION = re.compile(r"^(?:what|which) (?:(?:sorts?|kinds?|types?) of )?")
# A question can insert its predicate between the dish and qualifiers.
# Keep both sides, including unknown modifiers, restrictions and action verbs.
_INVERSION = re.compile(
    rf" (?:{_MODAL} you {_VERB}(?: (?:to )?(?:me|us))?"
    r"|(?:could|can|may|might) (?:i|we) (?:have|see|get|try)"
    r"|do you (?:serve|have)|(?:is |are )?on (?:your |the )?menu)(?= |$)"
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
    r"(?:mil|dikha|bata|suggest) (?:sakt[aei] (?:hai|hain|ho)|jayeg[ai]|kar(?:na|o))"
    r"|(?:मिल|दिखा|बता) (?:सकता|सकती|सकते) (?:है|हैं|हो)"
    r"|(?:चाहता|चाहती|चाहते) (?:हूँ|हूं|हैं)"
    r"|dikh(?:aiye|aenge|ao|ana)|बताइए|दिखाना|मिलेगा|मिलेगी|mileg[ai]"
    r"|(?:hai|hain) kya|है क्या)(?: kya| क्या)?(?=$|[ ,.!?])"
)
_POLITE = re.compile(r"(?:,? please)?[.!?]*$")


def parse_request(text: str) -> Request:
    """Peel bounded speech frames, never free-form text within the subject.

    Detect inversion from both ends, e.g. "what ... can you suggest".
    Keep unknown nouns for matching and leave policy extraction on the raw
    request. The result can only suggest a read operation.
    """
    text = " ".join(text.casefold().split())
    text = _POLITE.sub("", text).strip()
    opening = _OPEN.match(text)
    if opening:
        text = text[opening.end() :].strip()
        text = re.sub(r"^(?:me |us )?(?:instead (?!of ))?", "", text)
        text = text.removesuffix(" instead").strip()
    question = _QUESTION.match(text)
    if question:
        predicate = _INVERSION.search(text, question.end())
        if predicate:
            food = text[question.end() : predicate.start()]
            text = (food + text[predicate.end() :]).strip()
            return Request(text, True)
    verb = _HINDI_VERB.search(text)
    if verb:
        food = re.sub(r"^(?:kya|क्या) ", "", text[: verb.start()])
        rest = text[verb.end() :].lstrip(" ,")
        return Request(f"{food} {rest}".strip(), True)
    end = _ENGLISH_END.search(text)
    if end:
        text = _QUESTION.sub("", text[: end.start()])
    availability = _AVAILABILITY.match(text)
    if availability:
        text = text[availability.end() :].strip()
    return Request(text, bool(opening or end or availability))

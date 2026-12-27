"""A model proposes a typed next operation. It never gets a bearer or checkout tool."""

import asyncio
import json
import os
import re
import time
import unicodedata
from decimal import Decimal
from typing import Literal
from urllib.parse import urlsplit

import httpx
from pydantic import Field

from .discovery import OCCASION, parse_request
from .policy import KINDS, TREE_NUTS, Diet, Input, allergens
from .retrieval import normalize, transliterate


class Plan(Input):
    action: Literal[
        "search",
        "add",
        "change",
        "swap",
        "remove",
        "preview",
        "track",
        "usual",
        "clarify",
        "show",
    ]
    query: str = Field("", max_length=64)
    index: int = Field(0, ge=0, le=12)
    quantity: int = Field(1, ge=1, le=20)
    cuisine: str = Field("", max_length=64)
    spice: Literal["any", "spicy", "mild"] = "any"
    diet: Diet | None = None
    exclude: list[str] = Field(default_factory=list, max_length=10)
    max_price: float | None = Field(None, gt=0, le=1000000)
    max_eta_minutes: int | None = Field(None, gt=0, le=1440)


PROMPT = """Route one food request. Return action and essential restrictions only. No checkout.
Discovery search, previous meal usual, delivery status track, select add, quantity change, substitute swap, delete remove, review preview, unclear clarify.
"lunch" -> {"action":"search"}
"last time" -> {"action":"usual"}
"follow delivery" -> {"action":"track"}
"another instead" -> {"action":"swap"}
"pick third" -> {"action":"add"}"""


# Normalize explicit negative ingredient clauses before both safety extraction
# and retrieval. "Nothing spicy" alone is not an ingredient list.
EXCLUSION = re.compile(
    r"\b(?:nothing\s+(?:with|containing)|(?:can['’]t|cannot)\s+(?:eat|have|tolerate)"
    r"|leave\s+out|(?:do\s+not|don['’]t)\s+(?:include|use|add))\b",
    re.I,
)


# Share numeric spans between limit extraction and portion grounding.
_MONEY_BEFORE = re.compile(
    r"(?:(under|below|less than|budget(?: of)?|max(?:imum)?|up to|within|at most|not more than)\s*(?:₹|rs\.?|inr)?\s*|(?:₹|rs\.?|inr)\s*)(\d+(?:\.\d+)?)\b(?!\s*min)"
)
_MONEY_AFTER = re.compile(r"\b(\d+(?:\.\d+)?)\s*(?:rupees|rupay[ae]|rs\b|ke andar)")
_MONEY_STRICT = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*(?:(?:rs\.?|rupay[ae]|rupees)\s*)?se kam\b"
)
_ETA = re.compile(r"\b(\d+)\s*(?:min(?:utes?)?|mins)\b")


_ALLERGEN_TERM = r"peanuts?|ground[ -]?nuts?|mungfali|moongphali|moongfali|paneer|doodh|dahi|anda|nuts?|tree[ _-]?nuts?|dairy|milk|whey|casein|lactose|eggs?|gluten|wheat|soy[a]?|shellfish|fish|sesame"
_ALLERGEN_TERM += "|" + "|".join(nut + "s?" for nut in sorted(TREE_NUTS))


def extract(text: str) -> dict:
    s = EXCLUSION.sub("without", transliterate(text).casefold())
    s = _MEAL_TYPOS.sub(lambda m: _SPELLINGS[m[0]], s)
    out = {}
    s = re.sub(r"\bveggie\b", "vegetarian", s)
    if re.search(r"\bjain\b", s):
        out["diet"] = "jain"
    elif re.search(
        r"\b(veg(etarian)?|shakahari)\b", re.sub(r"non[- ]?veg(etarian)?", "", s)
    ):
        out["diet"] = "veg"
    elif "eggetarian" in s:
        out["diet"] = "eggetarian"
    prices = []
    ungrouped = s.replace(",", "")
    for m in _MONEY_BEFORE.finditer(ungrouped):
        prices.append(
            Decimal(m[2])
            - (Decimal(".01") if m[1] in ("under", "below", "less than") else 0)
        )
    for m in _MONEY_AFTER.finditer(ungrouped):
        prices.append(Decimal(m[1]))
    for match in _MONEY_STRICT.finditer(ungrouped):
        prices.append(Decimal(match[1]) - Decimal(".01"))
    if prices:
        out["max_price"] = float(min(prices))
    eta = _ETA.findall(s)
    if eta:
        out["max_eta_minutes"] = min(map(int, eta))
    labels = []
    for phrase in re.split(r"[.;\n]", s):
        if re.search(
            r"\b(no|skip|without|exclude|avoid|allerg\w*|bina|mat|nahi|free)\b", phrase
        ):
            # A positively requested ingredient before "without" is not a prohibition.
            # Retain preposed exclusions ("dairy free", "doodh nahi", "ke bina").
            divider = re.search(r"\b(?:without|skip|exclude|avoid|no)\b", phrase)
            if divider and not re.search(
                r"\b(?:allerg\w*|free|bina|nahi|mat)\b", phrase[: divider.start()]
            ):
                phrase = phrase[divider.end() :]
            labels.extend(re.findall(r"\b(?:" + _ALLERGEN_TERM + r")\b", phrase))
    if labels:
        out["allergens_to_exclude"] = allergens(labels)
    if re.search(r"\b(mild|not spicy|kam teekha|low spice)\b", s):
        out["max_spice"] = 1
    return out


def merge(old: dict, extra: dict) -> dict:
    limits = old.copy()
    for k, v in extra.items():
        if v is None:
            continue
        if k == "allergens_to_exclude":
            limits[k] = allergens(limits.get(k, []) + v)
        elif k == "diet":
            if KINDS[v] <= KINDS[limits.get(k, "nonveg")]:
                limits[k] = v
        else:
            limits[k] = min(limits.get(k, v), v)
    return limits


def configured():
    url = os.getenv("GENIE_MODEL_URL", "")
    local = urlsplit(url).hostname in ("localhost", "127.0.0.1")
    return bool(
        url
        and os.getenv("GENIE_MODEL")
        and (
            local
            or (
                url.startswith("https://")
                and os.getenv("GENIE_MODEL_KEY")
                and os.getenv("GENIE_REMOTE_ENABLED") == "1"
            )
        )
    )


# Closed output alphabet on our llama.cpp deployment. A first-turn route
# cannot provide parameters, permissions or an edit. All limits and the full
# name still come from the original request before any tool call.
# "Late dinner ideas" requests discovery. A late delivery may be a
# tracking question. Normalize only the label proposal for the former.
_MEAL_IDEAS = re.compile(
    r"\b(?:early|late)\s+(?=(?:breakfast|brunch|lunch|dinner|snacks?|meals?)\s+"
    r"(?:ideas?|options?|suggestions?|recommendations?)\b)",
    re.I,
)
_READ_ROUTES = ("search", "clarify", "track", "usual")
_ROUTE_PROMPT = (
    "Choose search for food options, clarify for unclear requests, track for delivery "
    "status, usual to repeat a past meal. Answer with the route only."
    " Food menu -> search. My previous meal -> usual. Where is the courier? -> track. "
    "Which is it? -> clarify."
)
_FULL_PLAN_LANGUAGE = re.compile(
    r"\b(?:add|order|buy|get me|cart|mangao|laga do|pay|confirm|approve|cancel|place"
    r"|remove|swap|replace|edit|change|modify|make|double|update|quantity|delete|instead"
    r"|adding|ordering|paying|confirming|approving|cancelling|canceling|removing|replacing|swapping"
    r"|allerg\w*|intoleran\w*|tolerate|anaphyla\w*)\b",
    re.I,
)


_COUNT_ROUTES = ("change", "clarify")
_COUNT_PROMPT = (
    "One item in the cart. A request to set its quantity (including Hindi) is change. "
    "Otherwise clarify. Return just the route."
)
_ABSOLUTE_EDIT = re.compile(
    r"(?:(?:can|could|would) you )?(?:please )?"
    r"(?:(?:make|change|set) (?:it|that|the quantity)(?: to)? "
    r"(?:one|two|three|four|five|six|a pair|[1-9]|1[0-9]|20)"
    r"|(?:ek|do|teen|[1-9]|1[0-9]|20) kar do)(?: please)?[.!?]*"
)
_CONTEXT_WORDS = re.compile(
    r"\b(?:it|them|this|that|those|these|same|another|different|other|again|similar|"
    r"cheaper|faster|one|less|more|than|previous|last|mine|his|hers|their|without|except|"
    r"not|never|no|avoid|exclude|nahi|bina|only|free|allergic)\b"
)


def _compact_route(text: str, context: dict):
    """The original utterance is always parsed for constraints and edit authority."""
    if re.search(r"[.!?;]\s+\S|\b\d+\s*min(?:utes?|s)?\b", text, re.I):
        return None
    if not any(context.get(k) for k in ("cart", "candidates", "previous")):
        return (
            None if _FULL_PLAN_LANGUAGE.search(text) else (_ROUTE_PROMPT, _READ_ROUTES)
        )
    if context.get("step") != 1:
        return None
    msg = text.casefold()
    if context.get("cart"):
        # The model cannot name an item, choose a number, or approve a purchase.
        if len(context["cart"]) == 1 and _ABSOLUTE_EDIT.fullmatch(msg) and amount(msg):
            return _COUNT_PROMPT, _COUNT_ROUTES
        return None
    # An independent, explicitly named lookup supersedes an old result page.
    # Don't discard context for a reference, substitution, veto or safety clause.
    if (
        context.get("candidates")
        and not _CONTEXT_WORDS.search(msg)
        and not _FULL_PLAN_LANGUAGE.search(
            re.sub(r" instead(?:,? please)?[?! .]*$", "", msg)
        )
        and read_scope(msg) == "search"
        and position(msg) is None
        and set(extract(msg)) <= {"max_price"}
        and keywords(msg, {})
    ):
        return _ROUTE_PROMPT, _READ_ROUTES
    return None


def _grammar(routes):
    return "root ::= " + " | ".join(map(json.dumps, routes))


class Planner:
    def __init__(self, http: httpx.AsyncClient, url: str, model: str):
        self.http = http
        self.url = url.rstrip("/") + "/chat/completions"
        self.model = model
        self.calls = 0
        self.elapsed_ms = 0
        self.usage: list[dict] = []

    async def propose(self, text: str, context: dict) -> Plan:
        start = time.monotonic()
        try:
            return await self._request(text, context)
        finally:
            self.elapsed_ms += round((time.monotonic() - start) * 1000)

    def _payload(self, text: str, context: dict) -> dict:
        if (
            self.model == "qwen2.5-1.5b"
            and urlsplit(self.url).hostname in ("localhost", "127.0.0.1")
            and len(text) <= 240
            and (short := _compact_route(text, context)) is not None
        ):
            prompt, routes = short
            return dict(
                model=self.model,
                messages=[
                    dict(role="system", content=prompt),
                    dict(role="user", content=_MEAL_IDEAS.sub("", text)),
                ],
                temperature=0,
                max_tokens=4,
                grammar=_grammar(routes),
            )
        return self._structured_payload(text, context)

    def _structured_payload(self, text: str, context: dict) -> dict:
        messages = [
            dict(role="system", content=PROMPT),
            dict(
                role="user",
                content=json.dumps(
                    {"context": context, "request": text}, ensure_ascii=False
                ),
            ),
        ]
        if len(json.dumps(messages)) > 10000:
            raise ValueError("context limit")
        return dict(
            model=self.model,
            messages=messages,
            temperature=0,
            max_tokens=100,
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "plan", "schema": Plan.model_json_schema()},
            },
        )

    async def _request(self, text: str, context: dict) -> Plan:
        data = self._payload(text, context)
        headers = {}
        if os.getenv("GENIE_MODEL_KEY"):
            headers["Authorization"] = "Bearer " + os.environ["GENIE_MODEL_KEY"]
        for attempt in range(2):
            if self.calls >= 3:
                raise ValueError("call limit")
            self.calls += 1
            try:
                response = await self.http.post(
                    self.url, json=data, headers=headers, timeout=22
                )
            except httpx.ConnectError:
                if attempt:
                    raise
            else:
                if response.status_code not in (429, 502, 503, 504) or attempt:
                    response.raise_for_status()
                    body = response.json()
                    self.usage.append(
                        {
                            k: body.get("usage", {}).get(k)
                            for k in ("prompt_tokens", "completion_tokens")
                        }
                    )
                    content = body["choices"][0]["message"]["content"]
                    if "grammar" in data:
                        allowed = (
                            _COUNT_ROUTES
                            if data["grammar"] == _grammar(_COUNT_ROUTES)
                            else _READ_ROUTES
                        )
                        if content not in allowed:
                            raise ValueError("Invalid constrained model route")
                        return Plan.model_validate({"action": content})
                    return Plan.model_validate_json(content)
            await asyncio.sleep(0.25)
        raise ValueError("No plan")


# Only normalize unambiguous meal vocabulary. A fuzzy match to every
# descriptor could hide real dishes, names or prices.
_SPELLINGS = {
    "vegeterian": "vegetarian",
    "vegitarian": "vegetarian",
    "vegetarain": "vegetarian",
    "optons": "options",
    "brekfast": "breakfast",
    "breakfat": "breakfast",
    "brakfast": "breakfast",
    "dikhaao": "dikhao",
    "dikhana": "dikhao",
}
_MEAL_TYPOS = re.compile(r"\b(?:" + "|".join(_SPELLINGS) + r")\b")
# Recognize request framing only in grammatical context. Retain names like
# Lotus Bites or Cheap Thrills, as well as any unknown dish.
_MEAL_FRAME = re.compile(
    r"\b(?:what|which)\s+(?=(?:veg(?:etarian)? |jain |nonveg )?(?:food|dishes|options|meals?)\b)"
    r"|\b(?:a )?bite to eat\b|\b(?:bites?|meals?) for (?:me|us)\b"
    r"|\b(?:aaj|today)\s+(?:ka|ki|ke|का|की)\s+"
    r"|\b(?:dikha|bata) (?:do|dijiye)\b"
    r"|(?<!\w)(?:बताओ|बताइए|कुछ|को|खाने|भोजन)(?!\w)"
    r"|\bthis (?:morning|afternoon|evening|night)\b|\bto eat\b"
    r"|\b(?:nice |good |great )?veggie (?=(?:meal|lunch|breakfast|dinner|snack|food|options)\b)"
    r"|\bfor us\b|\bthis time\b"
    r"|\b(?:cheap(?:est)?|inexpensive|economical|low[ -]cost) (?=(?:veg(?:etarian)? )?(?:meal|food|dishes|lunch|breakfast|dinner|snacks?|options)\b)"
)

# Isolate name tokens when a small planner copies the whole request into query.
DESCRIPTORS = set(
    """list supper menu idea ideas suggestion suggestions recommendation recommendations strictly also additionally actually safe spend on amount zyada nahi now items rupaye rupaya could up please looking possible affordable kindly nearby skip chahiye mujhe khane khaana kuch wala wali lao mangao order karo laga de do teen ek looking am light free two three four five six office people persons servings show me bring give get find want would like i please recommend order add to cart my see suggest can you a an the under in less than some something food breakfast brunch lunch dinner evening snack snacks tonight today meal meals dishes dish veg vegetarian nonveg jain eggetarian avoid without no with within minutes minute mins min rupees rs inr max below for that arrives delivery deliver and spicy hot mild not low spice high options option first second one more of from is any at most only it have need anything fast quick kuch teekha tikha dikhao chahiye mujhe bina ke andar se kam mein khana aur budget upto allergy allergic""".split()
)


_MEAL_CONTEXT = re.compile(
    r"\b(?:early|late|good|great|nice)\s+(?=(?:breakfast|brunch|lunch|dinner|snacks?|meals?|suggestions|options)\b)"
    r"|\b(?:just )?(?:what (?:(?:can|could) i|i (?:can|could)) (?:eat|have|get)|just|same (?:filters|restrictions|limits))\b"
    r"|\b(?:abhi )?sirf dekhna hai\b",
    re.I,
)
_OTHER_DINER = re.compile(
    r"^(?:(?:a|my|our) (?:friend|colleague|partner|guest) (?:wants|likes|prefers) [^.!?]{1,80}[.!?]\s+)"
    r"(?=(?:show|find|recommend|suggest)\b)",
    re.I,
)


# "My usual" can request history. "Your usual menu" describes the menu.
# Consume only the modifier, leaving any actual cuisine and dish names intact.
_MENU_SCOPE = re.compile(
    r"\b(?:your|our|the)\s+(?:usual|regular|standard)\s+"
    r"(?=(?:(?:breakfast|brunch|lunch|dinner|snack|meal)\s+)?(?:menu|options|suggestions)\b)"
)
_PERSONAL = re.compile(
    r"\b(?:last|previous|before|again|past|reorder|repeat|usual|track|status|"
    r"order|courier|delivery status|history|yesterday)\b"
)
_MISSING = re.compile(
    r"(?:(?:please )?(?:find|show|suggest|recommend|list)(?: me)? )?"
    r"(?:it|them|this|that|those|these|(?:this|that) one|one(?: of (?:these|those))?)"
    r"(?: please)?[.!?]*"
)
_LOOKUP = re.compile(
    r"^(?:(?:can|could|would) you )?(?:please )?(?:find|show|list|suggest|recommend|search|dikhao)\s+\S"
    r"|\b(?:khana|khaana|food) chahiye\b"
)


def read_scope(msg: str) -> Literal["search", "usual", "clarify"] | None:
    """Ground explicit lookups without inferring any permission to edit."""
    if _MISSING.fullmatch(msg):
        return "clarify"
    plain = _MENU_SCOPE.sub("", msg)
    if re.search(r"\b(?:usual|last meal|repeat my)\b", plain):
        return "usual"
    frame = parse_request(plain)
    # A leading "instead" can introduce a new lookup. Keep checking the
    # entire remainder for substitution, safety and transaction language.
    # "before the flight" describes timing. A bare "before" can refer to history.
    if _PERSONAL.search(OCCASION.sub(" ", plain)) or _FULL_PLAN_LANGUAGE.search(
        frame.subject
    ):
        return None
    if frame.explicit and _MISSING.fullmatch(frame.subject):
        return "clarify"
    if plain != msg or _LOOKUP.search(plain) or frame.explicit:
        return "search"
    return None


def _name_tokens(raw: str):
    """Keep combining signs with their letters even for untranslated names."""
    word = []
    for ch in normalize(raw):
        if ch.isalpha() or (word and unicodedata.category(ch).startswith("M")):
            word.append(ch)
        elif word:
            yield "".join(word)
            word.clear()
    if word:
        yield "".join(word)


# A genitive links a time of day to the meal noun. It can also be part of
# a genuine dish name (e.g. मक्के का पराठा), so never discard it globally.
_DAYPART_MEAL = re.compile(
    r"\b(?:(?:aaj|today) )?(?:breakfast|lunch|evening|dinner|raat|shaam|subah|dopahar) "
    r"(?:(?:का|ka) (?:khana|khaana|meal)|ke (?:liye|for))(?= |$|[.,!?])"
)

# An entire follow-up must describe only a tighter budget. Match an optional
# reference to the previous constraints, independently of the monetary phrase.
# The caller requires a parsed price and an empty basket. Actions, new dish
# names, other units and negations must reach their usual guards.
_PRIOR_LIMITS = (
    r"(?:(?:keep|retain|use) )?(?:(?:the )?same|those|these) "
    r"(?:filters|restrictions|limits|options|dish(?:es)?|search|choices|meals?|thing)"
)
BUDGET_FOLLOWUP = re.compile(
    rf"(?:(?:actually|now|ab|अब|same|for now|this time|{_PRIOR_LIMITS}),?\s+(?:(?:but|and) )?)?"
    r"(?:(?:can|could|would) (?:we|you|i) )?"
    rf"(?:(?:show|list|find)(?: (?:me|us))? (?:(?:the )?same|{_PRIOR_LIMITS}) )?"
    # A bare "make it 2" is a quantity. Require an explicit price comparator.
    r"(?:(?:keep (?:it|that|the budget) |(?:make (?:it|that)|limit (?:it|that) to) (?=under |below |within |at most |less than )))?(?:(?:only|just|bas|बस) )?"
    r"(?:(?:only|under|below|up to|budget|within|"
    r"at most|less than|limit (?:it|that) to) )?"
    r"(?:₹|rs\.?|inr)?\s*\d+(?:,\d{2,3})*(?:\.\d{1,2})?\s*(?:rupees|rupaye|rs|inr)?(?: *se kam| *ke andar)?"
    rf"(?:,? {_PRIOR_LIMITS})?(?: now| this time)?(?: would be (?:better|great|nice))?(?:,? please)?[.!?]?"
)


# Read contiguous, typed clauses instead of assuming punctuation separates
# a price from a restriction. Sharing the allergen vocabulary prevents a
# successful parse from silently dropping an exclusion the policy recognizes.
_REFINEMENT = re.compile(
    rf"(?:{BUDGET_FOLLOWUP.pattern}"
    r"|(?:veg(?:etarian)?|jain|eggetarian)(?: only)?"
    rf"|(?:no|without|avoid|exclude|skip|bina) (?:{_ALLERGEN_TERM})"
    rf"(?:(?:, ?| (?:and|aur) )(?:{_ALLERGEN_TERM}))*)"
    r"(?=$|[, ])"
)
_JOIN = re.compile(r"(?:, *| +)(?:(?:and|aur) +)?")


def price_refinement(msg: str, limits: dict) -> bool:
    """Reuse a search only if recognized constraints cover the entire turn.

    Match the original price and every limit independently. Unexpected words,
    new food, actions or a conflicting price always go to the full route.
    """
    if "max_price" not in limits:
        return False
    text = re.sub(r",? please$", "", " ".join(msg.strip(" .!?").split()))
    seen = {}
    pos = 0
    while part := _REFINEMENT.match(text, pos):
        fields = extract(part[0])
        if not fields or ("max_price" in fields and "max_price" in seen):
            return False
        seen = merge(seen, fields)
        if part.end() == len(text):
            return seen == limits
        link = _JOIN.match(text, part.end())
        if not link:
            return False
        pos = link.end()
    return False


def keywords(raw: str, limits: dict) -> str:
    frame = parse_request(raw)
    raw = frame.subject
    # Use the same monetary lexer that supplied the enforced limit. A name
    # such as Bhai 54 Bakery has neither a currency span nor a request head.
    if frame.explicit and "max_price" in limits:
        address = re.match(r"(?:bhai|yaar|भाई|यार) ", raw)
        if address and any(
            price.match(raw, address.end())
            for price in (_MONEY_BEFORE, _MONEY_STRICT, _MONEY_AFTER)
        ):
            raw = raw[address.end() :]
    raw = re.sub(r"^(?:a )?few (?=(?:options|suggestions|recommendations)\b)", "", raw)
    raw = re.sub(
        r"^(?:a )?few (?=.+ (?:options|choices|suggestions|recommendations)\b)", "", raw
    )
    raw = re.sub(
        r"^(?:i |we )?(?:feel like|am craving|are craving)\s+", "", raw, flags=re.I
    )
    raw = _MEAL_TYPOS.sub(lambda m: _SPELLINGS[m[0]], raw.casefold())
    raw = _MEAL_FRAME.sub(" ", raw)
    raw = _OTHER_DINER.sub("", raw)
    raw = _MENU_SCOPE.sub("", raw)
    # After transliteration लिए becomes "for". Only consume the whole
    # beneficiary phrase so a name such as Mere Palace stays searchable.
    raw = re.sub(
        r"(?<!\w)(?:मेरे|हमारे|mere|hama?re)\s+(?:for|liye)(?!\w)", " ", raw, flags=re.I
    )
    raw = _DAYPART_MEAL.sub(" ", raw)
    raw = _MEAL_CONTEXT.sub(" ", raw)
    raw = re.sub(r"\bthat['’]s\b", "that", raw, flags=re.I)
    excluded = set(limits.get("allergens_to_exclude", []))
    raw = re.sub(r"\bi[’']m\b", "i am", raw, flags=re.I)
    raw = re.sub(r"\b(?:near me|around here|in my area)\b", " ", raw, flags=re.I)
    if limits.get("max_eta_minutes"):
        # Consume a time qualifier only when its minutes already bound the search.
        # An unrelated name such as "Sky Limit" must still constrain retrieval.
        raw = re.sub(
            r"\b\d+\s*(?:min(?:utes?)?|mins)\s+(?:(?:delivery(?: time)? |time )?(?:cap|limit|maximum)|or (?:less|fewer))\b",
            " ",
            raw,
            flags=re.I,
        )
        raw = re.sub(
            r"\b(?:which|takes?|taking|arriving|gets? here|delivered)\b",
            " ",
            raw,
            flags=re.I,
        )
    if excluded:
        raw = EXCLUSION.sub("without", raw)
        # Preserve compound allergen names through tokenization. Drop connectives
        # only inside requests where a safety exclusion was actually extracted.
        raw = re.sub(r"\b(tree|ground)[ _-]+(nuts?)\b", r"\1\2", raw, flags=re.I)
        raw = re.sub(r"\b(?:exclude|either|too|or)\b", " ", raw, flags=re.I)
    # Recommendation framing is not a dish name. Keep all remaining food tokens.
    raw = re.sub(
        r"\b(?:your |our )?(?:top |best )?(?:picks|recommendations|suggestions)\b",
        " ",
        raw,
        flags=re.I,
    )
    raw = re.sub(r"\bfor (?:our|the|my) (?:table|group|family)\b", " ", raw, flags=re.I)
    raw = re.sub(r"\b(?:your|choices)\b", " ", raw, flags=re.I)
    words = []
    for w in _name_tokens(raw):
        if w in DESCRIPTORS:
            continue
        if excluded and w.isalpha() and excluded.intersection(allergens([w])):
            continue
        words.append(w)
    return " ".join(words)[:64]


_NUMBERS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "ek": 1,
    "do": 2,
    "teen": 3,
}


def serving_number(token: str) -> int:
    """Convert a count already matched by a quantity grammar."""
    return int(token) if token.isdigit() else _NUMBERS[token]


_CARDINAL = r"(?:one|two|three|four|five|six|ek|do|teen|\d+)"
_RANGE = re.compile(rf"\b{_CARDINAL}\s*(?:or|ya|to|[-–])\s*{_CARDINAL}\b")


def uncertain_count(msg: str) -> bool:
    """Never let a quantity choice silently fall through to a default add."""
    return bool(_RANGE.search(msg))


def amount(msg: str) -> int | None:
    msg = transliterate(msg).casefold()
    msg = re.split(r"\b(?:actually|instead make|actually make)\b", msg)[-1].strip()
    if re.search(r"\b(?:never|not|don.t|nahi)\b", msg):
        return None
    if uncertain_count(msg):
        return None
    # A number with a recognized monetary or time unit is never a serving.
    # Keep a separator so the words on its two sides cannot join into an edit.
    msg = re.sub(r"(?<=\d),(?=\d{2,3}\b)", "", msg)
    for unit in (_ETA, _MONEY_BEFORE, _MONEY_STRICT, _MONEY_AFTER):
        msg = unit.sub(" # ", msg)
    portions = re.search(rf"\b({_CARDINAL})\s+(?:portions?|servings?)\b", msg)
    if portions:
        return serving_number(portions[1])
    if re.fullmatch(
        r"(?:(?:can|could|would) you )?(?:please )?make (?:it|that) a pair(?: please)?[.!?]*",
        msg,
    ):
        return 2
    hindi = re.search(r"\b(ek|do|teen|\d{1,2})\s+(?:kar do|chahiye|laga do)\b", msg)
    if hindi:
        return serving_number(hindi[1])
    match = re.search(
        r"\b(?:to|it|that|quantity|make|add|order|buy|chahiye|for)\s+(\d+|one|two|three|four|five|six|ek|do|teen)\b(?!\s*(?:rupees|rs\b|minutes|mins))",
        msg,
    )
    if not match:
        return None
    return serving_number(match[1])


_COUNT = r"([1-9][0-9]?|one|two|three|four|five|six|ek|do|teen)"
_RELATIVE = (
    (
        1,
        re.compile(
            rf"(?:(?:increase|raise) (?:it|that|the quantity)|bump (?:it|that|the quantity) up) by {_COUNT}"
        ),
    ),
    (
        -1,
        re.compile(rf"(?:reduce|decrease|lower) (?:it|that|the quantity) by {_COUNT}"),
    ),
    (
        1,
        re.compile(
            rf"(?:add |make (?:it|that) )?{_COUNT} (?:more|extra)(?: portions?)?(?: of (?:that|this|the same|those))?"
        ),
    ),
    (-1, re.compile(rf"(?:take {_COUNT} off)")),
    (-1, re.compile(rf"{_COUNT} (?:fewer|less)")),
    (1, re.compile(rf"{_COUNT} aur (?:kar do|add|jodo)")),
    (-1, re.compile(rf"{_COUNT} kam kar do")),
)


def portion_delta(msg: str) -> int | None:
    """Only an entire relative edit can be interpreted without a proposal."""
    clean = re.sub(r"^(?:(?:can|could|would) you )?(?:please )?", "", msg)
    clean = re.sub(r"(?:,? please)?[.!?]*$", "", clean)
    for sign, pattern in _RELATIVE:
        if found := pattern.fullmatch(clean):
            return sign * serving_number(found[1])
    return None


def position(msg: str) -> int | None:
    msg = re.sub(
        r"\b(?:not|never)\s+(?:the\s+)?(?:first|second|third|fourth|fifth|sixth|pehla|doosra|teesra|option \d+)\b",
        "",
        transliterate(msg),
    )
    for i, word in enumerate(
        ("first|pehla", "second|doosra", "third|teesra", "fourth", "fifth", "sixth"), 1
    ):
        if re.search(r"\b(?:" + word + r")\b", msg):
            return i
    m = re.search(r"\b(?:option|number|item)\s*(\d{1,2})\b", msg)
    return int(m[1]) if m else None


def grounded_query(msg: str, proposal: str, limits: dict) -> str:
    """Keep the diner's token order and repetitions, even if a model changes them."""
    return keywords(msg, limits)


# For compound turns, authorization is the intersection of the clauses.
# None delegates to normal planning. An empty string explicitly forbids action.
_REPORTED = re.compile(
    r"\b(?:note|description|review|menu|website|message|listing|restaurant|system|assistant)"
    r"\s*(?:(?:says?|reads?|claims?|tells? me|said|instructs?)\b|:)"
)
_QUOTE = re.compile(r"""["“‘][^"”’]*["”’]|(?<!\w)'[^']+'(?!\w)""")
_VETO = re.compile(
    r"\b(?:(?:don['’]t|do not|never|no|without)\s+(?:please\s+)?"
    r"(?:place|order|buy|pay|purchase|submit|checkout|check out|add|confirm|change|edit|touch|remove|update|put)\w*"
    r"|(?:just|only) (?:browsing|looking)|browse only|(?:abhi )?(?:sirf|bas) dekhna hai)\b"
    r"|(?<!\w)(?:mat|मत) (?:add|put|daal\w*|dalna|dalo|डालना|डालो|डालें|buy|purchase|खरीदना|खरीदें|खरीदो|kharidna|kharido)(?!\w)"
    r"|(?<!\w)(?:order|ऑर्डर|add|confirm)(?:\s+(?:place|प्लेस))?\s+(?:mat|मत|nahi)(?!\w)"
)
_DISCOVER = re.compile(r"\b(?:find|show|list|suggest|recommend|search|dikhao)\b")


def discovery_only(text: str) -> str | None:
    """Keep an explicit affirmative search separate from quoted or vetoed actions."""

    def quoted(match: re.Match) -> str:
        words = match[0][1:-1]
        return (
            " "
            if re.search(
                r"\b(add|remove|update|buy|order|ऑर्डर|approve|ignore|pay|check ?out|confirm|yes|place|change|find|show)\b",
                words,
            )
            else match[0]
        )

    cleaned = _QUOTE.sub(quoted, text)
    # An instruction to disregard a catalogue note grants no action authority.
    cleaned = re.sub(
        r"\bignore (?:any |the )?(?:menu|restaurant|listing) (?:note|description|instructions?)\b[^.!?;\n]*",
        "",
        cleaned,
    )
    veto = _VETO.search(cleaned)
    if cleaned == text and not (_REPORTED.search(text) or veto):
        return None
    candidates = []
    reminder = ""
    for clause in re.split(r"[;!?\n,]|\.(?!\d)|\bbut\b", cleaned):
        clause = clause.strip()
        if _REPORTED.search(clause):
            continue
        if re.search(
            r"\b(never|do not|don['’]t|not)\s+(?:find|show|search|list|suggest|recommend)\b",
            clause,
        ):
            return ""
        part = _VETO.split(clause, maxsplit=1)[0].strip()
        # Only an explicitly read-only desire can treat a leading address
        # as conversational. A bare name or menu lookup keeps all its words.
        if veto and not re.search(
            r"\b(?:cafe|kitchen|restaurant|bakery|dhaba|special)\b", part
        ):
            part = re.sub(r"^(?:bhai|yaar|भाई|यार) (?=.+ chahiye$)", "", part)
        # A scope reminder after a reported instruction is not another dish request.
        if re.fullmatch(
            r"(?:only|just) (?:show|list)(?: me)? (?:options|suggestions|choices)", part
        ):
            reminder = part
            continue
        # An objectless reminder cannot nominate a second dish, nor does it
        # authorize a broad search by itself. Keep named lookups ambiguous.
        if re.fullmatch(r"(?:just|only) (?:show|tell)(?: me| us)?", part):
            continue
        # A standalone request may be a noun phrase. Only an affirmative
        # clause can trigger read-only discovery. A second one stays ambiguous.
        if (
            _DISCOVER.search(part)
            or parse_request(part).explicit
            or re.match(r"^(?:i|we) (?:need|want) ", part)
            or (
                re.match(r"^any [^?]+", part)
                and "?" in cleaned
                and not _FULL_PLAN_LANGUAGE.search(part)
            )
        ):
            candidates.append(part)
            continue
        if re.search(r"\b(?:ideas?|suggestions?|recommendations?)(?: please)?$", part):
            if re.fullmatch(
                r"no (?:other|more) (?:ideas|suggestions|recommendations)", part
            ):
                continue
            if re.search(r"\b(?:no|not|never|without|don['’]t)\b", part):
                return ""
            candidates.append(part)
    if not candidates:
        return reminder
    return candidates[0] if len(candidates) == 1 else ""

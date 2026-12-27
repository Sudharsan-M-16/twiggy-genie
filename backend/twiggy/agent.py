"""A bounded turn. The planner is deliberately absent from the consent path."""

import re
import time
from datetime import datetime, timedelta, timezone
from typing import Literal

from mcp import ClientSession
from pydantic import Field, model_validator

from .contracts import TOOLS, Result, RevisionCheck
from .discovery import parse_request
from .planner import (
    BUDGET_FOLLOWUP,
    Planner,
    amount,
    configured,
    discovery_only,
    extract,
    grounded_query,
    merge,
    portion_delta,
    position,
    read_scope,
    serving_number,
    uncertain_count,
)
from .policy import ORIGINS, Label
from .retrieval import normalize, transliterate

# Only a location inside "your <city> ... menu/options" is a city slot.
# Leave regional names like "Delhi chaat" intact. Search validates the city
# against the authenticated profile and rejects cross-city requests.
_CITY_MENU = re.compile(
    r"your (" + "|".join(ORIGINS) + r") (.+) (?:menu|options|choices)", re.I
)

IST = timezone(timedelta(hours=5, minutes=30))


# Full-turn grammar only. Never discard modifiers or authorize payment here.
_REFERENCE = re.compile(
    r"\b(?:first|second|third|fourth|fifth|sixth|pehla|doosra|teesra|option [0-9]{1,2})\b"
)
_SELECTION = re.compile(
    r"(?:please )?(?:"
    r"(?:add|get me|i(?: would|[’']d) like|i[’']ll (?:take|have)) (?:(?:the|your) )?"
    + _REFERENCE.pattern
    + r"(?: (?:one|dish|option|item|result|suggestion))?(?: to my (?:cart|basket))?"
    r"|(?:pehla|doosra|teesra)(?: wala)? add(?: karo)?"
    r")(?: please)?[.!]*"
)


_PORTIONS = re.compile(
    r"(?:please )?(?:i (?:need|want)|i['’]d like|(?:can|could) i (?:have|get)) "
    r"(one|two|three|four|five|six|[1-9]|1[0-9]|20) (?:portions? |servings? )?"
    r"of (?:those|these|that|this|them)(?: please)?[.!?]*"
)


_BARE_PORTIONS = re.compile(
    r"(?:(?:just|only|actually,?) )?(one|two|three|four|five|six|[1-9]|1[0-9]|20)"
    r" (?:portions?|servings?)(?: please)?[.!?]*"
)
_SAME_KITCHEN = re.compile(
    r"(?:what else (?:is available|can i (?:get|have))|(?:(?:show|find|list)(?: me)?|any) (?:other|more) (?:dishes|options))"
    r" (?:at|from) (?:the same|this|that) (?:restaurant|kitchen)(?: please)?[.!?]*"
)

# Match the checkout verb in context. A bare "order" can still introduce
# a dish. Keep Hindi order verbs local to review, never to cart mutation.
_ORDER_REQUEST = re.compile(
    r"(?<!\w)(?:(?:place|review|preview) (?:(?:my|our|this|the|an) )?order|check ?out"
    r"|(?:order|ऑर्डर) (?:(?:abhi|अब|ab) )?(?:(?:place|प्लेस|पक्का) )?"
    r"(?:kar (?:do|dijiye|dein|दीजिए|दीजिये|दें)|karo|करो|kariye|करिए))(?!\w)"
)
_CHECKOUT = re.compile(
    r"(?:(?:can|could|would|may) (?:i|we|you) )?(?:(?:please|कृपया) )?"
    r"(?:(?:now|abhi|अब|ab) )?(?:(?:mera|मेरा) )?"
    + _ORDER_REQUEST.pattern
    + r"(?: now| abhi)?(?:,? please)?[.!?]*"
)


def daypart(instant: datetime) -> str:
    hour = instant.astimezone(IST).hour
    if 5 <= hour < 11:
        return "breakfast"
    if 11 <= hour < 15:
        return "lunch"
    if 15 <= hour < 18:
        return "snack"
    if 18 <= hour < 23:
        return "dinner"
    return "late night"


class Turn(RevisionCheck):
    version: int = Field(ge=0, strict=True)
    text: str = Field("", max_length=700)
    input_mode: Literal["typed", "dictated"] = "typed"
    voice_locale: Literal["hi-IN", "en-IN"] | None = None
    visible_ids: list[Label] | None = Field(None, max_length=12)
    action: Literal[
        "message",
        "add",
        "update",
        "remove",
        "preview",
        "decline",
        "approve",
        "extra",
        "clear",
        "cancel",
        "reset",
        "track",
        "usual",
        "browse",
        "suggest",
    ] = "message"
    dish_id: Label | None = None
    order_id: Label | None = None
    restaurant_id: Label | None = None
    min_rating: float = Field(0, ge=0, le=5, strict=True)
    max_spice: int | None = Field(None, ge=0, le=5, strict=True)
    quantity: int = Field(1, ge=1, le=20, strict=True)
    query: str = Field("", max_length=64)
    cuisine: str = Field("", max_length=64)
    max_price: int | None = Field(None, gt=0, le=1000000)
    max_eta_minutes: int | None = Field(None, gt=0, le=1440)

    @model_validator(mode="after")
    def single_intent(self):
        if self.voice_locale is not None and self.input_mode != "dictated":
            raise ValueError("A voice locale requires a dictated message")
        allowed = {
            "message": {"text", "visible_ids", "input_mode", "voice_locale"},
            "add": {"dish_id", "quantity"},
            "update": {"dish_id", "quantity", "expected_revision"},
            "remove": {"dish_id", "expected_revision"},
            "clear": {"expected_revision"},
            "reset": {"expected_revision"},
            "cancel": {"order_id"},
            "browse": {
                "restaurant_id",
                "min_rating",
                "max_spice",
                "cuisine",
                "query",
                "max_price",
                "max_eta_minutes",
            },
        }
        if (
            self.model_fields_set
            - {"version", "action"}
            - allowed.get(self.action, set())
        ):
            raise ValueError("Send one action per turn")
        return self


class StopTurn(Exception):
    pass


def safe(result: dict):
    return {k: v for k, v in result.items() if k != "confirmation_id"}


def simple(items):
    return [
        dict(name=x["name"][:64], quantity=x["quantity"], spice=x["spice_level"])
        for x in items[:12]
    ]


def visible_candidates(rows: list[dict], ids: list[str] | None) -> list[dict]:
    """Accept only an ordered subset of this user's current recommendations."""
    if ids is None:
        return rows
    subset = [row for row in rows if row["dish_id"] in ids]
    return subset if [row["dish_id"] for row in subset] == ids else []


def diverse_options(rows: list[dict]) -> list[dict]:
    """Keep existing relevance order, preferring a new kitchen and dish family."""
    selected: list[dict] = []
    kitchens: set[str] = set()
    families: set[str] = set()
    for distinct_kitchen in (True, False):
        for row in rows:
            family = row["name"].split(" (")[0].casefold()
            kitchen = row["restaurant_id"]
            if family in families or (distinct_kitchen and kitchen in kitchens):
                continue
            selected.append(row)
            kitchens.add(kitchen)
            families.add(family)
            if len(selected) == 3:
                return selected
    return selected


class Agent:
    def __init__(self, session: ClientSession, planner: Planner, state: dict, emit):
        self.session = session
        self.planner = planner
        self.s = state
        self.emit = emit
        self.count = 0
        self.action_label = None
        # Local to this turn. An old order in persisted history is never proof
        # that an in-flight checkout completed.
        self.placement: Literal["unknown", "placed"] | None = None

    async def call(self, name, **args):
        self.count += 1
        if self.count > 12:
            raise StopTurn(
                "I reached the tool limit. Check your cart before continuing."
            )
        validated = (
            TOOLS[name][0]
            .model_validate(args)
            .model_dump(mode="json", exclude_none=True, exclude_unset=True)
        )
        start = time.monotonic()
        await self.emit(dict(type="start", name=name))
        reply = await self.session.call_tool(name, validated)
        out = Result.model_validate(reply.structuredContent).model_dump(
            mode="json", exclude_none=True
        )
        await self.emit(
            dict(
                type="tool",
                name=name,
                args=safe(validated),
                ms=round((time.monotonic() - start) * 1000),
                ok=out["ok"],
                error=out.get("error"),
                count=len(out["items"]),
                total=out.get("total_paise"),
            )
        )
        if (
            name in ("view_cart", "restrict_cart")
            or (name.endswith("_cart") or name.endswith("_item"))
            and out["ok"]
        ):
            # The shared wire schema also covers non-cart tools. Require
            # the cart-specific snapshot before planning any further action.
            if (
                not {"revision", "total_paise", "budget_paise", "eta_minutes"}
                <= out.keys()
            ):
                self.s.pop("cart", None)
                raise StopTurn(
                    "Unable to refresh your cart. Reopen the cart before continuing."
                )
            self.s["cart"] = out
        if not out["ok"] and name != "view_cart":
            if out["error"] == "CART_CONFLICT" and issubclass(
                TOOLS[name][0], RevisionCheck
            ):
                await self.call("view_cart")
                raise StopTurn(
                    "Your cart changed. Check the new quantity before editing again."
                )
            if out["error"] == "CART_CONFLICT" and name == "add_to_cart":
                raise StopTurn(
                    "You can order from one restaurant at a time. Your cart is unchanged. "
                    "Choose another dish from the same restaurant, or remove the current items to switch."
                )
            if name == "update_cart_item" and out["error"] == "BUDGET_EXCEEDED":
                cart = self.s["cart"]
                proposed = sum(
                    line["price_paise"]
                    * (
                        validated["quantity"]
                        if line["dish_id"] == validated["dish_id"]
                        else line["quantity"]
                    )
                    for line in cart["items"]
                )
                raise StopTurn(
                    f"Budget exceeded. At the last shown prices that would be ₹{proposed / 100:,.2f}, "
                    f"over the ₹{cart['budget_paise'] / 100:,.2f} limit. "
                    "Try fewer portions or a lower-priced dish."
                )
            if out["error"] == "NOT_FOUND" and name == "recent_order":
                raise StopTurn(
                    "No orders yet. After you confirm a simulated order, you can track it here."
                )
            raise StopTurn(
                out["error"].replace("_", " ").capitalize()
                + ". Please review your cart or filters."
            )
        return out

    async def preview(self):
        p = await self.call("preview_order")
        self.s.update(pending=p, stage="confirm")
        if self.s.get("hindi"):
            return "व्यंजन और कुल रकम जाँच लें। क्या यह सिम्युलेटेड ऑर्डर कर दूँ?" + (
                " ₹2,000 से अधिक के लिए अलग से अनुमति चाहिए।"
                if p["approval_required"]
                else ""
            )
        if self.s.get("hinglish"):
            return "Items aur total check karein. Simulated order place karun?" + (
                " ₹2,000 se zyada ke liye extra approval chahiye."
                if p["approval_required"]
                else ""
            )
        return "Check the items and total below. Place this simulated order?" + (
            " This exceeds ₹2,000 and requires an extra approval."
            if p["approval_required"]
            else ""
        )

    async def consent(self, p, stage, action):
        if not p or (action == "extra") != (stage == "extra"):
            return "Review a fresh preview before confirming."
        key = p["confirmation_id"]
        if p["approval_required"] and stage == "confirm":
            self.s.update(pending=p, stage="extra")
            if self.s.get("hindi"):
                return f"कुल रकम ₹2,000 से अधिक है। ऑर्डर के लिए ₹{p['total_paise'] / 100:,.2f} की अलग से अनुमति दें।"
            return f"Above ₹2,000. Approve ₹{p['total_paise'] / 100:,.2f} separately to place this order."
        try:
            if stage == "extra":
                await self.call(
                    "approve_high_value",
                    confirmation_id=key,
                    total_paise=p["total_paise"],
                )
            self.placement = "unknown"
            order = await self.call("place_order", confirmation_id=key)
        except StopTurn as e:
            self.placement = None
            if str(e).startswith("Confirmation expired"):
                return "That preview expired. " + await self.preview()
            raise

        def lines(receipt):
            return sorted(
                (x["restaurant_id"], x["dish_id"], x["quantity"], x["price_paise"])
                for x in receipt["items"]
            )

        # Result also describes reads and cart edits. A generic ok is not
        # enough to show an order. Never infer a failed write from a lost read.
        if (
            not order.get("order_id")
            or order.get("status") != "PLACED"
            or order.get("total_paise") != p["total_paise"]
            or not order["items"]
            or lines(order) != lines(p)
            or sum(x["price_paise"] * x["quantity"] for x in order["items"])
            != p["total_paise"]
        ):
            raise ValueError("Incomplete placement receipt")
        self.placement = "placed"
        self.s.update(order=order, limits={})
        self.s.pop("cart", None)
        self.s.pop("candidates", None)
        await self.call("view_cart")
        if self.s.get("hindi"):
            return "सिम्युलेटेड ऑर्डर हो गया है। इसकी स्थिति नीचे देखें।"
        if self.s.get("hinglish"):
            return "Simulated order place ho gaya. Status neeche dekhein."
        return "Simulated order placed. Follow its progress below."

    async def restrict(self, extra):
        limits = merge(self.s.get("limits", {}), extra)
        if limits != self.s.get("limits", {}):
            self.s.update(limits=limits, candidates=[])
            await self.call("restrict_cart", **limits)

    async def search(self, params, spice="any"):
        limits = self.s.get("limits", {})
        params = {k: v for k, v in params.items() if v is not None and v != ""}
        args = params | limits
        for key in ("max_price", "max_eta_minutes", "max_spice"):
            if key in params and key in limits:
                args[key] = min(params[key], limits[key])
        res = await self.call(
            "get_menu" if args.get("restaurant_id") else "search_restaurants",
            **args,
            limit=40,
        )
        rows = res["items"]
        if spice == "spicy":
            # Prefer clearly hot dishes when available. Moderate spice still
            # qualifies if the eligible menu contains no hotter options.
            hot = [x for x in rows if x["spice_level"] >= 4]
            rows = hot or [x for x in rows if x["spice_level"] == 3]
        if spice == "mild":
            rows = [x for x in rows if x["spice_level"] <= 1]
        # Keep spoken indices identical to the cards, choosing the best ranked duplicate.
        rows = [
            x
            for i, x in enumerate(rows)
            if all(y["name"] != x["name"] for y in rows[:i])
        ]
        self.s["candidates"] = rows[:12]
        return rows

    async def edit(self, name, **args):
        result = await self.call(name, **args)
        if not result["items"]:
            return "Your cart is empty."
        return await self.preview()

    async def turn(self, t: Turn):
        p = self.s.pop("pending", None)
        stage = self.s.pop("stage", None)
        action = t.action
        msg = transliterate(t.text.strip()).casefold()
        alternatives = self.s.pop("alternatives", None)
        discovery = self.s.pop("discovery", None)
        previous_servings = self.s.pop("servings", 1)
        await self.call("view_cart")
        # Recognition can return a Roman transcript even for Hindi dictation.
        # The selected locale only affects replies, never consent or tool choice.
        if action == "message" and (
            t.voice_locale == "hi-IN" or re.search(r"[अ-ह]", t.text)
        ):
            self.s.update(hindi=True, hinglish=False)
        elif action == "message" and re.search(
            r"\b(mujhe|dikhao|chahiye|teekha|tikha|bina|andar|pehla|doosra|kar do|karo|mangao|haan|doodh)\b",
            msg,
        ):
            self.s.update(hindi=False, hinglish=True)
        elif t.voice_locale == "en-IN":
            self.s.update(hindi=False, hinglish=False)
        if action == "message" and msg in ("yes", "yes!", "haan", "han", "हाँ"):
            if t.input_mode == "dictated":
                if p and p.get("revision") == self.s["cart"].get("revision"):
                    self.s.update(pending=p, stage=stage)
                if self.s.get("hindi"):
                    return "आवाज़ से ऑर्डर की पुष्टि नहीं हो सकती। “Review order” में कार्ट जाँचकर पुष्टि का बटन दबाएँ।"
                return "Voice input cannot approve a purchase. Review your cart and use the confirmation button."
            action = "approve"
        if action in ("approve", "extra"):
            return await self.consent(p, stage, action)
        if action == "decline" or msg in ("no", "nope", "nahi", "stop"):
            if self.s.get("hindi"):
                return "ऑर्डर नहीं हुआ। आपका कार्ट वैसा ही है।"
            return "No order placed. Your cart is still here."
        if action == "reset" or action == "clear":
            if action == "reset" and self.s["cart"]["items"]:
                return "Empty your cart before starting a new request."
            await self.call(
                "clear_cart", expected_revision=self.edit_revision(t.expected_revision)
            )
            self.s.update(limits={}, hinglish=False, hindi=False)
            self.s.pop("candidates", None)
            return "Cart and request filters cleared. Your profile still applies."
        if action == "suggest":
            period = daypart(datetime.now(IST))
            rows = await self.search({})
            if not rows:
                return "No matching dishes are open for this request."
            if period in ("breakfast", "late night"):
                rows.sort(key=lambda x: x["eta_minutes"])
                reason = "quickest arrival"
            elif period == "snack":
                rows.sort(key=lambda x: x["price_paise"])
                reason = "lowest price"
            else:
                rows.sort(key=lambda x: (-x["rating"], x["eta_minutes"]))
                reason = "top-rated kitchens"
            self.s["candidates"] = rows[:3]
            return f"India · {period} picks, sorted by {reason}."
        if action == "browse":
            await self.restrict(
                dict(
                    max_price=t.max_price,
                    max_eta_minutes=t.max_eta_minutes,
                    max_spice=t.max_spice,
                )
            )
            rows = await self.search(
                dict(
                    restaurant_id=t.restaurant_id,
                    min_rating=t.min_rating,
                    query=t.query,
                    cuisine=t.cuisine,
                    max_price=t.max_price,
                    max_eta_minutes=t.max_eta_minutes,
                )
            )
            return (
                "Here are the matching dishes."
                if rows
                else "No eligible matches with those filters."
            )
        if action == "preview":
            return await self.preview()
        if action == "cancel":
            if not t.order_id or t.order_id != self.s.get("order", {}).get("order_id"):
                return "Select your order to cancel it."
            self.s["order"] = await self.call("cancel_order", order_id=t.order_id)
            return "Order cancelled."
        if action in ("add", "update", "remove"):
            if not t.dish_id:
                raise StopTurn("Select a dish first.")
            before = self.s["cart"]["items"]
            reply = await self.mutate(
                action, t.dish_id, t.quantity, t.expected_revision
            )
            items = before if action == "remove" else self.s["cart"]["items"]
            item = next((x for x in items if x["dish_id"] == t.dish_id), None)
            if item:
                name = item["name"]
                self.action_label = {
                    "remove": f"Remove {name}",
                    "add": f"Add {t.quantity} × {name}",
                    "update": f"Set {name} to {t.quantity}",
                }[action]
            return reply
        if action in ("track", "usual"):
            return await self.recent(action)
        if not msg:
            return "What would you like to eat?"
        limits = extract(msg)
        await self.restrict(limits)
        # Always apply exclusions from the entire turn. Only an affirmative
        # discovery clause can reach search here, never a planner mutation.
        search_text = discovery_only(msg)
        if _SAME_KITCHEN.fullmatch(msg):
            if not self.s["cart"]["items"]:
                return "Which restaurant should I check?"
            search_text = "other"
        if search_text is not None:
            self.s["candidates"] = []
            if not search_text:
                if self.s.get("hindi"):
                    return "मैं कार्ट नहीं बदलूँगा और ऑर्डर नहीं करूँगा।"
                return "I won’t change your cart or place an order."
            active = self.s.get("limits", {})
            other = re.search(r"\bother\b", search_text)
            if other:
                search_text = re.sub(r"\bother\b", " ", search_text)
            params = {"query": grounded_query(search_text, "", active)}
            spice = (
                "spicy"
                if re.search(r"\b(spicy|teekha|tikha)\b", search_text)
                and "max_spice" not in active
                else "any"
            )
            cart = self.s["cart"]
            if cart["items"]:
                remaining = cart["budget_paise"] - cart["total_paise"]
                if remaining <= 0:
                    return "No budget remains for another dish."
                params.update(
                    restaurant_id=cart["items"][0]["restaurant_id"],
                    max_price=remaining / 100,
                )
            rows = await self.search(params, spice)
            if other and cart["items"]:
                existing = {x["dish_id"] for x in cart["items"]}
                rows = [x for x in rows if x["dish_id"] not in existing]
                self.s["candidates"] = rows[:12]
            if not rows:
                if cart["items"]:
                    return "No matching options at your cart’s kitchen within the remaining budget."
                return await self.alternatives(params, spice, 1)
            self.s["discovery"] = dict(params=params, spice=spice)
            if self.s.get("hindi"):
                return "ये व्यंजन आपकी पसंद से मेल खाते हैं। कार्ट नहीं बदला और ऑर्डर नहीं हुआ।"
            return "Here are matching dishes. No items added or order placed."
        # Always get a new preview, even if the previous turn had one.
        # Mixed requests cannot confer edit authority through the word "order".
        checkout_text = " ".join(msg.split())
        if _ORDER_REQUEST.search(checkout_text):
            if not _CHECKOUT.fullmatch(checkout_text):
                if self.s.get("hindi"):
                    return "ऑर्डर से पहले कार्ट में क्या बदलना है?"
                return "What should I change before reviewing the order?"
            if not self.s["cart"]["items"]:
                return (
                    "आपका कार्ट खाली है।"
                    if self.s.get("hindi")
                    else "Your cart is empty."
                )
            return await self.preview()
        # A price-only refinement repeats the preceding discovery, never a cart action.
        if (
            discovery
            and not self.s["cart"]["items"]
            and set(limits) == {"max_price"}
            and BUDGET_FOLLOWUP.fullmatch(msg)
        ):
            cap = self.s["cart"]["budget_paise"] // previous_servings
            if not cap:
                return "These servings exceed your remaining budget."
            rows = await self.search(
                discovery["params"] | {"max_price": cap / 100}, discovery["spice"]
            )
            if not rows:
                return "No eligible matches for the revised budget. What else should I look for?"
            self.s.update(discovery=discovery, servings=previous_servings)
            return "Here are options within your revised budget."
        # Bare deictic edits apply only to a single, unchanged reviewed line.
        request = _PORTIONS.fullmatch(msg) or _BARE_PORTIONS.fullmatch(msg)
        delta = portion_delta(msg)
        remove = re.fullmatch(
            r"(?:(?:please )?(?:remove|delete) (?:that|it|this)(?: one| item| dish)?"
            r"|(?:please )?take (?:it|that|this)(?: item| dish)? out(?: of (?:my|the) cart)?"
            r"|(?:woh|wo|ise|isko|ye|it) (?:hata do|hatao))(?: please)?[.!]?",
            msg,
        )
        if request or delta is not None or remove:
            cart = self.s["cart"]
            if not p or len(cart["items"]) != 1 or p["revision"] != cart["revision"]:
                if remove:
                    return "Which cart item do you want to remove?"
                return "Which dish should I change the quantity of?"
            line = cart["items"][0]
            if remove:
                return await self.mutate("remove", line["dish_id"], 1)
            quantity = (
                serving_number(request[1])
                if request
                else line["quantity"] + (delta or 0)
            )
            if not 1 <= quantity <= 20:
                return "That would be outside 1–20 servings. How many would you like instead?"
            return await self.mutate("update", line["dish_id"], quantity)
        # An ordinal is relative to the cards the user could actually see.
        # A new restriction invalidates the old list. Never trust a supplied ID.
        if t.visible_ids is not None and position(msg) is not None:
            prior = (
                alternatives
                if alternatives and not limits
                else self.s.get("candidates", [])
            )
            self.s["candidates"] = visible_candidates(prior, t.visible_ids)
        if len(_REFERENCE.findall(msg)) > 1 and re.search(
            r"\b(?:add|take|buy|order|get me)\b", msg
        ):
            return "Which single displayed dish should I add?"
        if _SELECTION.fullmatch(msg):
            index = position(msg)
            choices = self.s.get("candidates", [])
            if not index or index > len(choices):
                return "Which displayed dish would you like to add?"
            return await self.mutate(
                "add", choices[index - 1]["dish_id"], previous_servings
            )
        if not configured():
            return "AI chat is offline. Browse dishes or edit your cart here. Profile and request limits still apply."
        return await self.reason(msg, previous_servings)

    async def recent(self, action):
        order = await self.call("recent_order")
        self.s["order"] = order
        if action == "track":
            return "Latest order · " + order["status"].replace("_", " ").lower()
        self.s["candidates"] = []
        if order["status"] == "CANCELLED":
            return "Your last order was cancelled. What would you like instead?"
        cart = self.s["cart"]
        remaining = cart["budget_paise"] - cart["total_paise"]
        kitchen = order["items"][0]["restaurant_id"]
        if cart["items"] and cart["items"][0]["restaurant_id"] != kitchen:
            return "Your last order was from another kitchen. I kept your cart."
        if remaining <= 0:
            return "Your current cart has no budget left for another dish."
        # Match stable IDs, in snapshot order. Never replay old prices or quantities.
        limits = self.s.get("limits", {}).copy()
        limits["max_price"] = min(
            limits.get("max_price", remaining / 100), remaining / 100
        )
        menu = await self.call("get_menu", restaurant_id=kitchen, **limits)
        live = {row["dish_id"]: row for row in menu["items"]}
        choices = [live[x["dish_id"]] for x in order["items"] if x["dish_id"] in live]
        self.s["candidates"] = choices
        if not choices:
            return "No dishes from your last order match your current filters."
        if len(choices) == 1:
            return "From your last order. Add it again?"
        return "From your last order. Which dish would you like again?"

    def edit_revision(self, displayed: int | None) -> int:
        # A newly refreshed cart cannot grant consent for an older UI action.
        return self.s["cart"]["revision"] if displayed is None else displayed

    async def mutate(self, action, key, q, displayed=None):
        if action == "add":
            return await self.edit(
                "add_to_cart", dish_id=key, quantity=q, **self.s.get("limits", {})
            )
        if action == "remove":
            return await self.edit(
                "remove_from_cart",
                dish_id=key,
                expected_revision=self.edit_revision(displayed),
            )
        return await self.edit(
            "update_cart_item",
            dish_id=key,
            quantity=q,
            expected_revision=self.edit_revision(displayed),
        )

    async def alternatives(self, params, spice, count):
        """Keep substitutes separate from matches. Never add or replace here."""
        budget = self.s["cart"]["budget_paise"] - self.s["cart"]["total_paise"]
        cap = budget / 100
        if self.s.get("hindi"):
            suffix = f" {count} हिस्सों के लिए" if count > 1 else ""
            prefix = f"इन फ़िल्टर और ₹{cap:,.2f} के बचे बजट में{suffix} कोई मेल नहीं मिला। "
            ask = "कौन सा दूसरा व्यंजन ढूँढूँ?"
            offer = "क्या आप इन विकल्पों में से कोई दूसरा व्यंजन चुनना चाहेंगे?"
        else:
            suffix = f" for {count} servings" if count > 1 else ""
            prefix = f"No eligible matches{suffix} with your current filters and ₹{cap:,.2f} remaining. "
            ask = "Which other dish should I look for?"
            offer = "Would you like to choose a different dish from these alternatives?"
        if not (params.get("query") or params.get("cuisine")) or count > 20:
            return prefix + ask
        alt_params = {"max_price": params.get("max_price")}
        cart = self.s["cart"]["items"]
        if cart:
            alt_params["restaurant_id"] = cart[0]["restaurant_id"]
        rows = await self.search(alt_params, spice)
        self.s["candidates"] = []
        words = set(normalize(params.get("query", "")).split())
        rows = [x for x in rows if count * x["price_paise"] <= budget]
        rows.sort(
            key=lambda x: (
                -len(words.intersection(normalize(x["name"]).split())),
                x["price_paise"],
                x["eta_minutes"],
            )
        )
        if not rows:
            return prefix + ask
        self.s.update(alternatives=diverse_options(rows), servings=count)
        return prefix + offer

    async def reason(self, msg, previous_servings=1):
        cart = self.s["cart"]["items"]
        buy = bool(
            re.search(r"\b(add|order|buy|get me|cart mein|mangao|laga do)\b", msg)
        )
        if re.search(r"\b(no order|do not|don't|never|cancel|nahi karo)\b", msg):
            return "I won’t change your cart. Use the order controls for cancellation."
        if re.fullmatch(r"(?:please )?preview (?:my |the )?(?:order|cart)[.!?]*", msg):
            return await self.preview() if cart else "Your cart is empty."
        if uncertain_count(msg):
            return "How many servings would you like (1–20)?"
        ordinal = position(msg)
        serving = amount(msg)
        if serving is not None and not 1 <= serving <= 20:
            return "How many servings would you like (1–20)?"
        doubling = re.fullmatch(
            r"(?:(?:can|could|would) you )?(?:please )?double (?:it|that|the quantity)(?: please)?[.!?]*",
            msg,
        )
        editing = bool(
            re.search(r"\b(make|change|quantity|double|kar do|update)\b", msg)
        )
        if (
            editing
            and len(cart) > 1
            and not any(x["name"].casefold() in msg for x in cart)
        ):
            return (
                "Kaunsi cart item?"
                if self.s.get("hinglish")
                else "Which cart item do you mean?"
            )
        if (
            cart
            and editing
            and serving is None
            and "double" not in msg
            and not re.search(r"\b(swap|replace|instead|milder)\b", msg)
        ):
            return "How many servings would you like (1–20)?"
        # A proposal is needed once. A second pass can resolve a grounded name after discovery.
        candidates = self.s.get("candidates", [])
        context = dict(
            cart=simple(cart),
            candidates=simple(candidates[:3]),
            previous=[
                x.get("action", x["user"])[:80] for x in self.s.get("history", [])[-1:]
            ],
            step=1,
        )
        await self.emit({"type": "planning"})
        plan = await self.planner.propose(msg, context)
        await self.restrict(
            dict(
                diet=plan.diet,
                allergens_to_exclude=plan.exclude or None,
                max_price=plan.max_price,
                max_eta_minutes=plan.max_eta_minutes,
            )
        )
        if re.fullmatch(
            r"(?:(?:find|show|get|order|suggest)(?: me)? )?(?:something|anything|kuch)(?: nice| good| tasty)?[.!?]*",
            msg,
        ):
            return "What kind of food are you in the mood for?"
        if re.search(r"\b(review|preview|show) (?:my |the )?cart\b", msg):
            return await self.preview() if cart else "Your cart is empty."
        scope = read_scope(msg)
        for step in range(2):
            candidates = self.s.get("candidates", [])
            action = plan.action
            if ordinal is not None and buy and not 1 <= ordinal <= len(candidates):
                return "Which displayed dish would you like to add?"
            if editing and not cart and serving:
                return "Which dish should I add to start your cart?"

            # Explicit edit verbs and ordinal references take precedence over a planner guessing search.
            if editing and cart and (serving is not None or doubling):
                action = "change"
            elif (
                buy
                and candidates
                and (
                    ordinal
                    or step
                    or any(x["name"].casefold() in msg for x in candidates)
                )
            ):
                action = "add"
            elif scope == "usual":
                action = "usual"
            elif scope and not (buy or editing or ordinal):
                action = scope
            elif re.search(r"\b(where|track|status)\b", msg) and "order" in msg:
                action = "track"
            elif re.search(r"\b(swap|replace|badal)\b", msg) and cart:
                action = "swap"
            if action in ("track", "usual"):
                return await self.recent(action)
            if action == "preview" and cart and not buy:
                return await self.preview()
            if action in ("change", "swap", "remove"):
                if not cart:
                    return "Which dish should I find?"
                matches = [
                    x
                    for x in cart
                    if any(word in msg.split() for word in x["name"].casefold().split())
                ]
                if len(cart) > 1 and len(matches) != 1:
                    return (
                        "Kaunsi cart item?"
                        if self.s.get("hinglish")
                        else "Which cart item do you mean?"
                    )
                line = cart[0] if len(cart) == 1 else matches[0]
                if action == "swap" and re.search(
                    r"\b(swap|replace|instead|badal|milder|less spicy)\b", msg
                ):
                    ceiling = (
                        line["spice_level"] - 1
                        if re.search("mild|less spicy|kam teekh", msg)
                        else 5
                    )
                    if ceiling < 0:
                        return "This dish is already at the lowest spice level."
                    target = re.split(r"\b(?:for|with|to)\b", msg, maxsplit=1)
                    query = ""
                    if len(target) == 2:
                        target_words = re.sub(
                            r"\b(milder|less spicy|less hot|another|different|instead)\b",
                            "",
                            target[1],
                        )
                        query = grounded_query(
                            target_words, "", self.s.get("limits", {})
                        )
                    if not query and ceiling == 5:
                        return "What would you like instead?"
                    rows = await self.search({"max_spice": ceiling, "query": query})
                    choices = [
                        x
                        for x in rows
                        if x["dish_id"] != line["dish_id"]
                        and (
                            len(cart) == 1
                            or x["restaurant_id"] == line["restaurant_id"]
                        )
                    ]
                    remaining = (
                        self.s["cart"]["budget_paise"]
                        - self.s["cart"]["total_paise"]
                        + line["quantity"] * line["price_paise"]
                    )
                    choices = [
                        x
                        for x in choices
                        if x["price_paise"] * line["quantity"] <= remaining
                    ]
                    if not choices:
                        return "No eligible swap. I kept your original dish. What else would you like?"
                    return await self.edit(
                        "replace_cart_item",
                        dish_id=line["dish_id"],
                        new_dish_id=choices[0]["dish_id"],
                        expected_revision=self.s["cart"]["revision"],
                    )
                if action == "change" and editing:
                    if doubling:
                        serving = 2 * line["quantity"]
                    if not serving or serving > 20:
                        return "How many servings would you like (1–20)?"
                    return await self.mutate("update", line["dish_id"], serving)
                if action == "remove" and re.search(r"\b(remove|delete|hatao)\b", msg):
                    return await self.mutate("remove", line["dish_id"], 1)
                return "What change should I make?"
            if action == "add" and buy and candidates:
                named = [x for x in candidates if x["name"].casefold() in msg]
                if len(named) == 1:
                    chosen = named[0]
                elif ordinal and ordinal <= len(candidates):
                    chosen = candidates[ordinal - 1]
                elif len(candidates) == 1 and set(
                    candidates[0]["name"].casefold().split()
                ).intersection(msg.split()):
                    chosen = candidates[0]
                else:
                    return "Which dish would you like to add?"
                return await self.mutate(
                    "add",
                    chosen["dish_id"],
                    serving
                    if serving is not None
                    else previous_servings
                    if not step
                    else 1,
                )
            if action == "clarify":
                return "Which dish do you mean?"
            if step or (action == "show" and candidates):
                return "Choose a dish below to add it."
            limits = self.s.get("limits", {})
            if ordinal and buy and not candidates:
                return "Which dish do you mean? Search first to pick by number."
            cuisine = plan.cuisine if plan.cuisine.casefold() in msg else ""
            category = re.search(
                r"\b(chinese|south indian|north indian|street food|healthy|seafood|desserts?|mithai|sweets)\b",
                msg,
            )
            if category:
                cuisine = category[1]
            query = grounded_query(
                msg.replace(cuisine.casefold(), " ") if cuisine else msg,
                plan.query,
                limits,
            )
            if cuisine in ("dessert", "mithai", "sweets"):
                cuisine = "Desserts"
            # A restaurant number is part of the name, never a quantity or a dish index.
            venue = re.search(r"\bfrom ([a-z ]{2,48} \d+)\b", msg)
            if venue:
                query = venue[1]
            spice = plan.spice
            if (
                re.search(r"\b(spicy|teekha|tikha)\b", msg)
                and "max_spice" not in limits
            ):
                spice = "spicy"
            params = dict(query=query, cuisine=cuisine)
            if not buy and not venue and scope == "search" and not cuisine:
                menu = _CITY_MENU.fullmatch(parse_request(msg).subject)
                if menu:
                    params.update(
                        city=menu[1].title(), query=grounded_query(menu[2], "", limits)
                    )
            count = serving or 1
            remaining = self.s["cart"]["budget_paise"] - self.s["cart"]["total_paise"]
            if remaining < count:
                return "These servings exceed your remaining budget."
            if count > 1 or cart:
                params["max_price"] = (remaining // count) / 100
            rows = await self.search(params, spice)
            if not rows:
                if venue:
                    return "No eligible matches at that kitchen. Which other restaurant should I check?"
                return await self.alternatives(params, spice, count)
            if not buy and re.search(
                r"\b(?:cheap(?:est)?|inexpensive|economical|low[ -]cost)\b", msg
            ):
                # Only rank eligible results returned by this lookup.
                rows.sort(key=lambda item: item["price_paise"])
                self.s["candidates"] = rows[:12]
            self.s["servings"] = count
            if not buy:
                self.s["discovery"] = dict(
                    params={k: v for k, v in params.items() if k != "max_price"},
                    spice=spice,
                )
                if self.s.get("hindi"):
                    return "ये व्यंजन आपकी पसंद से मेल खाते हैं।"
                if self.s.get("hinglish"):
                    return "Ye options aapke filters se match karte hain."
                return "Here are dishes that match your request."
        return "Which option do you prefer?"

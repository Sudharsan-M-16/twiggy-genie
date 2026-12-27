"""Each call runs in one transaction, serialized on the authenticated user."""

import json
import secrets
from datetime import UTC, datetime, timedelta
from hashlib import sha256

from sqlalchemy import delete, insert, select, update
from sqlalchemy.engine import Connection

from . import db as d
from .contracts import TOOLS, Event, Line, Result
from .policy import KINDS, allergens, city, conflict, paise
from .retrieval import normalize, relevance


def digest(value: str) -> str:
    return sha256(value.encode()).hexdigest()


def now():
    return datetime.now(UTC)


class Refusal(Exception):
    pass


def tighten(old: dict, args: dict) -> dict:
    limits = old.copy()
    for key in ("max_eta_minutes", "max_spice"):
        if args.get(key) is not None:
            limits[key] = min(limits.get(key, args[key]), args[key])
    if args.get("max_price") is not None:
        limits["cap"] = min(limits.get("cap", 100000000), paise(args["max_price"]))
    limits["excluded"] = sorted(
        set(old.get("excluded", []))
        | set(allergens(args.get("allergens_to_exclude", [])))
    )
    allowed = set(old.get("allowed", KINDS["nonveg"]))
    if args.get("veg"):
        allowed &= KINDS["veg"]
    if args.get("diet"):
        allowed &= KINDS[args["diet"]]
    limits["allowed"] = sorted(allowed)
    return limits


def catalogue(conn: Connection, ids=None, location=None):
    r, b = d.restaurants.c, d.dishes.c
    stmt = select(
        d.dishes,
        r.name.label("restaurant"),
        r.cuisine,
        r.lat,
        r.lon,
        r.is_open,
        r.rating,
        r.city,
        r.source.label("restaurant_source"),
    ).join(d.restaurants)
    if ids is not None:
        stmt = stmt.where(b.id.in_(ids)).order_by(b.id).with_for_update(read=True)
    if location:
        stmt = stmt.where(r.city == location, r.is_open, b.available)
    return conn.execute(stmt).mappings()


def describe(row, q):
    from .policy import travel

    return Line(
        dish_id=row.id,
        restaurant_id=row.restaurant_id,
        restaurant=row.restaurant,
        name=row.name,
        cuisine=row.cuisine,
        city=row.city,
        rating=row.rating,
        kind=row.kind,
        allergens=row.allergens,
        price_paise=row.price,
        quantity=q,
        prep_minutes=row.prep,
        eta_minutes=row.prep + travel(row.city, row.lat, row.lon),
        spice_level=row.spice,
        available=row.available and row.is_open,
    )


def check(row, line, p, limits):
    if row.city != p.city:
        return "NOT_FOUND"
    if not row.is_open:
        return "RESTAURANT_CLOSED"
    if not row.available:
        return "ITEM_UNAVAILABLE"
    error = conflict(row.kind, row.allergens, p.diet, p.allergens + limits["excluded"])
    if error:
        return error
    if row.kind not in limits["allowed"]:
        return "DIET_CONFLICT"
    if line.eta_minutes > limits.get(
        "max_eta_minutes", float("inf")
    ) or row.spice > limits.get("max_spice", 5):
        return "CONSTRAINT_CONFLICT"
    return None


def discover(conn, p, a):
    limits = tighten({}, a)
    if a["city"] and city(a["city"]) != p.city:
        raise Refusal("CITY_CONFLICT")
    found = []
    category = normalize(a["cuisine"] or "")
    for row in catalogue(conn, location=p.city):
        if a.get("restaurant_id") and row.restaurant_id != a["restaurant_id"]:
            continue
        if (
            category
            and ("desserts" if category == "dessert" else category)
            != row.cuisine.casefold()
        ):
            continue
        score = 0
        if a["query"]:
            score = relevance(a["query"], row.name, row.restaurant)
            if not score:
                continue
        if row.rating < a["min_rating"] or row.price > min(
            p.budget_paise, limits.get("cap", p.budget_paise)
        ):
            continue
        if a["spice_level"] is not None and a["spice_level"] != row.spice:
            continue
        line = describe(row, 1)
        if not check(row, line, p, limits):
            found.append((score, line))
    found.sort(
        key=lambda pair: (
            -pair[0],
            -pair[1].rating,
            pair[1].eta_minutes,
            pair[1].price_paise,
            pair[1].dish_id,
        )
    )
    end = a["offset"] + a["limit"]
    page = [line for _, line in found[a["offset"] : end]]
    return Result(
        items=page,
        next_offset=end if end < len(found) else None,
        message=None
        if page
        else "No eligible matches on this page for this profile and filters.",
    )


def summary(conn, p, quantities, limits, revision):
    rows = list(catalogue(conn, quantities.keys()))
    if len(rows) != len(quantities):
        raise Refusal("NOT_FOUND")
    lines = [describe(row, quantities[row.id]) for row in rows]
    cap = min(p.budget_paise, limits.get("cap", p.budget_paise))
    total = sum(x.price_paise * x.quantity for x in lines)
    error = None
    for row, line in zip(rows, lines, strict=True):
        error = error or check(row, line, p, limits)
    if len({x.restaurant_id for x in lines}) > 1:
        error = error or "CART_CONFLICT"
    # A combined cart freezes guest quantities and prices. Every participant's
    # restrictions apply to every line. A changed profile requires regrouping.
    members = limits.get("members", {})
    if members and lines:
        profiles = conn.execute(
            select(d.profiles.c.user_id, d.profiles.c.revision)
            .where(d.profiles.c.user_id.in_(members.keys()))
            .with_for_update(read=True, nowait=True)
        )
        revisions = {k: v for k, v in profiles}
        prices = {x.dish_id: x.price_paise for x in lines}
        for uid, member in members.items():
            if revisions.get(uid) != member["revision"] or any(
                prices.get(k) != v for k, v in member["prices"].items()
            ):
                error = error or "GROUP_CHANGED"
    if total > cap:
        error = error or "BUDGET_EXCEEDED"
    result = Result(
        ok=not error,
        error=error,
        items=lines,
        total_paise=total,
        eta_minutes=max((x.eta_minutes for x in lines), default=0),
        revision=revision,
        budget_paise=cap,
    )
    binding = [
        p.revision,
        limits,
        result.model_dump(),
        [(x.source, x.restaurant_source) for x in rows],
    ]
    return result, digest(json.dumps(binding, sort_keys=True))


def save(conn, uid, quantities, limits):
    conn.execute(
        update(d.carts)
        .where(d.carts.c.user_id == uid)
        .values(revision=d.carts.c.revision + 1, limits=limits if quantities else {})
    )
    conn.execute(delete(d.items).where(d.items.c.user_id == uid))
    if quantities:
        conn.execute(
            insert(d.items),
            [dict(user_id=uid, dish_id=k, quantity=v) for k, v in quantities.items()],
        )


def edit(name, a, quantities):
    key = a.get("dish_id")
    if name == "clear_cart":
        quantities.clear()
    elif name == "add_to_cart":
        quantities[key] = quantities.get(key, 0) + a["quantity"]
    elif key not in quantities:
        raise Refusal("NOT_FOUND")
    elif name == "update_cart_item":
        quantities[key] = a["quantity"]
    elif name == "remove_from_cart":
        del quantities[key]
    elif name == "replace_cart_item":
        target = a["new_dish_id"]
        quantities[target] = quantities.pop(key) + quantities.get(target, 0)
    else:
        raise Refusal("INVALID_INPUT")
    if len(quantities) > 30 or any(q > 20 for q in quantities.values()):
        raise Refusal("INVALID_INPUT")


STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]


def track(conn, uid, oid, cancel=False):
    order = conn.execute(
        select(d.orders)
        .where(d.orders.c.user_id == uid, d.orders.c.id == oid)
        .with_for_update()
    ).one_or_none()
    if not order:
        raise Refusal("NOT_FOUND")
    timeline = [
        Event(status=e.status, at=e.at)
        for e in conn.execute(
            select(d.events).where(d.events.c.order_id == oid).order_by(d.events.c.at)
        )
    ]
    instant = now()

    def record(status, at):
        timeline.append(Event(status=status, at=at))
        conn.execute(insert(d.events).values(order_id=oid, status=status, at=at))

    if not timeline or timeline[-1].status != "CANCELLED":
        for i, status in enumerate(STAGES):
            due = order.created + timedelta(minutes=order.eta * i / 4)
            if i >= len(timeline) and due <= instant:
                record(status, due)
    if cancel:
        if timeline[-1].status not in STAGES[:3]:
            raise Refusal("INVALID_ORDER_STATE")
        record("CANCELLED", instant)
    lines = conn.scalars(
        select(d.order_items.c.snapshot).where(d.order_items.c.order_id == oid)
    )
    return Result(
        order_id=oid,
        items=[Line.model_validate(x) for x in lines],
        status=timeline[-1].status,
        timeline=timeline,
        total_paise=order.total_paise,
        eta_minutes=order.eta,
    )


def execute(conn: Connection, uid: str, name: str, args: dict) -> Result:
    a = TOOLS[name][0].model_validate(args).model_dump()
    p = conn.execute(
        select(d.profiles).where(d.profiles.c.user_id == uid).with_for_update()
    ).one()
    if name == "recent_order":
        oid = conn.scalar(
            select(d.orders.c.id)
            .where(d.orders.c.user_id == uid)
            .order_by(d.orders.c.created.desc())
            .limit(1)
        )
        if not oid:
            raise Refusal("NOT_FOUND")
        return track(conn, uid, oid)
    if name in ("track_order", "cancel_order"):
        return track(conn, uid, a["order_id"], name == "cancel_order")
    if name in ("search_restaurants", "get_menu"):
        return discover(conn, p, a)
    cart = conn.execute(select(d.carts).where(d.carts.c.user_id == uid)).one()
    quantities = {
        k: v
        for k, v in conn.execute(
            select(d.items.c.dish_id, d.items.c.quantity).where(
                d.items.c.user_id == uid
            )
        ).all()
    }
    # Compare after the same owner lock as cart writes, never in a separate read.
    if a.get("expected_revision") not in (None, cart.revision):
        raise Refusal("CART_CONFLICT")
    # Serialize the check and insertion under the same profile lock as the edit.
    # A replay observes the *current* cart, even after checkout or a policy edit.
    if name == "add_to_cart" and (key := a.pop("request_id")):
        request_key = digest(key)
        payload = digest(
            json.dumps(
                a,
                default=str,
                sort_keys=True,
            )
        )
        previous = conn.scalar(
            select(d.cart_requests.c.payload_hash).where(
                d.cart_requests.c.user_id == uid,
                d.cart_requests.c.key_hash == request_key,
            )
        )
        if previous is not None:
            if previous != payload:
                raise Refusal("REQUEST_CONFLICT")
            return summary(
                conn, p, quantities, tighten(cart.limits, {}), cart.revision
            )[0]
        # Refusals roll back the reservation together with the cart change.
        conn.execute(
            insert(d.cart_requests).values(
                user_id=uid, key_hash=request_key, payload_hash=payload
            )
        )
    limits = tighten(cart.limits, a)
    if name == "restrict_cart":
        conn.execute(
            update(d.carts)
            .where(d.carts.c.user_id == uid)
            .values(limits=limits, revision=cart.revision + 1)
        )
        return summary(conn, p, quantities, limits, cart.revision + 1)[0]
    if name not in ("view_cart", "preview_order", "approve_high_value", "place_order"):
        if limits.get("members") and name != "clear_cart":
            raise Refusal("GROUP_LOCKED")
        edit(name, a, quantities)
        # save() discards temporary restrictions on an empty cart. The
        # immediate tool result must match a fresh read of that same revision.
        if not quantities:
            limits = tighten({}, {})
        result, _ = summary(conn, p, quantities, limits, cart.revision + 1)
        if not result.ok:
            raise Refusal(result.error)
        save(conn, uid, quantities, limits)
        return result
    result, fingerprint = summary(conn, p, quantities, limits, cart.revision)
    if name == "view_cart":
        return result
    instant = now()
    high = (result.total_paise or 0) > 200000
    if name == "preview_order":
        if not quantities:
            raise Refusal("CART_EMPTY")
        if result.error:
            raise Refusal(result.error)
        code = secrets.token_urlsafe(32)
        expiry = instant + timedelta(minutes=5)
        conn.execute(
            insert(d.confirmations).values(
                user_id=uid,
                id=digest(code),
                expires=expiry,
                fingerprint=fingerprint,
                used=False,
                approved=False,
            )
        )
        return result.model_copy(
            update=dict(confirmation_id=code, expires_at=expiry, approval_required=high)
        )
    table = d.confirmations
    match = (table.c.id == digest(a["confirmation_id"])) & (table.c.user_id == uid)
    confirmation = conn.execute(
        select(table).where(match).with_for_update()
    ).one_or_none()
    if not confirmation or confirmation.used:
        raise Refusal("CONFIRMATION_REQUIRED")
    if confirmation.expires <= instant:
        raise Refusal("CONFIRMATION_EXPIRED")
    if result.error:
        raise Refusal(result.error)
    if confirmation.fingerprint != fingerprint or not quantities:
        raise Refusal("CART_CHANGED")
    if name == "approve_high_value":
        if not high or a["total_paise"] != result.total_paise:
            raise Refusal("INVALID_INPUT")
        conn.execute(update(table).where(match).values(approved=True))
        return result
    if high and not confirmation.approved:
        raise Refusal("APPROVAL_REQUIRED")
    conn.execute(update(table).where(match).values(used=True))
    oid = secrets.token_urlsafe(18)
    conn.execute(
        insert(d.orders).values(
            id=oid,
            user_id=uid,
            confirmation=confirmation.id,
            created=instant,
            total_paise=result.total_paise,
            eta=result.eta_minutes,
            city=p.city,
            address=p.address,
        )
    )
    conn.execute(
        insert(d.order_items),
        [
            dict(order_id=oid, dish_id=line.dish_id, snapshot=line.model_dump())
            for line in result.items
        ],
    )
    save(conn, uid, {}, {})
    return track(conn, uid, oid)

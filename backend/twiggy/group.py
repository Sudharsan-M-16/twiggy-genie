"""Guests send a copy. Only the authenticated host can merge into their cart."""

import secrets
from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, Request
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from . import db as d
from .auth import engine
from .commerce import Refusal, digest, execute, now, save, summary, tighten
from .policy import Input, Label

router = APIRouter(prefix="/api")


class Group(Input):
    action: Literal["create", "contribute", "combine", "revoke", "status", "withdraw"]
    invite: Label | None = None


def manage(conn, uid, cmd):
    t = d.invitations
    guest = cmd.action in ("contribute", "withdraw")
    profile = conn.execute(
        select(d.profiles).where(d.profiles.c.user_id == uid).with_for_update()
    ).one()
    own = t.c.user_id == uid
    if cmd.action == "create":
        code = secrets.token_urlsafe(32)
        values = dict(
            digest=digest(code), proposals={}, expires=now() + timedelta(minutes=30)
        )
        conn.execute(
            insert(t)
            .values(user_id=uid, **values)
            .on_conflict_do_update(index_elements=["user_id"], set_=values)
        )
        return dict(invite=code, expires=values["expires"])
    if cmd.action == "revoke":
        conn.execute(delete(t).where(own))
        return {}
    match = (t.c.digest == digest(cmd.invite or "")) if guest else own
    row = conn.execute(
        select(t).where(match, t.c.expires > now()).with_for_update()
    ).one_or_none()
    if not row:
        if cmd.action == "status":
            return dict(active=False, contributions=[])
        raise Refusal("NOT_FOUND")
    proposals = row.proposals.copy()
    if cmd.action == "status":
        return dict(
            active=True,
            expires=row.expires,
            contributions=[dict(items=p["items"]) for p in proposals.values()],
        )
    if guest and row.user_id == uid:
        raise Refusal("INVALID_INPUT")
    cart = conn.execute(select(d.carts).where(d.carts.c.user_id == uid)).one()
    if cmd.action == "withdraw":
        proposals.pop(uid, None)
        conn.execute(update(t).where(match).values(proposals=proposals))
        return {}
    if cart.limits.get("members"):
        raise Refusal("GROUP_LOCKED")
    current = execute(conn, uid, "view_cart", {})
    if current.error:
        raise Refusal(current.error)
    if guest:
        host_city = conn.scalar(
            select(d.profiles.c.city).where(d.profiles.c.user_id == row.user_id)
        )
        if profile.city != host_city:
            raise Refusal("CITY_CONFLICT")
        if not current.items:
            raise Refusal("CART_EMPTY")
        proposals[uid] = dict(
            revision=profile.revision,
            limits=cart.limits,
            items=[x.model_dump() for x in current.items],
        )
        if len(proposals) > 8:
            raise Refusal("GROUP_FULL")
        conn.execute(update(t).where(match).values(proposals=proposals))
        return {}
    if not proposals:
        raise Refusal("CART_EMPTY")
    amounts = {x.dish_id: x.quantity for x in current.items}
    limits = tighten(cart.limits, {})
    limits["members"] = {}
    for person, proposal in proposals.items():
        member = conn.execute(
            select(d.profiles)
            .where(d.profiles.c.user_id == person)
            .with_for_update(read=True, nowait=True)
        ).one()
        if member.revision != proposal["revision"] or member.city != profile.city:
            raise Refusal("GROUP_CHANGED")
        restrictions = proposal["limits"]
        limits = tighten(
            limits,
            dict(
                diet=member.diet,
                allergens_to_exclude=member.allergens
                + restrictions.get("excluded", []),
                max_eta_minutes=restrictions.get("max_eta_minutes"),
                max_spice=restrictions.get("max_spice"),
            ),
        )
        limits["allowed"] = sorted(
            set(limits["allowed"]).intersection(
                restrictions.get("allowed", limits["allowed"])
            )
        )
        prices = {}
        for x in proposal["items"]:
            key = x["dish_id"]
            prices[key] = x["price_paise"]
            amounts[key] = amounts.get(key, 0) + x["quantity"]
        limits["members"][person] = dict(revision=member.revision, prices=prices)
    if len(amounts) > 30 or max(amounts.values()) > 20:
        raise Refusal("INVALID_INPUT")
    combined, _ = summary(conn, profile, amounts, limits, cart.revision + 1)
    if combined.error:
        raise Refusal(combined.error)
    save(conn, uid, amounts, limits)
    conn.execute(delete(t).where(own))
    return {"cart": combined.model_dump()}


@router.post("/group")
def group(request: Request, cmd: Group):
    try:
        with engine.begin() as conn:
            return {"ok": True, **manage(conn, request.state.uid, cmd)}
    except Refusal as error:
        return {"ok": False, "error": str(error)}
    except SQLAlchemyError:
        return {"ok": False, "error": "TRY_AGAIN"}

"""Optional MCP delegation. Only a signed-in owner can release a purchase."""

import secrets
from datetime import timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import Field, model_validator
from sqlalchemy import func, insert, select, update

from . import db as d
from .auth import engine
from .commerce import Refusal, digest, execute, now
from .db import assistants as grants
from .origin import origin
from .policy import Input, Label, Money, paise

router = APIRouter(prefix="/api/assistant")
link = origin + "/#assistant"
resource_uri = origin + "/mcp"

# The fixed dining grant never inherits a newly registered commerce tool.
# Cancellation stays with the owner. Checkout has additional controls below.
DINING_TOOLS = frozenset(
    {
        "search_restaurants",
        "get_menu",
        "view_cart",
        "recent_order",
        "track_order",
        "add_to_cart",
        "restrict_cart",
        "update_cart_item",
        "remove_from_cart",
        "replace_cart_item",
        "clear_cart",
        "preview_order",
        "approve_high_value",
        "place_order",
    }
)


class Spending(Input):
    per_order: Money
    per_day: Money


Clock = Annotated[str, Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")]


class Limits(Spending):
    rolling: bool = Field(False, strict=True)
    start: Clock | None = None
    end: Clock | None = None

    @model_validator(mode="after")
    def paired(self):
        if (self.start is None) != (self.end is None) or (
            self.start and self.start == self.end
        ):
            raise ValueError("Select two different times or leave both unset")
        return self


class Reduction(Spending):
    grant_id: Label


class Decline(Input):
    review_id: Label
    stage: Literal["confirm", "extra", "approved"]
    total_paise: int = Field(gt=0, strict=True)


class Approval(Input):
    review_id: Label
    stage: Literal["confirm", "extra"]
    total_paise: int = Field(gt=0, strict=True)


IST_OFFSET = timedelta(hours=5, minutes=30)


def local_day(instant):
    return (instant + IST_OFFSET).date()


def in_hours(start, end, instant):
    """UTC instant, minute precision in IST, start inclusive and end exclusive."""
    if start is None:
        return end is None
    minute = (instant + IST_OFFSET).strftime("%H:%M")
    if start < end:
        return start <= minute < end
    return minute >= start or minute < end


def rolling_total(conn, uid, instant):
    # Account-wide attribution survives revocation, cancellation and client
    # rotation. All writers hold the same profile row lock as the caller.
    orders = d.orders.c
    return conn.scalar(
        select(func.coalesce(func.sum(orders.total_paise), 0))
        .join_from(
            d.orders, d.assistant_orders, d.assistant_orders.c.order_id == orders.id
        )
        .where(orders.user_id == uid, orders.created > instant - timedelta(hours=24))
    )


def spent(row, instant):
    return row.spent if row.day == local_day(instant) else 0


def lookup(secret):
    with engine.connect() as conn:
        row = conn.execute(
            select(grants).where(grants.c.secret == secret)
        ).one_or_none()
        return row.user_id if row and active(row) else None


def lock(conn, uid):
    # Same lock order as commerce, including rotation and simultaneous approvals.
    version = conn.scalar(
        select(d.profiles.c.revision)
        .where(d.profiles.c.user_id == uid)
        .with_for_update()
    )
    row = conn.execute(select(grants).where(grants.c.user_id == uid)).one_or_none()
    return version, row


def owner_lock(conn, request: Request):
    # Middleware may have admitted this request before logout or expiry. Recheck
    # after waiting for commerce, and serialize the decision with token deletion.
    uid = request.state.uid
    state = lock(conn, uid)
    token_id = digest(request.headers["authorization"].partition(" ")[2])
    expiry = conn.scalar(
        select(d.tokens.c.expires)
        .where(d.tokens.c.user_id == uid, d.tokens.c.id == token_id)
        .with_for_update(read=True)
    )
    if not expiry or expiry <= now():
        raise HTTPException(
            401, "AUTH_REQUIRED", headers={"WWW-Authenticate": "Bearer"}
        )
    return state


def active(row):
    if not row or not row.secret or row.expires <= now():
        return False
    # Only manual grants have neither OAuth field. A missing audience cannot
    # turn an OAuth bearer into a manual one, including after middleware.
    if row.oauth_client is None:
        return row.oauth_resource is None
    return row.oauth_resource == resource_uri


def change(conn, uid, **fields):
    conn.execute(update(grants).where(grants.c.user_id == uid).values(**fields))


def connect(
    request: Request,
    limits,
    *,
    token=None,
    code=None,
    client=None,
    challenge=None,
    resource=None,
):
    # Connection rotation never resets today’s spend. An authorization code
    # is a pending grant and cannot act until its bound client redeems it.
    uid = request.state.uid
    with engine.begin() as conn:
        _, row = owner_lock(conn, request)
        if not uid.startswith("google:") and not conn.scalar(
            select(d.users.c.email).where(d.users.c.id == uid)
        ):
            raise HTTPException(403, "SIGN_IN_REQUIRED")
        values = dict(
            secret=digest(token) if token else None,
            oauth_code=digest(code) if code else None,
            oauth_client=client,
            oauth_resource=resource,
            challenge=challenge,
            expires=now() + (timedelta(minutes=2) if code else timedelta(hours=24)),
            per_order=paise(limits.per_order),
            per_day=paise(limits.per_day),
            rolling=limits.rolling,
            start_at=limits.start,
            end_at=limits.end,
            review=None,
        )
        if row:
            change(conn, uid, **values)
        else:
            conn.execute(
                insert(grants).values(
                    user_id=uid, day=local_day(now()), spent=0, **values
                )
            )


@router.post("")
def issue(request: Request, body: Limits):
    token = "tg_" + secrets.token_urlsafe(32)
    connect(request, body, token=token)
    return {"token": token}


def disconnect(conn, uid):
    # Caller holds the profile lock. Keep the daily ledger and order receipts.
    change(
        conn,
        uid,
        secret=None,
        review=None,
        oauth_code=None,
        challenge=None,
        oauth_client=None,
        oauth_resource=None,
    )


@router.delete("")
def revoke(request: Request):
    with engine.begin() as conn:
        owner_lock(conn, request)
        disconnect(conn, request.state.uid)
    return {"active": False}


def current(conn, uid, row, version):
    if not active(row) or not (review := row.review) or review["version"] != version:
        return None
    table = d.confirmations.c
    expires = conn.scalar(
        select(table.expires).where(
            table.user_id == uid,
            table.id == review["id"],
            table.used.is_(False),
            table.expires > now(),
        )
    )
    cart = execute(conn, uid, "view_cart", {})
    if (
        not expires
        or not cart.ok
        or cart.revision != review["revision"]
        or cart.total_paise != review["amount"]
    ):
        return None
    return dict(id=review["id"], stage=review["stage"], cart=cart, expires=expires)


@router.get("")
def status(request: Request):
    uid = request.state.uid
    with engine.begin() as conn:
        version, row = owner_lock(conn, request)
        orders = d.orders.c
        source = d.assistant_orders.c
        history = (
            conn.execute(
                select(
                    source.order_id, source.client, orders.created, orders.total_paise
                )
                .join_from(d.orders, d.assistant_orders, source.order_id == orders.id)
                .where(orders.user_id == uid)
                .order_by(orders.created.desc(), orders.id.desc())
                .limit(5)
            )
            .mappings()
            .all()
        )
        if row is None or not active(row):
            return {
                "active": False,
                "orders": history,
                "pending": bool(row and row.oauth_code and row.expires > now()),
            }
        instant = now()
        return dict(
            active=True,
            grant_id=grant_id(row),
            orders=history,
            client=row.oauth_client,
            expires=row.expires,
            per_order=row.per_order,
            per_day=row.per_day,
            spent_paise=spent(row, instant),
            rolling=row.rolling,
            rolling_spent_paise=rolling_total(conn, uid, instant)
            if row.rolling
            else None,
            start=row.start_at,
            end=row.end_at,
            in_hours=in_hours(row.start_at, row.end_at, instant),
            review=current(conn, uid, row, version),
        )


def grant_id(row):
    # Public, non-authorizing identifier rotates with the credential.
    return digest("connection:" + row.secret)


@router.post("/limits")
def lower_limits(request: Request, body: Reduction):
    order, day = paise(body.per_order), paise(body.per_day)
    with engine.begin() as conn:
        _, row = owner_lock(conn, request)
        if not active(row) or grant_id(row) != body.grant_id:
            raise HTTPException(409, "CONNECTION_CHANGED")
        if (
            order > row.per_order
            or day > row.per_day
            or (order, day) == (row.per_order, row.per_day)
        ):
            raise HTTPException(409, "REDUCTION_REQUIRED")
        # Keep expiry and spend, even if the new daily limit is already exhausted.
        change(conn, request.state.uid, per_order=order, per_day=day, review=None)
        return {"per_order": order, "per_day": day}


def locked_review(conn, request, body):
    uid = request.state.uid
    version, row = owner_lock(conn, request)
    review = current(conn, uid, row, version)
    if (
        row is None
        or not review
        or review["id"] != body.review_id
        or review["stage"] != body.stage
        or review["cart"].total_paise != body.total_paise
    ):
        raise HTTPException(409, "REVIEW_CHANGED")
    return row


@router.post("/decline")
def decline(request: Request, body: Decline):
    with engine.begin() as conn:
        locked_review(conn, request, body)
        change(conn, request.state.uid, review=None)
        return {"declined": True}


@router.post("/approve")
def approve(request: Request, body: Approval):
    uid = request.state.uid
    with engine.begin() as conn:
        row = locked_review(conn, request, body)
        try:
            check_limit(conn, row, body.total_paise, now())
        except Refusal as error:
            raise HTTPException(409, str(error)) from None
        extra = body.stage == "confirm" and body.total_paise > 200000
        stage = "extra" if extra else "approved"
        change(conn, uid, review=row.review | dict(stage=stage))
        return {"stage": stage}


def check_limit(conn, row, amount, instant):
    if not in_hours(row.start_at, row.end_at, instant):
        raise Refusal("OUTSIDE_ORDER_HOURS")
    if amount > row.per_order:
        raise Refusal("ORDER_LIMIT")
    if spent(row, instant) + amount > row.per_day:
        raise Refusal("DAILY_LIMIT")
    if row.rolling and rolling_total(conn, row.user_id, instant) + amount > row.per_day:
        raise Refusal("ROLLING_LIMIT")


def delegated(conn, uid, secret, name, args):
    version, row = lock(conn, uid)
    if not active(row) or row.secret != secret:
        raise Refusal("AUTH_REQUIRED")
    if name not in DINING_TOOLS:
        raise Refusal("OWNER_ONLY")
    if name in ("place_order", "approve_high_value"):
        confirmation = args.get("confirmation_id")
        pending = row.review
        if (
            not pending
            or pending["stage"] != "approved"
            or not isinstance(confirmation, str)
            or digest(confirmation) != pending["id"]
        ):
            raise Refusal("OWNER_APPROVAL_REQUIRED")
        check_limit(conn, row, pending["amount"], now())
    # The ordinary fingerprint, expiry, high-value and one-use checks still run.
    result = execute(conn, uid, name, args)
    if name == "preview_order":
        if not result.confirmation_id or result.total_paise is None:
            raise Refusal("CONFIRMATION_REQUIRED")
        check_limit(conn, row, result.total_paise, now())
        change(
            conn,
            uid,
            review=dict(
                id=digest(result.confirmation_id),
                stage="confirm",
                version=version,
                revision=result.revision,
                amount=result.total_paise,
            ),
        )
        result.message = f"Open {link} in the signed-in owner's browser to approve. Keep this preview until approved."
    if name == "place_order":
        if result.total_paise is None or not result.order_id:
            raise Refusal("CONFIRMATION_REQUIRED")
        # A row lock or a slow write can cross midnight or closing time.
        # Bind ledger, grant expiry and authorization to the persisted order.
        # The new order is not attributed yet, so the rolling sum excludes it.
        orders = d.orders.c
        created = conn.execute(
            select(orders.created).where(
                orders.id == result.order_id, orders.user_id == uid
            )
        ).scalar_one()
        if created >= row.expires:
            raise Refusal("AUTH_REQUIRED")
        check_limit(conn, row, result.total_paise, created)
        # Only the locked server grant determines the recorded connection.
        conn.execute(
            insert(d.assistant_orders).values(
                order_id=result.order_id, client=row.oauth_client or "manual"
            )
        )
        change(
            conn,
            uid,
            spent=spent(row, created) + result.total_paise,
            day=local_day(created),
            review=None,
        )
    return result

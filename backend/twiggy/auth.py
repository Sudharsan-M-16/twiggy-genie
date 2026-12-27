import secrets
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import Field
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from . import browser as web
from . import db as d
from .commerce import digest, execute, now
from .planner import configured
from .policy import Account, Input, Profile

router = APIRouter(prefix="/api")
engine = d.database()
hasher = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)
dummy = hasher.hash(secrets.token_urlsafe())


class Login(Input):
    email: str = Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=12, max_length=128)


class Signup(Login):
    profile: Account


def identify(header: str):
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or len(token) != 43:
        return None
    with engine.connect() as conn:
        return conn.scalar(
            select(d.tokens.c.user_id).where(
                d.tokens.c.id == digest(token), d.tokens.c.expires > now()
            )
        )


def issue(conn, uid):
    raw = secrets.token_urlsafe(32)
    conn.execute(
        insert(d.tokens).values(
            id=digest(raw), user_id=uid, expires=now() + timedelta(hours=24)
        )
    )
    return {"token": raw}


def create(profile: Profile, login: Login | None = None, *, discovery: bool = False):
    uid = secrets.token_urlsafe(18)
    password = hasher.hash(login.password) if login else None
    try:
        with engine.begin() as conn:
            conn.execute(
                insert(d.users).values(
                    id=uid,
                    email=login.email.casefold() if login else None,
                    password_hash=password,
                )
            )
            conn.execute(
                insert(d.profiles).values(user_id=uid, revision=1, **profile.stored())
            )
            conn.execute(insert(d.carts).values(user_id=uid, revision=0, limits={}))
            session = issue(conn, uid)
            if discovery:
                # Fresh identity only. Keep the same policy, lock and transaction.
                return dict(
                    **session,
                    cart=execute(conn, uid, "view_cart", {}),
                    menu=execute(conn, uid, "search_restaurants", {"limit": 40}),
                    online=configured(),
                )
            return session
    except IntegrityError:
        raise HTTPException(409, "ACCOUNT_UNAVAILABLE") from None


@router.post("/eval/token")
def evaluation(body: Profile, discovery: bool = False):
    return create(body, discovery=discovery)


@router.post("/signup")
def signup(
    body: Signup,
    request: Request,
    response: Response,
    browser: bool = False,
    remember: bool = False,
):
    if browser:
        web.same_origin(request)
    session = create(body.profile, body)
    assert isinstance(session["token"], str)
    return web.establish(response, session["token"], remember) if browser else session


@router.post("/login")
def start_login(
    body: Login,
    request: Request,
    response: Response,
    browser: bool = False,
    remember: bool = False,
):
    if browser:
        web.same_origin(request)
    session = login(body)
    return web.establish(response, session["token"], remember) if browser else session


@router.post("/session")
def resume(request: Request, response: Response):
    web.same_origin(request)
    token = web.cookie(request)
    if token and identify("Bearer " + token):
        return {"binding": web.binding(token)}
    web.forget(response)
    return {"binding": None}


def login(body: Login):
    with engine.begin() as conn:
        record = conn.execute(
            select(d.users).where(d.users.c.email == body.email.casefold())
        ).one_or_none()
        try:
            hasher.verify(record.password_hash if record else dummy, body.password)
        except VerifyMismatchError:
            raise HTTPException(401, "AUTH_REQUIRED") from None
        if not record:
            raise HTTPException(401, "AUTH_REQUIRED")
        return issue(conn, record.id)


def public(row):
    return dict(
        city=row.city,
        diet=row.diet,
        allergens=row.allergens,
        address=row.address,
        budget=row.budget_paise / 100,
        revision=row.revision,
    )


@router.get("/profile")
def read(request: Request):
    with engine.connect() as conn:
        return public(
            conn.execute(
                select(d.profiles).where(d.profiles.c.user_id == request.state.uid)
            ).one()
        )


@router.put("/profile")
def revise(request: Request, body: Account):
    with engine.begin() as conn:
        stmt = (
            update(d.profiles)
            .where(d.profiles.c.user_id == request.state.uid)
            .values(**body.stored(), revision=d.profiles.c.revision + 1)
            .returning(d.profiles)
        )
        result = public(conn.execute(stmt).one())
        result["cart"] = execute(conn, request.state.uid, "view_cart", {}).model_dump()
        table = d.conversations
        row = conn.execute(
            select(table).where(table.c.user_id == request.state.uid).with_for_update()
        ).one_or_none()
        if row:
            if row.lease and row.lease > now():
                raise HTTPException(409, "TURN_IN_PROGRESS")
            state = {
                k: v
                for k, v in row.state.items()
                if k
                not in ("pending", "stage", "candidates", "alternatives", "servings")
            }
            state["cart"] = result["cart"]
            conn.execute(
                update(table)
                .where(table.c.user_id == request.state.uid)
                .values(state=state, version=row.version + 1)
            )
        return result


@router.post("/logout")
def logout(request: Request, response: Response):
    with engine.begin() as conn:
        conn.execute(
            delete(d.tokens).where(
                d.tokens.c.user_id == request.state.uid,
                d.tokens.c.id == digest(request.headers["authorization"].split(" ")[1]),
            )
        )
    if getattr(request.state, "browser", False):
        web.forget(response)
    return {"ok": True}

"""Optional first-party Google sign-in, independent of delegated MCP OAuth."""

import base64
import hashlib
import os
import re
import secrets
import time
from decimal import Decimal
from urllib.parse import urlencode, urlsplit

import httpx
import jwt
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy import insert
from sqlalchemy.dialects.postgresql import insert as create_if_new

from . import auth, browser, db
from .commerce import digest
from .origin import LOOPBACK, origin
from .policy import Profile

router = APIRouter(prefix="/api/google")
flow = "__Host-twiggy-google"
issuer = "https://accounts.google.com"
callback = origin + "/api/google/callback"
transport: httpx.BaseTransport | None = None


def credentials():
    host = urlsplit(origin).hostname or ""
    # Google web redirect URIs require a DNS name outside loopback.
    if host not in LOOPBACK and not re.search(r"\.[a-z]{2,}$", host):
        return None
    client = os.getenv("GENIE_GOOGLE_CLIENT_ID")
    secret = os.getenv("GENIE_GOOGLE_CLIENT_SECRET")
    return (client, secret) if client and secret else None


@router.get("/config")
def config():
    return {"enabled": bool(credentials())}


def challenge(verifier: str):
    return (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .decode()
        .rstrip("=")
    )


@router.post("/start")
def start(request: Request, response: Response, remember: bool = False):
    browser.same_origin(request)
    settings = credentials()
    if not settings:
        raise HTTPException(404, "DISABLED")
    verifier = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    ticket = f"{int(time.time())}.{int(remember)}.{nonce}.{verifier}"
    response.set_cookie(
        flow, ticket, secure=True, httponly=True, samesite="lax", max_age=300
    )
    params = dict(
        client_id=settings[0],
        scope="openid",
        redirect_uri=callback,
        response_type="code",
        state=digest("state:" + ticket),
        nonce=nonce,
        code_challenge_method="S256",
        code_challenge=challenge(verifier),
        prompt="select_account",
    )
    return {"url": issuer + "/o/oauth2/v2/auth?" + urlencode(params)}


def subject(settings: tuple[str, str], code: str, verifier: str, nonce: str) -> str:
    client, secret = settings
    with httpx.Client(timeout=5, trust_env=False, transport=transport) as http:
        result = http.post(
            "https://oauth2.googleapis.com/token",
            data=dict(
                client_id=client,
                client_secret=secret,
                code=code,
                redirect_uri=callback,
                code_verifier=verifier,
                grant_type="authorization_code",
            ),
        )
        token = result.raise_for_status().json()["id_token"]
        kid = jwt.get_unverified_header(token)["kid"]
        certs = http.get("https://www.googleapis.com/oauth2/v3/certs")
        keys = jwt.PyJWKSet.from_dict(certs.raise_for_status().json())
        key = keys[kid]
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            audience=client,
            issuer=[issuer, "accounts.google.com"],
            options={"require": ["exp", "iat", "sub", "nonce"], "strict_aud": True},
        )
        sub = claims["sub"]
        if (
            claims["nonce"] != nonce
            or claims.get("azp", client) != client
            or not isinstance(sub, str)
            or not 1 <= len(sub) <= 255
        ):
            raise ValueError("Unexpected identity")
        return sub


def session(sub: str):
    # One immutable provider subject. Never attach a login by email. The colon
    # cannot occur in existing random user IDs. Concurrent first logins converge.
    uid = "google:" + digest(issuer + ":" + sub)
    with auth.engine.begin() as conn:
        created = conn.scalar(
            create_if_new(db.users)
            .values(id=uid)
            .on_conflict_do_nothing()
            .returning(db.users.c.id)
        )
        if created:
            initial = Profile(
                city="Chennai", diet="veg", allergens=[], budget=Decimal(500)
            )
            conn.execute(
                insert(db.profiles).values(user_id=uid, revision=1, **initial.stored())
            )
            conn.execute(insert(db.carts).values(user_id=uid, revision=0, limits={}))
        return auth.issue(conn, uid)["token"]


@router.get("/callback")
def finish(request: Request):
    response = RedirectResponse(
        "/#login-error", 303, headers={"Referrer-Policy": "no-referrer"}
    )
    response.delete_cookie(flow, secure=True, httponly=True, samesite="lax")
    settings = credentials()
    args = request.query_params
    ticket = request.cookies.get(flow, "")
    parts = re.fullmatch(
        r"(\d{10})\.([01])\.([\w-]{43})\.([\w-]{43})", ticket, re.ASCII
    )
    if (
        not settings
        or not parts
        or "error" in args
        or len(args.getlist("state")) != 1
        or len(args.getlist("code")) != 1
        or not args["code"]
        or not args["state"].isascii()
        or not secrets.compare_digest(args["state"], digest("state:" + ticket))
    ):
        return response
    issued, remember, nonce, verifier = parts.groups()
    if not 0 <= time.time() - int(issued) <= 300:
        return response
    try:
        sub = subject(settings, args["code"], verifier, nonce)
    except (
        jwt.PyJWTError,
        httpx.HTTPError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ):
        return response
    browser.establish(response, session(sub), remember == "1")
    response.headers["location"] = "/"
    return response

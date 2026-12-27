"""Browser-only transport. A cookie alone never authenticates an API or MCP call."""

import re
import secrets

from fastapi import HTTPException, Request, Response

from .commerce import digest
from .origin import origin

SESSION = "__Host-twiggy"
HINT = "__Host-twiggy-account"


def same_origin(request: Request):
    if request.headers.getlist("origin") != [origin]:
        raise HTTPException(403, "FORBIDDEN")


def cookie(request: Request) -> str:
    value = request.cookies.get(SESSION, "")
    return value if re.fullmatch("[a-zA-Z0-9_-]{43}", value) else ""


def binding(token: str) -> str:
    # Per-session tag for stale-tab isolation, distinct from the stored token digest.
    return digest("browser:" + token)


def establish(response: Response, token: str, remember: bool):
    age = 86400 if remember else None
    response.set_cookie(
        SESSION, token, secure=True, httponly=True, samesite="strict", max_age=age
    )
    response.set_cookie(HINT, "1", secure=True, samesite="strict", max_age=age)
    return {"binding": binding(token)}


def forget(response: Response):
    response.delete_cookie(SESSION, secure=True, httponly=True, samesite="strict")
    response.delete_cookie(HINT, secure=True, samesite="strict")


def resolve(request: Request, tag: str):
    token = cookie(request)
    if (
        not token
        or not tag.isascii()
        or not secrets.compare_digest(tag, binding(token))
    ):
        return None
    return "Bearer " + token

"""OAuth authorization code + S256 for pre-registered public MCP clients.

No bearer enters the browser redirect. The consent page gets public parameters,
validates them again and requires a signed-in owner to set both spending caps.
Only the delegated MCP interface accepts the resulting token.
"""

import base64
import hashlib
import re
import secrets
from datetime import timedelta
from urllib.parse import parse_qsl, urlencode, urlsplit

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from pydantic import Field
from sqlalchemy import select
from starlette.concurrency import run_in_threadpool

from . import assistant
from .auth import engine
from .commerce import digest, now
from .db import assistants
from .origin import LOOPBACK
from .origin import origin as issuer
from .policy import Input

router = APIRouter()
resource = assistant.resource_uri
metadata = "/.well-known/oauth-protected-resource/mcp"
challenge_header = f'Bearer resource_metadata="{issuer}{metadata}", scope="dining"'
# One exact callback per public ID. Never trust display names, URLs or
# registration documents supplied by an unknown party.
clients = {
    "twiggy-claude": ("Claude", "https://claude.ai/api/mcp/auth_callback"),
    "twiggy-chatgpt": (
        "ChatGPT",
        "https://chatgpt.com/connector_platform_oauth_redirect",
    ),
}
if urlsplit(issuer).hostname in LOOPBACK:
    clients["twiggy-local"] = (
        "Local MCP client",
        "http://127.0.0.1:6274/oauth/callback",
    )


@router.get(metadata)
@router.get("/.well-known/oauth-protected-resource")
def protected_resource():
    return dict(
        resource=resource,
        authorization_servers=[issuer],
        scopes_supported=["dining"],
        bearer_methods_supported=["header"],
    )


@router.get("/.well-known/oauth-authorization-server")
def authorization_server():
    return dict(
        issuer=issuer,
        authorization_endpoint=issuer + "/oauth/authorize",
        token_endpoint=issuer + "/oauth/token",
        revocation_endpoint=issuer + "/oauth/revoke",
        revocation_endpoint_auth_methods_supported=["none"],
        authorization_response_iss_parameter_supported=True,
        response_types_supported=["code"],
        grant_types_supported=["authorization_code"],
        scopes_supported=["dining"],
        code_challenge_methods_supported=["S256"],
        token_endpoint_auth_methods_supported=["none"],
    )


class InvalidScope(ValueError):
    pass


def parameters(encoded: str):
    if len(encoded) > 4096:
        raise ValueError
    pairs = parse_qsl(
        encoded,
        strict_parsing=True,
        max_num_fields=10,
        keep_blank_values=True,
        errors="strict",
    )
    params = dict(pairs)
    if len(params) != len(pairs) or params.get("client_id") not in clients:
        raise ValueError
    return params


def parse(encoded: str, *, authorization: bool):
    params = parameters(encoded)
    client = clients[params["client_id"]]
    if params.get("redirect_uri") != client[1] or params.get("resource") != resource:
        raise ValueError
    if params.get("scope", "dining") != "dining":
        raise InvalidScope
    allowed = {"client_id", "redirect_uri", "resource", "scope"}
    if authorization:
        allowed.update(
            ("response_type", "state", "code_challenge_method", "code_challenge")
        )
        if (
            params.get("response_type") != "code"
            or params.get("code_challenge_method") != "S256"
            or not re.fullmatch(r"[A-Za-z0-9_-]{43}", params.get("code_challenge", ""))
            or not re.fullmatch(r"[!-~]{1,512}", params.get("state", ""))
        ):
            raise ValueError
    else:
        allowed.update(("grant_type", "code", "code_verifier"))
        if (
            params.get("grant_type") != "authorization_code"
            or not re.fullmatch(r"[A-Za-z0-9_-]{43}", params.get("code", ""))
            or not re.fullmatch(
                r"[A-Za-z0-9._~-]{43,128}", params.get("code_verifier", "")
            )
        ):
            raise ValueError
    if params.keys() - allowed:
        raise ValueError
    return params


@router.get("/oauth/authorize")
def authorize(request: Request):
    try:
        params = parse(request.url.query, authorization=True)
    except InvalidScope:
        return JSONResponse({"error": "invalid_scope"}, 400)
    except ValueError:
        # No redirect on unvalidated input.
        return JSONResponse({"error": "invalid_request"}, 400)
    return RedirectResponse(
        issuer + "/#connect?" + urlencode(params),
        303,
        headers={"Referrer-Policy": "no-referrer"},
    )


class Consent(Input):
    request: str = Field(max_length=4096)

    def validated(self):
        try:
            return parse(self.request, authorization=True)
        except ValueError:
            raise HTTPException(400, "INVALID_REQUEST") from None


class Decision(Consent, assistant.Limits):
    allow: bool = Field(strict=True)


@router.post("/api/assistant/oauth/details")
def details(body: Consent):
    name, callback = clients[body.validated()["client_id"]]
    return dict(name=name, host=urlsplit(callback).netloc)


@router.post("/api/assistant/oauth/decision")
def decide(request: Request, body: Decision):
    params = body.validated()
    result = dict(state=params["state"], iss=issuer)
    if body.allow:
        result["code"] = secrets.token_urlsafe(32)
        assistant.connect(
            request,
            body,
            code=result["code"],
            client=params["client_id"],
            challenge=params["code_challenge"],
            resource=resource,
        )
    else:
        result["error"] = "access_denied"
    return {"redirect": params["redirect_uri"] + "?" + urlencode(result)}


def redeem(params):
    code = digest(params["code"])
    proof = (
        base64.urlsafe_b64encode(
            hashlib.sha256(params["code_verifier"].encode()).digest()
        )
        .decode()
        .rstrip("=")
    )
    with engine.begin() as conn:
        uid = conn.scalar(
            select(assistants.c.user_id).where(assistants.c.oauth_code == code)
        )
        if uid:
            _, row = assistant.lock(conn, uid)
            if (
                row
                and row.oauth_code == code
                and row.oauth_client == params["client_id"]
                and row.oauth_resource == resource
                and row.expires > now()
                and row.challenge
                and secrets.compare_digest(row.challenge, proof)
            ):
                token = "tg_" + secrets.token_urlsafe(32)
                assistant.change(
                    conn,
                    uid,
                    secret=digest(token),
                    oauth_code=None,
                    challenge=None,
                    expires=now() + timedelta(hours=24),
                )
                return dict(
                    access_token=token,
                    token_type="Bearer",
                    expires_in=86400,
                    scope="dining",
                )
    return None


async def form_body(request: Request):
    if (
        request.headers.get("content-type", "").split(";")[0].lower()
        != "application/x-www-form-urlencoded"
        or len(request.headers.getlist("content-type")) != 1
        or "authorization" in request.headers
        or request.url.query
    ):
        raise ValueError
    return (await request.body()).decode()


@router.post("/oauth/token")
async def token(request: Request):
    try:
        params = parse(await form_body(request), authorization=False)
    except InvalidScope:
        return JSONResponse({"error": "invalid_scope"}, 400)
    except ValueError:
        return JSONResponse({"error": "invalid_request"}, 400)
    result = await run_in_threadpool(redeem, params)
    if not result:
        return JSONResponse({"error": "invalid_grant"}, 400)
    return JSONResponse(result, headers={"Pragma": "no-cache"})


def disconnect_client(client_id: str, token: str):
    secret = digest(token)
    with engine.begin() as conn:
        uid = conn.scalar(
            select(assistants.c.user_id).where(assistants.c.secret == secret)
        )
        if uid:
            # A replacement may have committed while this request waited.
            _, row = assistant.lock(conn, uid)
            if (
                row
                and row.secret == secret
                and row.oauth_client == client_id
                and row.oauth_resource == resource
            ):
                assistant.disconnect(conn, uid)


@router.post("/oauth/revoke")
async def revoke(request: Request):
    """RFC 7009 public clients. No refresh tokens or client secrets are issued."""
    try:
        params = parameters(await form_body(request))
        if not params.get("token") or params.keys() - {
            "client_id",
            "token",
            "token_type_hint",
        }:
            raise ValueError
    except ValueError:
        return JSONResponse({"error": "invalid_request"}, 400)
    # Unknown hints are ignored. Do not disclose whether a submitted token
    # exists, has expired or belongs to a different registered client.
    await run_in_threadpool(disconnect_client, params["client_id"], params["token"])
    return Response(status_code=200)

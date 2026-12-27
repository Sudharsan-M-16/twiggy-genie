import os
import re
import time
from collections import Counter
from contextlib import asynccontextmanager
from urllib.parse import urlsplit

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.staticfiles import StaticFiles

from . import assistant, browser, google_login, oauth
from .auth import engine, identify, router
from .chat import router as chat_router
from .commerce import Refusal, digest, execute
from .contracts import TOOLS, Result
from .db import dishes
from .group import router as group_router
from .origin import origin
from .planner import configured

host = urlsplit(origin).netloc
server = Server("Twiggy Genie • simulated")
manager = StreamableHTTPSessionManager(
    server,
    stateless=True,
    json_response=True,
    max_request_body_size=65536,
    security_settings=TransportSecuritySettings(
        allowed_hosts=[host, "localhost:*", "127.0.0.1:*"], allowed_origins=[origin]
    ),
)


def perform(uid, name, args, secret=None):
    if not uid:
        return Result(ok=False, error="AUTH_REQUIRED")
    if name not in TOOLS:
        return Result(ok=False, error="INVALID_INPUT")
    try:
        with engine.begin() as conn:
            if secret:
                return assistant.delegated(conn, uid, secret, name, args)
            return execute(conn, uid, name, args)
    except Refusal as e:
        return Result(ok=False, error=str(e))
    except ValueError:
        return Result(ok=False, error="INVALID_INPUT")
    except SQLAlchemyError:
        return Result(ok=False, error="SERVICE_UNAVAILABLE")


@server.list_tools()
async def tools():
    return [
        types.Tool(
            name=name,
            description=description,
            inputSchema=model.model_json_schema(),
            outputSchema=Result.model_json_schema(),
        )
        for name, (model, description) in TOOLS.items()
    ]


@server.call_tool(validate_input=False)
async def invoke(name: str, arguments: dict):
    request = server.request_context.request
    if not isinstance(request, Request):
        raise Refusal("AUTH_REQUIRED")
    result = await run_in_threadpool(
        perform,
        request.state.uid,
        name,
        arguments,
        getattr(request.state, "assistant", None),
    )
    return types.CallToolResult(
        content=[
            types.TextContent(
                type="text", text=result.model_dump_json(exclude_none=True)
            )
        ],
        structuredContent=result.model_dump(mode="json", exclude_none=True),
        isError=not result.ok,
    )


@asynccontextmanager
async def lifespan(app):
    async with manager.run():
        yield
    engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(router)
app.include_router(google_login.router)
app.include_router(assistant.router)
app.include_router(oauth.router)
app.include_router(chat_router)
app.include_router(group_router)


@app.exception_handler(SQLAlchemyError)
async def database_unavailable(request, exc):
    return JSONResponse({"error": "SERVICE_UNAVAILABLE"}, 503)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    message = (
        "Unsupported city. Choose Chennai, Bengaluru, Mumbai, Delhi, Hyderabad or Pune"
        if any("Unsupported city" in x["msg"] for x in exc.errors())
        else "INVALID_INPUT"
    )
    return JSONResponse({"error": message}, 422)


@app.get("/ready")
def ready():
    model = "offline"
    if configured():
        url = urlsplit(os.environ["GENIE_MODEL_URL"])
        model = "configured"
        if url.hostname in ("localhost", "127.0.0.1"):
            try:
                health = httpx.get(
                    f"{url.scheme}://{url.netloc}/health", timeout=2, trust_env=False
                )
                model = "available" if health.is_success else "unavailable"
            except httpx.HTTPError:
                model = "unavailable"
    with engine.connect() as conn:
        ok = bool(conn.scalar(select(dishes.c.id).limit(1)))
        return JSONResponse(
            {
                "model": model,
                "ready": ok,
                "simulated": True,
                "release": os.getenv("RELEASE", "local"),
            },
            200 if ok else 503,
        )


@app.post("/api/tools/{name}")
def tool(name: str, args: dict, request: Request):
    return perform(request.state.uid, name, args)


class Boundary:
    def __init__(self, app):
        self.app = app
        self.window = 0
        self.hits = Counter()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        r = Request(scope)
        path = scope["path"]

        async def reject(status, error):
            return await JSONResponse(
                {"error": error},
                status,
                headers={
                    "Cache-Control": "no-store",
                    **(
                        {
                            "WWW-Authenticate": oauth.challenge_header
                            if path in ("/mcp", "/mcp/")
                            else "Bearer"
                        }
                        if status == 401
                        else {}
                    ),
                },
            )(scope, receive, send)

        if r.headers.getlist("origin") not in ([], [origin]):
            return await reject(403, "FORBIDDEN")
        if (
            r.headers.get("content-length", "0").isdigit()
            and int(r.headers.get("content-length", "0")) > 65536
        ):
            return await reject(413, "INVALID_INPUT")
        minute = int(time.monotonic() / 60)
        if self.window != minute:
            self.window = minute
            self.hits.clear()
        rates = {
            "/oauth/authorize": 60,
            "/oauth/token": 60,
            "/oauth/revoke": 60,
            "/api/login": 30,
            "/api/signup": 30,
            "/api/session": 60,
            "/api/google/config": 60,
            "/api/google/start": 15,
            "/api/google/callback": 15,
            "/api/eval/token": 120,
        }
        buckets = rates | {"/api/chat": 60, "/api/group": 60}
        key = (r.client.host if r.client else "", path if path in buckets else "*")
        self.hits[key] += 1
        if self.hits[key] > buckets.get(path, 1200):
            return await reject(429, "RATE_LIMIT")
        mcp = path in ("/mcp", "/mcp/")
        if mcp or (path.startswith("/api/") and path not in rates):
            if len(r.headers.getlist("authorization")) != 1:
                return await reject(401, "AUTH_REQUIRED")
            # Identity checks precede FastAPI's exception handlers.
            try:
                auth = r.headers["authorization"]
                scheme, _, token = auth.partition(" ")
                if not mcp and scheme.lower() == "session":
                    resolved = browser.resolve(r, token)
                    if not resolved:
                        return await reject(401, "AUTH_REQUIRED")
                    # Forward the actual bearer only inside the app to the existing
                    # authorization and loopback MCP paths. Do not change MCP ingress.
                    scope["headers"] = [
                        (k, resolved.encode() if k == b"authorization" else value)
                        for k, value in scope["headers"]
                    ]
                    auth = resolved
                    r.state.browser = True
                if (
                    mcp
                    and scheme.lower() == "bearer"
                    and token.startswith("tg_")
                    and len(token) == 46
                ):
                    r.state.assistant = digest(token)
                    r.state.uid = await run_in_threadpool(
                        assistant.lookup, r.state.assistant
                    )
                else:
                    r.state.uid = await run_in_threadpool(identify, auth)
            except SQLAlchemyError:
                return await reject(503, "SERVICE_UNAVAILABLE")
            if not r.state.uid:
                return await reject(401, "AUTH_REQUIRED")

        async def secure(message):
            if message["type"] == "http.response.start":
                # Allow preloads to satisfy later image requests, but never cache
                # session-bearing responses, API data or error pages.
                artwork = message["status"] == 200 and re.fullmatch(
                    r"/(?:food/[0-9]+[ab]\.webp|(?:aura|genie)\.svg)", path
                )
                policy = b"public, max-age=300" if artwork else b"no-store"
                message["headers"].append((b"cache-control", policy))
            await send(message)

        if mcp:
            return await manager.handle_request(scope, receive, secure)
        size = 0

        async def bounded_receive():
            nonlocal size
            message = await receive()
            size += len(message.get("body", b""))
            if size > 65536:
                raise HTTPException(413, "INVALID_INPUT")
            return message

        return await self.app(scope, bounded_receive, secure)


app.add_middleware(Boundary)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", host.split(":")[0]]
)

# The production image and local Vite build both serve from the same origin.
if os.path.isdir("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="ui")

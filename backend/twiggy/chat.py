"""Authenticated SSE, isolated state and a real loopback MCP client."""

import asyncio
import json
import os
import time
from contextlib import asynccontextmanager
from datetime import timedelta

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from starlette.concurrency import run_in_threadpool

from .agent import Agent, StopTurn, Turn, safe
from .auth import engine
from .commerce import now
from .db import conversations as table
from .planner import Planner, configured

router = APIRouter(prefix="/api")


def public(state, version):
    return dict(
        **{k: v for k, v in state.items() if k not in ("pending", "discovery")},
        preview=safe(state["pending"]) if state.get("pending") else None,
        version=version,
        online=configured(),
    )


def claim(uid, version):
    # Release every SQL lock before any self-HTTP request.
    with engine.begin() as conn:
        conn.execute(
            insert(table)
            .values(user_id=uid, state={}, version=0)
            .on_conflict_do_nothing()
        )
        row = conn.execute(
            select(table).where(table.c.user_id == uid).with_for_update()
        ).one()
        if row.version != version or (row.lease and row.lease > now()):
            raise HTTPException(409, "REFRESH_REQUIRED")
        state = row.state
        conn.execute(
            update(table)
            .where(table.c.user_id == uid)
            .values(
                version=version + 1,
                lease=now() + timedelta(seconds=65),
                state={k: v for k, v in state.items() if k not in ("pending", "stage")},
            )
        )
        return state


def finish(uid, state, version):
    with engine.begin() as conn:
        result = conn.execute(
            update(table)
            .where(table.c.user_id == uid, table.c.version == version)
            .values(state=state, lease=None)
        )
        if result.rowcount != 1:
            raise RuntimeError("superseded")


@router.get("/chat")
def read(request: Request):
    with engine.connect() as conn:
        row = conn.execute(
            select(table).where(table.c.user_id == request.state.uid)
        ).one_or_none()
        return public(row.state, row.version) if row else public({"history": []}, 0)


@asynccontextmanager
async def connect(request):
    # Never use Host or a forwarded URL to decide where to send a bearer.
    port = request.scope["server"][1]
    async with (
        httpx.AsyncClient(
            headers={"Authorization": request.headers["authorization"]},
            trust_env=False,
            follow_redirects=False,
            timeout=10,
        ) as client,
        streamable_http_client(f"http://127.0.0.1:{port}/mcp", http_client=client) as (
            rx,
            tx,
            _,
        ),
        ClientSession(rx, tx) as session,
    ):
        await session.initialize()
        yield session


def sse(event):
    return "data: " + json.dumps(event, ensure_ascii=False) + "\n\n"


async def produce(request, t, state, queue):
    start = time.monotonic()
    connect_ms = 0
    label = None
    bot = None
    version = t.version + 1
    history = state.setdefault("history", [])
    async with httpx.AsyncClient(trust_env=False) as http:
        planner = Planner(
            http, os.getenv("GENIE_MODEL_URL", ""), os.getenv("GENIE_MODEL", "")
        )
        try:
            async with asyncio.timeout(50), connect(request) as session:
                connect_ms = round((time.monotonic() - start) * 1000)
                bot = Agent(session, planner, state, queue.put)
                try:
                    reply = await bot.turn(t)
                    label = bot.action_label
                except StopTurn as stop:
                    if bot.placement:
                        raise
                    reply = str(stop)
        except Exception:
            state.pop("pending", None)
            state.pop("stage", None)
            if bot and bot.placement == "placed":
                reply = "Simulated order placed. There was a connection problem. Check tracking before starting another order."
            elif bot and bot.placement == "unknown":
                # A timeout can come after commit. Drop pre-write snapshots
                # and never resend a placement to resolve uncertainty.
                state.pop("cart", None)
                state.pop("order", None)
                state.pop("candidates", None)
                reply = "Order status unknown. Check your latest order and cart before ordering again."
            else:
                reply = "I could not complete this request. Check the cart and latest order before retrying."
            await queue.put(dict(type="error", message=reply))
        history.append(
            dict(
                user=t.text
                if t.action == "message"
                else label or t.action.capitalize(),
                **({"action": t.action.capitalize()} if label else {}),
                reply=reply,
            )
        )
        state["history"] = history[-12:]
        await run_in_threadpool(finish, request.state.uid, state, version)
        await queue.put(
            dict(
                type="done",
                **public(state, version),
                model_calls=planner.calls,
                usage=planner.usage,
                timing=dict(
                    server_ms=round((time.monotonic() - start) * 1000),
                    connect_ms=connect_ms,
                    model_ms=planner.elapsed_ms,
                ),
            )
        )


@router.post("/chat")
async def chat(request: Request, t: Turn):
    state = await run_in_threadpool(claim, request.state.uid, t.version)

    async def stream():
        queue = asyncio.Queue()

        async def run():
            try:
                await produce(request, t, state, queue)
            finally:
                queue.put_nowait(None)

        task = asyncio.create_task(run())
        try:
            while (event := await queue.get()) is not None:
                yield sse(event)
            await task
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    return StreamingResponse(
        stream(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"}
    )


@router.get("/orders/{oid}/events")
async def events(request: Request, oid: str):
    async def check():
        async with connect(request) as session:
            result = await session.call_tool("track_order", dict(order_id=oid))
            return result.structuredContent if not result.isError else None

    first = await check()
    if not first:
        raise HTTPException(404, "NOT_FOUND")

    async def stream():
        current = first
        previous = None
        for _ in range(12):
            if not current:
                return
            if previous != current["status"]:
                yield sse(current)
                previous = current["status"]
            else:
                yield ": alive\n\n"
            if previous in ("CANCELLED", "DELIVERED"):
                return
            await asyncio.sleep(10)
            current = await check()

    return StreamingResponse(
        stream(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"}
    )

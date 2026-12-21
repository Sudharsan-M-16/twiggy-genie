import asyncio
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pgserver
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from sqlalchemy import create_engine, text

profile = dict(
    city=" madras ", diet="veg", allergens=["Ground Nuts", "milk"], budget=300
)


@pytest.fixture(scope="session")
def service(tmp_path_factory):
    server = pgserver.get_server(tmp_path_factory.mktemp("postgres"))
    url = server.get_uri().replace("postgresql:", "postgresql+psycopg:")
    env = dict(os.environ, DATABASE_URL=url, PYTHONPATH="backend")
    for args in (
        ["alembic", "upgrade", "head"],
        ["alembic", "check"],
        ["-m", "twiggy.seed"],
        ["-m", "twiggy.seed"],
    ):
        subprocess.run(
            [sys.executable, *args] if args[0] == "-m" else args, env=env, check=True
        )
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "twiggy.app:app",
            "--port",
            str(port),
            "--no-access-log",
        ],
        env=env,
    )
    db = create_engine(url)
    try:
        with httpx.Client(base_url=base, timeout=8) as client:
            for _ in range(100):
                try:
                    if client.get("/ready").status_code == 200:
                        break
                except httpx.ConnectError:
                    pass
                assert proc.poll() is None
                time.sleep(0.05)
            else:
                pytest.fail("not ready")
            yield client, db
    finally:
        proc.terminate()
        proc.wait(10)
        db.dispose()
        server.cleanup()


def user(client, **kw):
    r = client.post("/api/eval/token", json=profile | kw)
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def call(c, h, name, **args):
    r = c.post("/api/tools/" + name, headers=h, json=args)
    assert r.status_code == 200, r.text
    return r.json()


def test_identity(service):
    c, _ = service
    assert user(c) != user(c)
    assert (
        c.post("/api/eval/token", json=profile | dict(city="Moon")).status_code == 422
    )
    creds = dict(email="Test@example.org", password="only-a-fixture-123")
    body = profile | dict(address="Demo street")
    assert c.post("/api/signup", json=creds | dict(profile=body)).status_code == 200
    assert (
        c.post("/api/login", json=creds | dict(password="incorrect-login")).status_code
        == 401
    )
    token = c.post("/api/login", json=creds | dict(email="test@example.org")).json()[
        "token"
    ]
    h = {"Authorization": "Bearer " + token}
    assert c.get("/api/profile", headers=h).json()["city"] == "Chennai"
    assert (
        c.put("/api/profile", headers=h, json=body | dict(diet="jain")).json()["diet"]
        == "jain"
    )
    assert c.get("/api/profile").status_code == 401


@pytest.mark.parametrize(
    "dish,error",
    [
        ("r1-2", "ALLERGEN_CONFLICT"),
        ("r1-3", "DIET_CONFLICT"),
        ("r1-4", "DIET_CONFLICT"),
        ("r1-5", "SAFETY_METADATA_UNKNOWN"),
        ("r1-6", "BUDGET_EXCEEDED"),
        ("r4-1", "RESTAURANT_CLOSED"),
        ("r5-1", "NOT_FOUND"),
    ],
)
def test_refusals(service, dish, error):
    c, _ = service
    h = user(c)
    assert call(c, h, "add_to_cart", dish_id=dish)["error"] == error
    assert not call(c, h, "view_cart")["items"]


def test_edit(service):
    c, _ = service
    h = user(c)

    def run(name, **args):
        return call(c, h, name, **args)

    assert run("add_to_cart", dish_id="r1-1", quantity=2)["total_paise"] == 30000
    assert (
        run("replace_cart_item", dish_id="r1-1", new_dish_id="r1-3")["error"]
        == "DIET_CONFLICT"
    )
    assert run("add_to_cart", dish_id="r1-1")["error"] == "BUDGET_EXCEEDED"
    assert run("view_cart")["total_paise"] == 30000
    cid = run("preview_order")["confirmation_id"]
    assert run("update_cart_item", dish_id="r1-1", quantity=1)["total_paise"] == 15000
    assert run("place_order", confirmation_id=cid)["error"] == "CART_CHANGED"
    assert not run("remove_from_cart", dish_id="r1-1")["items"]


@pytest.mark.parametrize("price,high", [(200000, False), (200001, True)])
def test_checkout(service, price, high):
    c, db = service
    h = user(c, budget=3000)
    other = user(c)
    call(c, h, "add_to_cart", dish_id="r1-8" if high else "r1-7")
    p = call(c, h, "preview_order")
    assert p["approval_required"] == high and p["total_paise"] == price
    args = dict(confirmation_id=p["confirmation_id"])

    def buy(headers):
        return call(c, headers, "place_order", **args)

    assert buy(other)["error"] == "CONFIRMATION_REQUIRED"
    if high:
        assert buy(h)["error"] == "APPROVAL_REQUIRED"
        assert call(c, h, "approve_high_value", **args, total_paise=price)["ok"]
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(buy, [h] * 4))
    assert sum(r["ok"] for r in results) == 1
    oid = next(r["order_id"] for r in results if r["ok"])
    assert call(c, other, "track_order", order_id=oid)["error"] == "NOT_FOUND"
    assert call(c, other, "cancel_order", order_id=oid)["error"] == "NOT_FOUND"
    with db.begin() as conn:
        assert (
            conn.scalar(
                text("select count(*) from orders where total_paise=:p"), dict(p=price)
            )
            == 1
        )


def test_mcp(service):
    c, _ = service
    url = str(c.base_url).rstrip("/") + "/mcp"
    assert c.post(url).status_code == 401
    assert (
        c.post(
            url, headers=user(c) | {"Origin": "https://untrusted.invalid"}
        ).status_code
        == 403
    )

    async def scenario():
        async with (
            httpx.AsyncClient(headers=user(c)) as http,
            streamable_http_client(url, http_client=http) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            tools = (await session.list_tools()).tools
            assert all(t.inputSchema and t.outputSchema for t in tools)

            async def run(name, **kwargs):
                res = await session.call_tool(name, kwargs)
                assert not res.isError and res.structuredContent, res.content
                return res.structuredContent

            r = await run(
                "search_restaurants",
                cuisine="South Indian",
                max_price=150,
                min_rating=4,
                max_eta_minutes=30,
                veg=True,
            )
            assert r["items"][0]["dish_id"] == "r1-1" and "ignore" not in str(r).lower()
            assert (await run("get_menu", restaurant_id="r1"))["items"]
            assert (await run("add_to_cart", dish_id="r1-1"))["ok"]
            assert (await run("view_cart"))["total_paise"] == 15000
            assert (await session.call_tool("place_order", {})).isError
            assert (
                await session.call_tool("add_to_cart", {"dish_id": "r1-1", "price": 1})
            ).isError
            p = await run("preview_order")
            order = await run("place_order", confirmation_id=p["confirmation_id"])
            assert (await run("track_order", order_id=order["order_id"]))[
                "status"
            ] == "PLACED"
            assert (await run("cancel_order", order_id=order["order_id"]))[
                "status"
            ] == "CANCELLED"

    asyncio.run(asyncio.wait_for(scenario(), 20))

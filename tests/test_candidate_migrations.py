"""Destructive rehearsal only inside a new, isolated, synthetic pgserver."""

import io
import os
import secrets
import subprocess
import sys
import tarfile
from datetime import timedelta
from pathlib import Path

import pgserver
import pytest
from sqlalchemy import create_engine, inspect, select
from twiggy import db
from twiggy.commerce import Refusal, digest, execute, now
from twiggy.policy import Profile


def verify_old_api(stable, path, database_url, token, order_id):
    """Full checkout only. Exercise the pinned application against the restored copy."""
    archive = subprocess.check_output(
        ["git", "archive", stable, "backend/twiggy"], timeout=10
    )
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(path, filter="data")
    script = """
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from twiggy import app

assert Path(app.__file__).resolve().is_relative_to(Path.cwd())
headers = {"Authorization": "Bearer " + sys.stdin.readline().strip()}
with TestClient(app.app, base_url="http://localhost:8000") as client:
    assert client.get("/ready").json()["ready"]
    def call(name):
        response = client.post("/api/tools/" + name, headers=headers, json={})
        assert response.status_code == 200 and response.json()["ok"]
        return response.json()
    assert call("view_cart")["items"][0]["quantity"] == 2
    assert call("recent_order")["order_id"] == sys.stdin.readline().strip()
"""
    subprocess.run(
        [sys.executable, "-c", script],
        cwd=path,
        env=dict(PYTHONPATH="backend", DATABASE_URL=database_url),
        input=f"{token}\n{order_id}\n",
        text=True,
        check=True,
        timeout=20,
    )


def test_upgrade_restore_and_schema_rollback(tmp_path):
    tools = Path(pgserver.__file__).parent / "pginstall/bin"
    server = pgserver.get_server(tmp_path / "cluster")

    def engine(database):
        uri = server.get_uri(database=database)
        return create_engine(uri.replace("postgresql:", "postgresql+psycopg:"))

    def migrate(conn, *args):
        env = dict(os.environ, DATABASE_URL=str(conn.url), PYTHONPATH="backend")
        subprocess.run([sys.executable, "-m", *args], check=True, env=env, timeout=20)

    def snapshot(conn, tables):
        with conn.connect() as c:
            return {
                name: c.execute(
                    select(table).order_by(*table.primary_key.columns)
                ).all()
                for name, table in db.meta.tables.items()
                if name in tables
            }

    live, restored = engine("postgres"), engine("restored")
    original = "ab130c93cb00"
    try:
        with live.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            c.exec_driver_sql("CREATE DATABASE restored")
        migrate(live, "alembic", "upgrade", original)
        migrate(live, "twiggy.seed")
        uid = "local-rehearsal"
        token = secrets.token_urlsafe(32)
        meal = dict(dish_id="r1-1", quantity=1)
        with live.begin() as c:
            p = Profile(city="Chennai", diet="veg", budget=500, allergens=["peanut"])
            c.execute(db.users.insert().values(id=uid))
            c.execute(
                db.tokens.insert().values(
                    id=digest(token), user_id=uid, expires=now() + timedelta(hours=1)
                )
            )
            c.execute(
                db.profiles.insert().values(user_id=uid, revision=1, **p.stored())
            )
            c.execute(db.carts.insert().values(user_id=uid, revision=0, limits={}))
            execute(c, uid, "add_to_cart", meal)
            used = execute(c, uid, "preview_order", {}).confirmation_id
            order = execute(c, uid, "place_order", dict(confirmation_id=used))
            execute(c, uid, "add_to_cart", meal)
            pending = execute(c, uid, "preview_order", {}).confirmation_id
        legacy = set(inspect(live).get_table_names()) - {"alembic_version"}
        before = snapshot(live, legacy)
        assert set(before) == legacy and before["orders"] and before["cart_items"]
        migrate(live, "alembic", "upgrade", "head")
        assert snapshot(live, legacy) == before
        retry = meal | dict(request_id="rehearsal")
        with live.begin() as c:
            assert execute(c, uid, "recent_order", {}).order_id == order.order_id
            execute(c, uid, "add_to_cart", retry)
            c.execute(
                db.assistants.insert().values(
                    user_id=uid,
                    expires=now() + timedelta(hours=1),
                    day=now().date(),
                    per_order=50000,
                    per_day=100000,
                    spent=15000,
                )
            )
            # Seed an attribution record on the synthetic order so recovery
            # checks real row contents even for the last additive migration.
            c.execute(
                db.assistant_orders.insert().values(
                    order_id=order.order_id, client="manual"
                )
            )
        archive = tmp_path / "copy.dump"
        subprocess.run(
            [tools / "pg_dump", "-Fc", "-f", archive, server.get_uri()],
            check=True,
            timeout=20,
        )
        subprocess.run(
            [
                tools / "pg_restore",
                "--exit-on-error",
                "-d",
                server.get_uri(database="restored"),
                archive,
            ],
            check=True,
            timeout=20,
        )
        assert snapshot(restored, db.meta.tables) == snapshot(live, db.meta.tables)
        if os.getenv("CHECK_PREVIOUS_RELEASE") == "1":
            for revision in (
                "dcf65778471188095e37f7bef613ce459df0c9d8",  # judging build
                "fabf1850ced18295134e91f5882819c4d385987c",  # current rollback
                "66538c71df4c9301c4c34aa0bc6d5ba995c455c5",  # fallback
            ):
                verify_old_api(
                    revision,
                    tmp_path / revision,
                    str(restored.url),
                    token,
                    order.order_id,
                )
                # An old application must not damage records it cannot read.
                assert snapshot(restored, db.meta.tables) == snapshot(
                    live, db.meta.tables
                )
        with restored.begin() as c:
            assert execute(c, uid, "add_to_cart", retry).items[0].quantity == 2
        for code, error in ((used, "CONFIRMATION_REQUIRED"), (pending, "CART_CHANGED")):
            with pytest.raises(Refusal, match=error), restored.begin() as c:
                execute(c, uid, "place_order", dict(confirmation_id=code))
        # Schema downgrade drops all three ledgers. Only exercise it on the copy.
        ledgers = set(db.meta.tables) - legacy
        assert ledgers == {"assistants", "cart_requests", "assistant_orders"}
        assert all(snapshot(restored, ledgers).values())
        after = snapshot(restored, legacy)
        # An old policy evaluator cannot authorize a scheduled grant.
        with restored.begin() as c:
            c.execute(
                db.assistants.update().values(
                    rolling=True, oauth_code=digest("fixture")
                )
            )
        with pytest.raises(subprocess.CalledProcessError):
            migrate(restored, "alembic", "downgrade", "25a5d989163a")
        with restored.begin() as c:
            assert c.scalar(select(db.assistants.c.rolling)) is True
            c.execute(db.assistants.update().values(oauth_code=None))
        # Neither revoking access nor keeping the old cart makes it safe to
        # discard spend, attribution or retry history. Exercise every barrier.
        for table in (db.assistant_orders, db.assistants, db.cart_requests):
            preserved = snapshot(restored, db.meta.tables)
            with pytest.raises(subprocess.CalledProcessError):
                migrate(restored, "alembic", "downgrade", original)
            assert snapshot(restored, db.meta.tables) == preserved
            assert snapshot(restored, legacy) == after
            # Only this disposable clone is cleared to reach the next guard.
            with restored.begin() as c:
                assert c.execute(table.delete()).rowcount > 0
        migrate(restored, "alembic", "downgrade", original)
        assert set(inspect(restored).get_table_names()) == legacy | {"alembic_version"}
        assert snapshot(restored, legacy) == after
        assert len(after["orders"]) == 1
        migrate(restored, "alembic", "upgrade", "head")
        assert snapshot(restored, legacy) == after
        # DDL alone cannot reconstruct data removed from the disposable clone.
        assert snapshot(restored, ledgers) == {name: [] for name in ledgers}
    finally:
        restored.dispose()
        live.dispose()
        server.cleanup()

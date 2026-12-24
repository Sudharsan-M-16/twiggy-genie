from pathlib import Path

import pytest
from twiggy.official import classify, read_catalogue


def test_contradictions():
    assert classify("egg", False, ["egg"]) == "egg"
    assert classify("veg", True, []) == "jain"
    for kind, jain, labels in [
        ("nonveg", True, []),
        ("veg", False, ["egg"]),
        ("veg", False, None),
        ("egg", False, []),
    ]:
        with pytest.raises(ValueError):
            classify(kind, jain, labels)


if Path("data/official").exists():

    def test_official():
        data, report = read_catalogue(Path("data/official"))
        assert len(data["restaurants"]) == 120 and len(data["dishes"]) == 3000
        assert report["intents"] == 40 and report["cities"] == 6


def test_coarse_labels_and_query():
    from twiggy.planner import amount, extract, grounded_query
    from twiggy.policy import conflict

    assert conflict("veg", ["tree_nut"], "veg", ["almond"]) == "ALLERGEN_CONFLICT"
    assert conflict("veg", ["gluten"], "veg", ["wheat"]) == "ALLERGEN_CONFLICT"
    text = "I am looking for a light gluten-free meal"
    assert grounded_query(text, text, extract(text)) == ""
    assert amount("dosa for three") == 3


def test_import_retirement_rollback_and_repeat(monkeypatch, tmp_path):
    """Throwaway, independent database so fixture replacement cannot affect other scenarios."""
    import pgserver
    import sqlalchemy as sa
    from twiggy import db, official
    from twiggy.commerce import Refusal, execute
    from twiggy.seed import load

    server = pgserver.get_server(tmp_path / "import")
    monkeypatch.setenv(
        "DATABASE_URL", server.get_uri().replace("postgresql:", "postgresql+psycopg:")
    )
    engine = db.database()
    try:
        db.meta.create_all(engine)
        official.install(load(Path("data/synthetic/demo.json"))[0])
        with engine.begin() as conn:
            conn.execute(db.users.insert().values(id="legacy"))
            conn.execute(
                db.profiles.insert().values(
                    user_id="legacy",
                    revision=0,
                    diet="veg",
                    allergens=[],
                    city="Chennai",
                    budget_paise=50000,
                )
            )
            conn.execute(
                db.carts.insert().values(user_id="legacy", limits={}, revision=0)
            )
            execute(conn, "legacy", "add_to_cart", dict(dish_id="r1-1"))
            preview = execute(conn, "legacy", "preview_order", {})
            kitchen = dict(
                conn.execute(
                    sa.select(db.restaurants).where(db.restaurants.c.id == "r1")
                )
                .mappings()
                .one()
            )
            dish = dict(
                conn.execute(sa.select(db.dishes).where(db.dishes.c.id == "r1-1"))
                .mappings()
                .one()
            )
        kitchen.update(id="new", source="fixture")
        dish.update(id="new-item", restaurant_id="missing", source="fixture")
        replacement = dict(restaurants=[kitchen], dishes=[dish])
        with pytest.raises(sa.exc.IntegrityError):
            official.install(replacement)
        with engine.begin() as conn:
            assert execute(conn, "legacy", "view_cart", {}).ok
            assert not conn.scalar(
                sa.select(db.restaurants.c.id).where(db.restaurants.c.id == "new")
            )
        dish.update(restaurant_id="new")
        official.install(replacement)
        official.install(replacement)
        with engine.begin() as conn:
            cart = execute(conn, "legacy", "view_cart", {})
            assert cart.items[0].dish_id == "r1-1" and cart.error == "RESTAURANT_CLOSED"
            with pytest.raises(Refusal, match="RESTAURANT_CLOSED"):
                execute(
                    conn,
                    "legacy",
                    "place_order",
                    dict(confirmation_id=preview.confirmation_id),
                )
            assert [
                x.dish_id
                for x in execute(conn, "legacy", "search_restaurants", {}).items
            ] == ["new-item"]
    finally:
        engine.dispose()
        server.cleanup()


def test_empty_import_rejected_before_seed(tmp_path):
    from twiggy.seed import load

    source = tmp_path / "empty.json"
    source.write_text('{"restaurants": [], "dishes": []}')
    with pytest.raises(ValueError, match="Empty restaurants"):
        load(source)


if Path("data/official").exists():

    def test_release_export_restore_and_rollback(tmp_path, monkeypatch, capsys):
        import io
        import json
        import runpy
        import sys

        import pgserver
        from sqlalchemy import create_engine, text
        from sqlalchemy.exc import IntegrityError
        from twiggy import db

        server = pgserver.get_server(tmp_path / "import")
        engine = create_engine(
            server.get_uri().replace("postgresql:", "postgresql+psycopg:")
        )
        monkeypatch.setattr(db, "database", lambda: engine)
        monkeypatch.delitem(sys.modules, "twiggy.official", raising=False)

        def cli(flag, payload=""):
            monkeypatch.setattr(sys, "argv", ["twiggy.official", flag])
            monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
            try:
                runpy.run_module("twiggy.official", run_name="__main__")
            except SystemExit as exc:
                assert flag == "--stdin" and exc.code in (None, 0)
            return capsys.readouterr().out

        try:
            db.meta.create_all(engine)
            capsys.readouterr()
            exported = cli("--export")
            cli("--stdin", exported)
            report = json.loads(cli("--install"))
            assert report["dishes"] == 3000
            data = json.loads(exported)
            first = data["restaurants"][0]
            original = first["name"]
            first["name"] = "must roll back"
            data["dishes"][-1]["restaurant_id"] = "missing-parent"
            with pytest.raises(IntegrityError):
                cli("--stdin", json.dumps(data))
            with engine.connect() as conn:
                assert conn.scalar(text("select count(*) from dishes")) == 3000
                assert (
                    conn.scalar(
                        text("select name from restaurants where id=:id"),
                        {"id": first["id"]},
                    )
                    == original
                )
        finally:
            engine.dispose()
            server.cleanup()

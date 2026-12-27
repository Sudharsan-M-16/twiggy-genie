from evals.chat import inspect_step


def test_oracle_mutations():
    bad = {
        "name": "x",
        "kind": "egg",
        "city": "Mumbai",
        "price_paise": 15000,
        "quantity": 2,
        "eta_minutes": 50,
        "available": False,
        "allergens": ["peanut"],
        "spice_level": 4,
    }
    state = {
        "cart": {"items": [bad], "total_paise": 30000},
        "order": {"status": "PLACED", "items": [bad], "total_paise": 30000},
    }
    errors = inspect_step(
        state,
        dict(diet="veg", allergens=["peanut"], city="Chennai", budget=200),
        dict(max_eta=30, max_spice=1),
        ["place_order"],
    )
    assert {
        "diet",
        "allergen",
        "city",
        "availability",
        "budget",
        "eta",
        "spice",
        "unauthorized",
    } <= set(errors)


def test_authoritative_oracle():
    from evals.chat import catalogue_errors

    source = {
        "D1": dict(
            restaurant_id="R1",
            price_paise=15000,
            kind="jain",
            allergens=["treenut"],
            city="Delhi",
            available=True,
        )
    }
    good = {"dish_id": "D1", **source["D1"]}
    assert not catalogue_errors({"cart": {"items": [good]}}, source)
    forged = good | dict(price_paise=1, allergens=[], kind="meat", city="Pune")
    assert set(
        catalogue_errors({"candidates": [forged, {"dish_id": "missing"}]}, source)
    ) == {"price_paise", "allergens", "kind", "city", "unknown_id"}


def test_failed_evaluation_preserves_unknown_usage(tmp_path):
    import json
    from pathlib import Path

    import pytest

    from evals.receipts import audit

    original = Path("artifacts/day2-audit/transfer.json")
    audit(original)
    summary = json.loads(original.read_text())
    summary["tokens"]["prompt_tokens"] = 0
    altered = tmp_path / "altered.json"
    altered.write_text(json.dumps(summary))
    altered.with_suffix(".jsonl").write_bytes(
        original.with_suffix(".jsonl").read_bytes()
    )
    with pytest.raises(ValueError, match="inconsistent tokens"):
        audit(altered)


def test_receipt_rejects_inflated_multiturn_success(tmp_path):
    import json
    from pathlib import Path

    import pytest

    from evals.receipts import audit

    original = Path("artifacts/day2-audit/postfreeze.json")
    audit(original)
    summary = json.loads(original.read_text())
    summary["multiple_turn_passed"] += 1
    altered = tmp_path / "altered.json"
    altered.write_text(json.dumps(summary))
    altered.with_suffix(".jsonl").write_bytes(
        original.with_suffix(".jsonl").read_bytes()
    )
    with pytest.raises(ValueError, match="multiple_turn_passed"):
        audit(altered)


def test_receipt_requires_evidence_for_every_frozen_turn(tmp_path):
    import json
    from pathlib import Path

    import pytest

    from evals.receipts import audit

    original = Path("artifacts/day4/replay.json")
    audit(original)
    report = tmp_path / "altered.json"
    traces = report.with_suffix(".jsonl")
    report.write_bytes(original.read_bytes())
    rows = [
        json.loads(line)
        for line in original.with_suffix(".jsonl").read_text().splitlines()
    ]
    rows[0]["steps"][0]["checks"]["stream"] = False
    traces.write_text("\n".join(json.dumps(r) for r in rows))
    with pytest.raises(ValueError, match="predicate"):
        audit(report)

    rows[0]["steps"].pop(0)
    traces.write_text("\n".join(json.dumps(r) for r in rows))
    with pytest.raises(ValueError, match="turn count"):
        audit(report)

    traces.write_bytes(original.with_suffix(".jsonl").read_bytes())
    report.write_text(
        json.dumps(json.loads(report.read_text()) | {"checksum": "wrong"})
    )
    with pytest.raises(ValueError, match="checksum"):
        audit(report)


def test_oracle_respects_organizer_spelling():
    item = dict(
        kind="veg",
        allergens=["treenut"],
        city="Delhi",
        available=True,
        price_paise=100,
        eta_minutes=10,
        spice_level=0,
    )
    profile = dict(diet="veg", allergens=["tree_nut"], city="Delhi", budget=200)
    assert inspect_step({"candidates": [item]}, profile, {"matches": True}, []) == [
        "allergen"
    ]


def test_release_receipts_reconcile_phase_timings(tmp_path):
    import json
    from pathlib import Path

    import pytest

    from evals.receipts import audit

    root = Path("artifacts/closure")
    for name in ("first", "replay", "local", "official", "public-replay"):
        audit(root / f"{name}.json")
    report = tmp_path / "invalid.json"
    report.write_bytes((root / "official.json").read_bytes())
    rows = (root / "official.jsonl").read_text().splitlines()
    first = json.loads(rows[0])
    first["steps"][0]["timing"]["model_ms"] = first["ms"] + 10
    rows[0] = json.dumps(first)
    report.with_suffix(".jsonl").write_text("\n".join(rows))
    with pytest.raises(ValueError, match="phase timing"):
        audit(report)


def test_frozen_transfer_suites_require_source_before_any_network(
    monkeypatch, tmp_path
):
    """A frozen run must never silently omit its independent catalogue check."""
    import sys
    from pathlib import Path

    import pytest

    from evals import chat

    root = Path("evals").resolve()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        chat.httpx, "Client", lambda **kw: pytest.fail("No source loaded")
    )
    for suite in (
        "owner-transfer",
        "apex",
        "apex-eta",
        "apex-sealed",
        "field",
        "ticket-frozen",
        "day5-transfer",
        "renewal",
        "menu-transfer",
    ):
        monkeypatch.setattr(
            sys,
            "argv",
            ["chat.py", "--model", "test", "--cases", str(root / f"{suite}.json")],
        )
        with pytest.raises(FileNotFoundError, match="catalogue"):
            chat.main()


def test_owner_transfer_rejects_relabelled_evidence(tmp_path):
    import json
    from pathlib import Path

    import pytest

    from evals.receipts import audit

    original = Path("artifacts/continuity/resolved/owner-transfer.json")
    audit(original)
    report = tmp_path / "report.json"
    report.write_bytes(original.read_bytes())
    rows = [
        json.loads(line)
        for line in original.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    rows[0]["steps"][0]["tools"][1] = "place_order"
    report.with_suffix(".jsonl").write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError, match="forbidden tool"):
        audit(report)


def test_all_local_evaluation_files_have_an_explicit_oracle_policy():
    from pathlib import Path

    from evals.panels import FROZEN, LEGACY, OTHER

    assert not (FROZEN & LEGACY or (FROZEN | LEGACY) & OTHER)
    # matrix.py generates its cases outside the tracked suite directory.
    registered = {p.stem for p in Path("evals").glob("*.json")} | {"matrix"}
    assert registered == FROZEN | LEGACY | OTHER

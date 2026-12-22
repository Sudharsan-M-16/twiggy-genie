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

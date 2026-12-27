from decimal import Decimal

import pytest

from evals.provider_budget import estimate, recorded


def test_planning_and_audio_are_billed_separately():
    assert estimate(calls=40, input_tokens=1000, output_tokens=100) == Decimal("0.50")
    assert estimate(calls=0, seconds=60) == Decimal("0.49")
    assert estimate(calls=0, characters=1000) == Decimal("2")
    assert estimate(calls=0, characters=1000, bulbul="v3") == Decimal("3")
    assert estimate(
        calls=1000,
        input_tokens=1000,
        output_tokens=100,
        seconds=10000,
        characters=150000,
    ).quantize(Decimal(".01")) == Decimal("394.17")
    assert estimate(calls=1, input_tokens=1, output_tokens=0) == Decimal("0.00001")


@pytest.mark.parametrize(
    "key", ["calls", "input_tokens", "output_tokens", "seconds", "characters"]
)
def test_invalid_units_do_not_lower_cost(key):
    with pytest.raises(ValueError):
        estimate(**{key: -1})


def test_previous_release_preserves_its_original_call_counts(monkeypatch):
    from pathlib import Path

    from evals import provider_budget

    monkeypatch.setattr(provider_budget, "RELEASE", Path("artifacts/zenith/selection"))
    counts = recorded()
    assert counts["organizer"] == (40, 3911, 247)
    assert counts["panel"] == (181, 18149, 810)


@pytest.mark.parametrize("change", [dict(release="other"), dict(usage_records=0)])
def test_mixed_releases_or_incomplete_usage_are_rejected(monkeypatch, tmp_path, change):
    import json

    from evals import provider_budget

    monkeypatch.setattr(provider_budget, "RELEASE", tmp_path)
    (tmp_path / "live").mkdir()
    (tmp_path / "panel.json").write_text('{"release":"test","suites":[]}')
    row = {"release": "test", "usage_records": 1, "model_calls": 1}
    (tmp_path / "live/official-repeat.json").write_text(json.dumps(row | change))
    with pytest.raises(ValueError, match="incomplete or mixed"):
        recorded()


def test_public_release_call_ledger_matches_the_full_panel():
    from evals import provider_budget

    assert provider_budget.RELEASE.as_posix().endswith("artifacts/diner/release")
    assert recorded() == dict(organizer=(40, 3911, 247), panel=(179, 17768, 789))

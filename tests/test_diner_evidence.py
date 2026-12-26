"""Keep the two cohorts, matched controls and the failed selection gate auditable."""

import json
from pathlib import Path

from evals.receipts import audit, cold_samples

ROOT = Path("artifacts/diner")


def read(run, name):
    path = ROOT / run / (name + ".json")
    audit(path)
    data = json.loads(path.read_text())
    assert data["target"] == "127.0.0.1" and data["release"] == "local"
    assert data["affected"] == 0
    assert data["predicates"]["state"] == {"true": data["turns"]}
    return data


def test_paired_results_do_not_turn_the_reserve_into_replay_credit():
    for suite, control, before, after, size in (
        ("diner", "control", 10, 30, 30),
        ("diner-reserve", "paired", 8, 11, 20),
    ):
        a = read(control, suite)
        b = read("integrated", suite)
        for k in ["checksum", "catalogue", "model", "per_turn_interval_s", "turns"]:
            assert a[k] == b[k]
        assert a["attempted"] == b["attempted"] == size
        assert (a["passed"], b["passed"]) == (before, after)
        assert set(b["failures"]) <= set(a["failures"])
        assert b["runner"].startswith("7d88f92")
    reserve = read("integrated", "diner-reserve")
    assert reserve["passed"] < 19
    assert read("integrated", "official")["failures"] == [5, 15, 20, 29, 34]
    for cohort in ["language", "integrated"]:
        for suite, total in [
            ("diner", 30),
            ("final-transfer", 24),
            ("adversarial", 10),
        ]:
            assert read(cohort, suite)["passed"] == total


def test_local_cold_samples_and_separate_live_readiness():
    cold = json.loads((ROOT / "integrated/cold.json").read_text())
    assert cold["base"] == "http://localhost:8000"
    stats = cold_samples([cold])
    assert stats["passed"] == 9 and stats["max_cls"] <= 0.1
    probes = [
        json.loads(line)
        for line in (ROOT / "live/probe.jsonl").read_text().splitlines()
    ]
    assert len(probes) == 5 and all(
        p["ok"]
        and p["model_available"]
        and p["release_matches"]
        and p["unsigned_mcp_rejected"]
        for p in probes
    )


def test_menu_replays_preserve_the_original_denominators_and_state():
    first = read("discovery-trial", "menu-language")
    partial = read("menu-frames", "menu-language")
    final = read("menu-final", "menu-language")
    assert [r["passed"] for r in (first, partial, final)] == [7, 23, 23]
    assert final["failures"] == partial["failures"] == ["menu-language-22"]
    assert set(final["failures"]) <= set(first["failures"])
    assert first["runner"].startswith("5b4baf6")
    assert partial["runner"].startswith("ad5a23f")
    assert final["runner"].startswith("d46848f")
    for suite, score in [
        ("official", 35),
        ("diner", 30),
        ("adversarial", 10),
        ("final-transfer", 24),
    ]:
        a = read("menu-frames", suite)
        b = read("menu-final", suite)
        assert a["passed"] == b["passed"] == score
        assert a["failures"] == b["failures"]
        assert b["runner"] == final["runner"]
    assert read("menu-final", "official")["failures"] == [5, 15, 20, 29, 34]


def test_new_menu_first_pass_is_paired_with_control_and_fails_selection():
    for suite, base in (
        ("menu-language", "discovery-trial"),
        ("menu-unseen", "menu-control"),
    ):
        control = read(base, suite)
        result = read("menu-final", suite)
        for key in ("checksum", "catalogue", "per_turn_interval_s", "model", "turns"):
            assert control[key] == result[key]
        assert control["attempted"] == result["attempted"] == 24
        assert set(result["failures"]) <= set(control["failures"])
        steps = [
            step
            for line in (ROOT / "menu-final" / f"{suite}.jsonl")
            .read_text()
            .splitlines()
            for step in json.loads(line)["steps"]
        ]
        assert all(step["checks"]["forbid"] for step in steps)
    control = read("menu-control", "menu-unseen")
    result = read("menu-final", "menu-unseen")
    assert control["passed"] == 9
    assert result["passed"] == 14 < 23
    assert set(control["failures"]) - set(result["failures"]) == {
        f"menu-unseen-{number}" for number in (1, 2, 3, 7, 16)
    }

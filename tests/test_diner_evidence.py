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

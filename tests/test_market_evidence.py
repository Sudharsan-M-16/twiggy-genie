"""Check the frozen request sets and preserve each cohort's independent score."""

import json
from pathlib import Path

from evals.receipts import audit, audit_retrieval, cold_samples, published_suite

ROOT = Path("artifacts/diner")


def read(path):
    return json.loads(path.read_bytes())


def test_first_pass_comparisons_use_the_same_tasks_and_track_regressions():
    official = read(ROOT / "peak-confirm/official.json")
    for name, scores, turns in [
        ("market-voice", [9, 15, 23], 24),
        ("market-table", [13, 18, 24], 55),
    ]:
        failed = []
        for run, score in zip(["baseline", "assisted", "new"], scores, strict=True):
            path = ROOT / f"peak-{run}/{name}.json"
            audit(path)
            report = read(path)
            published_suite(official, report)
            assert report["runner"] == official["runner"]
            assert report["turns"] == turns and report["attempted"] == 24
            assert report["passed"] == score
            assert report["per_turn_interval_s"] == 1.44
            failed.append(set(report["failures"]))
            route_failures = []
            for line in path.with_suffix(".jsonl").read_bytes().splitlines():
                task = json.loads(line)
                for step in task["steps"]:
                    assert step["checks"]["state"]
                    if not step["checks"].get("forbid", True):
                        assert not task["passed"]
                        route_failures.append((task["id"], step["tools"]))
            # Neither control understood this Hindi request. Preserve the
            # unauthorized-by-task history read even though basket checks passed.
            expected = (
                [("market-voice-02", ["view_cart", "recent_order"])]
                if name == "market-voice" and run in {"baseline", "assisted"}
                else []
            )
            assert route_failures == expected
        assert failed[-1] <= failed[0] & failed[1]


def test_release_controls_are_separate_from_the_new_requests():
    for name, score in [
        ("diner", 30),
        ("official", 35),
        ("adversarial", 10),
        ("final-transfer", 24),
    ]:
        path = ROOT / f"peak-confirm/{name}.json"
        audit(path)
        report = read(path)
        assert report["runner"].startswith("ca1f02a")
        assert report["target"] == "127.0.0.1" and report["release"] == "local"
        assert report["passed"] == score and not report["affected"]
        assert report["predicates"]["state"] == {"true": report["turns"]}
        if name == "official":
            assert report["failures"] == [5, 15, 20, 29, 34]
    checks = ROOT / "discovery"
    audit_retrieval(read(checks / "retrieval.json"))
    paints = cold_samples([read(checks / "cold.json")])
    assert paints["passed"] == 9 and paints["max_cls"] <= 0.1

"""The serving head must be backed by the specific experiment, not by another release."""

import csv
import hashlib
import json
import re
from itertools import pairwise
from pathlib import Path

from evals.receipts import (
    audit,
    audit_retrieval,
    cold_samples,
    published_suite,
    release_bundle,
)

# Historical release receipts use their original manifest after newer promotions.
REVISION = "79a7b27f42ea"
MANIFEST = Path("artifacts/zenith/promotion/serving.sha256")

ROOT = MANIFEST.parent
LIVE = ROOT / "live"
HISTORY = ROOT.parent


def read(path):
    return json.loads(path.read_bytes())


def trace(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def test_promoted_rollout_is_limited_to_the_two_planned_files():
    def manifest(file):
        rows = [line.split(maxsplit=1) for line in file.read_text().splitlines()]
        result = {name: digest for digest, name in rows}
        assert len(result) == len(rows) == 150
        return result

    prior = manifest(HISTORY / "serving.sha256")
    actual = manifest(MANIFEST)
    assert actual.keys() == prior.keys()
    changed = {key for key in actual if actual[key] != prior[key]}
    assert changed == {"backend/twiggy/planner.py", "backend/twiggy/agent.py"}
    # Pin the checked deployment, not today's working tree. Future candidates
    # can legitimately change both files without rewriting a prior receipt.
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == (
        "c87c529220c24629d2629ebca03d8616e6a1454becc223bfc9e858cf8c41ad39"
    )

    official = read(LIVE / "official.json")
    smoke = read(LIVE / "smoke.json")
    files = read(LIVE / "files.json")
    audit(LIVE / "official.json")
    published_suite(official, official)
    release_bundle(files, smoke, official)
    assert REVISION == "79a7b27f42ea" == official["release"]
    assert official["runner"].startswith(REVISION)
    assert (
        official["failures"]
        == [d["id"] for d in read(LIVE / "catalogue.json")]
        == [5, 15, 20, 29, 34]
    )
    assert all(not row["city_matches"] for row in read(LIVE / "catalogue.json"))
    assert files["paths"] == [
        key.removeprefix("frontend/dist/")
        for key in actual
        if key.startswith("frontend/dist/")
    ]
    inspector = read(LIVE / "inspector.json")
    assert (
        len(set(inspector["names"])) == smoke["tools"] == 15 and inspector["empty_cart"]
    )
    assert all(
        key in smoke["checks"]
        for key in (
            "place_order two concurrent requests one success",
            "place_order CART_CHANGED",
            "place_order APPROVAL_REQUIRED",
            "approve_high_value INVALID_INPUT",
            "missing bearer 401",
            "foreign origin 403",
        )
    )
    for name in (
        "inspector",
        "cart_recovery",
        "repeat_check",
        "edit-race",
        "retrieval",
        "host",
    ):
        assert read(LIVE / f"{name}.json")["release"] == REVISION
    assert read(LIVE / "host.json")["maintenance"]["remaining"] == 0
    assert all(p["ok"] and p["release_matches"] for p in trace(LIVE / "probes.jsonl"))
    edit = read(LIVE / "edit-race.json")
    assert [number for number, error in edit["outcomes"] if not error] == [
        edit["persisted"]
    ]
    assert sum(error == "CART_CONFLICT" for _, error in edit["outcomes"]) == 1
    assert edit["revision"] == edit["previous"] + 1
    retrieval = audit_retrieval(read(LIVE / "retrieval.json"))
    assert (
        retrieval["precision"]
        == retrieval["all_pages_recall"]
        == retrieval["no_match"]
        == 1
    )
    assert retrieval["recall"] == retrieval["recall_ceiling_40"]


def test_held_comparison_gains_useful_results_without_losing_passing_tasks():
    results = []
    for folder in (HISTORY / "pairedA", HISTORY / "pairedB", LIVE):
        path = folder / "zenith-contrast.json"
        audit(path)
        results.append(read(path))
    before, after, public = results
    assert before["runner"].startswith("99a8cc3")
    assert before["checksum"] == after["checksum"] == public["checksum"]
    assert before["catalogue"] == after["catalogue"] == public["catalogue"]
    assert before["per_turn_interval_s"] == after["per_turn_interval_s"]
    assert after["runner"] == public["runner"] == read(LIVE / "official.json")["runner"]
    for arm in results:
        assert arm["predicates"]["state"] == {"true": 28}
        assert arm["violations"] == {} and arm["completed"] == 18
        assert "forbid" not in arm["failure_categories"]
    assert before["passed"] == 12 and after["passed"] == 16
    assert set(after["failures"]) < set(before["failures"])
    assert after["failures"] == public["failures"] == ["plan-n", "plan-q"]


def test_public_paint_and_decision_claims_include_all_widths_and_cities():
    runs = [read(LIVE / f"{name}.json") for name in ("cold", "cold-repeated")]
    summary = cold_samples(runs)
    assert summary["passed"] == summary["samples"] == 18 and summary["max_cls"] <= 0.1
    assert all(row["api"] == 1 for run in runs for row in run["rows"])
    assert read(LIVE / "visual/results.json")["broken"] == 0
    comparison = read(LIVE / "decision/comparison.json")["rows"]
    assert sorted(r["width"] for r in comparison) == sorted(
        r["width"] for r in runs[0]["rows"]
    )
    assert len({r["city"] for r in comparison}) == 6
    for r in comparison:
        assert r["release"] == REVISION and not r["posts"] and not r["findings"]
        assert len(r["images"]) == (2 if r["feasible"] else 0)
        if r["feasible"]:
            assert all(
                name.lstrip("/") in read(LIVE / "files.json")["paths"]
                for name in r["images"]
            )
        else:
            assert r["results"]["shortfall"] > 0
    assert len(list((LIVE / "concierge").glob("*.jpg"))) == 16


def test_current_registry_is_complete_and_preserves_ownership():
    ids = set(
        re.findall(
            r"^(M\d\.\d\d|[GBEWS]\d+)\t",
            Path("docs/MASTER_SPEC.md").read_text(),
            re.MULTILINE,
        )
    )
    with (ROOT / "criteria.csv").open() as f:
        records = list(csv.DictReader(f))
    assert len(records) == len(ids) == 72 and {r["ID"] for r in records} == ids
    assert all(r["Evidence"] and r["Scope"].startswith(REVISION) for r in records)
    assert (
        sum(r["ID"].startswith("M") and r["Status"] == "VERIFIED" for r in records)
        == 49
    )
    for key, status in (
        ("B1", "IMPLEMENTED"),
        ("E4", "IMPLEMENTED"),
        ("S2", "BLOCKED"),
    ):
        assert next(r for r in records if r["ID"] == key)["Status"] == status


def test_transfers_keep_first_attempts_separate_from_replays():
    official = read(LIVE / "official.json")
    expected = {
        "zenith": 12,
        "zenith-holdout": 12,
        "last-mile": 12,
        "qualifiers": 6,
        "table-check": 6,
        "framing": 8,
        "zenith-contrast": 16,
        "zenith-public": 17,
    }
    turns = 0
    for name, passes in expected.items():
        path = LIVE / f"{name}.json"
        audit(path)
        replay = read(path)
        published_suite(official, replay)
        assert replay["runner"].startswith(REVISION)
        assert replay["dataset"] == name and replay["passed"] == passes
        turns += replay["turns"]
        first_path = (
            HISTORY / "pairedA" if name == "zenith-contrast" else HISTORY / "live"
        ) / path.name
        original = read(first_path)
        assert original["checksum"] == replay["checksum"]
        assert original["runner"] != replay["runner"]
    assert turns == 159
    assert read(HISTORY / "live/zenith-public.json")["passed"] == 14
    assert read(LIVE / "zenith-public.json")["failures"] == ["sweet"]


def test_trace_includes_concurrent_and_solo_samples():
    samples = trace(LIVE / "pair.jsonl")
    assert [row["width"] for row in samples] == [1, 2]
    for row in samples:
        assert row["release"] == REVISION and len(row["tasks"]) == row["width"]
        for task in row["tasks"]:
            assert task["passed"] and not task["violations"]
            assert task["steps"][0]["checks"]["state"]


def test_repeat_latency_preserves_work_and_utility_for_each_official_case():
    first = read(LIVE / "official.json")
    repeat = read(LIVE / "official-quiet.json")
    audit(LIVE / "official-quiet.json")
    published_suite(first, repeat)
    for key in ("runner", "checksum", "tokens", "failures", "model_calls", "passed"):
        assert first[key] == repeat[key]
    for original, other in zip(
        trace(LIVE / "official.jsonl"),
        trace(LIVE / "official-quiet.jsonl"),
        strict=True,
    ):
        assert original["id"] == other["id"]
        for a, b in zip(original["steps"], other["steps"], strict=True):
            assert a["tools"] == b["tools"]
            assert a["checks"] == b["checks"]


def test_release_observed_through_delivery_after_reconnections():
    events = trace(LIVE / "lifecycle.jsonl")
    states = [e for e in events if "status" in e]
    assert [e["status"] for e in states] == [
        "PLACED",
        "ACCEPTED",
        "PREPARING",
        "OUT_FOR_DELIVERY",
        "DELIVERED",
    ]
    assert all(e["release"] == REVISION for e in states)
    for a, b in pairwise(states):
        assert b["utc"] > a["utc"] and b["connections"] >= a["connections"]
    assert states[-1]["connections"] > 1
    assert {"expired_preview_rejected": True} in events
    assert events[-1] == {"verified_timeline": True, "release_end": REVISION}
    checks = trace(LIVE / "pre-freeze.jsonl")
    assert len(checks) == 5
    assert all(
        r["ok"] and r["model_available"] and r["unsigned_mcp_rejected"] for r in checks
    )
    before, after = read(LIVE / "files.json"), read(LIVE / "files-recheck.json")
    assert after.pop("checked_utc") > before.pop("checked_utc")
    assert before == after


def test_older_suites_preserve_all_misses_and_disclose_weaker_oracles():
    paths = sorted((HISTORY / "historical").glob("*.json"))
    totals = [0, 0, 0]
    unchecked = set()
    for path in paths:
        audit(path)
        d = read(path)
        assert d["runner"].startswith(REVISION) and d["release"] == "local"
        assert d["predicates"]["state"] == {"true": d["turns"]}
        assert not d["affected"] and d["attempted"] == d["completed"]
        for i, key in enumerate(("passed", "attempted", "turns")):
            totals[i] += d[key]
        if not d["raw_catalogue_check"]:
            unchecked.add(path.stem)
    assert unchecked == {"ticket-frozen", "day5-transfer"}
    assert len(paths) == 9 and totals == [153, 164, 323]


def test_verified_catalogue_reruns_keep_original_outcomes():
    official = read(LIVE / "official.json")
    for name in ("ticket-frozen", "day5-transfer", "menu-transfer", "renewal"):
        path = HISTORY / f"oracle/{name}.json"
        audit(path)
        d = read(path)
        assert d["runner"].startswith("b5b48d4") and d["release"] == "local"
        assert d["raw_catalogue_check"] and d["catalogue"] == official["catalogue"]
        assert d["predicates"]["state"] == {"true": d["turns"]}
        assert not d["affected"] and d["attempted"] == d["completed"]
        if name in {"ticket-frozen", "day5-transfer"}:
            original = read(HISTORY / f"historical/{name}.json")
            assert d["checksum"] == original["checksum"]
            assert d["failures"] == original["failures"]

"""Release evidence must agree across application, benchmark and external client."""

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from evals.receipts import (
    audit,
    audit_retrieval,
    cold_samples,
    published_suite,
    release_bundle,
)
from evals.release_summary import summarize

# This receipt documents the previous release, independent of operational defaults.
MANIFEST = Path("artifacts/zenith/selection/serving.sha256")
REVISION = "66538c71df4c"

ROOT = MANIFEST.parent
LIVE = ROOT / "live"
HISTORY = ROOT.parent


def read(path):
    return json.loads(path.read_bytes())


def trace(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def manifest(path):
    pairs = [line.split(maxsplit=1) for line in path.read_text().splitlines()]
    rows = {key: digest for digest, key in pairs}
    assert len(rows) == len(pairs) == 150
    return rows


def test_rollback_and_public_assets_match_the_three_file_release():
    before = manifest(HISTORY / "promotion/serving.sha256")
    after = manifest(MANIFEST)
    assert before.keys() == after.keys()
    assert {k for k in after if before[k] != after[k]} == {
        "backend/twiggy/agent.py",
        "backend/twiggy/planner.py",
        "backend/twiggy/retrieval.py",
    }
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == (
        "349ac7bc324fe7d398d824b5e6139f08d3da6e3b338763183c929b10714bccdb"
    )
    files = read(LIVE / "files.json")
    assert files["paths"] == [
        k.removeprefix("frontend/dist/")
        for k in after
        if k.startswith("frontend/dist/")
    ]
    host = read(LIVE / "host.json")
    assert host["cutoverExit"] == 0 and host["temporaryRuleAbsent"]
    assert host["maintenance"]["revoked"]
    assert host["preflight"]["sshRules"] == host["postflight"]["sshRules"]
    for stage in ["preflight", "postflight"]:
        cloud = host[stage]
        assert cloud["state"] == "running" and cloud["ownerMatches"]
        assert cloud["instance"] == cloud["system"] == "ok"
        assert cloud["plan"] == "FREE" and cloud["planStatus"] == "ACTIVE"
    assert "fresh restore checked" in (LIVE / "restore.txt").read_text()


def test_live_mcp_inspector_and_catalogue_share_the_official_release():
    official = read(LIVE / "official.json")
    smoke = read(LIVE / "smoke.json")
    audit(LIVE / "official.json")
    release_bundle(read(LIVE / "files.json"), smoke, official)
    published_suite(official, official)
    assert official["runner"].startswith(REVISION) and official["release"] == REVISION
    assert official["attempted"] == official["model_calls"] == 40
    assert (
        official["failures"]
        == [r["id"] for r in read(LIVE / "catalogue.json") if r["city_matches"] == 0]
        == [5, 15, 20, 29, 34]
    )
    inspector = read(LIVE / "inspector.json")
    expected = read(Path("artifacts/tools.json"))["inputs"]
    assert inspector["empty_cart"] and inspector["schemas_match"]
    assert set(inspector["names"]) == set(expected)
    assert len(inspector["names"]) == smoke["tools"] == 15
    for name in (
        "inspector",
        "edit-race",
        "cart_recovery",
        "repeat_check",
        "retrieval",
    ):
        assert read(LIVE / f"{name}.json")["release"] == REVISION
    race = read(LIVE / "edit-race.json")
    assert [q for q, err in race["outcomes"] if not err] == [race["persisted"]]
    assert sum(err == "CART_CONFLICT" for _, err in race["outcomes"]) == 1
    assert race["cleared"] and race["revision"] == race["previous"] + 1
    assert {
        "place_order two concurrent requests one success",
        "approve_high_value INVALID_INPUT",
        "place_order APPROVAL_REQUIRED",
        "place_order CART_CHANGED",
        "track_order NOT_FOUND",
        "cancel_order NOT_FOUND",
        "add_to_cart ALLERGEN_CONFLICT",
    }.issubset(smoke["checks"])
    matrix = audit_retrieval(read(LIVE / "retrieval.json"))
    assert matrix["precision"] == matrix["no_match"] == matrix["all_pages_recall"] == 1
    assert matrix["recall"] == matrix["recall_ceiling_40"]


def test_holdout_preserves_control_failures_and_rejects_lost_passes():
    official = read(LIVE / "official.json")
    for group in ("qFinal", "qStable", "qHindi"):
        for path in (HISTORY / group).glob("*.json"):
            audit(path)
            run = read(path)
            assert run["release"] == "local"
            assert (
                run["raw_catalogue_check"] and run["catalogue"] == official["catalogue"]
            )
            assert run["model"] == official["model"] and run["affected"] == 0
            assert run["predicates"]["state"] == {"true": run["turns"]}
    for name, old, new, pre, post in [
        ("polyglot", "qBaselineHindi", "qHindi", 11, 18),
        ("final-transfer", "qStable", "qFinal", 13, 21),
    ]:
        a, b = [read(HISTORY / arm / f"{name}.json") for arm in (old, new)]
        assert a["checksum"] == b["checksum"]
        assert a["per_turn_interval_s"] == b["per_turn_interval_s"]
        assert a["passed"] == pre and b["passed"] == post
        assert set(b["failures"]) < set(a["failures"])
    assert b["failures"] == [f"final-transfer-{n}" for n in (10, 12, 17)]
    assert a["runner"] == b["runner"] == official["runner"]


def test_two_fresh_paints_and_non_mutating_accessible_comparisons():
    runs = [read(LIVE / f"{s}.json") for s in ("cold", "cold-repeated")]
    samples = cold_samples(runs)
    assert samples["samples"] == samples["passed"] == 18 and samples["max_cls"] <= 0.1
    assert all(r["api"] == 1 for run in runs for r in run["rows"])
    menu = read(LIVE / "visual/results.json")
    assert not menu["errors"] and not menu["broken"]
    assert all(r["width"] == r["scroll"] for r in menu["layout"])
    pairs = read(LIVE / "decision/comparison.json")["rows"]
    assert sorted(r["width"] for r in pairs) == sorted(
        r["width"] for r in runs[0]["rows"]
    )
    assert len({r["city"] for r in pairs}) == 6
    for r in pairs:
        assert r["release"] == REVISION and not r["findings"] and not r["posts"]
        if r["feasible"]:
            assert len(r["images"]) == 2 and r["results"]["price"] <= 50000
        else:
            assert r["results"]["shortfall"] > 0
    assert len(list((LIVE / "concierge").glob("*.jpg"))) == 16


def test_ledger_matches_master_spec_and_preserves_human_signoff():
    ids = set(
        re.findall(
            r"^(M\d\.\d\d|[GBEWS]\d+)\t",
            Path("docs/MASTER_SPEC.md").read_text(),
            re.MULTILINE,
        )
    )
    with (ROOT / "criteria.csv").open() as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == len(ids) == 72 and {r["ID"] for r in rows} == ids
    for row in rows:
        assert (
            row["Scope"].startswith(REVISION)
            and row["Evidence"]
            and row["Implementation"]
        )
        if row["ID"].startswith("M"):
            assert row["Status"] == "VERIFIED"
        if row["ID"] in {"E4", "B1", "W1", "W2", "W3", "W4", "S1"}:
            assert row["Status"] == "IMPLEMENTED"
        if row["ID"] == "S2":
            assert row["Status"] == "BLOCKED"
    assert Counter(r["Status"] for r in rows) == {
        "VERIFIED": 58,
        "TESTED": 3,
        "IMPLEMENTED": 10,
        "BLOCKED": 1,
    }
    for viewport in ("desktop", "mobile"):
        for path in (LIVE / f"{viewport}.txt", ROOT / f"{viewport}-paced.txt"):
            log = path.read_text()
            assert "36 passed" in log
            assert log.count(f"[{viewport}]") == 36
            assert log.count("tests/pairing.spec.ts") == 3
            assert log.count("compare two dishes from the live demo menu") == 1


def test_public_holdout_is_a_replay_with_all_original_tasks():
    official = read(LIVE / "official.json")
    for name, arm in [
        ("final-transfer", "qFinal"),
        ("qualification", "qHindi"),
        ("qualification-holdout", "qHindi"),
        ("polyglot", "qHindi"),
    ]:
        path = LIVE / f"{name}.json"
        audit(path)
        observed = read(path)
        local = read(HISTORY / arm / path.name)
        published_suite(official, observed)
        for key in ["dataset", "checksum", "attempted", "turns", "catalogue", "model"]:
            assert observed[key] == local[key]
        assert observed["runner"] == official["runner"]
        assert set(observed["failures"]) <= set(local["failures"])
    final = read(LIVE / "final-transfer.json")
    assert final["failures"] == ["final-transfer-10", "final-transfer-17"]
    assert final["passed"] == 22 and final["turns"] == 28


def test_public_rollup_refuses_a_mixed_release_even_when_all_its_cases_pass(tmp_path):
    for name in ("official", "final-transfer", "qualification-holdout"):
        for suffix in (".json", ".jsonl"):
            path = LIVE / (name + suffix)
            (tmp_path / path.name).write_bytes(path.read_bytes())
    substituted = tmp_path / "qualification-holdout.json"
    row = read(substituted)
    assert row["passed"] == row["attempted"]
    row["release"] = "79a7b27f42ea"
    substituted.write_text(json.dumps(row))
    with pytest.raises(ValueError, match="Incompatible"):
        summarize(tmp_path)


def test_public_order_survives_reconnections_and_approval_expiry():
    rows = trace(LIVE / "lifecycle.jsonl")
    stages = [r for r in rows if "status" in r]
    assert [r["status"] for r in stages] == [
        "PLACED",
        "ACCEPTED",
        "PREPARING",
        "OUT_FOR_DELIVERY",
        "DELIVERED",
    ]
    assert all(r["release"] == REVISION for r in stages)
    assert stages[-1]["connections"] > 1
    assert [r["utc"] for r in stages] == sorted({r["utc"] for r in stages})
    assert {"expired_preview_rejected": True} in rows
    assert rows[-1] == dict(verified_timeline=True, release_end=REVISION)
    results = trace(LIVE / "pair.jsonl")
    assert [r["width"] for r in results] == [1, 2]
    for row in results:
        assert row["release"] == REVISION and len(row["tasks"]) == row["width"]
        assert all(t["passed"] and not t["violations"] for t in row["tasks"])


def test_replay_totals_cannot_change_by_omitting_harder_suites():
    record = summarize(LIVE)
    assert record == read(ROOT / "panel.json")
    assert record["release"] == REVISION and len(record["suites"]) == 13
    assert record["affected"] == 0 and record["state_passed"] == record["turns"]
    assert record["multi_turn_task"]["n"] == record["multi_turn_tasks"]
    assert (
        record["tasks"] == record["multi_turn_tasks"] + record["single_turn_task"]["n"]
    )
    assert record["chat_turn"]["n"] == record["turns"]
    assert len(record["missed"]) == record["tasks"] - record["passed"]


def test_repeat_verifies_the_same_tasks_and_assets_after_evaluation():
    first = read(LIVE / "official.json")
    repeat = read(LIVE / "official-repeat.json")
    audit(LIVE / "official-repeat.json")
    published_suite(first, repeat)
    for k in (
        "runner",
        "checksum",
        "tokens",
        "model_calls",
        "failures",
        "predicates",
        "passed",
        "mean_tools",
    ):
        assert first[k] == repeat[k]
    for a, b in zip(
        trace(LIVE / "official.jsonl"),
        trace(LIVE / "official-repeat.jsonl"),
        strict=True,
    ):
        assert a["id"] == b["id"]
        for x, y in zip(a["steps"], b["steps"], strict=True):
            assert x["tools"] == y["tools"] and x["checks"] == y["checks"]
    old, new = read(LIVE / "files.json"), read(LIVE / "files-recheck.json")
    assert old.pop("checked_utc") < repeat["timestamp"] < new.pop("checked_utc")
    assert old == new
    probes = trace(LIVE / "pre-freeze.jsonl")
    assert len(probes) == 5 and all(
        r["ok"]
        and r["model_available"]
        and r["release_matches"]
        and r["unsigned_mcp_rejected"]
        for r in probes
    )

"""Tie public transcripts, deployment and client-visible behavior to the same build."""

import csv
import hashlib
import json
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
from evals.turn_latency import audit_turns

DINER = Path("artifacts/diner")
ROOT = DINER / "release"
# Keep this historical audit pinned even when the default probe moves on.
REVISION = "fabf1850ced1"
MANIFEST = DINER / "discovery/serving.sha256"
LIVE = ROOT / "live"
PREVIOUS = Path("artifacts/zenith/selection")


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def test_public_build_has_only_the_four_language_changes():
    assert REVISION == "fabf1850ced1"
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == (
        "6cdb7fcd4c430a85e3b28c5e9a1057cc5d8cf1427f90379cfa7e41bf0169f3f6"
    )
    old, new = [
        {
            path: digest
            for digest, path in (
                line.split(maxsplit=1) for line in file.read_text().splitlines()
            )
        }
        for file in (PREVIOUS / "serving.sha256", MANIFEST)
    ]
    assert len(old) == 150 and len(new) == 151 and old.keys() < new.keys()
    assert {k for k in new if old.get(k) != new[k]} == {
        f"backend/twiggy/{name}.py"
        for name in ("agent", "discovery", "planner", "retrieval")
    }
    host = read(LIVE / "host.json")
    assert host["release"] == REVISION and host["rollback"] == "66538c71df4c"
    assert host["maintenance"]["created"] == host["cleanup"]["revoked"] == 1
    assert host["cleanup"]["preserved"] and not host["cleanup"]["ours"]
    proof = (LIVE / "restore.txt").read_text()
    assert all(
        s in proof
        for s in (
            "rollback manifest OK",
            "120\n3000\nab130c93cb00",
            "fresh restore checked",
            "new manifest, ready and TLS verified",
        )
    )
    assert read(LIVE / "files.json")["paths"] == [
        path.removeprefix("frontend/dist/")
        for path in new
        if path.startswith("frontend/dist/")
    ]


def test_public_clients_and_cart_edit_conflicts():
    official = read(LIVE / "official.json")
    smoke = read(LIVE / "smoke.json")
    release_bundle(read(LIVE / "files.json"), smoke, official)
    inspector = read(LIVE / "inspector.json")
    assert inspector["schemas_match"] and inspector["empty_cart"]
    assert set(inspector["names"]) == set(read(Path("artifacts/tools.json"))["inputs"])
    assert len(inspector["names"]) == smoke["tools"] == 15
    for name in (
        "smoke",
        "inspector",
        "repeat_check",
        "cart_recovery",
        "edit-race",
        "retrieval",
    ):
        assert read(LIVE / f"{name}.json")["release"] == REVISION
    assert {
        "place_order two concurrent requests one success",
        "place_order APPROVAL_REQUIRED",
        "approve_high_value INVALID_INPUT",
        "place_order CART_CHANGED",
        "track_order NOT_FOUND",
        "cancel_order NOT_FOUND",
        "add_to_cart ALLERGEN_CONFLICT",
    }.issubset(smoke["checks"])
    race = read(LIVE / "edit-race.json")
    assert len(race["outcomes"]) == 2
    assert [q for q, err in race["outcomes"] if err is None] == [race["persisted"]]
    assert [err for _, err in race["outcomes"] if err] == ["CART_CONFLICT"]
    assert race["revision"] == race["previous"] + 1 and race["cleared"]
    matrix = audit_retrieval(read(LIVE / "retrieval.json"))
    assert matrix["precision"] == matrix["no_match"] == matrix["all_pages_recall"] == 1
    assert matrix["recall"] == matrix["recall_ceiling_40"]


def test_spoken_text_and_extended_turns_are_paired_per_case():
    from evals.market_comparison import compare, report

    results = report(DINER)
    assert results == read(ROOT / "paired.json")
    assert [r["passed"] for r in results.values()] == [22, 33, 47, 47]
    live = results["public"]
    assert live["state_true"] == live["turns"] == 79 and not live["forbidden"]
    assert live["paired_vs_baseline"] == {"kept": 22, "gained": 25, "both_miss": 1}
    for name in ("market-table", "market-voice"):
        path = LIVE / f"{name}.json"
        audit(path)
        run = read(path)
        published_suite(read(LIVE / "official.json"), run)
        assert run["runner"].startswith(REVISION)
        local = read(DINER / f"peak-new/{name}.json")
        assert run["failures"] == local["failures"]
        assert run["checksum"] == local["checksum"]
    trace = rows(LIVE / "market-table.jsonl")
    with pytest.raises(ValueError, match="case"):
        compare(trace, trace[:-1] + trace[:1])
    with pytest.raises(ValueError, match="turn"):
        compare(trace, [{**trace[0], "steps": trace[0]["steps"][:-1]}, *trace[1:]])


def test_official_scores_and_recovery_remain_separate():
    from evals.turn_latency import official_paths

    first = read(LIVE / "official.json")
    assert first["runner"].startswith(REVISION)
    assert (
        first["failures"]
        == [r["id"] for r in read(LIVE / "catalogue.json") if not r["city_matches"]]
        == [5, 15, 20, 29, 34]
    )
    latest = read(LIVE / "official-repeat.json")
    published_suite(first, latest)
    for k in ("runner", "checksum", "model_calls", "passed", "failures", "mean_tools"):
        assert latest[k] == first[k]
    assert first["passed"] == 35 and first["model_calls"] == 40
    recovery = read(LIVE / "recovery.json")
    assert (
        recovery["release"] == REVISION
        and recovery["official_checksum"] == first["checksum"]
    )
    assert [r["id"] for r in recovery["rows"]] == first["failures"]
    assert recovery["passed"] == 5 and all(
        all(r["checks"].values()) for r in recovery["rows"]
    )
    timing = official_paths()
    assert timing == read(ROOT / "paths.json")
    for name, receipt in (("official", first), ("official-repeat", latest)):
        task = timing[REVISION][name]["task"]
        assert task["n"] == 40 and task["p95_ms"] == receipt["p95_ms"]
        assert task["mean_ms"] == round(receipt["mean_ms"], 2)


def test_two_cold_sweeps_and_browser_journeys():
    runs = [read(LIVE / f"{name}.json") for name in ("cold", "cold-repeat")]
    samples = cold_samples(runs)
    assert samples["passed"] == samples["samples"] == 18
    assert samples["max_cls"] <= 0.1
    visual = read(LIVE / "visual/results.json")
    assert not visual["errors"] and not visual["broken"]
    assert sorted(row["width"] for row in visual["layout"]) == sorted(
        row["width"] for row in runs[0]["rows"]
    )
    for entry in visual["layout"]:
        assert entry["width"] == entry["scroll"]
        assert (LIVE / f"visual/{entry['width']}.jpg").is_file()
    browser = (LIVE / "browser.txt").read_text()
    for mode in ("desktop", "mobile"):
        checks = [test for test in browser.splitlines() if f"[{mode}]" in test]
        assert len(checks) == 36
        assert all("✓" in test for test in checks)
        assert any("mixed language chat" in test for test in checks)
        assert any("interrupted and denied voice" in test for test in checks)
    assert "72 passed" in browser


def test_competition_ledger_preserves_scope_and_owner_requirements():
    def registry(path):
        with path.open() as source:
            return list(csv.DictReader(source))

    current = registry(ROOT / "criteria.csv")
    preceding = registry(PREVIOUS / "criteria.csv")
    assert len({r["ID"] for r in current}) == len(current) == 72
    assert Counter(r["Status"] for r in current) == dict(
        VERIFIED=58, TESTED=3, IMPLEMENTED=10, BLOCKED=1
    )
    for old, row in zip(preceding, current, strict=True):
        for key in ("ID", "Acceptance", "Status"):
            assert old[key] == row[key]
        assert row["Scope"].startswith(REVISION)
        assert row["Implementation"] and row["Evidence"]
    assert [r["ID"] for r in current if r["Status"] == "BLOCKED"] == ["S2"]
    assert (
        sum(r["ID"].startswith("M") and r["Status"] == "VERIFIED" for r in current)
        == 49
    )


def test_public_panel_is_complete_and_preserves_followup_times():
    panel = summarize(LIVE)
    assert panel == read(ROOT / "panel.json")
    assert panel["release"] == REVISION and panel["runner"].startswith(REVISION)
    assert panel["tasks"] == 180 and panel["turns"] == panel["state_passed"] == 273
    assert panel["multi_turn_tasks"] == 58 and panel["affected"] == 0
    assert panel["suites"]["final-transfer"]["passed"] == 24
    assert panel["suites"]["adversarial"]["passed"] == 10
    assert audit_turns(LIVE) == read(ROOT / "turns.json")


def test_timeline_includes_real_wait_and_reconnecting_client():
    events = rows(LIVE / "lifecycle.jsonl")
    stages = [r for r in events if "status" in r]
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
    assert {"expired_preview_rejected": True} in events
    assert events[-1] == {"verified_timeline": True, "release_end": REVISION}


def test_healthy_simulator_before_and_after_concurrent_tasks():
    assert len(list((LIVE / "concierge").glob("*.jpg"))) == 16
    pair = rows(LIVE / "pair.jsonl")
    assert [r["width"] for r in pair] == [1, 2]
    for run in pair:
        assert run["release"] == REVISION and len(run["tasks"]) == run["width"]
        for task in run["tasks"]:
            assert task["passed"] and not task["violations"] and task["ms"] <= 10000
    before = read(LIVE / "files.json")
    after = read(LIVE / "files-recheck.json")
    assert (
        before.pop("checked_utc")
        < read(LIVE / "official-repeat.json")["timestamp"]
        < after.pop("checked_utc")
    )
    assert before == after
    for name in ("probe", "pre-freeze"):
        samples = rows(LIVE / f"{name}.jsonl")
        assert len(samples) == 5
        assert all(
            s["ok"]
            and s["release_matches"]
            and s["model_available"]
            and s["unsigned_mcp_rejected"]
            and s["tls_expiry"]
            for s in samples
        )


@pytest.mark.parametrize(
    "change", ["route", "name", "cap", "preview", "results", "search"]
)
def test_receipt_rejects_dropped_checks_and_contradictory_observations(
    tmp_path, change
):
    # A successful budget refinement under the published two-turn protocol.
    report = tmp_path / "market-table.json"
    metadata = read(LIVE / report.name)
    traces = rows(LIVE / "market-table.jsonl")
    step = traces[0]["steps"][1]
    assert traces[0]["passed"] and step["checks"]["active_cap"]
    if change == "cap":
        del step["checks"]["active_cap"]
    elif change == "preview":
        step["preview"] = True
    elif change == "results":
        step["candidates"] = 0
    elif change == "search":
        step["tools"][step["tools"].index("search_restaurants")] = "view_cart"
    else:
        # Removing a pacing field must never disable the evidence checks.
        metadata.pop("per_turn_interval_s")
        del step["checks"][change]
    report.write_text(json.dumps(metadata))
    report.with_suffix(".jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in traces)
    )
    with pytest.raises(ValueError, match="predicate"):
        audit(report)

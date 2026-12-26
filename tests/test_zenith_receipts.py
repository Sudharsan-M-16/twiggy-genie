"""Recompute serving evidence separately from earlier competition releases."""

import csv
import json
import re
from pathlib import Path

import pytest

from evals.receipts import (
    audit,
    audit_retrieval,
    cold_samples,
    published_suite,
    release_bundle,
)

REVISION = "dbaa5a4da2bf"
MANIFEST = Path("artifacts/zenith/serving.sha256")
ROOT = MANIFEST.parent
LIVE = ROOT / "live"


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def test_receipt_cannot_hide_a_forbidden_tool(tmp_path):
    path = tmp_path / "zenith.json"
    path.write_bytes((LIVE / path.name).read_bytes())
    traces = rows(LIVE / "zenith.jsonl")
    step = next(task for task in traces if task["id"] == "range")["steps"][-1]
    assert step["checks"]["forbid"]
    # Keep the tool count, checks and summary intact but change one observed operation.
    step["tools"][-1] = "add_to_cart"
    path.with_suffix(".jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in traces)
    )
    with pytest.raises(ValueError, match="forbidden tool"):
        audit(path)


def test_public_evaluation_matches_frozen_inputs_and_preserves_first_failures():
    public = read(LIVE / "official.json")
    assert public["release"] == REVISION == "dbaa5a4da2bf"
    misses = [5, 15, 20, 29, 34]
    diagnostic = read(LIVE / "catalogue.json")
    assert [r["id"] for r in diagnostic] == misses
    assert all(r["after_profile_before_price"] == 0 for r in diagnostic)
    for name, passed in (
        ("first", 5),
        ("repaired", 12),
        ("holdout", 12),
        ("rejected", 28),
    ):
        audit(ROOT / f"{name}.json")
        assert read(ROOT / f"{name}.json")["passed"] == passed
    assert [
        t["id"]
        for t in rows(ROOT / "first.jsonl")
        if any("forbid" in s["failed"] for s in t["steps"])
    ] == ["range"]
    for name in (
        "official",
        "zenith",
        "zenith-holdout",
        "framing",
        "qualifiers",
        "table-check",
        "last-mile",
    ):
        path = f"{name}.json"
        audit(ROOT / "candidate" / path)
        audit(LIVE / path)
        local, remote = read(ROOT / "candidate" / path), read(LIVE / path)
        published_suite(public, remote)
        assert local["checksum"] == remote["checksum"]
        assert local["runner"] == remote["runner"] == public["runner"]
        assert local["failures"] == (misses if name == "official" else [])
        assert remote["failures"] == (
            ["evening"] if name == "framing" else local["failures"]
        )
        assert not remote["failure_categories"].get("forbid")
    metrics = audit_retrieval(read(LIVE / "retrieval.json"))
    assert metrics["recall"] == metrics["recall_ceiling_40"]
    assert (
        metrics["precision"] == metrics["all_pages_recall"] == metrics["no_match"] == 1
    )
    assert metrics["unsafe"] == metrics["all_pages_unsafe"] == metrics["unknown"] == 0


def test_zenith_public_contract_includes_isolation_and_compare_and_set():
    paths = [
        line.split("  frontend/dist/")[1]
        for line in MANIFEST.read_text().splitlines()
        if "  frontend/dist/" in line
    ]
    smoke = read(LIVE / "smoke.json")
    assert smoke["release"] == REVISION
    for name in ("files", "files-recheck"):
        receipt = read(LIVE / f"{name}.json")
        release_bundle(receipt, smoke, read(LIVE / "official.json"))
        assert receipt["paths"] == paths
    assert len(paths) == 116
    inspector = read(LIVE / "inspector.json")
    assert (
        inspector["empty_cart"] and len(set(inspector["names"])) == smoke["tools"] == 15
    )
    for name in (
        "inspector",
        "edit-race",
        "host",
        "retrieval",
        "cart_recovery",
        "repeat_check",
    ):
        assert read(LIVE / f"{name}.json")["release"] == REVISION
    race = read(LIVE / "edit-race.json")
    assert [q for q, error in race["outcomes"] if not error] == [race["persisted"]]
    assert sum(error == "CART_CONFLICT" for _, error in race["outcomes"]) == 1
    assert race["cleared"] and race["revision"] == race["previous"] + 1
    probes = rows(LIVE / "probes.jsonl")
    assert len(probes) == 5 and all(
        p["ok"] and p["unsigned_mcp_rejected"] for p in probes
    )
    assert read(LIVE / "host.json")["summary"]["zenith_rules"] == 0
    bursts = rows(LIVE / "pair.jsonl")
    assert [b["width"] for b in bursts] == [1, 2]
    for burst in bursts:
        assert burst["release"] == REVISION and len(burst["tasks"]) == burst["width"]
        assert all(t["passed"] and not t["violations"] for t in burst["tasks"])


def test_public_comparison_does_not_post_or_mask_cold_miss():
    samples = cold_samples(
        [
            read(LIVE / name)
            for name in ("cold.json", "cold-repeated.json", "cold-isolated.json")
        ]
    )
    assert samples["misses"] == [(2, 1920, 2592)]
    assert samples["passed"] == 26 and samples["max_cls"] <= 0.1
    widths = [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920]
    comparison = read(LIVE / "decision-loaded/comparison.json")["rows"]
    assert [row["width"] for row in comparison] == widths
    assert len({r["city"] for r in comparison}) == 6
    for row in comparison:
        assert row["release"] == REVISION and row["posts"] == 0 and not row["findings"]
        if row["feasible"]:
            assert len(set(row["images"])) == 2 and row["results"]["price"] <= 50000
        else:
            assert not row["images"] and row["results"]["shortfall"] > 0
    layout = read(LIVE / "layout/results.json")
    assert not layout["errors"] and not layout["broken"]
    assert all(r["scroll"] <= r["width"] for r in layout["layout"])
    for device in ("desktop", "mobile"):
        assert "36 passed" in (LIVE / f"{device}.txt").read_text()


def test_zenith_criterion_scope_is_release_bound():
    ids = set(
        re.findall(
            r"^(M\d\.\d\d|[GBEWS]\d+)\t",
            Path("docs/MASTER_SPEC.md").read_text(),
            re.MULTILINE,
        )
    )
    with (ROOT / "criteria.csv").open() as f:
        criteria = list(csv.DictReader(f))
    statuses = {r["ID"]: r["Status"] for r in criteria}
    assert len(criteria) == len(ids) == 72 and set(statuses) == ids
    assert all(r["Evidence"] and r["Scope"].startswith(REVISION) for r in criteria)
    assert statuses["B1"] == "IMPLEMENTED" and statuses["S2"] == "BLOCKED"


def test_zenith_first_public_transfer_and_full_reconnected_tracking():
    path = LIVE / "zenith-public.json"
    audit(path)
    fresh = read(path)
    published_suite(read(LIVE / "official.json"), fresh)
    assert fresh["failures"] == ["break", "sweet", "printed", "kitchen"]
    assert fresh["turns"] == 29 and fresh["passed"] == 14
    baseline = ROOT / "candidate/postfreeze.json"
    audit(baseline)
    assert read(baseline)["failures"] == fresh["failures"]
    track = rows(LIVE / "lifecycle-full.jsonl")
    assert [event["status"] for event in track if "status" in event] == [
        "PLACED",
        "ACCEPTED",
        "PREPARING",
        "OUT_FOR_DELIVERY",
        "DELIVERED",
    ]
    assert any(e.get("expired_preview_rejected") for e in track)
    assert all(e.get("release", REVISION) == REVISION for e in track)
    assert track[-2]["connections"] > 1
    assert track[-1] == {"verified_timeline": True, "release_end": REVISION}

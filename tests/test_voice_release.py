"""Verify the latest public bundle and retain the original benchmark denominator."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from evals.receipts import audit, release_bundle
from evals.recovery import REPORT
from scripts.check_release import MANIFEST, REVISION

BASE = Path("artifacts/voice-review")
LIVE = BASE / "live"


def read(name):
    return json.loads((LIVE / name).read_text())


def test_ui_release_scope_and_identity():
    def manifest(path):
        return {
            f: d
            for d, f in (
                line.split(maxsplit=1) for line in path.read_text().splitlines()
            )
        }

    prior = manifest(Path("artifacts/diner/discovery/serving.sha256"))
    build = manifest(MANIFEST)
    assert REVISION == "dcf657784711"
    assert len(build) == 153 and len(prior) == 151
    for f in prior.keys() | build.keys():
        if not f.startswith("frontend/dist/"):
            assert prior[f] == build[f]
    assets = read("assets.json")
    assert assets["paths"] == [
        f.removeprefix("frontend/dist/")
        for f in build
        if f.startswith("frontend/dist/")
    ]
    assert len(assets["paths"]) == 118
    for f in ("ready", "cities", "assets", "mcp", "official", "recovery"):
        assert read(f + ".json")["release"] == REVISION
    assert len(read("cities.json")["rows"]) == 6
    probes = [json.loads(s) for s in (LIVE / "probes.jsonl").read_text().splitlines()]
    assert len(probes) == 5 and all(
        p["ok"]
        and p["model_available"]
        and p["release_matches"]
        and p["unsigned_mcp_rejected"]
        for p in probes
    )
    assert len(read("mcp.json")["checks"]) == 38
    assert (
        hashlib.sha256((BASE / "serving.sha256").read_bytes()).hexdigest()
        == "43a29876b64e1906104b4cc9ab7d33e6580c1e550d61cd63199cbc3f62bd2da6"
    )


def test_public_outcomes_and_separate_recovery():
    assert REPORT == LIVE / "official.json"
    audit(REPORT)
    official = read("official.json")
    release_bundle(read("assets.json"), read("mcp.json"), official)
    assert official["runner"].startswith(REVISION)
    assert official["passed"] == 35 and official["completed"] == 40
    assert not official["violations"] and official["predicates"]["state"] == {
        "true": 40
    }
    recovery = read("recovery.json")
    assert recovery["official_checksum"] == official["checksum"]
    assert (
        [r["id"] for r in recovery["rows"]]
        == official["failures"]
        == [5, 15, 20, 29, 34]
    )
    assert recovery["passed"] == 5 and all(
        r["passed"] and all(r["checks"].values()) for r in recovery["rows"]
    )
    rows = [row for f in ("cold.json", "cold-repeat.json") for row in read(f)["rows"]]
    assert len(rows) == 18 and sum(0 < s["lcp"] <= 2500 for s in rows) == 17
    assert max(r["cls"] for r in rows) < 0.1
    with (BASE / "criteria.csv").open() as f:
        criteria = list(csv.DictReader(f))
    assert len({r["ID"] for r in criteria}) == 72
    assert Counter(r["Status"] for r in criteria) == {
        "VERIFIED": 59,
        "IMPLEMENTED": 9,
        "TESTED": 3,
        "BLOCKED": 1,
    }
    assert all(r["Scope"].startswith(REVISION) for r in criteria)

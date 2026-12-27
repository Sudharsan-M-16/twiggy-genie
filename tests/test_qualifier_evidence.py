"""Check paired discovery against the exact case predicates and recorded actions."""

import json
from pathlib import Path

import pytest

from evals.market_comparison import compare, summarize
from evals.receipts import audit, published_suite

ROOT = Path("artifacts/diner/qualifiers")
SUITE = "spoken-qualifiers"


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [
        json.loads(line)
        for line in path.with_suffix(".jsonl").read_bytes().splitlines()
    ]


def test_both_arms_have_all_the_precommitted_observations():
    cases = load(Path("evals") / f"{SUITE}.json")
    assert len({c["profile"]["city"] for c in cases}) == 6
    assert len({c["turns"][0][0] for c in cases}) == 24
    assert not any(r["risk"] for r in load(ROOT / "supply.json"))
    paths = [ROOT / arm / f"{SUITE}.json" for arm in ("prior", "revised")]
    control, trial = map(load, paths)
    assert control["runner"].startswith("a463c48")
    assert trial["runner"].startswith("a4dde20")
    assert trial["failures"] == ["spoken-02", "spoken-11", "spoken-21"]
    for path in paths:
        audit(path)
        report = load(path)
        published_suite(control, report)
        assert report["checksum"] == control["checksum"]
        assert report["per_turn_interval_s"] == 1.44
        stats = summarize(rows(path))
        assert stats["state_true"] == stats["turns"] == 35
        assert not stats["forbidden"] and not stats["affected"]
    assert compare(*map(rows, paths)) == {"gained": 16, "kept": 5, "both_miss": 3}
    assert trial["passed"] == 21 < 23


@pytest.mark.parametrize(
    "mutation", ["active_cap", "name", "route", "preview", "candidates", "tools"]
)
def test_passing_evidence_must_include_each_promised_check_and_its_support(
    tmp_path, mutation
):
    path = ROOT / "revised" / f"{SUITE}.json"
    traces = rows(path)
    step = traces[0]["steps"][0]
    assert traces[0]["passed"] and step["candidates"] > 0
    if mutation == "tools":
        step["tools"][step["tools"].index("search_restaurants")] = "view_cart"
    elif mutation == "preview":
        step["preview"] = True
    elif mutation == "candidates":
        step["candidates"] = 0
    else:
        del step["checks"][mutation]
    copy = tmp_path / path.name
    metadata = load(path)
    if mutation == "route":
        metadata.pop("per_turn_interval_s")
    copy.write_text(json.dumps(metadata))
    copy.with_suffix(".jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in traces)
    )
    with pytest.raises(ValueError, match="predicate"):
        audit(copy)


def test_previous_controls_still_require_complete_cases_and_matching_source():
    first_pass = load(ROOT / "revised" / f"{SUITE}.json")
    for arm, name, n, ok in (
        ("revised", "dining-questions", 24, 24),
        ("revised", "market-table", 24, 24),
        ("revised", "market-voice", 24, 24),
        ("revised", "final-transfer", 24, 24),
        ("revised", "adversarial", 10, 10),
        ("official-only", "official", 40, 35),
    ):
        path = ROOT / arm / f"{name}.json"
        audit(path)
        report = load(path)
        published_suite(first_pass, report)
        assert report["runner"] == first_pass["runner"]
        assert report["attempted"] == n and report["passed"] == ok
        if name == "official":
            assert report["failures"] == [5, 15, 20, 29, 34]
        else:
            assert not summarize(rows(path))["forbidden"]


def test_menu_diagnostic_has_the_same_corpus_and_no_lost_frames():
    previous = load(ROOT.parent / "questions/frames-question.json")
    current = load(ROOT / "frames.json")
    assert current["frames"].keys() == previous["frames"].keys()
    for field in ("catalogue", "audit"):
        assert current["sha256"][field] == previous["sha256"][field]
    assert len(current["frames"]) == 8
    assert all(
        item["total"] == item["all"] == 230 for item in current["frames"].values()
    )

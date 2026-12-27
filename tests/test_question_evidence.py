"""Keep the prescribed comparison, completed replays and rate-limited attempt distinct."""

import json
from pathlib import Path

import pytest

from evals.market_comparison import compare
from evals.receipts import audit, published_suite

BASE = Path("artifacts/diner/questions")
DATA = "dining-questions"


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(s) for s in path.with_suffix(".jsonl").read_bytes().splitlines()]


def test_occasion_control_and_first_pass_are_measured_on_all_the_same_turns():
    arms = [BASE / name / f"{DATA}.json" for name in ("control", "selected")]
    control, candidate = map(read, arms)
    assert control["runner"].startswith("aaeb61e")
    assert candidate["runner"].startswith("0153f72")
    assert control["checksum"] == candidate["checksum"]
    assert control["passed"] == 12 and candidate["passed"] == 23
    assert candidate["failures"] == ["questions-05"]
    for path in arms:
        audit(path)
        trial = read(path)
        published_suite(control, trial)
        assert trial["turns"] == 37 and trial["attempted"] == 24
        assert trial["per_turn_interval_s"] == 1.44
        assert all(s["checks"]["forbid"] for task in rows(path) for s in task["steps"])
    assert compare(*map(rows, arms)) == dict(kept=12, gained=11, both_miss=1)
    assert len({r["profile"]["city"] for r in read(Path(f"evals/{DATA}.json"))}) == 6
    assert not any(row["risk"] for row in read(BASE / "preflight.json"))
    assert any(
        row["risk"] == "ranking-dependent"
        for row in read(BASE / "preflight-draft.json")
    )


def test_preserve_first_rate_limited_attempt_and_require_a_complete_replay():
    raw, repeat = [
        BASE / sub / "final-transfer.json" for sub in ("selected", "recovered")
    ]
    for file in (raw, repeat):
        audit(file)
    bad, good = read(raw), read(repeat)
    assert bad["runner"] == good["runner"] and bad["checksum"] == good["checksum"]
    assert bad["completed"] == 18 and bad["attempted"] == 24
    incomplete = [r for r in rows(raw) if r.get("failure")]
    assert len(incomplete) == 6 and all(
        r["status"] == 429 and not r["steps"] for r in incomplete
    )
    with pytest.raises(ValueError, match="incomplete"):
        published_suite(good, bad)
    published_suite(good, good)
    assert good["attempted"] == good["passed"] == 24


def test_replay_has_direct_matches_for_the_previously_missed_thali():
    report = BASE / "selected/market-voice.json"
    before = BASE.parent / "release/live/market-voice.json"
    audit(report)
    assert read(report)["checksum"] == read(before)["checksum"]
    assert read(report)["passed"] == 24 and read(before)["failures"] == [
        "market-voice-08"
    ]
    result = next(row for row in rows(report) if row["id"] == "market-voice-08")
    (query,) = result["steps"]
    assert query["candidates"] == 5 and not query["alternatives"]
    assert query["tools"] == ["view_cart", "search_restaurants"]
    assert query["checks"]["name"] and not query["preview"]


def test_rate_recovery_may_only_replace_missing_or_throttled_suites(tmp_path):
    from evals.release_summary import select_receipt

    before = BASE / "selected"
    after = BASE / "recovered"
    assert (
        select_receipt(before, after, "final-transfer") == after / "final-transfer.json"
    )
    assert select_receipt(before, after, "adversarial") == after / "adversarial.json"
    assert (
        select_receipt(before, after, "zenith-public") == before / "zenith-public.json"
    )
    with pytest.raises(ValueError, match="complete"):
        select_receipt(after, after, "final-transfer")

    # An unlogged failure or an application failure cannot be relabeled as throttling.
    trace = before / "final-transfer.jsonl"
    (tmp_path / trace.name).write_text(
        trace.read_text().replace('"status": 429', '"status": 503', 1)
    )
    (tmp_path / "final-transfer.json").write_bytes(
        (before / "final-transfer.json").read_bytes()
    )
    with pytest.raises(ValueError, match="throttling"):
        select_receipt(tmp_path, after, "final-transfer")


def test_recovery_rejects_changed_spacing_and_incompatible_runner(tmp_path):
    from evals.release_summary import select_receipt

    name = "final-transfer"
    for field, value in (
        ("per_turn_interval_s", 0),
        ("runner", "different"),
        ("checksum", "changed"),
    ):
        report = read(BASE / f"recovered/{name}.json")
        (tmp_path / f"{name}.json").write_text(json.dumps(report | {field: value}))
        with pytest.raises(ValueError, match="protocol"):
            select_receipt(BASE / "selected", tmp_path, name)


def test_resume_checks_continuation_pacing_and_rejects_partial_traces(tmp_path):
    from evals.release_summary import select_receipt, summarize

    first = BASE / "selected"
    second = BASE / "recovered"
    (tmp_path / "adversarial.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="Unfinished"):
        select_receipt(tmp_path, second, "adversarial")

    for name in ("adversarial", "final-transfer", "qualification-holdout"):
        path = second / (name + ".json")
        (tmp_path / (name + ".jsonl")).write_bytes(
            path.with_suffix(".jsonl").read_bytes()
        )
        report = read(path)
        if name == "qualification-holdout":
            report["per_turn_interval_s"] = 0
        (tmp_path / path.name).write_text(json.dumps(report))
    with pytest.raises(ValueError, match="pacing"):
        summarize(first, tmp_path)


def test_full_candidate_panel_accounts_for_every_request_and_failure():
    from evals.release_summary import SUITES, summarize

    first = BASE / "selected"
    with pytest.raises(ValueError, match="incomplete"):
        summarize(first)
    panel = summarize(first, BASE / "recovered")
    assert panel == read(BASE / "panel.json")
    assert len(panel["suites"]) == len(SUITES) == 13
    assert panel["repeated"] == ["final-transfer"]
    assert set(panel["resumed"]) == set(SUITES) - {"zenith-public"}
    assert panel["tasks"] == 180 and panel["passed"] == 179
    assert panel["missed"] == [
        dict(suite="zenith-public", id="sweet", predicates=["results"])
    ]
    assert panel["multi_turn_passed"] == panel["multi_turn_tasks"] == 58
    assert panel["state_passed"] == panel["turns"] == 273
    assert panel["affected"] == 0
    for name, total, success in (("official", 40, 35), ("market-table", 24, 24)):
        path = first / f"{name}.json"
        audit(path)
        trial = read(path)
        published_suite(read(first / "official.json"), trial)
        assert trial["runner"] == panel["runner"]
        assert trial["attempted"] == total and trial["passed"] == success

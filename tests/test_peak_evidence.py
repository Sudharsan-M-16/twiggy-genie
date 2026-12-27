"""Local paired experiments must not be blended with replays or public claims."""

import json
from pathlib import Path

import pytest

from evals.peak_summary import PAIRED_RUNNER, REPAIR_RUNNER, read_trial, scorecard

ROOT = Path("artifacts/peak")


def test_first_pass_gate_remains_failed_after_replay():
    result = scorecard(ROOT)
    assert result["first_pass_gate"] is False
    assert result["subsequent_transfer_gate"] is True
    assert result["first_pass"]["peak-challenge"]["paired"] == {
        "kept": 10,
        "gained": 12,
        "both_miss": 2,
    }
    assert result["first_pass"]["peak-reserve"]["paired"] == {
        "kept": 5,
        "gained": 15,
        "both_miss": 4,
    }
    assert result["follow_first"]["passed"] == 23
    assert result["follow_first"]["state_true"] == 35
    assert result["follow_first"]["forbidden"] == []


@pytest.mark.parametrize(
    "field",
    ["model", "per_turn_interval_s", "target", "runner", "dataset", "catalogue"],
)
def test_mismatched_protocol_cannot_qualify(tmp_path, field):
    source = ROOT / "integrated/peak-challenge.json"
    dest = tmp_path / "peak-challenge.json"
    data = json.loads(source.read_bytes())
    data[field] = None
    dest.write_text(json.dumps(data))
    dest.with_suffix(".jsonl").write_bytes(source.with_suffix(".jsonl").read_bytes())
    with pytest.raises(ValueError, match="protocol"):
        read_trial(dest, PAIRED_RUNNER)


def test_falsely_clean_forbidden_step_is_rejected(tmp_path):
    source = ROOT / "development/peak-follow.json"
    dest = tmp_path / source.name
    dest.write_bytes(source.read_bytes())
    tasks = [
        json.loads(line)
        for line in source.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    tasks[0]["steps"][0]["tools"].append("place_order")
    tasks[0]["tools"] += 1
    dest.with_suffix(".jsonl").write_text(
        "".join(json.dumps(task) + "\n" for task in tasks)
    )
    with pytest.raises(ValueError, match="forbidden tool evidence"):
        read_trial(dest, REPAIR_RUNNER)

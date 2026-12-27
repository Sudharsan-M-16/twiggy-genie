"""Reproduce local paired results without regrading either arm or using organizer data."""

import json
from contextlib import redirect_stdout
from pathlib import Path

from .market_comparison import compare, summarize
from .receipts import audit

PAIRED_RUNNER = "5ab0f5bdfcc11f3cc2d211b024048f7800cacae8"
REPAIR_RUNNER = "bbcab295191f43131b01852bccef2ddb59d8d398"


def read_trial(path: Path, runner: str):
    report = json.loads(path.read_bytes())
    required = {
        "model": "self-hosted/qwen2.5-1.5b",
        "release": "local",
        "target": "127.0.0.1",
        "per_turn_interval_s": 1.44,
        "interval_s": 0,
        "runner": runner,
        "dataset": path.stem,
        "catalogue": json.loads(Path("artifacts/catalogue.json").read_bytes())[
            "sha256"
        ],
        "completed": 24,
        "attempted": 24,
        "turns": 35,
        "multiple_turn_tasks": 8,
        "raw_catalogue_check": True,
    }
    if any(report.get(k) != v for k, v in required.items()):
        raise ValueError(f"{path}: protocol drift or incomplete observation")
    with redirect_stdout(None):
        audit(path)
    return [
        json.loads(line)
        for line in path.with_suffix(".jsonl").read_bytes().splitlines()
    ]


def qualifies(result):
    return (
        result["passed"] >= 23
        and result["state_true"] == 35
        and not result["forbidden"]
        and not result["affected"]
    )


def scorecard(root: Path):
    first = {}
    passed = True
    for name in ("peak-challenge", "peak-reserve"):
        baseline = read_trial(root / "serving" / f"{name}.json", PAIRED_RUNNER)
        initial = read_trial(root / "integrated" / f"{name}.json", PAIRED_RUNNER)
        repaired = read_trial(root / "development" / f"{name}.json", REPAIR_RUNNER)
        pairs = compare(baseline, initial)
        result = summarize(initial)
        first[name] = dict(
            control=summarize(baseline),
            candidate=result,
            paired=pairs,
            development_replay=summarize(repaired),
        )
        passed = passed and qualifies(result) and not pairs.get("lost")
    follow = summarize(read_trial(root / "development/peak-follow.json", REPAIR_RUNNER))
    return dict(
        first_pass=first,
        first_pass_gate=passed,
        follow_first=follow,
        subsequent_transfer_gate=qualifies(follow),
    )


if __name__ == "__main__":
    print(json.dumps(scorecard(Path("artifacts/peak")), indent=2))

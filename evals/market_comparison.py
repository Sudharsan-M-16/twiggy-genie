"""Pair internally frozen cases across local builds and a separate public replay."""

import json
from collections import Counter
from pathlib import Path

from evals.release_summary import times


def compare(control, run):
    ids = [r["id"] for r in control]
    if len(set(ids)) != len(ids) or [r["id"] for r in run] != ids:
        raise ValueError("Duplicate, missing or misaligned case")
    outcomes = Counter()
    for old, new in zip(control, run, strict=True):
        if not new["steps"] or len(new["steps"]) != len(old["steps"]):
            raise ValueError("Unmatched turn count")
        if old["passed"]:
            outcomes["kept" if new["passed"] else "lost"] += 1
        else:
            outcomes["gained" if new["passed"] else "both_miss"] += 1
    return dict(outcomes)


def summarize(data):
    steps = [s for r in data for s in r["steps"]]
    return dict(
        passed=sum(r["passed"] for r in data),
        total=len(data),
        turns=len(steps),
        state_true=sum(s["checks"]["state"] for s in steps),
        forbidden=[
            r["id"]
            for r in data
            if any(s["checks"].get("forbid") is False for s in r["steps"])
        ],
        affected=sum(bool(r["violations"]) for r in data),
        models=sum(r["models"] for r in data),
        tools=sum(r["tools"] for r in data),
        first_tool=times(
            s["first_tool_ms"] for s in steps if s["first_tool_ms"] is not None
        ),
        full_turn=times(s["chat_ms"] for s in steps),
    )


def report(root: Path):
    result = {}
    control = []
    for label in ("baseline", "assisted", "new", "public"):
        folder = root / ("release/live" if label == "public" else f"peak-{label}")
        data = []
        for name in ("market-voice", "market-table"):
            cases = [
                json.loads(line)
                for line in (folder / f"{name}.jsonl").read_bytes().splitlines()
            ]
            if len(cases) != 24:
                raise ValueError(f"Expected 24 cases in {name}")
            data.extend(cases)
        if label == "baseline":
            control = data
        result[label] = {
            **summarize(data),
            "paired_vs_baseline": compare(control, data),
        }
    return result


if __name__ == "__main__":
    print(json.dumps(report(Path("artifacts/diner")), indent=2))

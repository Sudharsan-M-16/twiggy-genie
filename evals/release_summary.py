"""Independently reconstruct a fixed replay panel from saved task traces."""

import json
import math
import statistics
import sys
from contextlib import redirect_stdout
from pathlib import Path

from evals.receipts import audit, published_suite

# Keep the original 40 and repeat independent. Only internally authored replays here.
SUITES = (
    "final-transfer",
    "qualification-holdout",
    "qualification",
    "polyglot",
    "zenith-contrast",
    "zenith-public",
    "adversarial",
    "framing",
    "table-check",
    "last-mile",
    "qualifiers",
    "zenith",
    "zenith-holdout",
)


def times(values):
    values = sorted(values)
    return {
        "n": len(values),
        "mean_ms": round(statistics.mean(values), 2),
        "median_ms": statistics.median(values),
        "p95_ms": values[math.ceil(0.95 * len(values)) - 1],
        "max_ms": max(values),
    }


def select_receipt(folder: Path, recovery: Path | None, name: str) -> Path:
    """Opt in to one matched retry after pre-action throttling. Keep both receipts."""
    first = folder / f"{name}.json"
    if recovery is None:
        return first
    second = recovery / first.name
    if not second.exists():
        return first
    if not first.exists():
        if first.with_suffix(".jsonl").exists():
            raise ValueError(f"Unfinished first trace for {name}")
        return second
    original = json.loads(first.read_bytes())
    if original["completed"] == original["attempted"]:
        raise ValueError(f"Cannot replace a complete run of {name}")
    with redirect_stdout(sys.stderr):
        audit(first)
    trace = [
        json.loads(line)
        for line in first.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    failed = [task for task in trace if "failure" in task]
    if (
        not failed
        or not original["raw_catalogue_check"]
        or original["predicates"]["state"] != {"true": original["turns"]}
        or original["affected"]
        or original["passed"] != original["completed"]
        or any(
            r.get("status") != 429
            or r["failure"] != "HTTPStatusError"
            or r["steps"]
            or r["tools"]
            or r["models"]
            or r["usage"]
            for r in failed
        )
    ):
        raise ValueError(f"Only clean pre-action throttling may be retried for {name}")
    replay = json.loads(second.read_bytes())
    fields = (
        "target",
        "release",
        "runner",
        "catalogue",
        "dataset",
        "checksum",
        "model",
        "interval_s",
        "per_turn_interval_s",
    )
    if (
        any(original[k] != replay[k] for k in fields)
        or replay["timestamp"] <= original["timestamp"]
    ):
        raise ValueError(f"Unmatched replay protocol for {name}")
    return second


def summarize(folder: Path, recovery: Path | None = None):
    official = json.loads((folder / "official.json").read_bytes())
    with redirect_stdout(sys.stderr):
        audit(folder / "official.json")
    published_suite(official, official)
    pacing = None
    cases = []
    by_suite = {}
    missed = []
    for name in SUITES:
        path = select_receipt(folder, recovery, name)
        receipt = json.loads(path.read_bytes())
        if receipt["dataset"] != name or receipt["runner"] != official["runner"]:
            raise ValueError(f"Unexpected source for {name}")
        with redirect_stdout(sys.stderr):
            audit(path)
        published_suite(official, receipt)
        if recovery is not None:
            # Official cases run at their own cadence. Check only the replay suites.
            current = (receipt["interval_s"], receipt["per_turn_interval_s"])
            if pacing is not None and pacing != current:
                raise ValueError(f"Inconsistent replay pacing for {name}")
            pacing = current
        rows = [
            json.loads(s) for s in path.with_suffix(".jsonl").read_bytes().splitlines()
        ]
        cases.extend(rows)
        by_suite[name] = {
            k: receipt[k]
            for k in (
                "passed",
                "attempted",
                "turns",
                "model_calls",
                "affected",
                "mean_ms",
                "p95_ms",
            )
        }
        for row in rows:
            if not row["passed"]:
                missed.append(
                    dict(
                        suite=name,
                        id=row["id"],
                        predicates=[k for step in row["steps"] for k in step["failed"]],
                    )
                )
    turns = [step for row in cases for step in row["steps"]]
    multi = [r for r in cases if len(r["steps"]) > 1]
    report = dict(
        release=official["release"],
        runner=official["runner"],
        suites=by_suite,
        tasks=len(cases),
        passed=sum(r["passed"] for r in cases),
        missed=missed,
        multi_turn_tasks=len(multi),
        multi_turn_passed=sum(r["passed"] for r in multi),
        turns=len(turns),
        state_passed=sum(s["checks"].get("state") is True for s in turns),
        affected=sum(bool(r["violations"]) for r in cases),
        tools=sum(r["tools"] for r in cases),
        models=sum(r["models"] for r in cases),
        single_turn_task=times(r["ms"] for r in cases if len(r["steps"]) == 1),
        multi_turn_task=times(r["ms"] for r in multi),
        chat_turn=times(s["chat_ms"] for s in turns),
        first_tool_event=times(
            s["first_tool_ms"] for s in turns if s["first_tool_ms"] is not None
        ),
        model_phase_on_model_turns=times(
            s["timing"]["model_ms"] for s in turns if s["timing"]["model_ms"] > 0
        ),
    )

    if recovery is not None:
        report["resumed"] = [
            name for name in SUITES if (recovery / f"{name}.json").exists()
        ]
        report["repeated"] = [
            name for name in report["resumed"] if (folder / f"{name}.json").exists()
        ]
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--recovery",
        type=Path,
        help="resume missing suites after throttling, preserving original failed trials",
    )
    args = parser.parse_args()
    print(json.dumps(summarize(args.folder, args.recovery), indent=2))

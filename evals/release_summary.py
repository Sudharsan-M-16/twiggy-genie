"""Independently reconstruct a fixed public replay panel from saved task traces."""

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


def summarize(folder: Path):
    official = json.loads((folder / "official.json").read_bytes())
    with redirect_stdout(sys.stderr):
        audit(folder / "official.json")
    cases = []
    by_suite = {}
    missed = []
    for name in SUITES:
        path = folder / f"{name}.json"
        receipt = json.loads(path.read_bytes())
        if receipt["dataset"] != name or receipt["runner"] != official["runner"]:
            raise ValueError(f"Unexpected source for {name}")
        with redirect_stdout(sys.stderr):
            audit(path)
        published_suite(official, receipt)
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
    return dict(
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


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))

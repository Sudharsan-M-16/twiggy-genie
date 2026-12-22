"""Recalculate real-model metrics from committed traces. No network or catalogue access."""

import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path


def audit(path):
    summary = json.loads(path.read_bytes())
    tasks = [
        json.loads(line)
        for line in path.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    n = len(tasks)
    ids = [t["id"] for t in tasks]
    if len(set(ids)) != n or (
        summary["dataset"] == "intents" and ids != list(range(1, 41))
    ):
        raise ValueError(f"{path}: missing or duplicate case")
    steps = [s for t in tasks for s in t["steps"]]
    for task in tasks:
        failed = (
            task.get("failure")
            or task["violations"]
            or any(step["failed"] for step in task["steps"])
        )
        if task["passed"] == bool(failed):
            raise ValueError(f"{path}: outcome inconsistent for {task['id']}")
        if "failure" not in task and task["tools"] != sum(
            len(s["tools"]) for s in task["steps"]
        ):
            raise ValueError(f"{path}: missing calls")
    latency = sorted(t["ms"] for t in tasks)
    usage = [u for t in tasks for u in t["usage"]]
    fields = dict(
        attempted=n,
        completed=sum("failure" not in t for t in tasks),
        passed=sum(t["passed"] for t in tasks),
        failures=[t["id"] for t in tasks if not t["passed"]],
        violations=Counter(v for t in tasks for v in t["violations"]),
        affected=sum(bool(t["violations"]) for t in tasks),
        mean_ms=sum(latency) / n,
        p50_ms=statistics.median(latency),
        p95_ms=latency[math.ceil(n * 0.95) - 1],
        mean_tools=sum(t["tools"] for t in tasks) / n,
        model_calls=sum(t["models"] for t in tasks),
        usage_records=len(usage),
        tokens={
            k: sum(u[k] for u in usage) for k in ("prompt_tokens", "completion_tokens")
        },
    )
    if "turns" in summary:
        fields.update(turns=len(steps), tool_ms=sum(s["tool_ms"] for s in steps))
    for key, value in fields.items():
        if summary[key] != value:
            raise ValueError(f"{path}: inconsistent {key}")
    print(path.stem, n, "tasks,", len(steps), "turns,", fields["passed"], "passed")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        audit(Path(arg))

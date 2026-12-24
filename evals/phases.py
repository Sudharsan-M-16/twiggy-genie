"""Read complete runs only. Keep timing outside the producer in the benchmark."""

import json
import sys
from pathlib import Path
from statistics import mean

from receipts import audit


def phases(path):
    audit(path)
    rows = [
        json.loads(line) for line in path.with_suffix(".jsonl").read_text().splitlines()
    ]
    if any("failure" in row or not row["steps"] for row in rows):
        raise ValueError("Incomplete run. No latency comparison.")
    totals = {
        field: mean(sum(s["timing"][field] for s in row["steps"]) for row in rows)
        for field in ("connect_ms", "model_ms", "server_ms")
    }
    totals["tool_ms"] = mean(sum(s["tool_ms"] for s in row["steps"]) for row in rows)
    totals["task_ms"] = mean(row["ms"] for row in rows)
    totals["outside_ms"] = totals["task_ms"] - totals["server_ms"]
    return {k: round(v, 2) for k, v in totals.items()}


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(json.dumps(phases(Path(arg))))

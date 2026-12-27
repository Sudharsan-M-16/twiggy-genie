"""Validate local trials with the frozen 24-task, 35-turn qualifier protocol."""

import json
from pathlib import Path

from .market_comparison import compare, summarize
from .peak_summary import qualifies, read_trial

ROOT = Path("artifacts/continuity")
PAIRED = "a7a38ba0a336a6ef935940829670ed4a1b7a6f62"


def report():
    trials = {}
    for name in ("peak-commute", "peak-supper"):
        control = read_trial(ROOT / "serving" / f"{name}.json", PAIRED)
        integration = read_trial(ROOT / "integrated" / f"{name}.json", PAIRED)
        result = summarize(integration)
        pairs = compare(control, integration)
        trials[name] = dict(
            control=summarize(control),
            integrated=result,
            paired=pairs,
            qualifies=qualifies(result) and not pairs.get("lost"),
        )
    return trials


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

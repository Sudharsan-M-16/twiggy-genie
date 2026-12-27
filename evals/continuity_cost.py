"""Reproduce the matched local ABBA planner comparison from frozen receipts."""

import json
from contextlib import redirect_stdout
from pathlib import Path

from .market_comparison import compare, summarize
from .receipts import audit
from .release_summary import times

ROOT = Path("artifacts/continuity")
RUNNER = "647e29cea35bfd16755cb5a1da7b925ebbe7db68"


def read_arm(path):
    with redirect_stdout(None):
        audit(path)
    report = json.loads(path.read_bytes())
    protocol = {
        "model": "self-hosted/qwen2.5-1.5b",
        "release": "local",
        "target": "127.0.0.1",
        "per_turn_interval_s": 1.44,
        "interval_s": 0,
        "runner": RUNNER,
        "dataset": "market-table",
        "completed": 24,
        "attempted": 24,
        "turns": 55,
        "raw_catalogue_check": True,
        "catalogue": json.loads(Path("artifacts/catalogue.json").read_bytes())[
            "sha256"
        ],
    }
    if any(report.get(k) != v for k, v in protocol.items()):
        raise ValueError(f"{path}: incomplete or different protocol")
    cases = [
        json.loads(line)
        for line in path.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    if any(len(c["usage"]) != c["models"] for c in cases):
        raise ValueError(f"{path}: missing model usage")
    return cases


def profile(cases):
    turns = [s for c in cases for s in c["steps"][1:]]
    return dict(
        **summarize(cases),
        first_chat_ms=cases[0]["steps"][0]["chat_ms"],
        followups=times(s["chat_ms"] for s in turns),
        followup_planning=times(s["timing"]["model_ms"] for s in turns),
        prompt_tokens=sum(u["prompt_tokens"] for c in cases for u in c["usage"]),
        completion_tokens=sum(
            u["completion_tokens"] for c in cases for u in c["usage"]
        ),
    )


def compare_arms(arms):
    metrics = {name: profile(cases) for name, cases in arms.items()}
    pairs = []
    for n in [1, 2]:
        left, right = f"normal-{n}", f"compact-{n}"
        before = metrics[left]
        after = metrics[right]
        paired = compare(arms[left], arms[right])
        passed = (
            not paired.get("lost")
            and after["followups"]["p95_ms"] < before["followups"]["p95_ms"]
            and all(
                not m["forbidden"] and not m["affected"] and m["state_true"] == 55
                for m in (before, after)
            )
        )
        pairs.append(dict(paired=paired, passed=passed))
    tokens = {
        name: sum(metrics[f"{name}-{i}"]["prompt_tokens"] for i in [1, 2])
        for name in ["normal", "compact"]
    }
    return dict(
        arms=metrics,
        comparisons=pairs,
        pooled_prompt_tokens=tokens,
        select=all(r["passed"] for r in pairs) and tokens["compact"] < tokens["normal"],
    )


if __name__ == "__main__":
    arms = {
        key: read_arm(ROOT / key / "market-table.json")
        for key in ("normal-1", "compact-1", "compact-2", "normal-2")
    }
    print(json.dumps(compare_arms(arms), indent=2))

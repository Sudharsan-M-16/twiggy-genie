"""Audit whole tasks, per-turn times and follow-ups without mixing denominators."""

import json
from pathlib import Path

from evals.release_summary import SUITES, summarize, times


def breakdown(rows):
    turns = [t for row in rows for t in row["steps"]]
    multi = [row for row in rows if len(row["steps"]) > 1]
    followups = [t for row in multi for t in row["steps"][1:]]
    slow = [t for t in followups if t["chat_ms"] > 4000]
    return {
        "all_turns": times(t["chat_ms"] for t in turns),
        "multi_turn_dialogue_turns": times(
            t["chat_ms"] for row in multi for t in row["steps"]
        ),
        "followups": times(t["chat_ms"] for t in followups),
        "followups_over_4s": len(slow),
        "slow_followup_model_share_pct": round(
            100
            * sum(t["timing"]["model_ms"] for t in slow)
            / sum(t["chat_ms"] for t in slow),
            2,
        )
        if slow
        else None,
        "complete_multi_turn_tasks": times(row["ms"] for row in multi),
    }


def audit_turns(folder: Path):
    panel = summarize(folder)
    rows = [
        json.loads(line)
        for name in SUITES
        for line in (folder / f"{name}.jsonl").read_bytes().splitlines()
    ]
    result = breakdown(rows)
    if (
        result["all_turns"] != panel["chat_turn"]
        or result["complete_multi_turn_tasks"] != panel["multi_turn_task"]
    ):
        raise ValueError("Panel denominators disagree")
    return {"release": panel["release"], **result}


if __name__ == "__main__":
    print(json.dumps(audit_turns(Path("artifacts/zenith/selection/live")), indent=2))

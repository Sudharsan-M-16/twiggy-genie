"""Audit whole tasks, per-turn times and follow-ups without mixing denominators."""

import argparse
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

from evals.receipts import audit, published_suite
from evals.release_summary import SUITES, summarize, times


def request_path(rows):
    """Wall times in ms. Subsets overlap, so only sum the disjoint phases."""
    phases = []
    for row in rows:
        if "failure" in row:
            raise ValueError("incomplete observation")
        if len(row["steps"]) != 1:
            raise ValueError("expected single-turn tasks")
        step = row["steps"][0]
        chat, token, state = step["chat_ms"], row["token_ms"], step["cart_read_ms"]
        server = step["timing"]["server_ms"]
        model = step["timing"]["model_ms"]
        phases.append(
            dict(
                task=row["ms"],
                token=token,
                chat=chat,
                first_tool=step["first_tool_ms"],
                model=model,
                server_other=server - model,
                chat_outside_server=chat - server,
                state_read=state,
                unattributed=row["ms"] - token - chat - state,
            )
        )
    return {name: times(p[name] for p in phases) for name in phases[0]}


def official_paths(root=Path("artifacts")):
    """Preserve both complete observations of the same 40 requests per deployment."""

    table = {}
    reference = None
    for directory in ("zenith/selection", "diner/release"):
        for name in ("official", "official-repeat"):
            path = root / directory / "live" / f"{name}.json"
            with redirect_stdout(sys.stderr):
                audit(path)
            receipt = json.loads(path.read_bytes())
            published_suite(receipt, receipt)
            rows = [
                json.loads(line)
                for line in path.with_suffix(".jsonl").read_bytes().splitlines()
            ]
            if receipt["attempted"] != 40 or receipt["dataset"] != "intents":
                raise ValueError("expected entire official workload")
            identity = (
                receipt["target"],
                receipt["checksum"],
                receipt["catalogue"],
                receipt["model"],
                [row["id"] for row in rows],
            )
            if reference is not None and reference != identity:
                raise ValueError("incomparable official trials")
            reference = identity
            key = receipt["release"]
            if (name == "official") == (key in table):
                raise ValueError("unexpected release change between trials")
            table.setdefault(key, {})[name] = request_path(rows)
    return table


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
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--official",
        action="store_true",
        help="compare the four complete public organizer runs",
    )
    mode = cli.parse_args()
    summary = (
        official_paths()
        if mode.official
        else audit_turns(Path("artifacts/diner/release/live"))
    )
    print(json.dumps(summary, indent=2))

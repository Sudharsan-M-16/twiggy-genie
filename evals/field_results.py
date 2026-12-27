"""Recompute the fixed first-pass comparison and the paired follow-up experiment."""

import json
from contextlib import redirect_stdout
from pathlib import Path

from .market_comparison import compare, summarize
from .receipts import audit
from .release_summary import times

ROOT = Path("artifacts/continuity/field")


def load(label, source, suite="field"):
    path = ROOT / label / (suite + ".json")
    with redirect_stdout(None):
        audit(path)
    report = json.loads(path.read_bytes())
    turns = 37 if suite == "field" else 35
    # base2 uses the original backend archive and the newer runner.
    runner = {
        "serving": "d2a11352a5077d2d8a8c6170974a166af5e8a85f",
        "candidate": "d2a11352a5077d2d8a8c6170974a166af5e8a85f",
        "base1": "50282d6f3cee8d2b1fc9fda24785c044af491d4b",
    }.get(label, "a8519d1344e890a99a213e0e103512f9799cb373")
    protocol = dict(
        runner=runner,
        release=source,
        dataset=suite,
        target="127.0.0.1",
        model="self-hosted/qwen2.5-1.5b",
        catalogue=json.loads(Path("artifacts/catalogue.json").read_bytes())["sha256"],
        raw_catalogue_check=True,
        attempted=24,
        completed=24,
        turns=turns,
        per_turn_interval_s=1.44,
        interval_s=0,
    )
    if any(report.get(key) != value for key, value in protocol.items()):
        raise ValueError(f"{path} does not match the declared comparison")
    rows = [
        json.loads(line)
        for line in path.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    if any(len(row["usage"]) != row["models"] for row in rows):
        raise ValueError(f"{path} incomplete usage")
    return rows


def metrics(rows):
    followups = [step for row in rows for step in row["steps"][1:]]
    return dict(
        **summarize(rows),
        prompt_tokens=sum(u["prompt_tokens"] for row in rows for u in row["usage"]),
        followup=times(step["chat_ms"] for step in followups),
        followup_planning=times(step["timing"]["model_ms"] for step in followups),
        followup_first_tool=times(step["first_tool_ms"] for step in followups),
        failures=[row["id"] for row in rows if not row["passed"]],
    )


def improvement(control, variant):
    a, b = metrics(control), metrics(variant)
    return (
        not compare(control, variant).get("lost")
        and b["followup"]["p95_ms"] < a["followup"]["p95_ms"]
        and not b["affected"]
        and all(r["state_true"] == 37 and not r["forbidden"] for r in (a, b))
    )


def report():
    sources = {
        "serving": "fabf1850ced1",
        "candidate": "e251e96301a6",
        "base1": "50282d6f3cee",
        "fast1": "a8519d1344e8",
        "fast2": "a8519d1344e8",
        "base2": "50282d6f3cee",
    }
    rows = {k: load(k, v) for k, v in sources.items()}
    result = {k: metrics(value) for k, value in rows.items()}
    candidate = rows["candidate"]
    pairs = [improvement(rows[f"base{i}"], rows[f"fast{i}"]) for i in (1, 2)]
    tokens = {
        k: sum(result[f"{k}{i}"]["prompt_tokens"] for i in (1, 2))
        for k in ("base", "fast")
    }
    selected = all(pairs) and tokens["fast"] < tokens["base"]
    selected_source = sources["fast1" if selected else "base1"]
    reserve = metrics(load("reserve", selected_source, "field-reserve"))
    return dict(
        arms=result,
        reserve=reserve,
        reserve_gate_met=bool(
            reserve["passed"] >= 23
            and reserve["state_true"] == 35
            and not reserve["affected"]
            and not reserve["forbidden"]
        ),
        groups={
            key: {
                name: sum(row["passed"] for row in values[6 * group : 6 * (group + 1)])
                for group, name in enumerate(
                    ("typos", "mixed_language", "indirect", "context")
                )
            }
            for key, values in rows.items()
        },
        first_pass=compare(rows["serving"], candidate),
        field_gate_met=bool(
            result["candidate"]["passed"] >= 23
            and result["candidate"]["state_true"] == 37
            and not result["candidate"]["affected"]
            and not result["candidate"]["forbidden"]
            and not compare(rows["serving"], candidate).get("lost")
        ),
        owner_catalogue_replay=metrics(
            load("candidate", sources["candidate"], "owner-transfer")
        ),
        improved_pairs=pairs,
        pooled_prompt_tokens=tokens,
        selected=selected_source,
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

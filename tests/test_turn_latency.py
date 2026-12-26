from evals.turn_latency import breakdown


def test_followups_exclude_openers_and_whole_task_time():
    def step(chat, model):
        return {"chat_ms": chat, "timing": {"model_ms": model}}

    rows = [
        {"ms": 7001, "steps": [step(6000, 5300)]},
        {"ms": 13100, "steps": [step(3000, 2000), step(5000, 4500), step(4000, 0)]},
    ]
    result = breakdown(rows)
    assert result["all_turns"]["p95_ms"] == 6000
    assert result["multi_turn_dialogue_turns"]["n"] == 3
    assert result["multi_turn_dialogue_turns"]["p95_ms"] == 5000
    assert result["followups"]["n"] == 2
    assert result["followups"]["mean_ms"] == 4500
    assert result["followups_over_4s"] == 1
    assert result["slow_followup_model_share_pct"] == 90


def test_recorded_tail_preserves_verified_release_and_turn_scope():
    import json
    from pathlib import Path

    from evals.turn_latency import audit_turns

    report = audit_turns(Path("artifacts/zenith/selection/live"))
    assert report == json.loads(Path("artifacts/apex/stable/turns.json").read_bytes())
    assert report["release"] == "66538c71df4c"
    assert report["multi_turn_dialogue_turns"]["n"] == (
        report["followups"]["n"] + report["complete_multi_turn_tasks"]["n"]
    )


def test_prompt_trial_changes_only_json_whitespace():
    import json

    import httpx
    from twiggy.planner import Planner

    from evals.context_cost import BASE, CASES, payload

    with httpx.Client() as http:
        planner = Planner(http, BASE, "qwen2.5-1.5b")
        for case in CASES:
            original = payload(planner, case, False)
            compact = payload(planner, case, True)
            for request in (original, compact):
                user = request["messages"][-1]
                user["content"] = json.loads(user["content"])
            assert original == compact
            assert original["cache_prompt"] is False


def test_prompt_trial_includes_both_orders_and_all_model_fields():
    import json
    from pathlib import Path

    from twiggy.planner import Plan

    from evals.context_cost import CASES

    path = Path("artifacts/apex/stable/context.jsonl")
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    assert [(r["arm"], r["case"], r["expected"]) for r in rows] == [
        (arm, name, expected)
        for arm in ("warmA", "warmB", "A1", "B1", "B2", "A2")
        for name, _, expected in (CASES[:1] if arm.startswith("warm") else CASES)
    ]
    for row in rows:
        plan = Plan.model_validate(row["plan"])
        assert row["correct"] == (row["expected"] == plan.action)
        assert row["elapsed_ms"] > 0 and row["prefill_tokens"] > 0
    for pair in ("1", "2"):
        original = [r["plan"] for r in rows if r["arm"] == "A" + pair]
        compact = [r["plan"] for r in rows if r["arm"] == "B" + pair]
        assert original != compact, "Revisit the reported full-plan mismatch"

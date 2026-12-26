"""Counterbalance first-turn planner inputs on the local server. No tool actions."""

import json
import sys
from pathlib import Path
from statistics import mean
from time import monotonic

import httpx
from plans import CASES
from twiggy.planner import PROMPT, Plan

PROBES = CASES[:9] + [
    ("Something without soy for four diners", "search"),
    ("Find Jain food below ₹350", "search"),
    ("मुझे बिना दूध वाला शाकाहारी खाना चाहिए।", "search"),
    ("Lunch for the family before a movie", "search"),
    ("Please check my recent order", "track"),
    ("Recommend mild dishes with no groundnuts", "search"),
    ("Spicy veg chahiye 250 ke andar", "search"),
]


def compare():
    out = Path(sys.argv[1])
    rows = []
    with (
        httpx.Client(
            base_url="http://127.0.0.1:8087/v1", trust_env=False, timeout=25
        ) as client,
        out.open("x") as log,
    ):
        for mode in ("full", "empty", "empty", "full"):
            for idx, (request, expected) in enumerate(PROBES):
                payload = {
                    "context": dict(cart=[], candidates=[], previous=[], step=1),
                    "request": request,
                }
                if mode == "empty":
                    del payload["context"]
                start = monotonic()
                result = (
                    client.post(
                        "chat/completions",
                        json=dict(
                            model="qwen2.5-1.5b",
                            temperature=0,
                            max_tokens=100,
                            response_format={
                                "type": "json_schema",
                                "json_schema": {
                                    "name": "plan",
                                    "schema": Plan.model_json_schema(),
                                },
                            },
                            messages=[
                                dict(role="system", content=PROMPT),
                                dict(
                                    role="user",
                                    content=json.dumps(payload, ensure_ascii=False),
                                ),
                            ],
                        ),
                    )
                    .raise_for_status()
                    .json()
                )
                plan = Plan.model_validate_json(
                    result["choices"][0]["message"]["content"]
                )
                t = result["timings"]
                row = dict(
                    variant=mode,
                    idx=idx,
                    correct=plan.action == expected,
                    action=plan.action,
                    ms=round(1000 * (monotonic() - start)),
                    prefill=round(t["prompt_ms"]),
                    generation=round(t["predicted_ms"]),
                    tokens=t["predicted_n"],
                )
                rows.append(row)
                print(json.dumps(row), file=log, flush=True)
    for mode in ("full", "empty"):
        subset = [r for r in rows if r["variant"] == mode]
        print(mode, sum(r["correct"] for r in subset), mean(r["ms"] for r in subset))


if __name__ == "__main__":
    compare()

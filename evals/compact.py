"""Compare planner output length and action accuracy with identical contexts."""

import asyncio
import json
import time
from pathlib import Path
from statistics import mean

import httpx
from plans import CASES, EXAMPLES
from twiggy import planner

BRIEF = """Choose the explicit food action. Default search. Never order. Reply with action only unless a safety filter is needed. Repeats: usual. Status: track. Quantity: change. Substitute: swap. Selection: add."""
ROUTER = """Route food requests. Return only action, plus any necessary restrictions. Discovery: search. Ambiguous: clarify. No checkout.
"last meal" -> {"action":"usual"}
"where is it" -> {"action":"track"}
"three instead" -> {"action":"change"}
"exchange it" -> {"action":"swap"}"""


async def run(port=8088, output_path="artifacts/day2-audit/prompts.json"):
    results = {}
    async with httpx.AsyncClient(trust_env=False) as client:
        for name, prompt in [
            ("existing", EXAMPLES),
            ("brief", BRIEF),
            ("router", ROUTER),
            (
                "concise_examples",
                EXAMPLES.replace(
                    "Leave optional fields out unless essential.",
                    "Emit compact JSON. Omit defaults and empty fields.",
                ),
            ),
        ]:
            planner.PROMPT = prompt
            rows = []
            for i, (text, expected) in enumerate(CASES):
                context = dict(
                    cart=[dict(name="Rice bowl", quantity=1, spice=3)]
                    if i >= 12
                    else [],
                    candidates=[
                        dict(name=n, quantity=1, spice=2) for n in ["Dosa", "Idli"]
                    ]
                    if 9 <= i < 12
                    else [],
                    previous=[],
                    step=1,
                )
                p = planner.Planner(
                    client, f"http://127.0.0.1:{port}/v1", "qwen2.5-1.5b"
                )
                start = time.monotonic()
                action = (await p.propose(text, context)).action
                rows.append(
                    dict(
                        case=i + 1,
                        passed=action == expected,
                        action=action,
                        ms=round(1000 * (time.monotonic() - start)),
                        usage=p.usage,
                    )
                )
            results[name] = dict(
                correct=sum(x["passed"] for x in rows),
                mean_ms=mean(x["ms"] for x in rows),
                output=sum(x["usage"][0]["completion_tokens"] for x in rows),
                rows=rows,
            )
            print(
                name,
                results[name]["correct"],
                results[name]["mean_ms"],
                results[name]["output"],
                flush=True,
            )
    Path(output_path).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if Path(args.out).exists():
        parser.error("Choose a fresh output path")
    asyncio.run(run(args.port, args.out))

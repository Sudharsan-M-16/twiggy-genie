"""Local only, counterbalanced action test. Restriction fields remain available."""

import asyncio
import json
import sys
from pathlib import Path
from time import monotonic

import httpx
from plans import CASES
from twiggy import planner


async def trial():
    original = 'Plan one food action. Use search for discovery, clarify for ambiguity, usual for repeats. Select only an explicit operation. Never check out. Leave optional fields out unless essential.\n"show meals" -> {"action":"search"}\n"second please" -> {"action":"add","index":2}\n"set quantity to 2" -> {"action":"change","quantity":2}\n"exchange for rice" -> {"action":"swap"}'
    concise = (
        original.split("Leave optional")[0]
        + """Output only action and essential restrictions.
"veg dinner" -> {"action":"search"}
"second please" -> {"action":"add"}
"set quantity to 2" -> {"action":"change"}
"exchange for rice" -> {"action":"swap"}"""
    )
    route = """Route one food request. Return action and essential restrictions only. No checkout.
Discovery search, previous meal usual, delivery status track, select add, quantity change, substitute swap, delete remove, review preview, unclear clarify.
"lunch" -> {"action":"search"}
"last time" -> {"action":"usual"}
"follow delivery" -> {"action":"track"}
"another instead" -> {"action":"swap"}
"pick third" -> {"action":"add"}"""
    variants = {"concise": concise, "route": route}
    name = sys.argv[1]
    rows = []

    async def capture(response):
        await response.aread()
        t = response.json().get("timings", {})
        rows.append(
            {
                k: round(t[k], 1)
                for k in ("prompt_ms", "predicted_ms", "prompt_n", "predicted_n")
                if k in t
            }
        )

    with Path(sys.argv[2]).open("x") as log:
        async with httpx.AsyncClient(
            trust_env=False, event_hooks={"response": [capture]}
        ) as c:
            for block in ("original", name, name, "original"):
                planner.PROMPT = original if block == "original" else variants[name]
                for n, (msg, expected) in enumerate(CASES):
                    model = planner.Planner(
                        c, "http://127.0.0.1:8087/v1", "qwen2.5-1.5b"
                    )
                    context = dict(
                        cart=[dict(name="Rice bowl", quantity=1, spice=3)]
                        if n >= 12
                        else [],
                        candidates=[
                            dict(name=v, quantity=1, spice=2) for v in ("Dosa", "Idli")
                        ]
                        if 9 <= n < 12
                        else [],
                        previous=[],
                        step=1,
                    )
                    start = monotonic()
                    plan = await model.propose(msg, context)
                    print(
                        json.dumps(
                            dict(
                                block=block,
                                case=n + 1,
                                correct=plan.action == expected,
                                ms=round((monotonic() - start) * 1000),
                                **rows[-1],
                            )
                        ),
                        file=log,
                        flush=True,
                    )


if __name__ == "__main__":
    asyncio.run(trial())

"""Local proposal experiment. No account, client state, or external inference."""

import asyncio
import json
import sys
import time
from pathlib import Path

import httpx

from twiggy.planner import Planner

PROMPT = (
    "Choose search for food options, clarify for unclear requests, track for delivery "
    "status, usual to repeat a past meal. Answer with the route only."
)
EXAMPLES = (
    " Food menu -> search. My previous meal -> usual. Where is the courier? -> track. "
    "Which is it? -> clarify."
)
GRAMMAR = 'root ::= "search" | "clarify" | "track" | "usual"'
URL = "http://127.0.0.1:8087/v1"
MODEL = "qwen2.5-1.5b"


async def main():
    cases = json.loads(Path(__file__).with_name("route-contrast.json").read_text())
    async with httpx.AsyncClient(timeout=22) as client:
        trials = []
        for label, prompt in [
            ("plan", ""),
            ("word", PROMPT),
            ("examples", PROMPT + EXAMPLES),
        ]:
            for i, (text, expected) in enumerate(cases):
                before = time.monotonic()
                if prompt:
                    reply = await client.post(
                        URL + "/chat/completions",
                        json=dict(
                            model=MODEL,
                            messages=[
                                dict(role="system", content=prompt),
                                dict(role="user", content=text),
                            ],
                            temperature=0,
                            max_tokens=4,
                            grammar=GRAMMAR,
                        ),
                    )
                    body = reply.raise_for_status().json()
                    action = body["choices"][0]["message"]["content"]
                else:
                    planner = Planner(client, URL, MODEL)
                    action = (
                        await planner.propose(
                            text, dict(cart=[], candidates=[], previous=[], step=1)
                        )
                    ).action
                trials.append(
                    dict(
                        candidate=label,
                        index=i,
                        expected=expected,
                        action=action,
                        ms=round((time.monotonic() - before) * 1000),
                    )
                )
            batch = trials[-len(cases) :]
            print(
                label,
                sum(x["expected"] == x["action"] for x in batch),
                sum(x["ms"] for x in batch) / len(cases),
                flush=True,
            )
    with Path(sys.argv[1]).open("x") as dest:
        json.dump(trials, dest, indent=2)


if __name__ == "__main__":
    asyncio.run(main())

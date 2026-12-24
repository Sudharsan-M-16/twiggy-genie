"""Loopback-only held workload. Route accuracy is a proxy, not order success."""

import asyncio
import json
from time import monotonic

import httpx
from twiggy import planner

CASES = [
    ("Lunch options under ₹380 please", "search"),
    ("मुझे शाकाहारी खाना चाहिए", "search"),
    ("Phir se mera usual", "usual"),
    ("Where is my dinner order?", "track"),
    ("Replace paneer with something mild", "swap"),
    ("Take the rice off my order", "remove"),
    ("Make that four", "change"),
    ("Pick the second dish", "add"),
]
SHORT = """Classify a meal request as search, usual, track, add, change quantity (change), swap, remove, preview or clarify. Return only action and essential restrictions. Never checkout."""


async def compare():
    original = planner.PROMPT
    async with httpx.AsyncClient(trust_env=False) as http:
        try:
            for block, variant in enumerate("ABBA"):
                planner.PROMPT = original if variant == "A" else SHORT
                for i, (request, expected) in enumerate(CASES):
                    client = planner.Planner(
                        http, "http://127.0.0.1:8087/v1", "qwen2.5-1.5b"
                    )
                    start = monotonic()
                    response = await client.propose(request, {})
                    print(
                        json.dumps(
                            dict(
                                block=block,
                                variant=variant,
                                index=i,
                                action=response.action,
                                correct=response.action == expected,
                                ms=round((monotonic() - start) * 1000),
                                usage=client.usage,
                            )
                        ),
                        flush=True,
                    )
        finally:
            planner.PROMPT = original


if __name__ == "__main__":
    asyncio.run(compare())

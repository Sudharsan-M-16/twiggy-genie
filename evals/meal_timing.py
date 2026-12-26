"""Proposal-only study. Does removing relative time cues lose genuine delay reports?"""

import asyncio
import json
import re
from pathlib import Path

import httpx
from twiggy.planner import Planner

# Two temporal frames, four meals, three distinct purposes. This diagnostic
# was specified after the public framing failure. It is development evidence.
CASES = [
    (request, expected)
    for meal in ("breakfast", "lunch", "dinner", "snack")
    for adjective in ("early", "late")
    for request, expected in (
        (f"any {adjective} {meal} ideas within ₹410?", "search"),
        (f"where is my {adjective} {meal}?", "track"),
        (f"my usual {adjective} {meal} please", "usual"),
    )
]


async def main():
    result = []
    async with httpx.AsyncClient(timeout=24) as client:
        for text, expected in CASES:
            for mode in ("released", "normalized", "structured"):
                request = text
                model = "qwen2.5-1.5b"
                if mode == "normalized":
                    request = re.sub(
                        r"\b(?:late|early) (?=breakfast|lunch|dinner|snack)", "", text
                    )
                if mode == "structured":
                    # Use the normal fallback contract while sending to the
                    # same single-model llama.cpp server (no external URL).
                    model = "full"
                planner = Planner(client, "http://127.0.0.1:8087/v1", model)
                context = dict(cart=[], candidates=[], previous=[], step=1)
                payload = planner._payload(request, context)
                payload["model"] = "qwen2.5-1.5b"
                response = await client.post(planner.url, json=payload)
                body = response.raise_for_status().json()
                content = body["choices"][0]["message"]["content"]
                action = (
                    json.loads(content)["action"] if mode == "structured" else content
                )
                result.append(
                    dict(
                        text=text,
                        expected=expected,
                        mode=mode,
                        action=action,
                        correct=action == expected,
                        tokens=body["usage"]["completion_tokens"],
                    )
                )
    path = Path("artifacts/zenith/meal-timing.json")
    with path.open("x") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    asyncio.run(main())

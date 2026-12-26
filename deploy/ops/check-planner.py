"""Release preflight. Exercise both proposal grammars against loopback, without MCP."""

import asyncio
import json

import httpx
from twiggy.planner import Planner
from twiggy.retrieval import transliterate


async def check():
    rows = []
    async with httpx.AsyncClient(trust_env=False) as client:
        for text, route in [
            ("Find vegetarian lunch", "short"),
            ("Find dinner within 55 minutes", "full"),
            ("Show vegetarian lunch", "short"),
        ]:
            planner = Planner(client, "http://127.0.0.1:8087/v1", "qwen2.5-1.5b")
            context = dict(cart=[], candidates=[], previous=[], step=1)
            # Agent.turn applies this exact normalization before calling reason.
            request = transliterate(text.strip()).casefold()
            proposal = await planner.propose(request, context)
            if proposal.action != "search" or not planner.usage[-1].get(
                "completion_tokens"
            ):
                raise RuntimeError("Unexpected planner response. Hold promotion.")
            rows.append(
                dict(route=route, ms=planner.elapsed_ms, usage=planner.usage[-1])
            )
    print(json.dumps({"loopback": rows}))


if __name__ == "__main__":
    asyncio.run(check())

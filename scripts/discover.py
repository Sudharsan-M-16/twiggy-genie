"""Record the real negotiated protocol and deduplicated schemas, never credentials."""

import asyncio
import json
import sys

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def discover(base):
    async with httpx.AsyncClient() as http:
        response = await http.post(
            base + "/api/eval/token",
            json=dict(diet="veg", city="Chennai", allergens=["peanuts"], budget=500),
        )
        response.raise_for_status()
        http.headers["Authorization"] = "Bearer " + response.json()["token"]
        async with (
            streamable_http_client(base + "/mcp", http_client=http) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            info = await session.initialize()
            tools = (await session.list_tools()).tools
            assert all(t.outputSchema == tools[0].outputSchema for t in tools)
            print(
                json.dumps(
                    dict(
                        protocol=info.protocolVersion,
                        inputs={t.name: t.inputSchema for t in tools},
                        shared_output=tools[0].outputSchema,
                    ),
                    indent=2,
                )
            )


if __name__ == "__main__":
    asyncio.run(discover(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"))

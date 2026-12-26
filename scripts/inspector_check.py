"""Run an independent, installed MCP Inspector CLI against the public demo."""

import json
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import httpx

ORIGIN = "https://13.239.133.4"


def inspect(revision: str, executable: str) -> dict:
    def ready():
        status = client.get("/ready").raise_for_status().json()
        if not (
            status["simulated"] and status["ready"] and status["release"] == revision
        ):
            raise ValueError("Unexpected release or unavailable demo")

    with (
        httpx.Client(base_url=ORIGIN, timeout=12) as client,
        tempfile.TemporaryDirectory() as folder,
    ):
        ready()
        profile = dict(city="Chennai", diet="veg", budget=300, allergens=["peanuts"])
        token = (
            client.post("/api/eval/token", json=profile)
            .raise_for_status()
            .json()["token"]
        )
        settings = dict(
            type="streamable-http",
            url=ORIGIN + "/mcp",
            headers={"Authorization": "Bearer " + token},
        )
        # Keep the demo bearer out of argv, terminal output and receipts.
        config = Path(folder) / "client.json"
        config.touch(mode=0o600)
        config.write_text(json.dumps({"mcpServers": {"twiggy": settings}}))

        def run(*args):
            proc = subprocess.run(
                [
                    executable,
                    "--cli",
                    "--config",
                    str(config),
                    "--server",
                    "twiggy",
                    "--method",
                    *args,
                ],
                capture_output=True,
                timeout=35,
                env={"PATH": os.environ["PATH"], "HOME": folder},
            )
            if proc.returncode:
                raise RuntimeError(
                    f"Inspector {args[0]} failed (exit {proc.returncode})"
                )
            return json.loads(proc.stdout)

        tools = run("tools/list")["tools"]
        schemas = json.loads(Path("artifacts/tools.json").read_text())["inputs"]
        names = [t["name"] for t in tools]
        if (
            len(names) != len(schemas)
            or {t["name"]: t["inputSchema"] for t in tools} != schemas
        ):
            raise ValueError("Inspector schema mismatch")
        reply = run("tools/call", "--tool-name", "view_cart")
        cart = reply["structuredContent"]
        if (
            reply.get("isError")
            or not cart["ok"]
            or cart["items"]
            or cart["total_paise"] != 0
        ):
            raise ValueError("Expected a new simulated profile with an empty cart")
        ready()
        return dict(
            utc=datetime.now(UTC).isoformat(),
            url=ORIGIN,
            release=revision,
            client="MCP Inspector CLI",
            names=names,
            schemas_match=True,
            empty_cart=True,
        )


if __name__ == "__main__":
    print(json.dumps(inspect(*sys.argv[1:]), indent=2))

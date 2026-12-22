"""Short, read-only HTTPS/ASGI check. Exit nonzero on any failure, including revision drift."""

import json
import sys
import time
from datetime import UTC, datetime

import httpx


def sample(client, release):
    row = {"utc": datetime.now(UTC).isoformat(), "ok": False}
    start = time.monotonic()
    try:
        ready = client.get("/ready").raise_for_status().json()
        row["ready_ms"] = round(1000 * (time.monotonic() - start))
        row["model_available"] = ready.get("model") == "available"
        row["release_matches"] = ready.get("release") == release
        row["unsigned_mcp_rejected"] = client.post("/mcp").status_code == 401
        row["ok"] = all(
            (
                ready.get("ready") is True,
                ready.get("simulated") is True,
                row["model_available"],
                row["release_matches"],
                row["unsigned_mcp_rejected"],
            )
        )
    except (httpx.HTTPError, ValueError, AttributeError) as exc:
        row["error"] = type(exc).__name__
    return row


if __name__ == "__main__":
    base, version = sys.argv[1:]
    passed = True
    with httpx.Client(base_url=base, timeout=8) as c:
        for index in range(5):
            if index:
                time.sleep(10)
            result = sample(c, version)
            print(json.dumps(result), flush=True)
            passed &= result["ok"]
    sys.exit(0 if passed else 1)

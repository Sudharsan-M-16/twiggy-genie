"""Short, read-only HTTPS/ASGI check. Exit nonzero on any failure, including revision drift."""

import json
import ssl
import sys
import time
from datetime import UTC, datetime

import httpx


def valid_until(cert, now):
    """Require more than one day to recover from a failed renewal."""
    try:
        return ssl.cert_time_to_seconds(cert["notAfter"]) > now + 86400
    except (KeyError, TypeError, ValueError):
        return False


def sample(client, release):
    row = {"utc": datetime.now(UTC).isoformat(), "ok": False}
    start = time.monotonic()
    try:
        response = client.get("/ready").raise_for_status()
        if response.url.scheme == "https":
            stream = response.extensions.get("network_stream")
            tls = stream.get_extra_info("ssl_object") if stream else None
            cert = (tls.getpeercert() or {}) if tls else {}
            row["tls_expiry"] = cert.get("notAfter")
            if not valid_until(cert, time.time()):
                return row | {"error": "TLS_EXPIRY"}
        ready = response.json()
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

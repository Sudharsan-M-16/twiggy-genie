"""One configured authority for browser, MCP and OAuth, independent of headers."""

import os
import re

LOOPBACK = {"localhost", "127.0.0.1"}


def canonical_origin(value: str) -> str:
    # Match the DNS or IPv4 hosts accepted by our proxy and TrustedHost.
    match = re.fullmatch(
        r"(https?)://([A-Za-z0-9.-]{1,253})(?::([0-9]{1,5}))?/?", value
    )
    if not match:
        raise ValueError(
            "PUBLIC_ORIGIN must be an origin without a path or credentials"
        )
    scheme, hostname, raw_port = match.groups()
    hostname = hostname.lower()
    default = 443 if scheme == "https" else 80
    port = int(raw_port) if raw_port else default
    if (
        (scheme == "http" and hostname not in LOOPBACK)
        or not 1 <= port <= 65535
        or any(
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in hostname.split(".")
        )
    ):
        raise ValueError("PUBLIC_ORIGIN must use HTTPS or local loopback HTTP")
    return f"{scheme}://{hostname}" + (f":{port}" if port != default else "")


origin = canonical_origin(os.getenv("PUBLIC_ORIGIN", "http://localhost:8000"))

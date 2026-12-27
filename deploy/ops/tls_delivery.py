"""Bounded TLS check for the existing renewal unit. No private key access."""

import hashlib
import json
import socket
import ssl
import time
from datetime import UTC, datetime
from pathlib import Path

IP = "13.239.133.4"


def disk_leaf():
    return ssl.PEM_cert_to_DER_cert(
        Path("/etc/letsencrypt/live", IP, "cert.pem").read_text("ascii")
    )


def presented():
    # A fresh TCP connection to the local listener, validated against the public IP.
    context = ssl.create_default_context()
    with (
        socket.create_connection(("127.0.0.1", 443), timeout=3) as conn,
        context.wrap_socket(conn, server_hostname=IP) as tls,
    ):
        return tls.getpeercert(binary_form=True), ssl.cert_time_to_seconds(
            tls.getpeercert()["notAfter"]
        )


def assess(disk, leaf, expiry, now):
    remaining = int(expiry - now)
    status = "ok"
    if disk != leaf or remaining <= 36 * 3600:
        status = "critical"
    elif remaining <= 48 * 3600:
        status = "warning"
    return dict(
        status=status,
        remaining_seconds=remaining,
        disk_matches=disk == leaf,
        sha256=hashlib.sha256(leaf).hexdigest(),
        expires=datetime.fromtimestamp(expiry, UTC).isoformat(),
    )


def main():
    # Nginx reload can return before the replacement workers accept connections.
    for attempt in range(3):
        if attempt:
            time.sleep(2)
        try:
            disk = disk_leaf()
            leaf, expiry = presented()
            result = assess(disk, leaf, expiry, time.time())
            if result["disk_matches"]:
                break
        except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
            result = dict(status="critical", error=type(exc).__name__)
    priority = {"ok": 6, "warning": 4, "critical": 2}[result["status"]]
    print(f"<{priority}>twiggy-tls " + json.dumps(result, sort_keys=True))
    return int(result["status"] == "critical")


if __name__ == "__main__":
    raise SystemExit(main())

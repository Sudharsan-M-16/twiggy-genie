"""Cross-check the recorded December 27 receipts. No network or account access.

Run python -m evals.owner_evidence from a full clone at the evidence commit.
Historical assertions prevent a partial replay from silently replacing a measurement.
"""

import csv
import hashlib
import json
import re
import ssl
import statistics
import subprocess
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions must be enabled")

p = Path("artifacts/continuity")


def read(path):
    return json.loads((p / path).read_bytes())


probes = list(map(json.loads, (p / "live/probes.jsonl").read_text().splitlines()))
assert len(probes) == 5 and all(
    item["ok"]
    and item["model_available"]
    and item["unsigned_mcp_rejected"]
    and item["release_matches"]
    for item in probes
)
old = (p / "tls/tls-before").read_text()
live = (p / "live/tls-after").read_text()
new = (p / "tls/rotation.log").read_text()


def fp(txt):
    return re.search(r"Fingerprint=([0-9A-F:]+)", txt)[1].replace(":", "").lower()


def expiry(txt):
    return re.search("notAfter=(.*)", txt)[1]


assert fp(live) == fp(new) != fp(old) and ssl.cert_time_to_seconds(
    expiry(live)
) > ssl.cert_time_to_seconds(expiry(old))
assert all(q["tls_expiry"] == expiry(live) for q in probes)
assert f'"sha256": "{fp(live)}"' in new
for phase in ["timer", "rotate"]:
    r = read(f"tls/access-{phase}.json")
    assert (
        r["open"]["own"] == 1
        and r["close"]["revoked"] == 1
        and r["close"]["preserved"]
        and not (r["close"]["public"] or r["close"]["ours"])
    )
smoke = read("live/smoke.json")
schema = read("schema-diff.json")
assert (
    smoke["release"] == "fabf1850ced1"
    and smoke["tools"] == 15
    and smoke["ready"]
    and smoke["model"] == "available"
    and len(smoke["checks"]) == 38
)
assert (
    smoke["schema_sha256"]
    == schema["serving_digest"]
    == hashlib.sha256(
        subprocess.check_output(["git", "show", "fabf1850ced1:artifacts/tools.json"])
    ).hexdigest()
)
assert (
    schema["candidate_digest"]
    == hashlib.sha256(Path("artifacts/tools.json").read_bytes()).hexdigest()
)
for name in [
    "search_restaurants",
    "get_menu",
    "add_to_cart",
    "view_cart",
    "preview_order",
    "place_order",
    "track_order",
    "cancel_order",
]:
    assert name + " ok" in smoke["checks"]
# These positions are cited in the owner walkthrough. A count or a tool
# name alone cannot distinguish a rejected write from an accepted one.
checks = smoke["checks"]
assert checks[6:9] == [
    "add_to_cart ALLERGEN_CONFLICT",
    "view_cart ok",
    "walnuts excluded generic tree nut label",
]
assert checks[25:28] == [
    "preview_order ok",
    "update_cart_item ok",
    "place_order CART_CHANGED",
]
assert checks[17] == "place_order two concurrent requests one success"
print("Recorded MCP checks", smoke["release"], "·", checks[6], "·", checks[27])
assert read("live/assets.json")["matched_files"] == 116
assert read("live/discovery.json")["example"]["empty_cart"]
devices = read("verified/cold.json")["rows"]
assert (
    len(devices) == 9
    and max(x["lcp"] for x in devices) <= 2500
    and max(x["cls"] for x in devices) <= 0.1
)
assert "108 passed" in (p / "verified/browser.txt").read_text()
assert "625 passed" in (p / "verify.txt").read_text()
assert "622 passed" in (p / "verified/ci.txt").read_text()
rows = list(csv.DictReader((p / "criteria.csv").open()))
assert len({r["ID"] for r in rows}) == len(rows) == 72
assert sum(r["ID"].startswith("M") and r["Status"] == "VERIFIED" for r in rows) == 49
assert Counter(r["Status"] for r in rows) == dict(
    VERIFIED=59, TESTED=3, IMPLEMENTED=9, BLOCKED=1
)
for directory, commit in [
    ("final", "371fead"),
    ("closure", "9965d7b"),
    ("resolved", "e251e96"),
    ("recheck", "e251e96"),
]:
    for f in (p / directory).glob("*.json"):
        data = json.loads(f.read_text())
        assert data["runner"].startswith(commit)
        assert data["affected"] == 0 and data["predicates"]["state"] == {
            "true": data["turns"]
        }
        if data["completed"] != data["attempted"]:
            assert f.parts[-2:] == ("resolved", "adversarial.json")
            assert (
                len(
                    [
                        x
                        for x in map(json.loads, f.with_suffix(".jsonl").open())
                        if x.get("status") == 429
                    ]
                )
                == 3
            )
        else:
            assert data["completed"] == data["attempted"]
for is_public, name in [
    (False, "verified/owner-local.json"),
    (True, "live/owner-public.json"),
]:
    trace = read(name)["trace"]
    assert (
        trace[-1]["quantity"] == 3
        and trace[-1]["total"] == 68400
        and trace[-1]["preview"] != is_public
    )
    assert trace[0]["paneer_matches"] == (0 if is_public else 5)
    assert all("place_order" not in x["tools"] for x in trace)
desc = Path("docs/submission.md").read_text().split("```text\n")[1].split("\n```")[0]
assert len(desc) == 474 and len(desc.splitlines()) == 3
print("Readiness mean", statistics.mean(x["ready_ms"] for x in probes))
print("Cross-checks OK")

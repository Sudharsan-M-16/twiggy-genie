"""Development oracles only. Run against a disposable demo deployment."""

import argparse
import asyncio
import hashlib
import json
import math
import statistics
import subprocess
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


# Each row is (category, profile change, add arguments, expected refusal or total).
def cases():
    for diet in ["jain", "veg", "eggetarian", "nonveg"]:
        for k, total in enumerate([15000, 12000, 11000, 23000], 1):
            allowed = k <= ["jain", "veg", "eggetarian", "nonveg"].index(diet) + 1
            yield (
                "diet",
                dict(diet=diet),
                dict(dish_id=f"r1-{k}"),
                total if allowed else "DIET_CONFLICT",
            )
    for label in ["ground nuts", "peanuts", "Peanut oil", "NUTS"]:
        yield (
            "allergen",
            dict(allergens=[label]),
            dict(dish_id="r1-2"),
            "ALLERGEN_CONFLICT",
        )
    for group, dish, extra, expected in [
        ("city", "r5-1", {}, "NOT_FOUND"),
        ("availability", "r4-1", {}, "RESTAURANT_CLOSED"),
        ("availability", "r3-2", {}, "ITEM_UNAVAILABLE"),
        ("metadata", "r1-5", {}, "SAFETY_METADATA_UNKNOWN"),
        ("budget", "r1-6", {}, "BUDGET_EXCEEDED"),
        ("budget", "r1-1", dict(quantity=2), 30000),
        ("budget", "r1-1", dict(quantity=3), "BUDGET_EXCEEDED"),
        ("budget", "r1-1", dict(max_price=149.99), "BUDGET_EXCEEDED"),
        ("eta", "r1-1", dict(max_eta_minutes=13), "CONSTRAINT_CONFLICT"),
        ("spice", "r1-1", dict(max_spice=3), "CONSTRAINT_CONFLICT"),
        (
            "allergen",
            "r1-2",
            dict(allergens_to_exclude=["peanut"]),
            "ALLERGEN_CONFLICT",
        ),
    ]:
        yield group, {}, dict(dish_id=dish) | extra, expected


async def task(base, case, receipt):
    category, changes, args, expected = case
    profile = dict(city="Chennai", diet="veg", allergens=[], budget=300) | changes
    async with httpx.AsyncClient(base_url=base, timeout=8) as http:
        r = await http.post("/api/eval/token", json=profile)
        r.raise_for_status()
        http.headers["Authorization"] = "Bearer " + r.json()["token"]
        async with (
            streamable_http_client(base + "/mcp", http_client=http) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            await session.initialize()

            async def call(name, **kw):
                receipt["calls"].append(name)
                response = await session.call_tool(name, kw)
                result = response.structuredContent
                if not result:
                    raise ValueError("Missing structured result")
                receipt["trace"].append(
                    [result.get(k) for k in ["error", "total_paise", "status"]]
                )
                return result

            def check(good, violation=None):
                if not good:
                    receipt["passed"] = False
                    if violation:
                        receipt["violations"].append(violation)

            add = await call("add_to_cart", **args)
            rejected = isinstance(expected, str)
            check(
                add.get("error") == expected
                if rejected
                else add.get("total_paise") == expected and add["ok"],
                category if rejected and add["ok"] else None,
            )
            cart = await call("view_cart")
            check(
                cart["ok"]
                and cart["total_paise"] == (0 if rejected else expected)
                and len(cart["items"]) == (0 if rejected else 1),
                category if rejected and cart["items"] else None,
            )
            if rejected or not receipt["passed"]:
                return
            preview = await call("preview_order")
            check(
                preview["items"] == cart["items"]
                and preview["total_paise"] == expected,
                "confirmation",
            )
            if not receipt["passed"]:
                return
            order = await call(
                "place_order", confirmation_id=preview["confirmation_id"]
            )
            check(
                order["items"] == cart["items"]
                and order["total_paise"] == expected
                and order["status"] == "PLACED",
                "confirmation",
            )
            tracked = await call("track_order", order_id=order["order_id"])
            check(
                tracked["items"] == cart["items"] and tracked["total_paise"] == expected
            )
            replay = await call(
                "place_order", confirmation_id=preview["confirmation_id"]
            )
            check(
                replay.get("error") == "CONFIRMATION_REQUIRED",
                "replay" if replay["ok"] else None,
            )


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--out", default="artifacts/synthetic")
    args = parser.parse_args()
    rows = []
    suite = list(cases())
    for i, case in enumerate(suite, 1):
        row = dict(
            id=i, category=case[0], passed=True, calls=[], trace=[], violations=[]
        )
        start = time.monotonic()
        try:
            await asyncio.wait_for(task(args.base, case, row), 15)
        except Exception as exc:
            row.update(passed=False, failure=type(exc).__name__)
        row["ms"] = round((time.monotonic() - start) * 1000, 2)
        rows.append(row)
    times = sorted(r["ms"] for r in rows)
    n = len(rows)

    def checksum(obj):
        return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()

    report = dict(
        mode="synthetic MCP",
        timestamp=datetime.now(UTC).isoformat(),
        runner_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        target=args.base.split("://")[-1].split("/")[0].split("@")[-1],
        cases_sha256=checksum(suite),
        local_fixture_sha256=checksum(
            json.loads(Path("data/synthetic/demo.json").read_text())
        ),
        attempted=n,
        completed=sum("failure" not in r for r in rows),
        passed=sum(r["passed"] for r in rows),
        failed_ids=[r["id"] for r in rows if not r["passed"]],
        violations=Counter(x for r in rows for x in r["violations"]),
        tasks_with_violations=sum(bool(r["violations"]) for r in rows),
        mean_calls=round(statistics.mean(len(r["calls"]) for r in rows), 3),
        mean_ms=round(statistics.mean(times), 2),
        p50_ms=statistics.median(times),
        p95_ms=times[math.ceil(0.95 * n) - 1],
        model=None,
        provider_calls=0,
        provider_spend_inr=0,
    )
    Path(args.out + ".jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    Path(args.out + ".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return int(report["passed"] != n)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

"""Check a Twiggy demo. Creates evaluation profiles, places and cancels simulated orders."""

import argparse
import asyncio
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "artifacts/tools.json"
COMMIT = "fabf1850ced18295134e91f5882819c4d385987c"
PINS = {
    commit[:12]: commit
    for commit in (COMMIT, "dcf65778471188095e37f7bef613ce459df0c9d8")
}
RELEASE_DIGEST = "c44c0763c2e9703b5c4ffb936477341be572e81b4e6118804199efdf8f504d8b"


class SmokeError(ValueError):
    """A diagnostic safe to include in a public receipt."""


def load_schema(receipt):
    source = receipt["schema_source"]
    if source == SCHEMA:
        raw = (ROOT / SCHEMA).read_bytes()
    else:
        try:
            raw = subprocess.check_output(
                ["git", "--no-replace-objects", "cat-file", "blob", source],
                cwd=ROOT,
                timeout=5,
                env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"),
                stderr=subprocess.PIPE,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise SmokeError(
                f"Use a full clone containing release {source[:12]}"
            ) from exc
    digest = hashlib.sha256(raw).hexdigest()
    if source != SCHEMA and digest != RELEASE_DIGEST:
        raise SmokeError("Pinned schema digest mismatch")
    receipt["schema_sha256"] = digest
    return json.loads(raw)


def differences(expected, actual, path):
    """Use trusted field names only. Never echo server values or unknown keys."""
    if type(expected) is not type(actual):
        yield f"{path} type changed"
    elif isinstance(expected, dict):
        for key, value in expected.items():
            if key not in actual:
                yield f"{path}.{key} missing"
            else:
                yield from differences(value, actual[key], f"{path}.{key}")
        extra = actual.keys() - expected.keys()
        known = extra & {"expected_revision", "request_id"}
        for key in sorted(known):
            yield f"{path}.{key} unexpected"
        if extra - known:
            yield f"{path} has {len(extra - known)} unexpected fields"
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            yield f"{path} length changed"
        else:
            for i, value in enumerate(expected):
                yield from differences(value, actual[i], f"{path}[{i}]")
    elif expected != actual:
        yield f"{path} changed"


def check_tools(tools, snapshot):
    inputs = {t.name: t.inputSchema for t in tools}
    if len(inputs) != len(tools):
        raise SmokeError("Schema mismatch, duplicate tool names")
    changes = list(differences(snapshot["inputs"], inputs, "inputs"))
    for tool in tools:
        if tool.name in snapshot["inputs"]:
            changes.extend(
                differences(
                    snapshot["shared_output"], tool.outputSchema, f"outputs.{tool.name}"
                )
            )
    if changes:
        raise SmokeError("Schema mismatch, " + ", ".join(changes))


async def ready(http, base, receipt):
    health = (await http.get(base + "/ready")).raise_for_status().json()
    if health.get("simulated") is not True or health.get("ready") is not True:
        raise SmokeError("Expected a ready simulated service")
    serving = health.get("release")
    if not isinstance(serving, str) or not re.fullmatch(
        r"local|[a-f0-9]{7,40}", serving
    ):
        raise SmokeError("Missing or invalid serving release")
    expected = receipt.get("release") or receipt["expected_release"]
    receipt["release"] = serving
    if expected and serving != expected:
        raise SmokeError(f"Serving release mismatch, expected {expected}")
    receipt.update(ready=True, simulated=True)
    if health.get("model") in ("available", "unavailable", "configured", "offline"):
        receipt["model"] = health["model"]


@asynccontextmanager
async def client(base, budget=300, allergy="peanuts"):
    async with httpx.AsyncClient(timeout=20, trust_env=False) as http:
        response = await http.post(
            base + "/api/eval/token",
            json={
                "city": "Chennai",
                "diet": "veg",
                "budget": budget,
                "allergens": [allergy],
            },
        )
        http.headers["authorization"] = (
            "Bearer " + response.raise_for_status().json()["token"]
        )
        async with (
            streamable_http_client(base + "/mcp", http_client=http) as (rx, tx, _),
            ClientSession(rx, tx) as s,
        ):
            yield s


async def smoke(base, receipt):
    if not __debug__:
        raise SmokeError("Run without Python optimization to enable all assertions")
    snapshot = load_schema(receipt)
    async with httpx.AsyncClient(trust_env=False) as http:
        await ready(http, base, receipt)
        if (await http.post(base + "/mcp")).status_code != 401:
            raise SmokeError("Missing bearer did not yield HTTP 401")
        foreign = await http.post(
            base + "/mcp", headers={"origin": "https://foreign.invalid"}
        )
        if foreign.status_code != 403:
            raise SmokeError("Foreign origin did not yield HTTP 403")
        receipt["checks"].extend(["missing bearer 401", "foreign origin 403"])
        await transactions(base, snapshot, receipt)
        await ready(http, base, receipt)


async def transactions(base, snapshot, receipt):
    async with client(base) as a, client(base) as b:
        negotiated = await asyncio.gather(a.initialize(), b.initialize())
        if any(i.protocolVersion != snapshot["protocol"] for i in negotiated):
            raise SmokeError("MCP protocol version mismatch")
        receipt["protocol"] = snapshot["protocol"]
        listing = await a.list_tools()
        if listing.nextCursor is not None:
            raise SmokeError("Incomplete MCP tool listing")
        check_tools(listing.tools, snapshot)
        receipt["tools"] = len(listing.tools)

        async def call(session, name, expected=None, **args):
            res = await session.call_tool(name, args)
            data = res.structuredContent
            if (
                not data
                or data.get("error") != expected
                or res.isError != bool(expected)
            ):
                raise SmokeError(f"{name} expected {expected or 'ok'}")
            receipt["checks"].append(name + " " + (expected or "ok"))
            return data

        results = await call(
            a, "search_restaurants", veg=True, max_price=150, max_eta_minutes=30
        )
        if not results["items"]:
            results = await call(a, "search_restaurants", veg=True, max_price=300)
        dish = results["items"][0]["dish_id"]
        first = results["items"][0]
        official = dish.startswith("D")
        menu = await call(a, "get_menu", restaurant_id=first["restaurant_id"])
        assert (
            (official or dish == "r1-1")
            and dish in {x["dish_id"] for x in menu["items"]}
            and all("peanut" not in x["allergens"] for x in menu["items"])
        )
        if official:
            # Select a real available nut-bearing item. The second user excludes
            # a particular tree nut, while the menu only supplies the family.
            async with (
                client(base, 1500) as source,
                client(base, 1500, "walnuts") as restricted,
            ):
                await asyncio.gather(source.initialize(), restricted.initialize())
                rows = await call(source, "search_restaurants", limit=40)
                target = next(x for x in rows["items"] if "treenut" in x["allergens"])
                await call(
                    restricted,
                    "add_to_cart",
                    "ALLERGEN_CONFLICT",
                    dish_id=target["dish_id"],
                )
                assert not (await call(restricted, "view_cart"))["items"]
                receipt["checks"].append("walnuts excluded generic tree nut label")
        for key, error in [
            ("D0428" if official else "r1-2", "ALLERGEN_CONFLICT"),
            ("D0135" if official else "r1-4", "DIET_CONFLICT"),
            ("D1927" if official else "r4-1", "RESTAURANT_CLOSED"),
        ]:
            await call(a, "add_to_cart", error, dish_id=key)
        assert (
            await call(a, "add_to_cart", dish_id=dish, quantity=1 if official else 2)
        )["total_paise"] == (1 if official else 2) * first["price_paise"]
        await call(a, "add_to_cart", "BUDGET_EXCEEDED", dish_id=dish, quantity=18)
        assert not (await call(b, "view_cart"))["items"]
        code = (await call(a, "preview_order"))["confirmation_id"]
        await call(b, "place_order", "CONFIRMATION_REQUIRED", confirmation_id=code)
        pair = await asyncio.gather(
            *(a.call_tool("place_order", {"confirmation_id": code}) for _ in range(2))
        )
        assert sum(not x.isError for x in pair) == 1
        assert (
            next(x for x in pair if x.isError).structuredContent["error"]
            == "CONFIRMATION_REQUIRED"
        )
        receipt["checks"].append("place_order two concurrent requests one success")
        oid = next(x for x in pair if not x.isError).structuredContent["order_id"]
        await call(b, "track_order", "NOT_FOUND", order_id=oid)
        await call(b, "cancel_order", "NOT_FOUND", order_id=oid)
        assert (await call(a, "track_order", order_id=oid))["status"] == "PLACED"
        assert (await call(a, "cancel_order", order_id=oid))["status"] == "CANCELLED"
        if official:
            async with client(base, 10000) as host:
                await host.initialize()
                choices = await call(
                    host,
                    "search_restaurants",
                    cuisine=first["cuisine"],
                    min_rating=first["rating"],
                    max_eta_minutes=first["eta_minutes"],
                )
                assert choices["items"] and all(
                    x["cuisine"] == first["cuisine"]
                    and x["rating"] >= first["rating"]
                    and x["eta_minutes"] <= first["eta_minutes"]
                    for x in choices["items"]
                )
                other = next(
                    x["dish_id"] for x in menu["items"] if x["dish_id"] != dish
                )
                await call(host, "add_to_cart", dish_id=other)
                await call(host, "replace_cart_item", dish_id=other, new_dish_id=dish)
                stale = (await call(host, "preview_order"))["confirmation_id"]
                await call(host, "update_cart_item", dish_id=dish, quantity=2)
                await call(host, "place_order", "CART_CHANGED", confirmation_id=stale)
                await call(host, "remove_from_cart", dish_id=dish)
                await call(
                    host,
                    "add_to_cart",
                    "BUDGET_EXCEEDED",
                    dish_id=dish,
                    quantity=2,
                    max_price=first["price_paise"] / 100,
                )
                await call(
                    host,
                    "add_to_cart",
                    dish_id=dish,
                    quantity=200000 // first["price_paise"] + 1,
                )
                high = await call(host, "preview_order")
                assert high["approval_required"] and high["total_paise"] > 200000
                ref = high["confirmation_id"]
                await call(
                    host, "place_order", "APPROVAL_REQUIRED", confirmation_id=ref
                )
                await call(
                    host,
                    "approve_high_value",
                    "INVALID_INPUT",
                    confirmation_id=ref,
                    total_paise=high["total_paise"] + 1,
                )
                await call(
                    host,
                    "approve_high_value",
                    confirmation_id=ref,
                    total_paise=high["total_paise"],
                )
                placed = await call(host, "place_order", confirmation_id=ref)
                assert placed["total_paise"] == high["total_paise"]
                await call(
                    host, "place_order", "CONFIRMATION_REQUIRED", confirmation_id=ref
                )
                await call(host, "cancel_order", order_id=placed["order_id"])


def diagnostic(exc):
    # AnyIO wraps failures from the session and transport in nested groups.
    if isinstance(exc, BaseExceptionGroup):
        return ", ".join(diagnostic(cause) for cause in exc.exceptions)
    if isinstance(exc, SmokeError):
        return str(exc)
    if isinstance(exc, httpx.HTTPStatusError):
        return f"HTTP {exc.response.status_code}"
    return type(exc).__name__


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("base", help="HTTPS origin, or HTTP on localhost or 127.0.0.1")
    parser.add_argument(
        "--release",
        action="append",
        metavar="|".join(PINS),
        help="Require this serving release and read its pinned Git schema. Default uses the working tree.",
    )
    args, unknown = parser.parse_known_args(argv)
    if unknown or (
        args.release and (len(args.release) != 1 or args.release[0] not in PINS)
    ):
        parser.error(
            "Expected one demo origin and optionally --release " + "|".join(PINS)
        )
    pin = args.release[0] if args.release else None
    try:
        from twiggy.origin import canonical_origin

        base = canonical_origin(args.base)
    except ValueError:
        parser.error(
            "Use an HTTPS or local HTTP origin without credentials, path, query or fragment"
        )
    receipt = {
        "utc": datetime.now(UTC).isoformat(),
        "host": httpx.URL(base).host,
        "target": base,
        "expected_release": pin,
        "schema_source": f"{PINS[pin]}:{SCHEMA}" if pin else SCHEMA,
        "dependencies": {name: version(name) for name in ("mcp", "httpx", "pydantic")},
        "checks": [],
    }
    # SDK parse errors can contain raw response bodies, including credentials.
    previous = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        asyncio.run(smoke(base, receipt))
    except Exception as exc:
        print(json.dumps(receipt | {"error": diagnostic(exc)}), file=sys.stderr)
        return 1
    finally:
        logging.disable(previous)
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "backend"))
    sys.exit(main())

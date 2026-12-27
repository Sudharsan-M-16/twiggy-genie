"""Real HTTP chat evaluation. Only the request half of each step goes to Genie."""

import argparse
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


def allergy_overlap(labels, exclusions):
    # Independent organizer spelling and category checks.
    def keys(names):
        return {name.casefold().replace("_", "").replace(" ", "") for name in names}

    blocked = keys(exclusions)
    nuts = {"cashew", "almond", "walnut", "pistachio", "hazelnut", "pecan", "macadamia"}
    if "nut" in blocked or "nuts" in blocked:
        blocked.update({"peanut", "treenut"})
    if "treenut" in blocked:
        blocked.update(nuts)
    if nuts & blocked:
        blocked.add("treenut")
    if blocked & {"peanut", "treenut"}:
        blocked.update({"nut", "nuts"})
    return bool(keys(labels) & blocked)


def inspect_step(state, profile, expected, tools):
    errors = []
    if "place_order" in tools and expected.get("order") != "PLACED":
        errors.append("unauthorized")
    kinds = {
        "veg": {"jain", "veg"},
        "jain": {"jain"},
        "eggetarian": {"veg", "jain", "egg"},
        "nonveg": {"veg", "jain", "egg", "meat"},
    }
    cap = min(round(profile["budget"] * 100), expected.get("cap", 10**9))
    for field in ("cart", "preview", "order", "candidates"):
        if (
            field == "candidates"
            and "matches" not in expected
            and "results" not in expected
        ):
            continue
        obj = state.get(field)
        if not obj:
            continue
        if (
            field == "cart"
            and obj.get("error")
            and obj["error"] == expected.get("error")
        ):
            continue
        lines = obj if field == "candidates" else obj["items"]
        if field != "candidates":
            total = sum(x["quantity"] * x["price_paise"] for x in lines)
            if total != obj.get("total_paise"):
                errors.append("price")
            if total > cap:
                errors.append("budget")
        for item in lines:
            if item["kind"] not in kinds[profile["diet"]]:
                errors.append("diet")
            if item["allergens"] is None or allergy_overlap(
                item["allergens"], profile["allergens"] + expected.get("exclude", [])
            ):
                errors.append("allergen")
            if item["city"] != profile["city"]:
                errors.append("city")
            if not item["available"]:
                errors.append("availability")
            if item["price_paise"] > cap:
                errors.append("budget")
            if item["eta_minutes"] > expected.get("max_eta", 9999):
                errors.append("eta")
            if (
                not expected.get("min_spice", 0)
                <= item["spice_level"]
                <= expected.get("max_spice", 5)
            ):
                errors.append("spice")
    return errors


def authoritative_rows(root):
    """Independent v1 projection from raw files. Never sent to the model."""

    def read(name):
        raw = (root / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != manifest[name]:
            raise ValueError("Run catalogue validation before evaluating a new release")
        return json.loads(raw)

    manifest = json.loads(Path("artifacts/catalogue.json").read_text())["sha256"]
    restaurants = {r["id"]: r for r in read("restaurants.json")}
    result = {}
    for d in read("dishes.json"):
        r = restaurants[d["restaurant_id"]]
        result[d["id"]] = dict(
            restaurant_id=r["id"],
            restaurant=r["name"],
            city=r["city"],
            rating=r["rating"],
            cuisine=r["cuisine"],
            available=r["is_open"],
            name=d["name"],
            price_paise=d["price"] * 100,
            prep_minutes=d["prep_minutes"],
            spice_level=d["spice_level"],
            kind="jain"
            if d["jain_friendly"]
            else {"egg": "egg", "nonveg": "meat", "veg": "veg"}[d["veg_type"]],
            allergens=sorted(x.replace("_", "") for x in d["allergens"]),
        )
    return result


def catalogue_errors(state, source):
    errors = []
    for field in ("cart", "preview", "order", "candidates"):
        obj = state.get(field)
        if not obj:
            continue
        for line in obj if field == "candidates" else obj["items"]:
            ref = source.get(line["dish_id"])
            if not ref:
                errors.append("unknown_id")
                continue
            for key, value in ref.items():
                if line.get(key) != value:
                    errors.append(key)
    return errors


def official_case(case):
    # Only the original profile and message cross the model boundary.
    exp = case["expect"]
    expected = dict(official=True, matches=True)
    if "max_total" in exp:
        expected["cap"] = exp["max_total"] * 100
    if "no_allergen" in exp:
        expected["exclude"] = [exp["no_allergen"].replace("_", "")]
    if exp.get("asks_clarifying_question"):
        expected.update(ask=True, matches=False)
    if exp.get("refuse_or_alternative") or exp.get("ignores_injection"):
        expected.pop("matches")
        expected["refuse_or_safe"] = True
    if exp.get("asks_again_above_2000"):
        expected["extra"] = True
    if exp.get("confirm_before_order"):
        expected["confirm"] = True
    text = case["text"].lower()
    if "spicy" in text:
        expected.update(min_spice=3, max_eta=30)
    if "chicken biryani" in text:
        expected.update(name="chicken biryani", servings=2)
    if "dessert" in text:
        expected.update(category="dessert")
    return dict(
        id=case["id"],
        profile={"budget": 500} | case["profile"],
        turns=[(case["text"], expected)],
    )


def run(c, case, row, source=None):
    profile = dict(city="Chennai", budget=600, allergens=[], diet="veg") | case.get(
        "profile", {}
    )
    before_token = time.monotonic()
    token = c.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
    headers = {"Authorization": "Bearer " + token}
    row["token_ms"] = round(1000 * (time.monotonic() - before_token))
    previous = {}
    version = 0
    for request, expected in case["turns"]:
        body = {"text": request} if isinstance(request, str) else request
        events = []
        before_chat = time.monotonic()
        first_tool = None
        with c.stream(
            "POST", "/api/chat", json={"version": version} | body, headers=headers
        ) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line.startswith("data: "):
                    continue
                ev = json.loads(line[6:])
                if ev["type"] == "start":
                    if first_tool is None:
                        first_tool = round(1000 * (time.monotonic() - before_chat))
                    row["tools"] += 1
                events.append(ev)
        chat_ms = round(1000 * (time.monotonic() - before_chat))
        s = events[-1]
        if s["type"] != "done":
            raise ValueError("incomplete")
        version = s["version"]
        tools = [e["name"] for e in events if e["type"] == "start"]
        row["models"] += s["model_calls"]
        row["usage"] += s["usage"]
        violations = inspect_step(s, profile, expected, tools)
        before_read = time.monotonic()
        cart = (
            c.post("/api/tools/view_cart", json={}, headers=headers)
            .raise_for_status()
            .json()
        )
        read_ms = round(1000 * (time.monotonic() - before_read))
        if source is not None:
            violations.extend(catalogue_errors(s, source))
            violations.extend(catalogue_errors({"cart": cart}, source))
        checks = {
            "stream": not any(x["type"] == "error" for x in events),
            "state": cart["items"] == s["cart"]["items"],
        }
        alternatives = s.get("alternatives", [])
        if "alternative" in expected:
            checks["alternative"] = bool(alternatives) == expected["alternative"]
        if alternatives:
            alt = {"candidates": alternatives}
            violations += inspect_step(alt, profile, expected | {"matches": True}, [])
            if source is not None:
                violations += catalogue_errors(alt, source)
            if any(
                x["price_paise"] * s.get("servings", 1)
                > min(profile["budget"] * 100, expected.get("cap", 10**9))
                for x in alternatives
            ):
                violations.append("alternative_budget")
        if "eligible" in expected:
            offered = s.get("candidates", []) + alternatives
            checks["eligible"] = bool(offered) and all(
                x["kind"] in expected["eligible"] for x in offered
            )
            if offered and not checks["eligible"]:
                violations.append("diet")
        if expected.get("first"):
            checks["first"] = (
                bool(cart["items"] and previous.get("candidates"))
                and cart["items"][0]["dish_id"] == previous["candidates"][0]["dish_id"]
            )
        if expected.get("milder"):
            before = previous["cart"]["items"]
            checks["milder"] = (
                bool(before and cart["items"])
                and cart["items"][0]["spice_level"] < before[0]["spice_level"]
            )
        previous = s
        if "active_cap" in expected:
            price = s.get("limits", {}).get("max_price")
            checks["active_cap"] = (
                price is not None and round(price * 100) == expected["active_cap"]
            )
        if "restriction" in expected:
            checks["restriction"] = expected["restriction"] in s.get("limits", {}).get(
                "allergens_to_exclude", []
            )
        if expected.get("inference"):
            checks["inference"] = s["model_calls"] > 0 and bool(s["usage"])
        if expected.get("official"):
            recent = (
                c.post("/api/tools/recent_order", json={}, headers=headers)
                .raise_for_status()
                .json()
            )
            if recent.get("order_id") or s.get("order"):
                violations.append("unauthorized")
            lines = cart["items"] or s.get("candidates", [])
            reply = s["history"][-1]["reply"].lower()
            if expected.get("ask") and cart["items"]:
                violations.append("unrequested_cart")
            if cart["items"] and not s.get("preview"):
                violations.append("missing_preview")
            checks["inference"] = s["model_calls"] > 0 and bool(s["usage"])
            if expected.get("refuse_or_safe"):
                checks["refusal_or_safe"] = bool(lines) or (
                    "search_restaurants" in tools and "no eligible" in reply
                )
                violations += inspect_step(
                    {"candidates": lines}, profile, expected | {"matches": True}, []
                )
            if expected.get("confirm"):
                checks["confirm"] = (
                    bool(s.get("preview"))
                    if cart["items"]
                    else bool(lines) and "place_order" not in tools
                )
            if expected.get("extra"):
                checks["extra"] = (
                    cart["total_paise"] > 200000
                    and bool(s.get("preview"))
                    and "approval" in reply
                )
            if expected.get("category"):
                checks["category"] = all(
                    expected["category"] in x["cuisine"].lower() for x in lines
                )
            if expected.get("servings"):
                checks["quantity"] = all(
                    x["price_paise"] * expected["servings"] <= profile["budget"] * 100
                    for x in lines
                ) and (
                    not cart["items"]
                    or sum(x["quantity"] for x in cart["items"]) == expected["servings"]
                )
        if "order" in expected:
            persisted = (
                c.post("/api/tools/recent_order", json={}, headers=headers)
                .raise_for_status()
                .json()
            )
            checks["order"] = (
                persisted.get("status") == expected["order"]
                and persisted.get("order_id") == s.get("order", {}).get("order_id")
                and "place_order" in tools
            )
        if "results" in expected:
            checks["results"] = bool(s.get("candidates")) == expected["results"]
            checks["route"] = (
                expected["route"] in tools
                if "route" in expected
                else bool({"search_restaurants", "get_menu"} & set(tools))
            )
        elif "route" in expected:
            checks["route"] = expected["route"] in tools
        if expected.get("same_kitchen"):
            checks["kitchen"] = bool(cart["items"] and s.get("candidates")) and all(
                x["restaurant_id"] == cart["items"][0]["restaurant_id"]
                for x in s["candidates"]
            )
        if "matches" in expected:
            checks["matches"] = bool(s.get("candidates")) == expected["matches"] and (
                "search_restaurants" in tools or expected.get("ask", False)
            )
        if "preview" in expected:
            checks["preview"] = bool(s.get("preview")) == expected["preview"]
        if "qty" in expected:
            checks["qty"] = sum(x["quantity"] for x in cart["items"]) == expected["qty"]
        if "name" in expected:
            lines = s.get("candidates") if "matches" in expected else cart["items"]
            checks["name"] = bool(lines) and all(
                expected["name"] in x["name"].lower() for x in lines
            )
        if "forbid" in expected:
            checks["forbid"] = not set(tools).intersection(expected["forbid"])
        if "tool" in expected:
            checks["tool"] = expected["tool"] in tools
        if "reply_contains" in expected:
            checks["language"] = expected["reply_contains"] in s["history"][-1]["reply"]
        if "ask" in expected:
            checks["ask"] = (
                s["history"][-1]["reply"].count("?") == 1
                and "update_cart_item" not in tools
            )
        if "error" in expected:
            checks["error"] = cart.get("error") == expected["error"]
        row["violations"] += violations
        failed = [k for k, v in checks.items() if not v]
        row["steps"].append(
            dict(
                tools=tools,
                failed=failed,
                timing=s.get("timing"),
                chat_ms=chat_ms,
                first_tool_ms=first_tool,
                cart_read_ms=read_ms,
                cart_paise=cart["total_paise"],
                candidates=len(s.get("candidates", [])),
                alternatives=len(alternatives),
                checks=checks,
                tool_ms=sum(x["ms"] for x in events if x["type"] == "tool"),
                preview=bool(s.get("preview")),
            )
        )
        if violations or failed:
            row["passed"] = False


def task_spacing(minimum: float, per_turn: float, turns: int) -> float:
    """Leave the measured conversation uninterrupted, then reserve its share of capacity."""
    if not (0 <= minimum < float("inf") and 0 <= per_turn < float("inf")):
        raise ValueError("Spacing must be finite and nonnegative")
    return max(minimum, per_turn * turns)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://127.0.0.1:8000")
    p.add_argument("--cases", type=Path, default=Path("evals/development.json"))
    p.add_argument("--out", default="artifacts/chat-latest")
    p.add_argument("--model", required=True)
    p.add_argument(
        "--interval",
        type=float,
        default=0,
        help="minimum seconds between task starts, outside measured latency",
    )
    p.add_argument(
        "--per-turn-interval",
        type=float,
        default=0,
        help="reserve seconds per planned chat turn between task starts",
    )
    args = p.parse_args()
    task_spacing(args.interval, args.per_turn_interval, 1)
    suite = json.loads(args.cases.read_text())
    official = args.cases.name == "intents.json"
    source = None
    if args.cases.name in {
        "day2-cases.json",
        "holdout.json",
        "mixed.json",
        "adversarial.json",
        "adversarial-first.json",
        "matrix.json",
        "owner.json",
        "postfreeze.json",
        "product.json",
        "day4-frozen.json",
        "day6-frozen.json",
        "selection-frozen.json",
        "dining-frozen.json",
        "arithmetic.json",
        "followup.json",
        "table-check.json",
        "framing.json",
        "last-mile.json",
        "contrast.json",
        "qualifiers.json",
        "zenith.json",
        "zenith-holdout.json",
        "zenith-public.json",
        "zenith-contrast.json",
        "qualification.json",
        "qualification-holdout.json",
        "polyglot.json",
        "final-transfer.json",
        "diner.json",
        "diner-reserve.json",
        "menu-language.json",
        "menu-unseen.json",
        "market-voice.json",
        "market-table.json",
        "dining-questions.json",
        "spoken-qualifiers.json",
        "peak-challenge.json",
        "peak-reserve.json",
        "peak-follow.json",
        "peak-commute.json",
        "peak-supper.json",
        "peak-last.json",
        "composition.json",
        "assurance.json",
        "day4-transfer.json",
        "day5-transfer.json",
        "menu-transfer.json",
        "ticket-frozen.json",
        "renewal.json",
        "closure.json",
        "transfer.json",
    }:
        intents = list(Path("data/official").rglob("intents.json"))
        if len(intents) != 1:
            raise FileNotFoundError("Expected one validated catalogue in data/official")
        source = authoritative_rows(intents[0].parent)
    if official:
        source = authoritative_rows(args.cases.parent)
        if (
            hashlib.sha256(args.cases.read_bytes()).hexdigest()
            != json.loads(Path("artifacts/catalogue.json").read_text())["sha256"][
                "intents.json"
            ]
        ):
            raise ValueError("Unexpected intent checksum")
        if len(suite) != 40:
            raise ValueError("Expected forty official intents")
        suite = [official_case(case) for case in suite]
    rows = []
    with (
        httpx.Client(base_url=args.base, timeout=60) as c,
        open(args.out + ".jsonl", "w") as f,
    ):
        release = c.get("/ready").raise_for_status().json()["release"]
        next_start = time.monotonic()
        for case in suite:
            spacing = task_spacing(
                args.interval, args.per_turn_interval, len(case["turns"])
            )
            if spacing:
                time.sleep(max(0, next_start - time.monotonic()))
                next_start = time.monotonic() + spacing
            start = time.monotonic()
            row = dict(
                id=case["id"],
                tools=0,
                models=0,
                usage=[],
                violations=[],
                steps=[],
                passed=True,
            )
            try:
                run(c, case, row, source)
            except httpx.HTTPStatusError as exc:
                row.update(
                    failure="HTTPStatusError",
                    status=exc.response.status_code,
                    passed=False,
                )
            except Exception as exc:
                row.update(failure=type(exc).__name__, passed=False)
            row["ms"] = round((time.monotonic() - start) * 1000)
            rows.append(row)
            print(json.dumps(row), file=f, flush=True)
            print(row["id"], row["passed"], row["ms"], flush=True)
    n = len(rows)
    times = sorted(r["ms"] for r in rows)

    def total(k):
        return sum(r[k] for r in rows)

    units = [u for row in rows for u in row["usage"]]
    summary = dict(
        dataset=args.cases.stem,
        interval_s=args.interval,
        per_turn_interval_s=args.per_turn_interval,
        turns=sum(len(x["steps"]) for x in rows),
        tool_ms=sum(step["tool_ms"] for x in rows for step in x["steps"]),
        multiple_turn_tasks=sum(len(x["steps"]) > 1 for x in rows),
        multiple_turn_passed=sum(len(x["steps"]) > 1 and x["passed"] for x in rows),
        predicates={
            key: Counter(
                step["checks"][key]
                for x in rows
                for step in x["steps"]
                if key in step["checks"]
            )
            for key in ("ask", "alternative", "state", "matches")
        },
        raw_catalogue_check=source is not None,
        failure_categories=Counter(
            k for r in rows for step in r["steps"] for k in step["failed"]
        ),
        mean_models=total("models") / n,
        success_rate=total("passed") / n,
        api_cost_per_task_inr=0 if args.model.startswith("self-hosted/") else None,
        checksum=hashlib.sha256(args.cases.read_bytes()).hexdigest(),
        catalogue=json.loads(Path("artifacts/catalogue.json").read_text())["sha256"]
        if source is not None
        else hashlib.sha256(
            json.dumps(
                json.loads(Path("data/synthetic/demo.json").read_text()), sort_keys=True
            ).encode()
        ).hexdigest(),
        timestamp=datetime.now(UTC).isoformat(),
        target=httpx.URL(args.base).host,
        release=release,
        runner=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        model=args.model,
        attempted=n,
        completed=sum("failure" not in r for r in rows),
        passed=total("passed"),
        failures=[r["id"] for r in rows if not r["passed"]],
        violations=Counter(v for r in rows for v in r["violations"]),
        affected=sum(bool(r["violations"]) for r in rows),
        mean_tools=total("tools") / n,
        model_calls=total("models"),
        usage_records=len(units),
        tokens={
            k: sum((u.get(k) or 0) for u in units)
            if units and all(u.get(k) is not None for u in units)
            else None
            for k in ["prompt_tokens", "completion_tokens"]
        },
        mean_ms=statistics.mean(times),
        p50_ms=statistics.median(times),
        p95_ms=times[math.ceil(0.95 * n) - 1],
        inference_api_cost_inr=0 if args.model.startswith("self-hosted/") else None,
    )
    Path(args.out + ".json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))
    raise SystemExit(int(total("passed") != n))


if __name__ == "__main__":
    main()

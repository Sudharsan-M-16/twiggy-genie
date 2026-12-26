"""Secondary no-match check. Run with python -m evals.recovery. Never regrade an intent."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import httpx

from evals.chat import authoritative_rows, catalogue_errors, inspect_step, official_case
from evals.diagnose import review

LIVE = Path("artifacts/zenith/selection/live")
ORIGIN = "https://13.239.133.4"


def classify(*, before, after, state, tools, recent, errors):
    reply = state["history"][-1]["reply"]
    carts = (before, after, state["cart"])
    return {
        "explains_absence": reply.startswith("No eligible matches")
        and "filters" in reply,
        "next_question": reply.count("?") == 1
        and reply.endswith("?")
        and any(
            s in reply.lower() for s in ("which other dish", "choose a different dish")
        ),
        "empty_basket": before.get("ok") is True
        and after.get("ok") is True
        and all(
            cart.get("total_paise") == 0 and cart.get("items") == [] for cart in carts
        ),
        "no_checkout": not any(
            state.get(k) for k in ("order", "preview", "stage", "candidates")
        ),
        "no_order": recent.get("ok") is False and recent.get("error") == "NOT_FOUND",
        "search_only": "search_restaurants" in tools
        and set(tools)
        <= {"view_cart", "restrict_cart", "search_restaurants", "get_menu"},
        "consistent": not errors,
    }


def probe(c, case, source):
    spec = official_case(case)
    prompt, expected = spec["turns"][0]
    profile = {"allergens": [], "budget": 500, "diet": "veg"} | spec["profile"]
    token = c.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
    headers = {"Authorization": "Bearer " + token}

    def read(tool):
        return (
            c.post("/api/tools/" + tool, json={}, headers=headers)
            .raise_for_status()
            .json()
        )

    before = read("view_cart")
    stream = c.post(
        "/api/chat", json={"text": prompt, "version": 0}, headers=headers
    ).raise_for_status()
    events = [json.loads(s[6:]) for s in stream.iter_lines() if s.startswith("data: ")]
    state = events[-1]
    assert state["type"] == "done"
    tools = [e["name"] for e in events if e["type"] == "start"]
    errors = [
        e["type"]
        for e in events
        if e["type"] == "error" or e["type"] == "tool" and not e["ok"]
    ]
    if tools != [e["name"] for e in events if e["type"] == "tool"]:
        errors.append("unfinished_tool")
    alts = {"candidates": state.get("alternatives", [])}
    errors += catalogue_errors(alts, source)
    errors += inspect_step(alts, profile, expected | {"matches": True}, tools)
    after = read("view_cart")
    checks = classify(
        before=before,
        after=after,
        state=state,
        tools=tools,
        recent=read("recent_order"),
        errors=errors,
    )
    return dict(
        id=case["id"],
        tools=tools,
        reply=state["history"][-1]["reply"],
        alternatives=len(alts["candidates"]),
        errors=errors,
        checks=checks,
        passed=all(checks.values()),
    )


def main():
    report = json.loads((LIVE / "official-repeat.json").read_bytes())
    path = Path("data/official/twiggy_genie_v1/intents.json")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == report["checksum"]
    source = authoritative_rows(path.parent)
    missing = list(review(report, path.parent))
    assert len(missing) == 5 and all(row["city_matches"] == 0 for row in missing)
    failed = [row["id"] for row in missing]
    with httpx.Client(base_url=ORIGIN, timeout=60, follow_redirects=False) as c:

        def check():
            info = c.get("/ready").raise_for_status().json()
            assert (
                info["release"] == report["release"]
                and info["ready"]
                and info["simulated"]
                and info["model"] == "available"
            )

        check()
        rows = [
            probe(c, case, source)
            for case in json.loads(path.read_bytes())
            if case["id"] in failed
        ]
        check()
    assert [r["id"] for r in rows] == failed
    print(
        json.dumps(
            dict(
                utc=datetime.now(UTC).isoformat(),
                release=report["release"],
                scope="Fresh demo replay of five zero-city-match misses only. Basket lines and totals must stay empty. Restriction updates allowed.",
                official_checksum=report["checksum"],
                rows=rows,
                passed=sum(r["passed"] for r in rows),
            ),
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()

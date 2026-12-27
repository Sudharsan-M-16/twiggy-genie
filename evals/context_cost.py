"""Loopback only. Compare JSON whitespace on the same synthetic follow-up turns."""

import json
import time

import httpx
from twiggy.planner import Plan, Planner

BASE = "http://127.0.0.1:8087/v1"
# Diagnostic action labels are not end-to-end task predicates. Never execute a plan.
CASES = [
    ("select", "i'll take the second one", "add"),
    ("more", "make that three please", "change"),
    ("mild", "something milder instead", "swap"),
    ("remove", "take out the soup", "remove"),
    ("milk", "anything else with no milk?", "search"),
    ("history", "what did i get last time?", "usual"),
    ("review", "show me the bill before i decide", "preview"),
    ("track", "where is my delivery now", "track"),
    ("quantity", "do kar do", "change"),
    ("compare", "that one or the last one?", "clarify"),
    ("budget", "actually stay below 280 please", "search"),
    ("replace", "change the soup for the rice instead", "swap"),
]


def payload(planner, case, compact):
    tag, text, _ = case
    items = [
        {"name": name, "quantity": 1, "spice": heat}
        for name, heat in [("Tomato Soup", 3), ("Lemon Rice", 2), ("Veg Pulao", 1)]
    ]
    context = {
        "cart": [] if tag in ("select", "budget", "compare") else items[:1],
        "candidates": items,
        "previous": ["show lunch ideas"],
        "step": 1,
    }
    # This historical experiment compares JSON encodings only. The
    # compact route has a plain-text payload and is measured separately.
    request = planner._structured_payload(text, context)
    user = request["messages"][-1]
    if compact:
        user["content"] = json.dumps(
            json.loads(user["content"]), ensure_ascii=False, separators=(",", ":")
        )
    # Disable reuse in both arms to isolate fresh prompt processing.
    request["cache_prompt"] = False
    return request


def measure():
    with httpx.Client(timeout=30, trust_env=False) as http:
        planner = Planner(http, BASE, "qwen2.5-1.5b")
        for arm in ("warmA", "warmB", "A1", "B1", "B2", "A2"):
            cases = CASES[:1] if arm.startswith("warm") else CASES
            for case in cases:
                request = payload(planner, case, "B" in arm)
                start = time.monotonic()
                result = http.post(planner.url, json=request).raise_for_status().json()
                elapsed = round(1000 * (time.monotonic() - start))
                plan = Plan.model_validate_json(
                    result["choices"][0]["message"]["content"]
                )
                timings = result["timings"]
                print(
                    json.dumps(
                        dict(
                            arm=arm,
                            case=case[0],
                            expected=case[2],
                            plan=plan.model_dump(exclude_defaults=True),
                            correct=plan.action == case[2],
                            elapsed_ms=elapsed,
                            prefill_ms=timings["prompt_ms"],
                            prefill_tokens=timings["prompt_n"],
                            generation_ms=timings["predicted_ms"],
                            generated=timings["predicted_n"],
                        )
                    ),
                    flush=True,
                )


if __name__ == "__main__":
    measure()

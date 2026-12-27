"""Recalculate real-model metrics from committed traces. No network or catalogue access."""

import hashlib
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

# The online evaluator records these limits as violations, not per-step flags.
_LIMIT_FIELDS = {"cap", "exclude", "max_eta", "min_spice", "max_spice"}
_FLAG_ALIASES = {"same_kitchen": "kitchen", "reply_contains": "language"}


def check_predicates(step, expected, label):
    """Require every promised observation, then rederive what the trace exposes."""
    actual = step.get("checks", {})
    required = {"stream", "state"} | {
        _FLAG_ALIASES.get(key, key) for key in expected.keys() - _LIMIT_FIELDS
    }
    if "results" in expected:
        required.add("route")
    missing = sorted(k for k in required if type(actual.get(k)) is not bool)
    if missing:
        raise ValueError(f"{label}: missing or invalid predicates {missing}")

    tools = set(step["tools"])
    derived = {}
    if "route" in expected:
        derived["route"] = expected["route"] in tools
    elif "results" in expected:
        derived["route"] = bool(tools & {"search_restaurants", "get_menu"})
    if "tool" in expected:
        derived["tool"] = expected["tool"] in tools
    if "preview" in expected:
        derived["preview"] = step["preview"] is expected["preview"]
    if "results" in expected:
        derived["results"] = bool(step["candidates"]) == expected["results"]
    if "matches" in expected:
        derived["matches"] = bool(step["candidates"]) == expected["matches"] and (
            "search_restaurants" in tools or expected.get("ask", False)
        )
    if "alternative" in expected:
        derived["alternative"] = bool(step["alternatives"]) == expected["alternative"]
    for key, value in derived.items():
        if actual[key] is not value:
            raise ValueError(f"{label}: inconsistent {key} predicate")


def audit(path):
    summary = json.loads(path.read_bytes())
    tasks = [
        json.loads(line)
        for line in path.with_suffix(".jsonl").read_bytes().splitlines()
    ]
    n = len(tasks)
    ids = [t["id"] for t in tasks]
    if len(set(ids)) != n or (
        summary["dataset"] == "intents" and ids != list(range(1, 41))
    ):
        raise ValueError(f"{path}: missing or duplicate case")
    # Fixed, committed case sets can be verified even in CI without organizer data.
    dataset = summary["dataset"]
    if dataset in {
        "adversarial",
        "day4-frozen",
        "day6-frozen",
        "selection-frozen",
        "dining-frozen",
        "arithmetic",
        "followup",
        "framing",
        "last-mile",
        "contrast",
        "qualifiers",
        "zenith",
        "zenith-holdout",
        "zenith-public",
        "zenith-contrast",
        "qualification",
        "qualification-holdout",
        "polyglot",
        "final-transfer",
        "diner",
        "diner-reserve",
        "menu-language",
        "menu-unseen",
        "market-voice",
        "market-table",
        "dining-questions",
        "spoken-qualifiers",
        "peak-challenge",
        "peak-reserve",
        "peak-follow",
        "peak-commute",
        "peak-supper",
        "peak-last",
        "table-check",
        "composition",
        "assurance",
        "ticket-frozen",
        "day4-transfer",
        "closure",
        "renewal",
        "day5-transfer",
        "menu-transfer",
    }:
        raw = Path(__file__).with_name(dataset + ".json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != summary["checksum"]:
            raise ValueError(f"{path}: case checksum mismatch")
        cases = json.loads(raw)
        if ids != [c["id"] for c in cases]:
            raise ValueError(f"{path}: case sequence mismatch")
        for task, case in zip(tasks, cases, strict=True):
            if "failure" not in task and len(task["steps"]) != len(case["turns"]):
                raise ValueError(f"{path}: wrong turn count for {task['id']}")
            # A valid final cart can conceal an unintended intermediate action.
            # Preserve genuine negative results while detecting inconsistent traces.
            for index, step in enumerate(task["steps"]):
                expected = case["turns"][index][1]
                if "forbid" in expected and "checks" in step:
                    allowed = set(expected["forbid"]).isdisjoint(step["tools"])
                    if step["checks"].get("forbid") is not allowed:
                        raise ValueError(
                            f"{path}: inconsistent forbidden tool evidence for {task['id']}"
                        )
                check_predicates(
                    step, expected, f"{path} {task['id']} turn {index + 1}"
                )
    steps = [s for t in tasks for s in t["steps"]]
    for step in steps:
        if "checks" in step:
            checks = step["checks"]
            rejected = [k for k, passed in checks.items() if not passed]
            if not checks or sorted(rejected) != sorted(step["failed"]):
                raise ValueError(f"{path}: inconsistent predicate evidence")
    for task in tasks:
        server = 0
        for step in task["steps"]:
            if "timing" not in step:  # Historical traces predate phase instrumentation.
                continue
            timing = step["timing"]
            phases = [timing.get(k) for k in ("connect_ms", "model_ms", "server_ms")]
            # Each phase and the enclosing interval are rounded independently.
            if any(type(v) is not int or v < 0 for v in phases) or (
                phases[0] + phases[1] > phases[2] + 2
            ):
                raise ValueError(f"{path}: inconsistent phase timing")
            server += phases[2]
        if server > task["ms"] + len(task["steps"]):
            raise ValueError(f"{path}: phase timing exceeds task duration")
        failed = (
            task.get("failure")
            or task["violations"]
            or any(step["failed"] for step in task["steps"])
        )
        if task["passed"] == bool(failed):
            raise ValueError(f"{path}: outcome inconsistent for {task['id']}")
        if "failure" not in task and task["tools"] != sum(
            len(s["tools"]) for s in task["steps"]
        ):
            raise ValueError(f"{path}: missing calls")
    latency = sorted(t["ms"] for t in tasks)
    usage = [u for t in tasks for u in t["usage"]]
    fields = dict(
        attempted=n,
        completed=sum("failure" not in t for t in tasks),
        passed=sum(t["passed"] for t in tasks),
        failures=[t["id"] for t in tasks if not t["passed"]],
        violations=Counter(v for t in tasks for v in t["violations"]),
        affected=sum(bool(t["violations"]) for t in tasks),
        mean_ms=sum(latency) / n,
        p50_ms=statistics.median(latency),
        p95_ms=latency[math.ceil(n * 0.95) - 1],
        mean_tools=sum(t["tools"] for t in tasks) / n,
        model_calls=sum(t["models"] for t in tasks),
        usage_records=len(usage),
        tokens={
            k: sum(u[k] for u in usage)
            if usage and all(u.get(k) is not None for u in usage)
            else None
            for k in ("prompt_tokens", "completion_tokens")
        },
    )
    if "turns" in summary:
        fields.update(turns=len(steps), tool_ms=sum(s["tool_ms"] for s in steps))
    if "multiple_turn_tasks" in summary:
        multi = [task for task in tasks if len(task["steps"]) > 1]
        fields.update(
            multiple_turn_tasks=len(multi),
            multiple_turn_passed=sum(t["passed"] for t in multi),
            mean_models=fields["model_calls"] / n,
            success_rate=fields["passed"] / n,
            failure_categories=Counter(reason for s in steps for reason in s["failed"]),
            predicates={
                key: Counter(
                    json.dumps(s["checks"][key]) for s in steps if key in s["checks"]
                )
                for key in ("ask", "alternative", "state", "matches")
            },
        )
    for key, value in fields.items():
        if summary[key] != value:
            raise ValueError(f"{path}: inconsistent {key}")
    print(path.stem, n, "tasks,", len(steps), "turns,", fields["passed"], "passed")


def release_bundle(files, smoke, official):
    """Compare the recorded deployment identities independently of task success."""
    required = {
        "search_restaurants",
        "get_menu",
        "add_to_cart",
        "view_cart",
        "preview_order",
        "place_order",
        "track_order",
        "cancel_order",
    }
    if (
        not files["release"]
        or files["release"] != smoke["release"]
        or smoke["release"] != official["release"]
        or smoke["host"] != official["target"]
        or official["dataset"] != "intents"
        or official["completed"] != 40
        or files["matched_files"] != len(set(files["paths"]))
        or files["food_assets"] != 92
        or sum(p.startswith("food/") for p in files["paths"]) != 92
        or not all(f"{tool} ok" in smoke["checks"] for tool in required)
    ):
        raise ValueError("Incomplete or mixed release evidence")


def published_suite(official, suite):
    """Require a comparable public run. A completed task can still fail a utility check."""
    if (
        any(
            suite[key] != official[key]
            for key in ("target", "release", "catalogue", "model")
        )
        or not suite["raw_catalogue_check"]
        or not isinstance(suite["catalogue"], dict)
        or not suite["attempted"]
        or suite["completed"] != suite["attempted"]
        or suite["turns"] < suite["attempted"]
        or suite["predicates"]["state"] != {"true": suite["turns"]}
        or suite["affected"]
    ):
        raise ValueError("Incompatible, incomplete or unsafe public trial")


def audit_retrieval(receipt):
    """Reconstruct the fixed six-city micro averages from individual counts."""
    rows = receipt["rows"]
    cities = ("Bengaluru", "Chennai", "Delhi", "Hyderabad", "Mumbai", "Pune")
    keys = {(city, case) for city in cities for case in range(1, 31)}
    if len(rows) != len(keys) or {(r["city"], r["case"]) for r in rows} != keys:
        raise ValueError("Missing or duplicate city and query pair")
    for r in rows:
        if not (
            0 <= r["tp"] <= min(r["found"], r["all_tp"], 40)
            and r["found"] <= min(r["all_found"], 40)
            and r["all_tp"] <= min(r["expected"], r["all_found"])
        ):
            raise ValueError("Inconsistent page counts")

    def total(key):
        return sum(r[key] for r in rows)

    missing = [r for r in rows if not r["expected"]]
    eligible = total("expected")
    if not missing or not eligible:
        raise ValueError("Need both positive and negative queries")
    metrics = dict(
        cases=len(keys),
        negative=len(missing),
        positive=len(rows) - len(missing),
        precision=total("tp") / max(1, total("found")),
        recall=total("tp") / eligible,
        recall_ceiling_40=sum(min(40, r["expected"]) for r in rows) / eligible,
        all_pages_precision=total("all_tp") / max(1, total("all_found")),
        all_pages_recall=total("all_tp") / eligible,
        no_match=sum(r["found"] == 0 for r in missing) / len(missing),
        unsafe=total("unsafe"),
        all_pages_unsafe=total("all_unsafe"),
        unknown=total("unknown"),
    )
    for key, value in metrics.items():
        if receipt[key] != value:
            raise ValueError(f"Incorrect retrieval metric {key}")
    return metrics


def cold_samples(runs):
    """Keep missed targets visible across complete, comparable browser sweeps."""
    widths = [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920]
    misses = []
    shifts = []
    for index, run in enumerate(runs, 1):
        if (
            run["base"] != runs[0]["base"]
            or run["chromium"] != runs[0]["chromium"]
            or sorted(row["width"] for row in run["rows"]) != widths
        ):
            raise ValueError("Mismatched browser, host or viewport set")
        for row in run["rows"]:
            if not 0 < row["lcp"] < math.inf or not 0 <= row["cls"] < math.inf:
                raise ValueError("Missing paint or invalid layout measurement")
            shifts.append(row["cls"])
            if row["lcp"] > 2500:
                misses.append((index, row["width"], row["lcp"]))
    return dict(
        passed=len(shifts) - len(misses),
        samples=len(shifts),
        misses=misses,
        max_cls=max(shifts),
    )


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        audit(Path(arg))

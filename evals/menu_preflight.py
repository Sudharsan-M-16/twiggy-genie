"""Check positive name predicates in vegetarian discovery suites before scoring.

This narrow oracle checks catalogue availability and portion affordability. It
doesn't establish rankings or validate natural language. Run from project root
using python -m evals.menu_preflight with licensed local data.
"""

import argparse
import json
from pathlib import Path

from .chat import allergy_overlap, authoritative_rows


def examine(cases, rows):
    report = []
    for case in cases:
        profile = case["profile"]
        if profile["diet"] != "veg":
            raise ValueError("Only the vegetarian discovery contract is supported")
        cap = round(profile["budget"] * 100)
        # The oracle consumes declared checks, never the agent's own output.
        # Carry forward newly prohibited allergens through later price edits.
        exclusions = set(profile["allergens"])
        turns = case["turns"]
        for index, (_, check) in enumerate(turns):
            cap = min(cap, check.get("cap", cap))
            exclusions.update(check.get("exclude", []))
            if "restriction" in check:
                exclusions.add(check["restriction"])
            if not (check.get("matches") and check.get("name")):
                continue
            city = [
                row
                for row in rows
                if row["city"] == profile["city"]
                and check["name"] in row["name"].lower()
            ]
            prices = [
                row["price_paise"]
                for row in city
                if row["available"]
                and row["kind"] in ("veg", "jain")
                and row["price_paise"] <= cap
                and not allergy_overlap(row["allergens"], exclusions)
            ]
            # In a single-line journey a test that adds the first dish and
            # doubles it is conditional on the ranking of that first dish.
            count = 1
            future = turns[index + 1 :]
            if future and future[0][1].get("first"):
                for _, edit in future:
                    if "matches" in edit:
                        break
                    count = max(count, edit.get("qty", 1))
            affordable = sum(price * count <= cap for price in prices)
            risk = None
            if not prices:
                risk = "no-match"
            elif not affordable:
                risk = "over-budget"
            elif affordable < len(prices):
                risk = "ranking-dependent"
            report.append(
                dict(
                    case=case["id"],
                    turn=index + 1,
                    city_name_matches=len(city),
                    eligible=len(prices),
                    requested_qty=count,
                    affordable_for_requested_qty=affordable,
                    risk=risk,
                )
            )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path, nargs="+")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any risk")
    args = parser.parse_args()
    source = authoritative_rows(Path("data/official/twiggy_genie_v1"))
    report = [
        item
        for suite in args.cases
        for item in examine(json.loads(suite.read_bytes()), source.values())
    ]
    print(json.dumps(report, indent=2))
    if args.strict and any(row["risk"] for row in report):
        raise SystemExit(1)

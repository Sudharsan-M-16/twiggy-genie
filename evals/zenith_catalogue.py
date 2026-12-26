"""Count feasible options for the fresh missed discovery predicates, offline."""

import json
from collections import Counter
from pathlib import Path

from chat import allergy_overlap, authoritative_rows


def project(menu, city, kinds, cap, exclusions=(), cuisine=None):
    counts = Counter()
    for row in menu.values():
        if row["city"] != city or (cuisine and row["cuisine"] != cuisine):
            continue
        counts["city"] += 1
        if not row["available"]:
            continue
        counts["open"] += 1
        if row["kind"] not in kinds or allergy_overlap(
            row["allergens"], list(exclusions)
        ):
            continue
        counts["eligible_before_price"] += 1
        if row["price_paise"] <= cap:
            counts["within_price"] += 1
    return {
        k: counts[k] for k in ("city", "open", "eligible_before_price", "within_price")
    }


if __name__ == "__main__":
    menu = authoritative_rows(next(Path("data/official").rglob("intents.json")).parent)
    veg = ("veg", "jain")
    print(
        json.dumps(
            {
                "break": project(menu, "Hyderabad", veg, 25999, ("dairy", "egg")),
                "sweet": project(menu, "Mumbai", veg, 32000, cuisine="Desserts"),
                "printed": project(menu, "Delhi", ("jain",), 55000),
                "evening": project(menu, "Pune", veg, 41000),
                "kitchen": "No dish IDs in the redacted trace. Check by replay and compare the returned kitchen at runtime.",
                "scope": "Raw v1 city, open, cuisine, diet, allergens and paise only. No inference about all desserts at other cuisine labels.",
            },
            indent=2,
        )
    )

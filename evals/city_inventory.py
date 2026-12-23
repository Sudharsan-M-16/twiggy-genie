"""Measure supply before safety filters, independently of JSON retrieval and intent labels."""

import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path


def inventory(root):
    with (root / "restaurants.csv").open(encoding="utf-8-sig") as stream:
        venues = {r["id"]: r for r in csv.DictReader(stream)}
    with (root / "dishes.csv").open(encoding="utf-8-sig") as stream:
        dishes = list(csv.DictReader(stream))
    if (
        len(venues) != 120
        or len({d["id"] for d in dishes}) != len(dishes)
        or len(dishes) != 3000
    ):
        raise ValueError("Unexpected organizer inventory")

    def family(d):
        return d["name"].casefold().partition(" (")[0]

    sweets = {
        family(d) for d in dishes if venues[d["restaurant_id"]]["cuisine"] == "Desserts"
    }
    counts = {}
    for dish in dishes:
        venue = venues[dish["restaurant_id"]]
        city = counts.setdefault(venue["city"], Counter())
        city["all"] += 1
        city["biryani_name"] += "biryani" in family(dish)
        city["biryani_cuisine"] += venue["cuisine"] == "Biryani"
        city["dessert_cuisine"] += venue["cuisine"] == "Desserts"
        city["dessert_family"] += family(dish) in sweets
        city["dessert_family_at_most_150"] += (
            family(dish) in sweets and Decimal(dish["price"]) <= 150
        )
    return counts


if __name__ == "__main__":
    print(
        json.dumps(
            inventory(next(Path("data/official").rglob("restaurants.csv")).parent),
            indent=2,
            sort_keys=True,
        )
    )

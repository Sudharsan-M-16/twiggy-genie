"""Review retrieval misses independently. Does not edit outcomes or call Genie."""

import json
import sys
from pathlib import Path


def review(report, root):
    cases = json.loads((root / "intents.json").read_bytes())
    kitchens = {
        x["id"]: x for x in json.loads((root / "restaurants.json").read_bytes())
    }
    dishes = json.loads((root / "dishes.json").read_bytes())
    for case in cases:
        if case["id"] not in report["failures"]:
            continue
        text = case["text"].casefold()
        profile = case["profile"]
        # Diagnostic taxonomy, intentionally limited to named item and cuisine misses.
        dish = next(
            (q for q in ("chicken biryani", "paneer biryani") if q in text), None
        )
        cuisine = "Desserts" if "dessert" in text else None
        if not (dish or cuisine):
            yield dict(id=case["id"], review="requires separate diagnosis")
            continue
        local = [
            d
            for d in dishes
            if kitchens[d["restaurant_id"]]["city"] == profile["city"]
            and (not dish or dish in d["name"].casefold())
            and (not cuisine or kitchens[d["restaurant_id"]]["cuisine"] == cuisine)
        ]
        active = [d for d in local if kitchens[d["restaurant_id"]]["is_open"]]
        safe = [
            d
            for d in active
            if (profile["diet"] == "nonveg" or d["veg_type"] == "veg")
            and (profile["diet"] != "jain" or d["jain_friendly"])
            and not set(profile["allergens"]).intersection(d["allergens"])
        ]
        yield dict(
            id=case["id"],
            city_matches=len(local),
            open_matches=len(active),
            after_profile_before_price=len(safe),
        )


if __name__ == "__main__":
    report = json.loads(Path(sys.argv[1]).read_bytes())
    root = next(Path("data/official").rglob("intents.json")).parent
    print(json.dumps(list(review(report, root)), indent=2))

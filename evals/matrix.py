"""Development transfer from isolated retrieval to the full model and MCP stack."""

import json
from pathlib import Path

from retrieval import CASES


def build(root):
    restaurants = {
        r["id"]: r for r in json.loads((root / "restaurants.json").read_bytes())
    }
    dishes = json.loads((root / "dishes.json").read_bytes())
    rows = []
    for city in sorted({r["city"] for r in restaurants.values()}):
        for index, (query, label, cap) in enumerate(CASES, start=1):
            eligible = [
                dish
                for dish in dishes
                if (r := restaurants[dish["restaurant_id"]])["city"] == city
                and r["is_open"]
                and dish["price"] <= cap
                and "peanut" not in dish["allergens"]
                and label in dish["name"].lower()
            ]
            expected = dict(
                inference=True,
                matches=bool(eligible),
                qty=0,
                preview=False,
                cap=cap * 100,
            )
            if eligible:
                expected["name"] = label
            else:
                expected["ask"] = True
            template = ("Please find {}", "Mujhe {} dikhao", "Show me {}")[index % 3]
            rows.append(
                dict(
                    id=f"{city}-{index}",
                    profile=dict(
                        city=city, budget=cap, allergens=["peanut"], diet="nonveg"
                    ),
                    turns=[[template.format(query), expected]],
                )
            )
    return rows


if __name__ == "__main__":
    print(
        json.dumps(
            build(next(Path("data/official").rglob("restaurants.json")).parent),
            ensure_ascii=False,
        )
    )

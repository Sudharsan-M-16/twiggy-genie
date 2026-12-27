"""Check phrasing invariance across unique menu names. No model or customer data."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from twiggy import discovery, planner

# Fixed stress frames, including expressions outside the proposed grammar.
FRAMES = {
    "direct": "show {name}",
    "recommend": "which {name} would you recommend for dinner",
    "availability": "what {name} do you serve before our flight",
    "shared": "which {name} might we try after practice",
    "indirect": "any chance of finding {name} for tonight",
    "polite": "would you mind showing us {name}",
    "mixed": "kya aap {name} dikha sakte ho",
    "spoken": "we’re thinking of getting {name} after work",
}
LIMITS = " under ₹400 without peanut"


def inspect_frame(text: str, reference: str):
    limits = planner.extract(text)
    return {
        "name": bool(reference)
        and planner.grounded_query(text, "", limits) == reference,
        "cap": limits.get("max_price") == 399.99,
        "peanut": "peanut" in limits.get("allergens_to_exclude", []),
        "read": planner.read_scope(text) == "search",
    }


def measure(rows: list[str]):
    names = sorted({item.strip().casefold() for item in rows})
    frames = {key: Counter() for key in FRAMES}
    for name in names:
        direct = FRAMES["direct"].format(name=name) + LIMITS
        reference = planner.grounded_query(direct, "", planner.extract(direct))
        for key, template in FRAMES.items():
            result = inspect_frame(template.format(name=name) + LIMITS, reference)
            frames[key].update(result)
            frames[key].update(total=1, all=all(result.values()))
    return {"rows": len(rows), "unique": len(names), "frames": frames}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if __name__ == "__main__":
    path = Path("data/official/twiggy_genie_v1/dishes.csv")
    with path.open(encoding="utf-8-sig") as stream:
        results = measure([row["name"] for row in csv.DictReader(stream)])
    results["sha256"] = {
        "catalogue": digest(path),
        "audit": digest(__file__),
        "planner": digest(planner.__file__),
        "discovery": digest(discovery.__file__),
    }
    print(json.dumps(results, indent=2))

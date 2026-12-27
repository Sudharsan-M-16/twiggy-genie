"""Recheck supply and opener uniqueness with the licensed catalogue, without Genie."""

import hashlib
import json
import unicodedata
from pathlib import Path

from .chat import allergy_overlap, authoritative_rows
from .menu_preflight import examine


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(
        "".join(" " if unicodedata.category(c)[0] in "PS" else c for c in text).split()
    )


def strings(node):
    if isinstance(node, str):
        yield normalize(node)
    elif isinstance(node, list | dict):
        for value in node if isinstance(node, list) else node.values():
            yield from strings(value)


def preflight():
    root = Path("data/official/twiggy_genie_v1")
    source = authoritative_rows(root).values()
    intents = (root / "intents.json").read_bytes()
    manifest = json.loads(Path("artifacts/catalogue.json").read_bytes())["sha256"]
    if hashlib.sha256(intents).hexdigest() != manifest["intents.json"]:
        raise ValueError("Unexpected intent checksum")
    prior = set(strings(json.loads(intents)))
    suites = sorted(Path("evals").glob("peak-*.json"))
    for path in set(Path("evals").glob("*.json")) - set(suites):
        prior.update(strings(json.loads(path.read_bytes())))
    report = {}
    for path in suites:
        raw = path.read_bytes()
        cases = json.loads(raw)
        rows = examine(cases, source)
        for case in cases:
            profile = case["profile"]
            opener = normalize(case["turns"][0][0])
            if opener in prior:
                raise ValueError(f"Duplicate opener in {case['id']}")
            prior.add(opener)
            for turn, (query, check) in enumerate(case["turns"], 1):
                if check.get("matches") is False:
                    token = next(w for w in ("juniper", "starfruit") if w in query)
                    if any(
                        token in normalize(row["name"] + " " + row["restaurant"])
                        for row in source
                    ):
                        raise ValueError(f"Unexpected match in {case['id']}")
                    rows.append(dict(case=case["id"], turn=turn, unknown_token_hits=0))
        by_id = {case["id"]: case for case in cases}
        for row in rows:
            if "risk" not in row:
                continue
            case = by_id[row["case"]]
            profile = case["profile"]
            check = case["turns"][row["turn"] - 1][1]
            cap = min(profile["budget"] * 100, check.get("cap", 10**9))
            eligible = sum(
                r["available"]
                and r["city"] == profile["city"]
                and r["kind"] in ("veg", "jain")
                and check["name"] in r["name"].casefold()
                and r["price_paise"] * row["requested_qty"] <= cap
                and r["spice_level"] <= check.get("max_spice", 5)
                and not allergy_overlap(
                    r["allergens"], profile["allergens"] + check.get("exclude", [])
                )
                for r in source
            )
            if row["risk"] or not eligible:
                raise ValueError(f"Insufficient supply in {case['id']}")
            row["eligible_with_requested_exclusions_and_spice"] = eligible
        report[path.name] = dict(
            sha256=hashlib.sha256(raw).hexdigest(),
            turns=sum(len(c["turns"]) for c in cases),
            tasks=len(cases),
            multi_turn=sum(len(c["turns"]) > 1 for c in cases),
            supply=rows,
        )
    return report


if __name__ == "__main__":
    print(json.dumps(preflight(), indent=2))

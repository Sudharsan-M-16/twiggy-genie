"""Replay only the known opening requests through the local parser."""

import hashlib
import json
from pathlib import Path

from twiggy import discovery, planner
from twiggy.retrieval import transliterate


def inspect(case):
    text, expected = case["turns"][0]
    msg = transliterate(text).casefold()
    active = planner.extract(msg)
    clause = planner.discovery_only(msg)
    if clause is None:
        query = planner.grounded_query(msg, "", active)
        route = planner.read_scope(msg)
    else:
        query = planner.grounded_query(clause, "", active)
        route = "search" if clause else "veto"
    return {
        "id": case["id"],
        "query": query,
        "scope": route,
        "limits": active,
        "ok": query == expected["name"] and route == "search",
    }


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if __name__ == "__main__":
    data = Path("evals/spoken-qualifiers.json")
    cases = [inspect(case) for case in json.loads(data.read_text())]
    result = {
        "sha256": {
            "data": digest(data),
            "discovery": digest(discovery.__file__),
            "planner": digest(planner.__file__),
            "diagnostic": digest(__file__),
        },
        "total": len(cases),
        "correct": sum(row["ok"] for row in cases),
        "cases": cases,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

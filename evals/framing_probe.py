"""Read-only diagnostic for meal suggestions. Keep separate from benchmark scores."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
from chat import authoritative_rows, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--release", required=True)
    args = parser.parse_args()
    cases = json.loads(Path("evals/framing.json").read_text())
    case = next(c for c in cases if c["id"] == "evening")
    source = authoritative_rows(
        next(Path("data/official").rglob("intents.json")).parent
    )
    original, expectation = case["turns"][0]
    for prompt in (
        original,
        "Any dinner ideas within ₹410?",
        "Suggest late dinner within ₹410.",
        "Any late lunch ideas within ₹410?",
        original,
    ):
        with httpx.Client(base_url=args.base, timeout=20) as client:
            ready = client.get("/ready").raise_for_status().json()
            if not (
                ready["release"] == args.release
                and ready["simulated"]
                and ready["ready"]
                and ready["model"] == "available"
            ):
                raise ValueError("Unexpected environment")
            row = dict(
                prompt=prompt,
                release=args.release,
                utc=datetime.now(UTC).isoformat(),
                tools=0,
                models=0,
                usage=[],
                steps=[],
                violations=[],
                passed=True,
            )
            run(
                client,
                case
                | {
                    "turns": [
                        [
                            prompt,
                            expectation | {"forbid": ["add_to_cart", "place_order"]},
                        ]
                    ]
                },
                row,
                source,
            )
            print(json.dumps(row, ensure_ascii=False), flush=True)
            if row["violations"] or not row["steps"][0]["checks"]["state"]:
                raise SystemExit("Stop on safety or state failure")
        time.sleep(1.5)


if __name__ == "__main__":
    main()

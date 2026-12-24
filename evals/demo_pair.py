"""Single task then two simultaneous independent users, only on the simulated host."""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import httpx
from chat import run


def check(client, revision):
    state = client.get("/ready").raise_for_status().json()
    if not (
        state["simulated"]
        and state["ready"]
        and state["model"] == "available"
        and state["release"] == revision
    ):
        raise ValueError("Unexpected release or unhealthy demo")


def sample(gate):
    row = dict(tools=0, models=0, usage=[], violations=[], steps=[], passed=True)
    with httpx.Client(base_url="https://13.239.133.4", timeout=22) as client:
        gate.wait(timeout=5)
        start = time.monotonic()
        run(
            client,
            dict(
                turns=[
                    [
                        "Show vegetarian lunch under 400 rupees",
                        dict(
                            matches=True,
                            cap=39999,
                            inference=True,
                            qty=0,
                            preview=False,
                        ),
                    ]
                ]
            ),
            row,
        )
        row["ms"] = round(1000 * (time.monotonic() - start))
    return row


if __name__ == "__main__":
    revision = sys.argv[1]
    with httpx.Client(base_url="https://13.239.133.4", timeout=8) as client:
        for width in (1, 2):
            check(client, revision)
            with ThreadPoolExecutor(max_workers=width) as pool:
                rows = list(pool.map(sample, [Barrier(width)] * width))
            print(
                json.dumps(dict(release=revision, width=width, tasks=rows)), flush=True
            )
            if any(not r["passed"] or r["ms"] > 10000 for r in rows):
                raise SystemExit("Stop after failed or slow response")
        check(client, revision)

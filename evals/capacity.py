"""Small loopback-only bursts with fresh users. Never accepts a remote target."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import httpx
from chat import run


def task(barrier):
    row = dict(tools=0, models=0, usage=[], violations=[], steps=[], passed=True)
    with httpx.Client(
        base_url="http://127.0.0.1:8000", timeout=55, trust_env=False
    ) as c:
        barrier.wait(timeout=5)
        start = time.monotonic()
        run(
            c,
            dict(
                turns=[
                    [
                        "Show vegetarian lunch under 400 rupees",
                        dict(matches=True, cap=39999, inference=True),
                    ]
                ]
            ),
            row,
        )
        row["elapsed_ms"] = round((time.monotonic() - start) * 1000)
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--paced", action="store_true", help="30 pairs, three seconds apart on loopback"
    )
    args = parser.parse_args()
    start = time.monotonic()
    for index, width in enumerate([2] * 30 if args.paced else (1, 2, 4)):
        if args.paced:
            time.sleep(max(0, start + index * 3 - time.monotonic()))
        offset_ms = round((time.monotonic() - start) * 1000)
        gate = Barrier(width)
        with ThreadPoolExecutor(max_workers=width) as pool:
            rows = list(pool.map(task, [gate] * width))
        print(
            json.dumps(dict(concurrency=width, offset_ms=offset_ms, tasks=rows)),
            flush=True,
        )
        if any(not r["passed"] for r in rows):
            raise SystemExit(1)

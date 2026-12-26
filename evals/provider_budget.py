"""No API, credentials or account data. December 26 2026 list-price scenarios.

https://docs.sarvam.ai/api/getting-started/pricing
The introductory 105B schedule is only listed through the end of 2026.
"""

import argparse
import json
from decimal import Decimal
from pathlib import Path

RELEASE = Path(__file__).resolve().parents[1] / "artifacts/zenith/selection"


def estimate(
    *,
    calls=0,
    input_tokens=0,
    output_tokens=0,
    seconds=0,
    characters=0,
    bulbul="v4-flash",
):
    """Return INR before tax. Tokens per call, total audio units. No cache discount."""
    for value in (calls, input_tokens, output_tokens, seconds, characters):
        if type(value) is not int or value < 0:
            raise ValueError("Use non-negative integer units")
    playback = {"v4-flash": 2, "v3": 3}[bulbul]
    text = Decimal(calls * (10 * input_tokens + 25 * output_tokens)) / 1_000_000
    transcription = Decimal(seconds) * Decimal("0.49") / 60
    return text + transcription + Decimal(playback * characters) / 1000


def recorded():
    """Read metadata only. A missing usage record must not appear to be a free call."""
    panel = json.loads((RELEASE / "panel.json").read_text())

    def totals(suites):
        calls = input_tokens = output_tokens = 0
        for name in suites:
            row = json.loads((RELEASE / "live" / f"{name}.json").read_text())
            if (
                row["release"] != panel["release"]
                or row["usage_records"] != row["model_calls"]
            ):
                raise ValueError("Cannot price incomplete or mixed release telemetry")
            calls += row["model_calls"]
            input_tokens += row["tokens"]["prompt_tokens"]
            output_tokens += row["tokens"]["completion_tokens"]
        return calls, input_tokens, output_tokens

    return {"organizer": totals(["official-repeat"]), "panel": totals(panel["suites"])}


def main():
    parser = argparse.ArgumentParser(
        description="Offline estimates only. INR before GST at Dec 26 2026 introductory text and pay-as-you-go audio rates."
    )
    parser.add_argument(
        "--calls",
        type=int,
        default=1000,
        help="Include retries and any additional model requests",
    )
    parser.add_argument(
        "--input-tokens", type=int, default=1000, help="Uncached per call"
    )
    parser.add_argument(
        "--output-tokens",
        type=int,
        default=100,
        help="Per call, including billed reasoning",
    )
    parser.add_argument(
        "--seconds", type=int, default=0, help="Total speech input seconds"
    )
    parser.add_argument(
        "--characters", type=int, default=0, help="Total synthesized characters"
    )
    parser.add_argument("--bulbul", choices=["v4-flash", "v3"], default="v4-flash")
    args = parser.parse_args()
    try:
        total = estimate(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(f"Scenario INR {total:.5f} before GST. Estimate only, no API request.")
    for name, (calls, inputs, outputs) in recorded().items():
        proxy = estimate(calls=1, input_tokens=inputs, output_tokens=outputs)
        print(
            f"{name}: {calls} Qwen calls, {inputs} input, {outputs} output. Same token count at list rates INR {proxy:.6f}."
        )
    print(
        "Remote planning uses a different schema and tokenizer. Refresh rates after 2026."
    )


if __name__ == "__main__":
    main()

# What would hosted planning cost?

**Serving build 66538c71df4c** uses a self-hosted [planner](../backend/twiggy/planner.py) and browser speech. Per-request inference API charges were ₹0. Hosting uses the existing credit-backed server. Browser speech implementations may process audio remotely.

## Measure calls before pricing a switch

The [40-task repeat](../artifacts/zenith/selection/live/official-repeat.json) recorded 40 model calls with 3,911 input and 247 output tokens. The [13-suite replay](../artifacts/zenith/selection/panel.json) recorded 181 calls across 273 turns with 18,149 input and 810 output tokens. These are Qwen counts. A remote planner would send a different schema and its tokenizer, retry behavior and reasoning overhead can differ. The local classifier uses a short grammar for certain reads.

Run the [offline calculator](../evals/provider_budget.py) from the repository root. It reads aggregate records, rejects missing usage or mismatched releases, and needs no key or network.

```sh
python3 evals/provider_budget.py --calls 40 --input-tokens 1000 --output-tokens 100
python3 evals/provider_budget.py --calls 1000 --seconds 10000 --characters 150000
```

| Illustrative workload | INR before GST |
|---|---:|
| 40 text calls, each 1,000 input and 100 billed output tokens | 0.50 |
| 1,000 such calls | 12.50 |
| Same calls plus 10 seconds transcribed and 150 characters spoken per call | 394.17 |
| 100,000 such calls, text only | 1,250.00 |

[Sarvam rates checked December 26, 2026](https://docs.sarvam.ai/api/getting-started/pricing) include introductory 105B Chat rates through year-end. Per million tokens, ₹10 for uncached input and ₹25 for output including reasoning. Pay-as-you-go speech input costs ₹0.49 per minute and Bulbul v4 Flash costs ₹2 per thousand characters. Refresh prices before considering any switch. Scenario amounts omit GST and provider rounding. They say nothing about an event grant's eligibility or remaining balance.

## Release boundary

Keep the existing provider. A future comparison needs approval to use credits and send data, a synthetic local workload, a hard shared spend ceiling that accounts for retries, and a separate quality gate. New keys share [account rate limits](https://docs.sarvam.ai/api/getting-started/rate-limits). A per-IP endpoint limit cannot protect a shared balance. Stop on quota exhaustion. Never put a credential in a browser bundle, repository, transcript or screenshot.

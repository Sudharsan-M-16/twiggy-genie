## December 27 · spoken questions and follow-ups

[Predeclared comparison](../artifacts/diner/discovery/README.md) · [Paired outcomes](../artifacts/diner/release/paired.json) · [Public trials](../artifacts/diner/release/README.md). The previous backend completed 22/48. The new backend kept all 22 and gained 25. All three local alternatives had 79 correct cart states, though both controls fetched prior orders for a generic thali question. Keep the original development, failed selection and fresh first-pass cohorts separate. No public competitor has been measured on this workload.

# Evaluation history

[Back to Twiggy Genie](../README.md) · [Current scorecard](../artifacts/zenith/selection/README.md)

These results preserve the original denominators, including corrected evaluations and failed experiments. The first table uses the supplied intents. The synthetic suite below uses a separate catalogue and never contributes to the organizer score.

## Supplied tasks over time

|One pass over 40 supplied development intents|Passed|Mean tools|Model calls|Mean / median / p95 ms|
|---|---:|---:|---:|---:|
|[Original local](../artifacts/official-baseline.json) including erroneous search requirement on clarification|18/40|2.575|41|701 / 638 / 1029|
|[Corrected local baseline](../artifacts/official-corrected.json) before agent changes|23/40|2.575|41|686 / 647 / 1079|
|[Local after retrieval fixes](../artifacts/official-local.json)|35/40|2.575|42|739 / 650 / 1061|
|[Public HTTPS](../artifacts/official-public.json) at 5a5f7d8763e5|35/40|2.525|42|4585 / 3607 / 6499|
|[Previous public rerun](../artifacts/official-release.json) at 50a69a537239, with source checks|35/40|2.525|42|4452 / 3636 / 5252|
|[Day 2 public](../artifacts/day2/release.json) at 1794b98b66e4|35/40|2.775|40|4222 / 3923 / 5801|
|[Earlier public](../artifacts/day2/final.json) at 74497879da8e|35/40|2.775|40|3897 / 3838 / 4472|
|[Earlier public](../artifacts/owner/official.json) at 6a0a085c748b|35/40|2.775|40|4097 / 3970 / 4787|
|[Day 2 final](../artifacts/day2-audit/final.json) at 8f21351d396f|35/40|2.775|40|3956 / 3946 / 4390|
|[Day 3 public](../artifacts/day3-live/official.json) at 8fe35dfe4b83|35/40|2.775|40|4004 / 3940 / 4488|
|[Day 4 initial](../artifacts/day4/public-official.json) at f786d9c332dd|35/40|2.775|40|4119 / 4056 / 5280|
|[Day 4 public](../artifacts/day4/final/official.json) at 5323129b3170|35/40|2.775|40|4072 / 4020 / 4549|
|[Previous public](../artifacts/closure/official.json) at 2f3cda1b0035|35/40|2.775|40|4028 / 4042.5 / 4724|
|[Previous public](../artifacts/renewal/final-official.json) at 0341f47c3361|35/40|2.775|40|3980.325 / 4142.5 / 4629|
|[Illustrated menu](../artifacts/menu-live/official.json) at 081f20fac383|35/40|2.775|40|4132.7 / 4199.5 / 6202|
|[Day 5 public](../artifacts/day5-final/official.json) at b4fe13846ea9|35/40|2.775|40|4055.325 / 4179 / 4724|
|[Day 6 public](../artifacts/day6/live/official.json) at a29cec6708a6|35/40|2.775|40|3971.475 / 4127.5 / 4699|
|[Day 7 public](../artifacts/day7/live/official.json) at db95fdfe666c|35/40|2.775|40|3983.325 / 4148 / 4981|
|[First context repair](../artifacts/ascension/context/live/official.json) at 324afdb84a5e|35/40|2.775|40|4024.1 / 4178.5 / 4807|
|[Previous concierge](../artifacts/ascension/qualifiers/live/official.json) at 759e74333eea|35/40|2.775|40|3689.75 / 3635.5 / 4410|
|[Zenith](../artifacts/zenith/live/official.json) at dbaa5a4da2bf|35/40|2.775|40|2999.125 / 2517 / 4416|
|[Meal intent](../artifacts/zenith/promotion/live/official.json) at 79a7b27f42ea|35/40|2.775|40|3277.1 / 2824 / 5461|
|[Quieter repeat](../artifacts/zenith/promotion/live/official-quiet.json) at 79a7b27f42ea|35/40|2.775|40|3026.125 / 2546.5 / 4284|
|[Qualified discovery](../artifacts/zenith/selection/live/official.json) at 66538c71df4c|35/40|2.775|40|2472.125 / 1943 / 3819|
|[Repeat](../artifacts/zenith/selection/live/official-repeat.json) at 66538c71df4c|35/40|2.775|40|2400.725 / 1906.5 / 3582|

[Day 2 follow-up](../artifacts/day2-audit/README.md) covers visible-page references, profile refresh, local prompt comparisons and remaining latency gaps.

Public coverage 40/40, 40 completed, 35 passed (87.5%), five failed, no timeouts. [Latest per-case traces](../artifacts/zenith/selection/live/official.jsonl) contain zero violations detected by the implemented checks. The CLI exits nonzero on failed tasks. Each timed task includes new identity, original chat turn, SSE, cart and order reads. Only MCP calls started by Genie count toward the average. Missing profile budgets default to ₹500. We check offered dishes or safe refusal, clarification, cart agreement and no premature placement. A recommendation awaiting a selection can pass without a checkout. The latest evaluator independently checks returned IDs, names, cuisine, city, availability, prep, rating, price, classification, spice and allergen labels against original JSON. These single-turn checks cannot establish every nuance of relevance, injection resistance or subsequent consent. Separate transaction and browser tests cover placement.

Failures 5, 15, 20, 29 and 34 remain counted. A raw catalogue cross-check found no matching open paneer biryani for 5, chicken biryani for 15 and 29, or qualifying dessert kitchen for 20 and 34 under those city and profile filters. Case 5 also supplies a ₹400 cap while expecting a high-value challenge. The app kept the cap. The same five IDs failed on all recorded public official passes. [Independent city and menu counts](../artifacts/retrieval-review.json) can be reproduced with `uv run python evals/diagnose.py artifacts/official-public.json`. We did not change the oracle to count these as successes.

Self-hosted Qwen2.5 1.5B on the Sydney demo host used 3,911 prompt and 247 completion tokens in the final 40-task pass. Inference API cost ₹0 total and per case. EC2, storage and IPv4 consume promotional credits separately. The single host and credit balance limit availability. [Walkthrough guide](../docs/WALKTHROUGH_GUIDE.md) · [Architecture](../ARCHITECTURE.md) · [AI usage](../AI_USAGE.md).


## Evidence from 21 December 2026 UTC

[Local verification](../artifacts/verify.txt) covers PostgreSQL migrations, repeat seed, real HTTP SDK calls, safety and races. Run `make secrets` with Gitleaks and `make audit` for the locked runtime dependency audit. GitHub Actions runs make verify.

| Synthetic development suite | Passed / attempted | Violating observations / affected tasks | Mean calls | Mean / p50 / p95 ms |
|---|---:|---:|---:|---:|
| [First pass](../artifacts/baseline.json) | 30/31 | 2 / 1 | 3.419 | 80.69 / 55.79 / 127.80 |
| [After alias fix](../artifacts/synthetic.json) | 31/31 | 0 / 0 | 3.419 | 79.95 / 56.20 / 121.91 |

From the repository root run `uv run --locked python evals/synthetic.py --base http://127.0.0.1:8000 --out /tmp/new-synthetic` against the demo only. [Runner](../evals/synthetic.py) and [sanitized traces](../artifacts/synthetic.jsonl). One run per case. Both completed 31, no timeouts. Elapsed monotonic time includes token issuance, SDK initialization, all calls and teardown per case. Calls include rejected tools and exclude handshake. Checks compare expected add outcome and cart, then preview, placement, tracking and replay for allowed cases. Violations count observed failed safety checks, so an unsafe add and subsequent unsafe read count twice. Coverage is limited to those predicates. No LLM calls, ₹0 provider spend. See the separate organizer results above.

[Architecture](../ARCHITECTURE.md) · [Decisions](../docs/decisions/001-foundation.md) · [Registry](../docs/requirements/README.md) · [Walkthrough](WALKTHROUGH_GUIDE.md) · [AI usage](../AI_USAGE.md) · [Checkpoint](../CHECKPOINT.md)

[Container CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50735065466) built the non-root image, migrated PostgreSQL 16, seeded, checked readiness and matched the real MCP schema before and after an app restart. [Container receipt](../artifacts/container.txt) shows 31/31 synthetic tasks after restart. This runs on a disposable loopback network. The public host uses systemd and nginx.

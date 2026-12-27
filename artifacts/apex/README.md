# Apex qualification

Stable application 66538c71df4c. Baseline source 29aa76f. Gate new work on a branch. Preserve main and the live service until all gates are met.

1. Does separating follow-up language from menu names improve task completion without relaxing constraints? Compare both runtimes on the [fresh development panel](../../evals/apex.json), then rerun final-transfer and prior failures. Preserve results before any repairs. No lost control passes or unsafe actions. Keep ambiguous follow-ups out of the cart. Report task, state, attempted tools and latency separately.
2. Freeze [a separate internally written set](../../evals/apex-sealed.json) here. Run once after selection without tuning to it. Some elementary follow-up commands naturally recur. Require at least 95% task success with no safety failures for a new release. This is a small diagnostic, not externally blind.
3. Evaluate multi-diner plans against independent enumeration, including insufficient balance and locked kitchens. Require real responsive use and unchanged checkout behavior.
4. Use the same validated catalogue and local Qwen, two threads, one slot, temperature zero. Separate fresh local processes from historical public observations. Require official, safety, MCP, browser, CI, restore and operational gates before promotion. The public fallback and the owner deadline take priority.

The task and invariance checks draw on [CheckList](https://arxiv.org/abs/2005.04118) and the use of end state in [τ-bench](https://arxiv.org/abs/2406.12045). Twiggy also rejects forbidden intermediate tool calls. No published benchmark score is implied.

### Time-limited search ablation

For a separate [12-case latency diagnostic](../../evals/apex-eta.json), vary whether the local label grammar is allowed for an explicit new time-bounded search after zero or more earlier menus. Require deterministic extraction of the time limit. Leave history, edits, unknown modifiers and compound turns with the existing planner. Two runs per variant, 1.44 seconds between planned turn starts, local PostgreSQL and the same model. Require no task or safety regression and lower median and p95 in both comparisons. Keep the holdout unopened until candidate selection.

The time route failed its predeclared gate. [A1](eta-A1/apex-eta.json) and [A2](eta-A2/apex-eta.json) gave 1,268.5/1,688 and 1,282.5/1,788 ms median/p95. [B1](eta-B1/apex-eta.json) and [B2](eta-B2/apex-eta.json) gave 669.5/2,244 and 640.5/1,664. All passed 12/12. In B1 the full plan for the exclusion in task 3 took 2,123 ms. B started after a process restart whereas A had handled prior traffic. This is an uncontrolled cache difference. The highest of twelve defines this p95. There is no evidence of a repeatable tail win. Retain the candidate at 519fc63, reject the trial at 4cb467f and keep the cold transition visible. A future experiment should counterbalance launch order and prewarm both formats before measuring steady traffic.

## Decision · 26 December 2026 UTC

Keep **66538c71df4c** public with **79a7b27f42ea** available for rollback. Do not promote this branch. [Unseen internal tasks](candidate/apex-sealed.json) reached 17/18 (94.44%), short of the 95% gate declared in be75bdd. At this sample size the gate requires 18. The system returned alternatives for a Hindi meal request using भोजन. The cart stayed safe but the discovery task failed. Retain the failure. Do not use this set for tuning or claim that it estimates external performance.

| Question | Earlier runtime | Branch evidence | Interpretation |
|---|---|---|---|
| Mixed-language discovery and price corrections | [12/18](control/apex.json) on first exposure | [18/18 replay](language/apex.json) | Same 27 turns, 20 → 17 model calls and 754 → 552 ms mean local task time. Development gain only. |
| Older transfer challenge | [21/24](control/final-transfer.json) | [24/24](language/final-transfer.json) | Hindi meal frames retain dish words. Price refinements preserve the previously displayed eligible set or repeat the scoped search without requesting order history. |
| Other regressions | Prior internal cases | [18/18](language/qualification-holdout.json), [17/18](language/zenith-public.json) | No Mumbai Desserts cuisine match for the sweet request under this catalogue. Alternate food is not evidence of satisfying a dessert request. |
| New internal holdout | Frozen before work | [17/18](candidate/apex-sealed.jsonl), 27/27 state checks, 7/7 multi-turn | Run once on 564b18b. No detected violations. The later checkout change has no fresh holdout score. |
| Official sample | [35/40 public](../zenith/selection/live/official-repeat.json) | [35/40 local](final/official.json), 40/40 state, zero detected violations | Same five failures, same input hash. Local 585/999 ms mean/p95 cannot predict EC2 timing. [Live recovery](stable/recovery.json) is separate. |
| Refusal and confirmation | [10/10](language/adversarial.json) | [10/10](final/adversarial.json), 29 turns | [Receipt checks](../../tests/test_flow.py) also inject seven failures after consent. No write retry. |
| Local capacity | One model slot | [60/60](candidate/capacity.jsonl) using `uv run --locked python evals/capacity.py --paced` | One lunch request, 30 pairs spaced three seconds apart. 333.85 ms mean, 396 p95, 524 max. Does not establish a production limit. |

The control at be75bdd uses the serving application. Language runs use 519fc63. [Checkout change](../../backend/twiggy/agent.py) and [stream handling](../../backend/twiggy/chat.py) at 264886f protect the current turn from a generic retry after a lost refresh. A receipt must match the preview including restaurant, dishes, quantities, prices and total. Simulated failures cover connection loss, missing cart fields, teardown, lost placement response, generic success, wrong amount and a same-price substitution. An old order is never evidence for this turn. See the [source comparison](../../docs/competition-review.md).

## Compare a table

[Earlier mobile](visual/390.jpg) · [New mobile](visual/groups/table-390.jpg) · [Earlier desktop](visual/1440.jpg) · [New desktop](visual/groups/table-1440.jpg) · [Tablet](visual/groups/table-768.jpg)

[The selector](../../frontend/src/pairing.ts) prices 2–20 distinct dish families for the current profile from the loaded eligible menu. Choose lowest total, earliest kitchen or lowest peak spice. Require one mild option if useful. The best combination stays in one kitchen and uses the balance remaining after the cart. If every eligible combination costs too much, show the smallest shortfall. This cannot infer individual guest allergies or the number of people a serving feeds. Use each guest's own profile for group contributions. Comparing never writes a cart.

The algorithm tries each observed heat or time ceiling. At a ceiling the cheapest representative of each family suffices. Trying every mild anchor includes the mild dish of any optimum. An [independent enumeration](../../frontend/tests/pairing.spec.ts) checks finite fixtures through six portions and budget boundaries. [Three-dish checks](visual/groups/table.json) counted 15,685 combinations across nine viewports, six cities and both mild settings. No POSTs or detected issues in the sampled accessibility checks. The [initial test](visual/first-check.txt) assumed the API order survived interleaving. The [corrected test](../../frontend/tests/table.mjs) compares actual sets, kitchen and ETA. [Two-dish control](visual/pairs/comparison.json).

[Desktop](candidate/desktop.txt) and [mobile](candidate/mobile.txt) passed 39 checks each, including four calculation tests per run. [Cold local Chromium](candidate/cold.json) had maximum LCP 152 ms and CLS 0.00914. No WAN delay was simulated. [Python client](candidate/smoke.json) and [CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52009643966) cover 564b18b. [Final placement workflows](final/orders.txt), [backend gate](final/gate.txt) and [runtime CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52011348835) cover the last change. The local 406-test run preceded one additional [evidence assertion](final/receipts.txt). 700/704 branches covered and 26/26 policy. Uncovered paths include the optional cart label, a redundant ordinal fallback and two loop exits. No coverage exclusions added.

A future candidate needs independently authored cases, new evidence of natural phrasing under constraint changes, matched tail measurements, the same full release gates and a fresh restore. Keep public, local and peer evidence separate. Do not put this branch in the submission links.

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

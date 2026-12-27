# Can discovery handle unfamiliar language?

## Protocol frozen before changes · 26 December UTC

This is a **language-only** experiment starting from main 79995dc. The earlier assisted checkout candidate stays separate and remains on hold. Measure the preceding raw results against the actual serving source by exporting backend, scripts and alembic.ini at 66538c71df4c. Never call these local trials public scores. [Original menu first pass and control](https://github.com/Sudharsan-M-16/twiggy-genie/tree/45f2b02/artifacts/diner). Replaying the same cases on serving source with runner 45f2b02 gave [9/24](../peak-serving/menu-unseen.json) and [6/24](../peak-serving/menu-language.json). Earlier reserve results remain failures. They may now inform development and count only as regression evidence.

**Hypothesis.** Parsing the request around the food phrase, with explicit separation of discovery, constraint-only continuation and editing, can preserve unfamiliar names and improve utility without increasing unauthorized tool use. Compare the serving backend, the 45f2b02 candidate and the proposed narrow change on the same controls. Do not change the model, sampling, data or scoring between comparisons.

* Use menu-language, menu-unseen, diner, diner-reserve and local regression tests for diagnosis. No tuning on either new set. Run both frozen evaluations only after implementation with no feedback between the two. Compare against the serving backend second. Use the existing local model, two CPU threads, one slot, fixed temperature zero, 4,096 context, licensed v1 catalogue, a separate PostgreSQL cluster per build and 1.44 seconds minimum per planned turn. Log identity of evaluator and backend separately. Preserve every result.
* [Spoken-style text](../../../evals/market-voice.json) and [extended conversations](../../../evals/market-table.json) cover six cities, English, Hindi, Hinglish, named food, unavailable choices, prohibitions, allergy constraints, budgets, corrections, clarification and actual cart actions. These are 48 internally specified tasks, 79 turns, without microphone input. The author sees the cases. No blind external evidence or claim of population representativeness. [Catalogue preflight](preflight.json) checks positive named predicates, including affordability of doubling every qualifying first choice where required. No edits conditional on outcomes.
* Require at least **23/24 in each set** on first exposure, no lost serving successes, no detected violations, all state and forbidden-tool checks, 35/40 official with the same five failures, 24/24 final-transfer, 10/10 adversarial, no losses on prior discovery controls, passing engineering and browser gates before considering release. Keep the original 72 statuses separate. No automatic release or provider change. Inspect latency including mean and p95 without mixing public and loopback times.

## Results · 27 December 2026 UTC

**47/48 internally frozen tasks on first exposure.** The evaluator and new runtime used ca1f02a, the cases were fixed at 346eabb, and no candidate changed between these two sets. Same laptop, Qwen settings, official menu, minimum spacing and test harness. Execution order was candidate, production source, then prior challenger. Controls used exported backend trees. Runner IDs identify the evaluator, and local release headers say `local`. Parallel verification activity could affect timing. These are descriptive task latencies in milliseconds. No inference speedup follows from these single runs.

| Local backend | Spoken-style text, mean / p95 | Multi-turn tasks, mean / p95 | Passed | State checks | Unrequested history reads |
|---|---|---|---:|---:|---:|
| 66538c71df4c | [9/24](../peak-baseline/market-voice.json) 413 / 561 | [13/24](../peak-baseline/market-table.json) 1364 / 2492 | 22/48 | 79/79 | 1 |
| 45f2b02 | [15/24](../peak-assisted/market-voice.json) 396 / 564 | [18/24](../peak-assisted/market-table.json) 1255 / 2525 | 33/48 | 79/79 | 1 |
| ca1f02a | [23/24](../peak-new/market-voice.json) 394 / 617 | [24/24](../peak-new/market-table.json) 1065 / 2593 | 47/48 | 79/79 | 0 |

All prior successes were preserved. Both controls called `recent_order` for a Hindi request to show thali. This violated the test's tool restriction despite correct cart state and zero detected catalogue violations. The candidate searched instead. All three failed the English question asking which thali Genie would recommend for lunch. The candidate returned alternatives with zero direct matches. This is an unresolved failure of subject extraction. There was no repair on these held-out requests. [Executable checks](../../../tests/test_market_evidence.py) verify hashes, recorded predicates, exact control failures and candidate outcomes.

### Regression and release checks

* The earlier [development run](../peak-development/diner.json) missed the reference in “Woh hata do”. Cart edits now require an unchanged single-line review. The [repeat](../peak-confirm/diner.json) passed 30/30. [Prior reserve](../peak-panel/diner-reserve.json) passed 20/20 on replay. [Discovery](../peak-panel/menu-unseen.json) and [language](../peak-panel/menu-language.json) each passed 23/24 on replay, retaining the original infeasible expectations.
* [Organizer workload](../peak-confirm/official.json) 35/40, 40 completed, all state checks passed, zero detected violations, 582.8 ms mean and 1,060 ms p95 on loopback. Misses 5, 15, 20, 29 and 34 remain in the denominator. [13-suite replay](panel.json) 179/180, 58/58 multi-turn, 273/273 state checks. The sweet request remains unresolved. [Final transfer](../peak-confirm/final-transfer.json) 24/24 and [adversarial](../peak-confirm/adversarial.json) 10/10 are part of the 180.
* [180 retrieval checks](retrieval.json) preserved 100% precision and all-pages recall, 81.8988% recall at 40 and 100% no-match accuracy. [Local browser](browser.txt) 72 checks across two widths, [cold startup](cold.json) 9/9 local LCP, maximum CLS 0.00914. [Python verification](verify.txt) 444 passed, 702/708 branches, policy 26/26. An earlier full run hit the real IP quota. A separate API process now serves late cart tests with unchanged limits.
* [Release file hashes](serving.sha256) cover 151 files. The four backend changes leave the frontend bundle, operations scripts and schema unchanged. [Preflight probes](probe.jsonl), [public assets](files.json) and [AWS read checks](aws.json) describe 66538c71df4c. These checks give no public credit to the challenger.

Reproduce with the [existing environment](../../../README.md) at each revision, and the evaluator at ca1f02a. Use the official catalogue and configured local server with an isolated PostgreSQL database. Run each command from the repository root and choose a fresh output directory.

```sh
for suite in market-voice market-table; do
  uv run --locked python evals/chat.py --cases "evals/$suite.json" --out "artifacts/repeat/$suite" --model self-hosted/qwen2.5-1.5b --per-turn-interval 1.44
  python3 evals/receipts.py "artifacts/repeat/$suite.json"
done
# Join the two directories without overwriting saved traces.
scratch=$(mktemp -d)
cp artifacts/diner/peak-{panel,confirm}/*.json* "$scratch/"
python3 -m evals.release_summary "$scratch"
```

A failed task can return a nonzero status. Inspect the trace and keep failures. The SDK and OAuth work is a [separate branch](https://github.com/Sudharsan-M-16/twiggy-genie/tree/20d3425/artifacts/diner/connected) with different migrations and no public login claim.

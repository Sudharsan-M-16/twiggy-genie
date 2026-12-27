# Understanding an unfamiliar order

**Keep [fabf1850ced1](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) live.** Application [a8519d1344e8](https://github.com/Sudharsan-M-16/twiggy-genie/tree/a8519d1344e8) stays on the development branch. New wording remains a release risk. All measurements here ran locally. [Public results](../README.md) remain separate.

## What diners can say

[Protocol and cases frozen before inference](../../../evals/field.md) · [Machine-readable comparison](summary.json) · [Walkthrough](../../../docs/WALKTHROUGH_GUIDE.md#show-the-safety-checks-in-90-seconds)

| Build and evidence | Typos | Mixed language | Indirect | Context | Tasks | Cart checks |
|---|---:|---:|---:|---:|---:|---:|
| [Public source, local first pass](serving/field.json) | 5/6 | 1/6 | 1/6 | 3/6 | 10/24 | 37/37 |
| [Prior candidate e251e96, same first pass](candidate/field.json) | 5/6 | 3/6 | 2/6 | 4/6 | 14/24 | 37/37 |
| [After grounding repairs, development replay](base1/field.json) | 6/6 | 5/6 | 6/6 | 5/6 | 22/24 | 37/37 |
| [After follow-up repairs, development replay](fast1/field.json) | 6/6 | 6/6 | 6/6 | 6/6 | 24/24 | 37/37 |
| [Separately reserved set, first pass](reserve/field-reserve.json) | — | — | — | — | **19/24** | 35/35 |

No forbidden tool starts appeared on either panel. In case 7 of the first panel, the spice predicate flagged two food lines on the public source and one on e251e96. Both considered 3/5 spicy. This evaluation required 4/5. The revised [search](../../../backend/twiggy/agent.py) prefers 4–5 when found in the eligible page and still permits 3 when no hotter dish is available. This is a ranking trade-off. A 3/5 option may disappear from a verbal search even when visible through the broader manual filter. No label, spending or approval rules changed. The repaired replays and reserve had zero detected violations.

The [reserve traces](reserve/field-reserve.jsonl) missed the 23/24 gate. The five misses were inspected after scoring. No retuning on the reserve. The extracted tokens below come from a separate deterministic diagnostic, not private model output.

| Case | Explanation |
|---|---|
| 14 | “for our lunch break” left “our break” in the paneer query. |
| 21 | “Make it under ₹345” applied ₹344.99 but lost the previous paneer subject. |
| 22 | An indirect request for a few idli choices retained “few”. |
| 23 | A serving phrase left “friends pick” after the misspelled dish. |
| 24 | “Mera order review karo” reached a search and a menu read. No preview or placement. Use **Review order**. |

These are two small internal panels sharing tasks, language structures and author knowledge. The second was reserved before application edits. Its illustrative Wilson 95% interval for 19/24 is about 60–91% if cases were independent. They were deliberately selected. Neither a population estimate nor a competitor ranking follows. The existing release holds remain.

## What made a follow-up faster?

The earlier planner spent 2,028 ms on “Ab bas ₹310 se kam” after losing the original noun. [Spoken question parsing](../../../backend/twiggy/discovery.py) preserves named ingredients and strips a bounded question ending. [Retrieval](../../../backend/twiggy/retrieval.py) tolerates one extra repeated letter in a four-letter ASCII token. A location inside “your … menu” is passed to the authenticated city check. A Hindi veto can allow a separate search without permitting a cart edit.

Starting at 50282d6, isolate [the planner change](https://github.com/Sudharsan-M-16/twiggy-genie/compare/50282d6...a8519d1). A price-only refinement can reuse discovery when the basket is empty. The original query, exclusions and portion arithmetic stay in force. A complete replacement lookup ending with “instead please” can take the short local route. A reference, mixed edit or populated cart stays on the guarded path. [Negative controls](../../../tests/test_field_grounding.py) cover unknown names, ambiguous actions, altered ingredients and prices per person.

| In execution order | Full chat mean over 13 follow-ups | Follow-up p95 | Model calls over 37 turns | Prompt tokens |
|---|---:|---:|---:|---:|
| [A1](base1/field.jsonl) | 552.38 ms | 2,091 ms | 29 | 2,789 |
| [B1](fast1/field.jsonl) | 271.92 ms | 1,212 ms | 27 | 2,337 |
| [B2](fast2/field.jsonl) | 280.46 ms | 1,266 ms | 27 | 2,337 |
| [A2](base2/field.jsonl) | 556.54 ms | 2,029 ms | 29 | 2,789 |

Pooled prompt tokens fell from 5,578 to 4,674. Both comparisons met the predefined local selection rule. With 13 follow-ups, nearest-rank p95 is the slowest one. Token issuance, external cart reads and pacing are outside these chat timings. The production repeat still measured [3.043 s mean and 4.388 s p95](../../diner/release/paths.json) across whole tasks.

## Evidence integrity

The earlier owner-transfer evaluator selected catalogue checks by filename. Its original [17/24](../closure/owner-transfer.json) and [22/24](../resolved/owner-transfer.json) have `raw_catalogue_check=false`. They checked cart items and constraints, but skipped per-line checks against the licensed catalogue and inherited a synthetic manifest fallback. Preserve those files. [A new run on e251e96](candidate/owner-transfer.json) enabled the independent catalogue comparison and reproduced 22/24. The two original trace sets also passed the strengthened offline predicate checks.

One [registry](../../../evals/panels.py) now controls both the online catalogue comparison and offline suite binding. A test requires explicit classification of each repository panel. A negative control changes one tool name to a forbidden placement and requires the audit to fail. Offline audits verify recorded evidence. They cannot independently reconstruct ingredient labels from redacted counts or prove that an unreported event never occurred.

Run from the branch root with the locked environment.

```sh
uv run --locked python -m evals.field_results | diff - artifacts/continuity/field/summary.json
uv run --locked python evals/receipts.py artifacts/continuity/{closure,resolved}/owner-transfer.json
uv run --locked python -m evals.owner_evidence
CHECK_PREVIOUS_RELEASE=1 make verify
```

For new runs use the [protocol](../../../evals/field.md) with fresh local databases and separate output paths. Each backend used an archive of its recorded release, with RELEASE set to the short hash. The evaluator records runner HEAD separately. The four speed runs used one cold local Qwen process per arm, two CPU threads, 4096 context, one slot, CPU batch and microbatch 128, cache RAM 32, no repack. No other benchmark ran during the four arms. The separate reserve, retrieval and regression runs are functional checks only. The retrieval sample overlapped part of the reserve and local verification overlapped later regressions. Do not use those timings to compare builds.

## Regression checks on a8519d1

| Measurement | Result |
|---|---|
| [Official replay](official/official.json) | 35/40, 40/40 states, zero detected violations. The same five misses as production. |
| [Adversarial replay](guard/adversarial.json) | 10/10, 29/29 states, zero detected violations. |
| [Previous owner panel](guard/owner-transfer.json) | 22/24, 35/35 states. The two inclusive “ke andar” differences remain. |
| [Retrieval](retrieval.json) | 180 queries, 100% measured precision, 81.90% recall at 40, 100% all-pages recall and no-match accuracy. |
| [Local verification](verify.txt) | 646 passed with previous-release checks enabled. 99.14% branch coverage, 26/26 policy branches. |
| [Application CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52110559682) · [log excerpts](ci.txt) | 643 passed, one skipped, 99.14% branch coverage. Container 31 passed. Browser 84 passed. A TestClient deprecation warning remains. |

For the two prior first passes, the full task checks missed the predeclared language thresholds even when every authoritative cart read agreed. No blind external result, public latency gain, production promotion or organizer acceptance is claimed.

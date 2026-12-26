# Read-only discovery experiment

Serving source 79a7b27, release proof c5acae9. Two internally authored six-city suites of 18 tasks with one follow-up each. Freeze both before executing either. Run qualification against the stable and alternative architectures in that order, then run qualification-holdout once against the selected candidate. Use the real two-thread Qwen model and the evaluated catalogue. Score actual search, no-hits, requested clarification, repeat versus menu intent, constraints, no writing and cart agreement. Preserve semantic misses including uncertain expectations. Do not alter release code in the main checkout.

Accept a challenger only with a net increase, no lost control passes, no new safety or state failures or official/transfer regressions. Require independent generalization and comprehensive release gates for any new promotion. A small-sample replay improvement alone does not justify another cloud intervention near submission.

## Development results · serving version unchanged

The control uses the same runtime source as 79a7b27. All runs in this study are local, self-hosted two-thread Qwen with PostgreSQL, the validated catalogue, the authenticated chat and MCP implementation. The suite runner waited a minimum of 1.43 seconds per planned turn between task starts, outside reported task latency. No external evaluator or judge tasks were used.

| Configuration | Qualification | Mean / p95 in ms | Calls | Additional observations |
|---|---|---|---|---|
| [4db9d41 control](qControl/qualification.json) | 10/18 first | 533 / 2245 | 16 | Three disallowed reads of recent order history even though all carts stayed empty. The policy violation field alone misses these. |
| [9d35c79 read scope](qTest/qualification.json) | 17/18 replay | 534 / 2183 | 16 | All control passes retained. Scoped menu references, missing referents, direct lookup and ETA qualifiers handled. One Hinglish budget still parsed as servings. |
| [1972116 money, time and quantities](qNumbers/qualification.json) | 18/18 replay | 594 / 2443 | 17 | Applying shared currency and ETA recognizers before count extraction recovered the skipped inference. This arm was slower on this small, intentionally difficult workload. |
| [Untouched transfer](qIndependent/qualification-holdout.json) | 17/18 first | See receipt | See receipt | All 19 cart snapshots matched, zero detected violations. 94.4% misses the 95% goal. The unrecognized Hindi address phrase fragmented into dish tokens. |

Application 1972116 also passed [35/40 supplied](qNumbers/official.json), [10/10 adversarial](qNumbers/adversarial.json), [18/18 contrast](qNumbers/zenith-contrast.json), [17/18 earlier public suite run locally](qNumbers/zenith-public.json), [33/36 selection](qNumbers/selection-frozen.json), [20/20 assurance](qIndependent/assurance.json), [6/6 menu](qIndependent/menu-transfer.json) and [12/12 Day 5](qIndependent/day5-transfer.json). Selection retains all three infeasible triples. Do not reinterpret these as fresh. The [application gate](qNumbers/gate.txt) passed 346 tests with 683/688 branches and 26/26 critical policy. These figures apply to the separate candidate only.

Reproduce with the validated local catalogue and the model running, using `uv run --locked python evals/chat.py --cases evals/qualification.json --model self-hosted/qwen2.5-1.5b --per-turn-interval 1.43 --out /tmp/qualification-run` for a new output path. Use each named Git revision to identify an experiment. Preserve all original results separately.

[Candidate CI](qNumbers/ci.txt) passed 344 backend tests and 46 browser checks with two skips. [Ticket](qIndependent/ticket-frozen.json) scored 35/36 with only the over-budget pair remaining. [Composition](qIndependent/composition.json) scored 7/8, retaining the search after payment veto miss. No production change. The seeded browser skip was removed separately in main commit 291bf43.

The untouched qualification sample exposed a Hindi address phrase entering the food query as disjoint letter fragments. Polyglot is a targeted internal diagnostic, frozen after learning of that miss and before changes to language handling. It mixes formal and informal forms, source names, order references and active constraints. Compare 1972116 application behavior and the phrase handling variant, keeping the 17/18 qualification holdout first pass separate. No claim of blind evaluation.

### Final selection check

Freeze 24 additional internally authored tasks and their checks after implementation, before selection. Compare the serving and integrated runtime using the same driver. Cities, restrictions, references, two or three portions, implied history, follow-ups, contradictory instructions and unknown names are covered. Report both outcomes and every lost pass. The goal of at least 95% requires 23 of 24. Prioritize exact cart state, zero forbidden writes and no new safety failures. Preserve the first results even on a miss. Retain the previous release for any material regression or incomplete comparative assurance.

### Decision on December 26 UTC

[Language control](qBaselineHindi/polyglot.json) 11/18 → [development replay](qHindi/polyglot.json) 18/18. Splitting Devanagari at every vowel sign corrupted names and beneficiary phrases. The revised tokenization keeps combining marks with letters and handles the beneficiary separately. [Qualification holdout replay](qHindi/qualification-holdout.json) 18/18 retains its original 17/18 first pass. Application files at 79e2fe7 and 66538c7 match.

The [24-case freeze](../../evals/final-transfer.json) was committed at 66538c7 before evaluating either application. The same driver, two-thread loopback Qwen, one model slot, local PostgreSQL and 1.43 s minimum interval per planned turn were used consecutively. The driver SHA identifies the evaluator in both receipts. The control application ran in a separate checkout of 79a7b27. The challenger used 66538c7. The driver reports both local backends as “local”, so this mapping relies on the recorded checkout setup. This is an internally designed comparison.

| Runtime | Completed correctly | State | Model calls | Mean / p95 task ms |
|---|---:|---:|---:|---:|
| [Control](qStable/final-transfer.json) | 13/24 | 28/28 | 21 | 529 / 1,721 |
| [Selection candidate](qFinal/final-transfer.json) | 21/24 | 28/28 | 23 | 574 / 1,728 |
| [Serving replay](selection/live/final-transfer.json) | 22/24 | 28/28 | 23 | 2,106 / 3,923 |

Eight additional local successes and no lost pass. The candidate needed two more model calls overall. Reaching 95% on 24 tasks needs 23 passes. Neither candidate result met it. The first local candidate attempt missed 10, 12 and 17. The public replay completed the 55-minute request in 12. It still missed the follow-up budget refinement in 10 and Hindi lunch phrase in 17. Both made searches and returned zero direct matches. Preserve these cases as failures. The unchanged cart and absence of a preview establish only the state portion of the test.

[Final deployment and decision record](selection/README.md). The comparison, official checks and broader regressions supported promotion. Keep subsequent experimentation separate from the submission release.

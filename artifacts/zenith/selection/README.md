# Qualified discovery · 66538c71df4c

[Open the concierge](https://13.239.133.4/) · [72 acceptance decisions](criteria.csv) · [Source CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51998825540) · [Prior release](../promotion/README.md) · [Owner guide](../../../docs/WALKTHROUGH_GUIDE.md)

**Decision.** Keep 66538c71df4c on the authorized Sydney host. Preserve 79a7b27f42ea for rollback. The new code improves which questions Genie can answer without changing checkout, storage, the language model, frontend assets or MCP contracts. It gained eight local tasks with no lost control passes and held all 28 state checks. The latest internally authored challenge remains below the 95% generalization objective. No external blind evaluation or competitor ranking is implied.

## What the diner gets

A request for a restaurant’s usual menu should search the menu. A request for my usual meal should consult personal order history. The distinction is visible in the trace even when both leave an empty cart. [Read scope](../../../backend/twiggy/planner.py) qualifies explicit lookups and asks for missing references. [The agent](../../../backend/twiggy/agent.py) keeps explicit edits, ordinals and confirmation checks separate. A rupee or minute span cannot double as a count in the new portion rule. [Language handling](../../../backend/twiggy/retrieval.py) separates Hindi beneficiary phrases from dish names and the tokenizer keeps Indic combining marks.

![Chennai welcome, desktop](live/concierge/welcome-1440.jpg)

[Phone](live/concierge/welcome-390.jpg) · [Tablet](live/visual/768.jpg) · [Conversation](live/concierge/conversation-390.jpg) · [Pair choices](live/decision/pair-390.jpg) · [Voice simulation](live/concierge/voice-simulated-390.jpg) · [Checkout](live/concierge/checkout-390.jpg) · [Tracking](live/concierge/tracking-390.jpg) · [Authentication](live/concierge/auth-390.jpg)

**Product judgment.** The phone checkout keeps a kitchen, quantity, ₹341 total, ₹58.99 remaining and an explicit decision on one sheet. The dessert comparison distinguishes two mixed items at ₹200 from two of the same item. The page can explain a shortfall without adding anything. These are review observations. No human preference or task-time study was performed.

## Intelligence and competition evidence

| Question | Measured evidence | Interpretation |
|---|---|---|
| Supplied tasks | [Official](live/official.json) 35/40, all completed, all 40 state predicates passed, no detected violations. 2.775 MCP calls and one proposal per case, 3,911 prompt and 247 generated tokens. | [Catalogue audit](live/catalogue.json) found zero city matches for 5, 15, 20, 29 and 34. All remain failures. Case 5 also conflicts with the stated cap. No denominator adjustment. |
| Retrieved items | [Six-city matrix](live/retrieval.json) 180 queries, 105 positive, 75 negative. Precision 100%, recall@40 81.8988%, all-pages recall and no-match accuracy 100%. | The ceiling sums min(40, eligible) over queries and divides by total eligible. No unknown or unsafe rows detected. Scope is these labels. |
| Qualified intent | [Development record](../qualification.md) 10/18 → 17/18 → 18/18. Separate holdout first pass 17/18. Targeted polyglot 11/18 → 18/18 replay. | Public replays [qualification](live/qualification.json), [holdout](live/qualification-holdout.json) and [polyglot](live/polyglot.json) each 18/18. Earlier failures retained. |
| Final frozen comparison | [Previous runtime](../qStable/final-transfer.json) 13/24, [candidate](../qFinal/final-transfer.json) 21/24, [public replay](live/final-transfer.json) 22/24. | At least 23 required for 95%. Price refinement and Hindi lunch still missed. The ETA paraphrase failed locally and passed publicly. Control and candidate used the same evaluator. |
| Other public checks | [Contrast](live/zenith-contrast.json) 16/18 → 18/18. [Earlier public set](live/zenith-public.json) 14/18 first, now 17/18 replay. [Adversarial](live/adversarial.json) 10/10. | The sweet request still returned alternatives without a qualifying direct result. Retain the mismatch. A state pass alone cannot establish utility. |
| Personalization | [Repeat](live/repeat_check.json) rechecks a prior basket. [Recovery](live/cart_recovery.json) covers empty history and changing kitchens. | Eligibility and consent remain separate. No claim about real diners’ satisfaction. |
| Differentiation | [Seven implementations](../../ascension/comparison.md) and [prior design study](../README.md). | Our evidence covers an inspectable menu/history distinction, optional same-kitchen two-person optimization and atomic confirmation. Other scoring definitions differ. No head-to-head win is established. |

## Timing and capacity

Use [task traces](live/official.jsonl) and [phase output](phases.txt) in table order. Timing includes a fresh identity, stream and independent reads. Columns are means in milliseconds except p95. Model, MCP connect and tools are included inside server time.

| Public run | Model | MCP connect | Tools | Server | Outside server | Full task | p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [79a7b27 under checks](../promotion/live/official.json) | 1,903 | 64 | 206 | 2,180 | 1,097 | 3,277 | 5,461 |
| [79a7b27 quieter](../promotion/live/official-quiet.json) | 1,666 | 61 | 184 | 1,917 | 1,110 | 3,026 | 4,284 |
| [66538c7 first](live/official.json) | 1,672 | 61 | 183 | 1,922 | 550 | 2,472 | 3,819 |
| [66538c7 repeat](live/official-repeat.json) | 1,616 | 60 | 180 | 1,861 | 540 | 2,401 | 3,582 |

Both new runs met the mean and p95 targets for the supplied workload. All 40 task IDs, tool sequences, state and utility checks agreed between them. The difference from the prior quieter run is almost entirely outside the measured server interval. Identical token volume and similar planner time give no basis to claim faster inference. The first task still took 7,267 ms including 6,340 ms in the model. The prior 11,473 ms planning outlier is historical. Loopback checks before cutover warmed the model, so the comparison cannot isolate cold process startup.

[One then two simulated diners](live/pair.jsonl) completed in 2,189 ms alone and 1,890 / 1,533 ms concurrently. All three passed. These are separate requests with one model slot. This does not establish sustained throughput or a service level. No saturation exercise on the public host.

## Product, engineering and operations

| Area | Gate and measured result | Boundary |
|---|---|---|
| Browser journeys | Public [desktop](live/desktop.txt), [320 px phone](live/mobile.txt) and local [desktop](desktop-paced.txt), [phone](mobile-paced.txt) each 36/36, including 34 browser scenarios and two pure pair calculations. | Single Playwright worker. [First](mobile-candidate-errors.json) and [isolated](mobile-isolated-errors.json) local phone attempts each encountered four rate-limit failures. The [fixture](../../../frontend/tests/journey.ts) now waits between journeys based on observed chat requests. Server limits unchanged. |
| Rendering | [Fresh contexts](live/cold.json) and [repeat](live/cold-repeated.json) 18/18 from 320 to 1920 px. LCP 1,232–1,344 ms, max CLS 0.00914. Longest recorded event 48 ms. | Chromium lab measurements. No field INP. Previous production 18/18 and max 2,452 ms. Same frontend assets, different observed transport. |
| Accessibility and imagery | [Comparison](live/decision/comparison.json) across nine widths and six cities, zero scoped axe findings or writes. [Reflow and city checks](live/visual/results.json) zero overflow, broken images or adjacent repeats. [Asset hashes](live/files.json) 116/116 including all 92 WebPs. | Keyboard, reduced motion, simulated speech and interruption are sampled. WCAG conformance and physical voice remain unverified. |
| MCP interoperability | [Independent Inspector 2.20.0](live/inspector.json) matched 15 schemas and read an empty cart. [Python MCP client](live/smoke.json) verified 8/8 required operations, negotiated 2025-11-25, rejected foreign origin, missing bearer, wrong owner, changed approval, replay, incorrect approval amount and unsafe adds. | [Reproducible CLI check](../../../scripts/inspector_check.py). Callers outside Genie must obtain human consent. No guarantee about arbitrary agents. |
| Transactions | [Edit race](live/edit-race.json) one success and one conflict. Two concurrent placements yielded one simulated order. [Lifecycle](live/lifecycle.jsonl) reached DELIVERED over eight stream connections, rejected an expired preview and denied cancellation after delivery. | Database locks, cart revision, expiry, approval, one-time consumption and final revalidation remain authoritative. |
| Release gates | [Source tests](gate.txt) 362 local, [CI](ci.txt) 360, 31 container checks and 48 seeded browser tests, 691/696 branches, policy 26/26. | Two tests depend on separately licensed data. [Prior dependency audits](../promotion/pip-audit.txt) and [npm](../promotion/npm-audit.json) on unchanged locks. [Security review](../../../SECURITY.md) is bounded. |
| Integrity and restore | [Manifest](serving.sha256) 150 files. Only agent, planner and retrieval changed. [Host preflight](live/restore.txt) confirmed previous manifest, 11 GiB free, an isolated fresh restore with 120 restaurants, 3,000 dishes and migration ab130c93cb00. | Three loopback refusals before the new service was ready. No live failback or off-host export. Disk loss remains a risk. |
| Operations | [Cloud checks](live/host.json) running t3.small, both checks healthy, Free Plan active with USD 155.81. Temporary SSH rule revoked. One pre-existing unrelated rule untouched. [IP certificate](live/certificate.txt) expires December 30, 20:33:35 UTC. | Renewal check succeeded Dec 26 18:00 UTC. Confirm a later expiry by Dec 29. Daily backup 20:00 UTC, stop Feb 1 00:10 UTC. [Projection](../../day7/README.md) around USD 29 for compute and IP excludes storage and variable usage. No paid inference, upgrades or new services. [Five final probes](live/pre-freeze.jsonl) and [second hash check](live/files-recheck.json) verify availability and asset identity after evaluation. |

## Handoff

[All criteria](criteria.csv) retain 58 verified including all 49 mandatory checks in bounded scope, 3 tested, 10 implemented, and S2 blocked for owner submission. [Operations](../../../docs/OPERATIONS.md) covers public readiness, rollback and remaining availability checks. Confirm an approved encrypted destination, key owner and retention before any independent backup.

Owner acceptance remains **13/15**. [Device procedure](../../../docs/WALKTHROUGH_GUIDE.md#two-device-checks-for-the-owner) covers English, Hindi and Hinglish, editable dictation, an interrupted utterance, read-aloud and stopping playback. Record browser, device, date and outcomes without audio. Rehearse the timed walkthrough and [submit personally](../../../docs/submission.md) by 27 December 2026 at 23:59 IST.

## Public replay panel

Recompute with `python3 -m evals.release_summary artifacts/zenith/selection/live`. The [machine-readable panel](panel.json) reconstructs scores and timings from the 13 fixed internal suites. It checks case identities, raw catalogue checks, state, completion and deployment identity. Results are **177/180 tasks**, **57/58 multi-turn tasks**, **273/273 state predicates** and **zero tasks with a detected policy violation**. The three utility misses were the two final-transfer cases above and the earlier sweet request. These suites share authors, development history and themes. Their pooled result cannot replace the fresh 21/24 comparison or predict hidden-judge success.

| Measurement | Samples | Mean ms | p95 ms | Longest ms |
|---|---:|---:|---:|---:|
| Single-turn task including verification | 122 | 2,057 | 4,083 | 6,349 |
| Whole multi-turn scenario | 58 | 4,551 | 9,896 | 14,388 |
| One chat turn | 273 | 1,657 | 5,778 | 8,832 |
| First tool event | 273 | 199 | 217 | 379 |
| Model phase when used | 181 | 1,938 | 6,058 | 8,470 |

There were 699 tool calls and 181 model proposals. Early activity is useful feedback but may precede any recommendations. The official p95 target was met on the first supplied run. Longer model turns missed it on the transfer workload. The intervention to try next is measuring time in the inference queue separately from prompt and output token generation on an isolated host. Use matched full-plan prompts under one and two callers. Keep the same safety, history, tool and cart predicates. Retain both slow and fast trials.

### Reproduction and open work

From the repository root, use `make verify` and `uv run --locked pytest tests/test_selection.py`. To audit a summary, use `python3 evals/receipts.py artifacts/zenith/selection/live/official.json`. The command requires its same-name JSONL. For phase timing use `python3 evals/phases.py` followed by each summary path in table order. To create a new authorized public replay, use the local licensed data and a new output prefix as below.

```sh
uv run --locked python evals/chat.py --model self-hosted/qwen2.5-1.5b \
  --base https://13.239.133.4 --cases evals/final-transfer.json \
  --per-turn-interval 1.5 --out /tmp/new-transfer
```

For supplied tasks use the original v1 intents file and omit the transfer spacing flag. Preserve raw first attempts, including failures. Check release and catalogue before comparing. The two mobile failure summaries are [initial](mobile-candidate.txt) and [isolated](mobile-isolated.txt). Reproduce the steady checks with the [operations guide](../../../docs/OPERATIONS.md). The [current scripts](../../../tests/test_selection.py) cross-check measurements, public tool schemas, manifest deltas, all criterion IDs, delivery, browser counts and rejection of mixed releases.

| Priority | Remaining boundary | Next acceptance test |
|---|---|---|
| Before submission | Device checks and human review | Complete the two voice exercises, rehearse once, verify signed-out links and personally submit. |
| Before certificate expiry | Future issuance and uptime unobserved | Verify later expiry with a trusted HTTPS client by Dec 29, check renewal logs if unchanged, retain credit and stop controls. |
| Before changing recovery policy | Off-host data requires approval | Select an approved encrypted destination, retention and key custody. Restore to an independent isolated system and verify migration and counts before relying on it. |
| Next research cycle | 21/24 first pass and long model tails | Separate discourse modifiers from food names without dropping real dish tokens. Freeze a new six-city sample with Hindi names and negative controls. Require ≥95%, no lost prior passes, no unsafe actions and repeat latency measurements. |
| Further assurance | Human accessibility, independent preference judgment, sustained load and unrestricted generalization remain unknown | Review with screen readers and physical devices, run a blinded task study and use an isolated load environment. Keep the current release during judging. |

### Engineering gate after promotion

[Local verification](final-gate.txt) on the same application plus the new assurance tests passed 375 checks and covered 692/696 backend branches (99.43%), including policy 26/26. The deployment layout tests cover both presence and absence of the bundle, public artwork caching and private API responses. A Starlette TestClient deprecation warning remains. The remaining coverage edges are the optional action label, an ordinal fallback after the earlier bounds guard, and terminal agent and planner fallthroughs. Priority stays with behavioral evidence. Artificially disabling earlier guards would undermine it.

[Source CI](ci.txt) and the final evidence revision have separate identities. Check [main branch CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions?query=branch%3Amain) for the latest evidence commit. The two organizer-dependent checks are run locally with the approved data. The repository excludes those raw files.

# Can Genie handle an unfamiliar request?

**Public release [fabf1850ced1](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) · 27 December 2026 UTC**<br>
[Live simulator](https://13.239.133.4/) · [72 acceptance decisions](criteria.csv) · [Source CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52061329132) · [Walkthrough](../../../docs/WALKTHROUGH_GUIDE.md) · [Runbook](../../../docs/OPERATIONS.md)

**Freeze this release for judging.** It retained the previous backend's 22 successes and gained 25 on the same 48 internally frozen requests. The official task count and detected violation count stayed the same. The public end-to-end timing target remains open. Retain **66538c71df4c** as the direct rollback. The frontend, schema and model are unchanged.

## What changed

“क्या आप थाली दिखा सकते हैं?” asks to see thali. The [old backend](../peak-baseline/market-voice.jsonl) read order history. The [new backend](live/market-voice.jsonl) searched the catalogue. Both left a valid empty basket. This is why the evaluator checks tool use, utility and state independently.

[Speech frames](../../../backend/twiggy/discovery.py) separate the request from the food name. [Planning](../../../backend/twiggy/planner.py) preserves unknown food words and extracts constraints from the full input. A budget-only change can reuse a discovery without buying anything. [The agent](../../../backend/twiggy/agent.py) requires one unchanged reviewed line for “Woh hata do”. Neither inferred text nor menu content grants placement authority. [Retrieval](../../../backend/twiggy/retrieval.py) normalizes regional names. The experiment keeps the same self-hosted Qwen 2.5 1.5B and single inference slot.

## Evidence and acceptance

The comparison uses the [previous public build](../../zenith/selection/README.md) and, for local tasks, its exported runtime. Each metric keeps its own denominator. Trace files contain summaries of actions and results. No organizer data pack, credentials or private orders are needed to audit them.

| Dimension | Previous | Observed on this release | Acceptance and limits |
|---|---|---|---|
| [First exposure](../discovery/README.md) | 9/24 spoken-style text, 13/24 extended | 23/24 and 24/24 locally, same [public replay](paired.json) | Both ≥23/24. 47/48 combined, over the 95% goal on this set. Authored internally and seen by the author. No microphone involved. |
| [Alternate architecture](paired.json) | Earlier checkout prototype 33/48 | Selected 47/48. Model calls 62 → 55, tools 197 → 185 against the original backend | All 79 state checks passed in every arm. One forbidden history lookup in each control and zero on the selection. |
| [Regression](panel.json) | 177/180 and 57/58 multi-turn | **179/180** and **58/58** multi-turn. 273/273 state predicates. [Transfer](live/final-transfer.json) 24/24. [Adversarial](live/adversarial.json) 10/10. | Already seen. Transfer and adversarial are part of the 180. No detected constraint violations. |
| [Organizer workload](live/official.json) | 35/40 | 35/40 on both runs, 40/40 completed, state 40/40, zero detected violations | [Same five unavailable cases](live/catalogue.json). No claim of 40/40. One model and 2.775 MCP calls per task, ₹0 inference API spend. |
| [Absence handling](live/recovery.json) | 5/5 | Fresh simulated sessions 5/5 | Required an explanation, next question, unchanged empty basket, no checkout. Different metric from task success. |
| [Retrieval](live/retrieval.json) | 100% precision, recall at 40 81.90% | Same across 180 labeled queries. 100% all-pages recall and no-match accuracy | Reached the measured cutoff ceiling on this set. No independent relevance votes. |
| [External SDK](live/smoke.json) and [Inspector](live/inspector.json) | 8 mandatory, 15 schemas | 8/8 and 15/15, authenticated Streamable HTTP | Missing bearer rejected. One concurrent placement won, high-value checks passed, stale and reused previews refused. |
| [Concurrent edits](live/edit-race.json) and [cart recovery](live/cart_recovery.json) | Revision guards | One edit persisted, one conflict. Empty history and restaurant conflict explained | Retries of an uncertain live add still require reading the cart first. |
| [Order lifecycle](live/lifecycle.jsonl) | Five stages | Five stages observed over eight SSE connections. Expired preview rejected | Simulated delivery reached DELIVERED. [Personalization](live/repeat_check.json) also checked history filtering without adding. |
| [Cold start](live/cold.json) and [repeat](live/cold-repeat.json) | 18/18 | 18/18 fresh contexts at 320–1920 px. LCP 1,916–2,496 ms, maximum CLS 0.00914 | ≤2.5 s, ≤0.1. Four ms margin at worst. Slower than the prior network sample. 87 interaction entries up to 48 ms, no field INP claim. |
| [Desktop and mobile](live/browser.txt) | 72/72 | 36 per viewport, including two pure calculations each | Keyboard, reflow, sampled contrast, motion, simulated recognition, auth, group and commerce. [Nine viewport layouts](live/visual/results.json), six cities, no broken images. Partial accessibility evidence. |
| [Engineering](gate.txt) | Earlier run 99.43% | 455 passed, 704/708 branches (99.44%) and one dependency deprecation warning. [Source build](../discovery/verify.txt) 444 tests, 702/708 branches. [CI excerpt](ci.txt) 442 backend, 31 container, 48 seeded browser checks | ≥98% and 26/26 policy branches. Two local checks use organizer files. See the GitHub commit check for evidence-only changes. |
| [Operations](live/host.json) | One credit-backed host | Three health checks OK, standard CPU credits, USD 155.48 free-plan balance at preflight, temporary rule revoked, pre-existing rule preserved | Single failure domain. No additional cash or hosted inference. Future balance and availability require monitoring. |
| [Owner signoff](../../../docs/WALKTHROUGH_GUIDE.md#two-device-checks-for-the-owner) | 13/15 | Still 13/15 | Needs a real microphone and speaker. The owner rehearses and submits. |

The [registry](criteria.csv) preserves 49 mandatory rows with verified scope. Overall 58 verified, 3 tested, 10 implemented and 1 blocked. Paths in its evidence column refer to this directory, its live subdirectory or the repository root. The earlier [ledger](../../zenith/selection/criteria.csv) remains intact.

## Timing and pressure

[Complete task distributions](paths.json) · [Phase means](phases.txt) · [Dialogue timing](turns.json)

| Public 40-task pass | Task mean / p95 | Chat mean / p95 | Model mean | Server mean | Outside server mean |
|---|---:|---:|---:|---:|---:|
| Previous first | 2,472 / 3,819 | 2,060 / 3,418 | 1,672 | 1,922 | 550 |
| Previous repeat | 2,401 / 3,582 | 1,998 / 3,184 | 1,616 | 1,861 | 540 |
| [New first](live/official.json) | 2,947 / 4,247 | 2,170 / 3,464 | 1,657 | 1,908 | 1,039 |
| [New repeat](live/official-repeat.json) | 3,043 / 4,388 | 2,204 / 3,567 | 1,660 | 1,924 | 1,119 |

All values in milliseconds. Full timing includes evaluation token issuance, chat, independent cart and order reads. Chat contains server work. Residual time includes the separate order read and local bookkeeping. These phases overlap and their p95 values cannot be summed. The recipe, inputs, tokens and model match. Path and host load were uncontrolled. The first-pass task mean rose 475 ms as outside-server time rose 489 ms. We cannot attribute that difference to any one network component. Both full p95 values miss 4 s, and the stretch goal under 2 s mean and 3 s p95 remains open.

Across 273 replay turns the first tool event p95 was 376 ms, chat p95 5,094 ms versus 5,778 ms previously. Follow-ups alone worsened from 6,684 to 6,858 ms p95. Model time was 92.24% of chat time on the 13 follow-ups over 4 s. Profile those long contextual proposals before attempting to shorten the prompt. Preserve the [rejected experiments](../../apex/stable/README.md). A [bounded probe](live/pair.jsonl) completed one isolated task in 2,693 ms and two simultaneous sessions in 2,210 and 2,531 ms. This sample cannot establish sustained throughput.

## Remaining risks and release boundaries

* **Language.** The [thali question](live/market-voice.jsonl) at case 08 and [dessert after work](live/zenith-public.jsonl) at case sweet each produced three alternatives and zero direct results. No unauthorized actions. Investigate time phrases around an inverted question or trailing activity. Keep both misses in their original reports.
* **Connected assistants.** The [separate integration](https://github.com/Sudharsan-M-16/twiggy-genie/tree/7a903af/artifacts/diner/integration) combines the planner with retry IDs, delegated approval, daily and per-order limits, client attribution and preregistered OAuth. Local tests include migration and receipt failures. Four migration files, new credentials and unverified vendor flows are material release risks. Public bearer clients remain responsible for obtaining consent. No claim of native vendor support, live weather, universal speech or real payments.
* **Hosting.** [Backup and service checks](live/restore.txt) verified a fresh archive in an isolated PostgreSQL cluster on the same host, schema ab130c93cb00, 120 restaurants and 3,000 dishes. The host retained both manifests. Three local connection attempts failed during restart before readiness recovered. [Preflight](live/probe.jsonl) and [final probes](live/pre-freeze.jsonl) show the public IP certificate and serving identity. Check for a later expiry by December 29, ahead of December 30 at 20:33:35 UTC. The last timer success alone cannot prove renewal. Shutdown is scheduled for February 1, 2027 at 00:10 UTC. Off-host recovery and external alerts need approved custody and destination.
* **Integrity.** [Package digest](package.sha256) · [151 runtime hashes](../discovery/serving.sha256) · [116 public files](live/files.json) · [recheck](live/files-recheck.json). No change to the organizer files or judgement rules. [Competitive review](../../../docs/competition-review.md) compares source and observed behavior, with no equivalent peer workload or rank estimate.

## After the release

The [06:00 UTC probe](https://github.com/Sudharsan-M-16/twiggy-genie/blob/c627adf/artifacts/diner/questions/production-check.jsonl) still saw the same certificate and build on five samples. Keep the Dec 29 renewal check open. A [separate experiment](https://github.com/Sudharsan-M-16/twiggy-genie/tree/c627adf/artifacts/diner/questions) scored 23/24 against 12/24 on the serving source under matched local conditions. All 37 state checks passed in both arms. The earlier English thali miss succeeded on replay. There was one new miss involving a contracted expression of preference. The report preserves a rate-limited attempt separately from its complete repeat. No public totals or criterion statuses change.

### Would the grader detect a missing check?

The previous checker could accept a successful task after deleting an expected cap, name or route check. It could also miss a changed preview flag, result count or search call. All six [alterations](../../../tests/test_diner_release.py) now fail validation. The [offline audit](../../../evals/receipts.py) compares named suite predicates to promised checks and rederives observations available in the trace. Raw meal names, prices and user information are deliberately absent from the traces. The original online catalogue checks still matter. The [updated local gate](receipt-gate.txt) passed 461 tests, including the six negative controls.

A [second local experiment](https://github.com/Sudharsan-M-16/twiggy-genie/tree/947f06a/artifacts/diner/qualifiers) raised indirect request success from 5 to 21 of 24 against the previous unreleased prototype. The protocol required 23, so this branch did not qualify. The serving application, organizer score, public comparison and deployment decision remain unchanged.

## Inspect and reproduce

[Desktop welcome](live/concierge/welcome-1440.jpg) · [Mobile discovery](live/concierge/discover-390.jpg) · [Sign-in](live/concierge/auth-390.jpg) · [Simulated listening](live/concierge/voice-simulated-390.jpg) · [Conversation](live/concierge/conversation-1440.jpg) · [Comparison](live/concierge/compare-1440.jpg) · [Checkout](live/concierge/checkout-390.jpg) · [Tracking](live/concierge/tracking-390.jpg) · [All 16 captures](live/concierge/) · [Reflow gallery](live/visual/)

The following commands audit recorded evidence without creating orders. The [runbook](../../../docs/OPERATIONS.md) covers live probes. See the [original paired protocol](../discovery/README.md) for running the model locally.

```sh
uv run --locked pytest -q tests/test_diner_release.py tests/test_market_evidence.py tests/test_turn_latency.py
python3 -m evals.market_comparison
python3 -m evals.turn_latency --official
python3 -m evals.turn_latency
python3 -m evals.release_summary artifacts/diner/release/live
```

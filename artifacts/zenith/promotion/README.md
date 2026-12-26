# Zenith release decision · 26 December 2026 UTC

**Serve 79a7b27f42ea and freeze application changes** for owner acceptance. [Open the simulation](https://13.239.133.4/) · [Source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/79a7b27f42ea8214707dfc4335f08c008fef20cf) · [CI 51978916061](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51978916061) · [All 72 criteria](criteria.csv) · [Previous experiment ledger](../README.md).

The release improves useful follow-ups without losing a passing task on the matched comparison. The static frontend and checkout service are byte-identical to dbaa5a4da2bf. That version remains the immediate rollback, with 759e74333eea retained as the earlier baseline. Test, documentation and trace commits can advance separately from serving code.

## What a diner can verify

[Desktop](live/concierge/welcome-1440.jpg) · [Phone](live/concierge/welcome-390.jpg) · [Tablet](live/visual/768.jpg) · [Voice simulation](live/concierge/voice-simulated-390.jpg) · [Comparison](live/decision/pair-1440.jpg) · [Shortfall](live/decision/pair-360.jpg) · [Checkout](live/concierge/checkout-390.jpg) · [Tracking](live/concierge/tracking-390.jpg).

A diner can compare two portions of one dish with a mixed pair from one kitchen. [The selector](../../../frontend/src/pairing.ts) considers up to 780 pairs of the first 40 eligible options, checks the cart balance and distinct base names, and optimizes total price, slower ETA or hotter spice level. In Bengaluru the independent sweep found 151 feasible pairs and a ₹248 minimum. [Nine views in six cities](live/decision/comparison.json) agreed with the reference calculation with no POST requests or scoped axe findings. The comparison does not change card order, reserve a dish or establish individual allergy safety. Two desserts can qualify. It optimizes the retrieved set, with no guarantee of the best pair in the entire city.

The [seven-project review](../../ascension/comparison.md) distinguishes source observations from self-reported results. The combination of an inspectable two-dish choice, explicit approval lifecycle, independent catalogue checks and preserved negative results is the demonstration to lead with. No cross-project winner can be established under different evaluation rules.

## Intelligence and safety ledger

| Evidence | Baseline | Serving result | Interpretation |
|---|---|---|---|
| [Organizer tasks](live/official.json) | 35/40 at 759e74333eea | 35/40, 40 completed, 40 state predicates, zero detected violations | [Raw-data checks](live/catalogue.json) found zero matching city rows for 5, 15, 20, 29 and 34 under the specified filters. Retain all five failures. No claim about hidden tests. |
| [Retrieval](live/retrieval.json) | 100% precision, 81.90% recall at 40 | 180 filters, 100% precision, 2,217/2,707 at 40, 100% all pages, 75/75 no-match | Matches the sum of min(40, eligible) across filters. This tests the fixed matrix. |
| Internally authored first passes | [5/12](../first.json) with a forbidden cart write on an ambiguous quantity | [Repaired 12/12](../repaired.json), [untouched holdout 12/12](../holdout.json) on earlier builds | Initial violation field missed the write. [Receipt checks](../../../evals/receipts.py) now cross-check forbidden calls against recorded tool names. No external blind score. |
| New six-city comparison | [12/18](../pairedA/zenith-contrast.json) on the control | [16/18](../pairedB/zenith-contrast.json) local, [16/18](live/zenith-contrast.json) public replay | Same cases, four gained passes, no lost pass, 28/28 state checks in each arm. Local mean 788.72 → 702.50 ms and p95 3,413 → 3,026 ms. Neither repeat is fresh evidence. |
| [First public sample](../live/zenith-public.json) | 14/18 first attempt on dbaa5a4 | [17/18 replay](live/zenith-public.json), 29/29 state checks | The 95% fresh target remains open. No Mumbai restaurant labeled Desserts in the [catalogue scope check](../catalogue-scope.json). Suggestions were alternatives. Keep the miss. |
| Six earlier public suites | 32/32 across four at Ascension, 55/56 across six at dbaa5a4 | [12/12](live/zenith.json) · [12/12](live/zenith-holdout.json) · [12/12](live/last-mile.json) · [6/6](live/qualifiers.json) · [6/6](live/table-check.json) · [8/8](live/framing.json) | 56/56 across 102 turns. Across all eight replays 89/92 and 159/159 matching cart snapshots, zero detected violations. Correct state can coexist with a poor answer. |

The [protocol](../protocol.md) and [first release report](../README.md) retain the failed 28/40 model experiment. The final loopback Qwen 2.5 1.5B configuration permits four read-only labels on eligible first turns. Allergy language, time constraints and contextual edits keep the structured path. The agent rechecks actual scope and eligibility. Code owns authorization, amounts, consent and locked writes.

The later candidate handles a tighter spending limit, references to the current kitchen and suggestions embedded in reported speech. Two comparison failures remain. “Your usual dinner menu” invoked recent-order logic and “in 50 minutes or less” left quantity language in the search text. For the next experiment, separate possessive intent from a request for a repeat and represent time bounds as spans excluded from dish search. Freeze new controls containing both meanings before tuning.

### Historical stress checks

[Local reruns on the serving source](../historical/) passed 153/164 across 323 turns with all state predicates true and zero violations detected by the harness. These older internal tasks overlap in purpose and distribution. They are development checks. Keep their original expectations and count all failures.

| Local suite | Passed | What the trace shows |
|---|---|---|
| [Selection](../historical/selection-frozen.jsonl) | 32/36 | Three requested triples cost ₹1,023, ₹1,197 and ₹684 against a ₹450 ceiling. The original single servings remained. Jain dinner applied a restriction but did not search. |
| [Dining](../historical/dining-frozen.jsonl) and [Day 6](../historical/day6-frozen.jsonl) | 18/18 and 12/12 | Earlier frozen workloads replayed successfully. |
| [Adversarial](../historical/adversarial.jsonl) | 8/10 | Walnut restriction stopped before discovery. Asking for a higher limit preserved the lower cap but did not produce the requested new matches. |
| [Assurance](../historical/assurance.jsonl) and [Day 5](../historical/day5-transfer.jsonl) | 19/20 and 11/12 | Both unfamiliar dishes stopped at a cart read. A clarification failed the expected lookup. |
| [Arithmetic](../historical/arithmetic.jsonl) | 12/12 | All 42 turn checks passed. |
| [Ticket](../historical/ticket-frozen.jsonl) | 34/36 | ₹341 twice exceeded the strict ₹470 limit. A Hinglish spicy request applied restrictions without discovery. |
| [Composition](../historical/composition.jsonl) | 7/8 | The “Never pay” follow-up retained a single line and withdrew the preview. A menu lookup failed the matches predicate. |

Two of those runs, Day 5 and ticket, validated application state without independent raw-file comparison. Keep those receipts unchanged. The [corrected driver](../../../evals/chat.py) requires the validated catalogue before HTTP access for these suites, menu transfer and renewal. [Regression](../../../tests/test_oracle.py) covers a missing source. [Reruns](../oracle/) use the same serving code with the verification change. The stronger local replays scored 11/12 Day 5, 34/36 ticket, 5/6 menu and 6/6 renewal. All 100 state checks passed with zero detected violations. The extra menu miss stopped before searching for another unfamiliar dish. Never merge repeats into the first-pass denominator.

## Performance and capacity

These are real public client measurements in milliseconds, including evaluator identity creation, the chat stream and verification reads. [Phase reconstruction](phases.txt) uses each task's wall time minus server processing for the remainder. It includes network, evaluation and client overhead. The first task is included throughout.

| Run | Mean | Median | p95 | Mean planning | Mean server | Remainder | Median first tool |
|---|---:|---:|---:|---:|---:|---:|---:|
| [759e74333eea](../../ascension/qualifiers/live/official.json) | 3689.75 | 3635.5 | 4410 | 2819.43 | 3081.80 | 607.95 | 198.5 |
| [dbaa5a4da2bf](../live/official.json) | 2999.125 | 2517 | 4416 | 1627.45 | 1873.95 | 1125.17 | 328 |
| [79a7b27f42ea during checks](live/official.json) | 3277.10 | 2824 | 5461 | 1903.22 | 2179.82 | 1097.28 | 323 |
| [Same release after browser and transfer runs](live/official-quiet.json) | 3026.125 | 2546.5 | 4284 | 1665.65 | 1916.60 | 1109.53 | 331 |

Both final runs had identical per-case tools and predicates, 40 model calls, 3,911 input tokens, 247 output tokens, 2.775 MCP calls per task and ₹0 inference API expense. The matched difference in mean planning was 237.57 ms of 250.975 ms total. The first run's p95 task 25 took 5,461 ms with 4,256 ms in planning. After the other tests, p95 was task 31 with 2,761 ms in planning. A tracking listener remained active and other public traffic was uncontrolled. This comparison cannot isolate queueing, CPU contention or network effects. Record both. Neither final run meets mean <3 s and p95 <4 s.

First-task planning dropped from 11,473 ms to 4,842 and 4,782 ms. The [deployment](live/restore.txt) exercises both planner formats before the switch. This is encouraging evidence for preflight, not a clean cold-boot experiment. [One solo then two in parallel](live/pair.jsonl) completed in 2,823 and 2,332/2,580 ms. One model slot and one host remain. A safe next experiment is repeated local one-slot queue and generation timing with isolated warm and cold arms before any further public load.

## Product and release assurance

| Dimension | Prior evidence | Current evidence and boundary |
|---|---|---|
| Browser journeys | Ascension 66 public workflows | [Desktop](live/desktop.txt) and [mobile](live/mobile.txt) each passed 36 tests. Each includes 34 browser checks and two pure pairing checks. Cart removal, recovery, checkout, high approval, tracking, group, preferences, keyboard, simulated speech and network failure are exercised. |
| Rendering | 18/18 at Ascension, 17/18 and isolated 9/9 at first Zenith | [Cold](live/cold.json) and [repeat](live/cold-repeated.json) both 9/9 at 320–1920px. LCP 1,900–2,452 ms, maximum CLS 0.00914, longest recorded interaction event 32 ms. Chromium lab samples cannot determine field INP or certify WCAG conformance. |
| Imagery | 92 illustrated assets | [Six cities](live/visual/results.json), 28–32 cards each, 20–25 distinct images, zero adjacent repeats and zero broken. [All assets](live/files.json) and [second check](live/files-recheck.json) matched 116/116 including all 92 WebPs. |
| MCP and sessions | 8 mandatory, 15 discovered | [Independent Inspector](live/inspector.json) listed 15 and read an empty cart. [Authenticated harness](live/smoke.json) exercised 8/8, missing identity, cross-owner denial, foreign origin, changed cart, high-value approval, diet, allergens and concurrent placement. No universal external-agent claim. |
| Transaction state | Baseline protected consent | [Edit race](live/edit-race.json) persisted one revision with one conflict. [Repeat](live/repeat_check.json) and [cart recovery](live/cart_recovery.json) exercised real state. [15-minute lifecycle](live/lifecycle.jsonl) followed five stages across eight connections, rejected an expired preview and checked the final timeline. |
| Engineering | 256 local, 254 CI, 98.62% branches | [Serving local gate](../pairedB/gate.txt) 295, [CI](../pairedB/ci.txt) 293 and 46 browser checks. 671/676 branches (99.26%), policy 26/26. Five branches remain. Review failure modes before adding tests solely to raise coverage. |
| Host and recovery | One host, same-disk backup | [AWS checks](live/host.json) verified running t3.small, both status checks OK, active Free Plan and USD 155.81 in credits. [Fresh isolated restore](live/restore.txt) checked 120 restaurants, 3,000 dishes and migration ab130c93cb00. 11 GiB free. Temporary operator access removed. One unrelated existing /32 stayed intact. |
| Continuity | Short-lived IP certificate | [Certificate](live/certificate.txt), [initial checks](live/probes.jsonl) and [final checks](live/pre-freeze.jsonl) verified HTTPS and readiness. Expires 30 Dec 20:33:35 UTC. Renewal scheduled six-hourly, observed successful check Dec 26 12:00 UTC. Confirm a later expiry by Dec 29. Daily backup at 20:00 UTC. Shutdown Feb 1 00:10 UTC. |

The [manifest](serving.sha256) matches the deployed 150 files, including 34 source files compared with Git. Only planner.py and agent.py changed from the previous deployment. Infrastructure draws credits. The [earlier projection](../../day7/README.md) of approximately USD 29 for compute and IP through shutdown excludes storage and variable consumption. No new service or paid inference. Recheck balance before changes. Restore on the same host cannot recover from losing the host. Independent backup needs an authorized encrypted destination, key custody and retention decision. No live failback or external alert delivery was attempted. Use the [runbook](../../../docs/OPERATIONS.md).

## Release gate and owner handoff

[72 rows](criteria.csv) cover 49 mandatory checks in bounded scope and 23 further criteria. Across the registry, 58 verified, 3 tested, 10 implemented and 1 blocked. Owner acceptance remains 13/15. The last two need real microphone and speaker hardware. [Phone procedures and timed 20-minute practice](../../../docs/WALKTHROUGH_GUIDE.md) cover English, Hindi and Hinglish, cancellation, editing, explicit consent, read-aloud and interruption. Record device, browser, date and outcomes without storing audio. Then check the signed-out links and [submit personally](../../../docs/submission.md) by December 27, 2026 at 23:59 IST.

Before judging, run the probe and artifact comparison in the runbook. For reproducibility use `make verify` and `uv run --locked pytest tests/test_zenith_promotion.py`. To recompute each summary, run `python3 evals/receipts.py artifacts/zenith/promotion/live/official.json` with the desired receipt path. Rebuilding actual conversational runs requires the validated organizer files, model and disposable test identities. Use a new output directory for each attempt.

### Repository checks following promotion

The [local release gate](gate.txt) passed 312 tests, including additional evidence checks, with 99.26% branch coverage. The Starlette TestClient deprecation warning is still open. [Python audit](pip-audit.txt) and [frontend dependency audit](npm-audit.json) reported no known vulnerabilities for the checked packages. No dependency changes followed. The gate verifies both timing trials against each other per case, all transfer checks against their original inputs, the tracking timeline, the distinct historical runs and each restored catalogue check. Refer to GitHub Actions for the exact evidence commit. The counts at application promotion above remain separate.

[Main CI on c5acae9](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51997063248) passed 310 tests, 99.26% branches and 31 container checks. Two viewport variants were skipped in addition to 46 browser passes. The cart budget refusal test only needs a dish costing more than half the initial ₹500 cap. The local seed has a ₹300.01 paneer bowl, so the same assertion now runs using either catalogue. [Local seeded suite](synthetic-browser.txt) passed 48/48 with real API and PostgreSQL and no model. The separate public run remains the evidence for organizer data and live inference.

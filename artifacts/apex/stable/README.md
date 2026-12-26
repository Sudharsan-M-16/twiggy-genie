# Final comparison and release decision

26 December 2026 UTC · **Keep [66538c71df4c](https://github.com/Sudharsan-M-16/twiggy-genie/tree/66538c71df4c) live.** Rollback 79a7b27f42ea. Only the client demo, verification, evidence and documentation changed on main. No new deployment or competition submission.

[Public demo](https://13.239.133.4/) · [Complete scorecard](../../zenith/selection/README.md) · [72 criteria](../../zenith/selection/criteria.csv) · [Experimental report](https://github.com/Sudharsan-M-16/twiggy-genie/tree/f9e332d7831b02782e0806fad10c72223c769f69/artifacts/apex) · [Source review](../../../docs/competition-review.md)

## Latest release review

[Hinglish recording and live checks](../../diner/live/README.md) · [Peer sources and fourteen questions](../../../docs/competition-review.md) · [Separate candidate results](https://github.com/Sudharsan-M-16/twiggy-genie/tree/1d5ac8875d0348b30a91be3a71c2797ae65153b1/artifacts/diner)

| Local, separate from production | Baseline | Experimental result |
|---|---|---|
| Diner development tasks | 10/30 | 30/30 on replay |
| Reserve on the same 20 internal tasks | 8/20 | 11/20, including all eight earlier successes. Required 19/20 |
| Backend | 395 local, 99.43% branches | 441 local, 751/756 branches (99.34%). Critical policy 26/26. Five uncovered branches remain |
| Official-menu browser checks | 72 public in the serving suite | 84 local on expanded checks. No comparison of browser speed implied |
| External checkout authority | Client collects consent | Dedicated connection requires signed-in review, optional keyed add retries and delegated limits. Unreleased |

A new backend and new browser tests change both denominators. These figures cannot establish a rank against competitors. The failed selection threshold rules out promotion. No provider trial, new hosting service or off-host backup in this review.

## What changed for reviewers

A fresh external MCP client can demonstrate the product without putting tokens in a terminal transcript. From the repository root run `uv run --locked python scripts/discover.py https://13.239.133.4 --example`. It obtained [one matched dish at ₹341](example.json), verified the menu row and read an unchanged empty cart twice. With no flag, discovery reproduced [all schemas](../../tools.json). This creates a disposable demo session. It requires a client that supports bearer headers.

The [five recovery replies](recovery.json) address what happens when dinner cannot be found. On fresh simulated sessions, the agent explained the absence, asked a next question and never attempted a checkout. Before and after cart reads showed no items and zero total. The separate latest-order read returned NOT_FOUND. Restriction updates were allowed. Alternatives were checked against the original catalogue and active limits. The [runner](../../../evals/recovery.py) pins the input checksum and checks the serving revision before and after. The [regression tests](../../../tests/test_recovery_evidence.py) reject a hidden add/remove, missing state, an unexplained refusal or a false success.

## Release evidence and open targets

| Dimension | Measured result | Decision |
|---|---|---|
| Organizer tasks | [35/40](../../zenith/selection/live/official-repeat.json), 40 completed, 40 state checks, zero detected violations. [Zero city matches](../../zenith/selection/live/catalogue.json) on 5, 15, 20, 29, 34. | Preserve the five misses. The 5/5 result measures recovery only. |
| Generalization | [Public replay](../../zenith/selection/panel.json) 177/180 and 273/273 state checks. On the same local workload the branch improved from 12/18 to 18/18 and 21/24 to 24/24 on development replays. | Fresh internal branch result 17/18 (94.44%), 7/7 multi-turn and zero detected violations. Below the frozen 95% threshold. One Hindi request yielded alternatives. No external blind score. |
| Relevance | [180-query benchmark](../../zenith/selection/live/retrieval.json) 100% precision, 81.90% recall at 40, 100% all-pages recall and 100% no-match accuracy. | Ceiling for this matrix. Guest-specific recommendation utility remains unmeasured. Live comparison covers two portions. |
| Safety and MCP | [15 schemas](inspector.json), [38 client checks](smoke.json), all eight mandatory tools. Includes concurrent use, ownership, changed previews and extra approval. | Matched receipt recovery for an interrupted placement is branch-only. On production check cart and latest order before any retry. OAuth-only clients remain unsupported. |
| Automated checks | [375 previous](../../zenith/selection/final-gate.txt) → [391](gate.txt) → [395 local](gate-latency.txt), 692/696 branches, 26/26 policy. [Main CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions?query=branch%3Amain) omits two file-dependent checks. | Sixteen tests validate the client and grading. Four check timing and prompt comparisons. No claim of added backend coverage. TestClient emits a deprecation warning. |
| Timing | Latest [two public runs](../../zenith/selection/phases.txt) 2.472/3.819 and 2.401/3.582 s mean/p95. [All turns p95 5.778 s, follow-ups 6.684 s](turns.json). | Below 3/4 s on official tasks. Stretch targets 2/3 s and 4 s multi-turn remain open. A faster local median with a worse cold tail was rejected. Branch 60/60 paced local tasks cannot establish sustained EC2 capacity. |
| Interface | [36 desktop](../../zenith/selection/live/desktop.txt) and [36 mobile](../../zenith/selection/live/mobile.txt) checks including two calculations per run. [Cold](../../zenith/selection/live/cold.json) and [repeat](../../zenith/selection/live/cold-repeated.json) 18/18, CLS ≤0.00914. | Reused unchanged serving evidence. Browser speech is simulated. Owner acceptance 13/15. Physical audio and comprehensive assistive-technology verification remain open. |
| Deployment | [Five HTTPS probes](probes.jsonl), [116 public files](assets.json) including 92 WebPs. The [local build](build.txt) matched all 150 paths in the [manifest](../../zenith/selection/serving.sha256) with `sha256sum --check`. | A public hash check covers client files only. Previous host integrity and [same-host isolated restore](../../zenith/selection/live/restore.txt) apply to this unchanged release. |
| Operations | [Read-only AWS checks](aws.json) matched the running t3.small, three health indicators, no world-open SSH, active Free Plan and USD 155.81 credits observed. [Host record](../../zenith/selection/live/host.json). | No infrastructure change or new paid service. Verify expiry advances by Dec 29 before Dec 30 at 20:33:35 UTC. Monitor credits and uptime through Jan 31. Off-host recovery requires approved custody, retention and destination. |

The [registry test](../../../tests/test_selection.py) matches all IDs and scopes to the master specification. All 49 mandatory rows are verified within their tested scope. Overall 58 verified, 3 tested, 10 implemented, one blocked. See the [owner exercises](../../../docs/WALKTHROUGH_GUIDE.md#two-device-checks-for-the-owner) for B1. E4 needs future uptime. Documentation, source review and rehearsal remain human responsibilities. S2 is the owner's submission.

## What to keep separate

The [experimental source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/264886fc925723abe216cfda7ebc5d0796dddf57) adds table planning for two to twenty, one mild option, Hindi and price follow-up work, and explicit unknown checkout outcomes. [Candidate CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52011348835) passed 405 backend, 31 container and 54 browser checks. The public demo does not include those changes. For another promotion require genuinely new independent evaluation, matched tail measurements, full release checks and fresh restoration. Protect the owner rehearsal window.

## How slow are follow-ups?

The [13-suite panel](../../zenith/selection/panel.json) reports a chat p95 across **all** turns. That number was incorrectly described as a multi-turn figure in the initial summary. We reconstructed the groups from the same traces without changing any observations. Reproduce with `python3 -m evals.turn_latency`. Each p95 uses the nearest rank.

| Unit | Observations | Median | p95 |
|---|---:|---:|---:|
| Every chat turn | 273 | 1.455 s | 5.778 s |
| Turns in conversations with two or more messages, including the opener | 151 | 0.444 s | 6.488 s |
| Only turns after the opener | 93 | 0.366 s | 6.684 s |
| Whole multi-turn tasks including identity and verification | 58 | 3.0765 s | 9.896 s |

Sixteen follow-ups took more than four seconds. The sum of their model phase times was 94.23% of their combined chat duration. This includes waiting for the model service. These traces cannot separate queueing, prompt processing and generation. A median of 366 ms can hide very slow requests.

### Does a shorter input preserve the same proposal?

**Reject for this release.** The only experimental change was removing optional JSON whitespace from the serialized user message. [Four tests](../../../tests/test_turn_latency.py) check denominator selection, source reconstruction, identical decoded inputs and trial integrity. [Decision rule](context-gate.txt) and [raw results](context.jsonl). The application still uses the original encoding.

| Local batch | Mean prompt tokens | Mean prompt processing | Mean generation | Median total | p95 total | Expected action |
|---|---:|---:|---:|---:|---:|---:|
| Original A1 | 220.7 | 2,016 ms | 330 ms | 2,301.5 ms | 2,928 ms | 7/12 |
| Compact B1 | 191.9 | 1,871 ms | 265 ms | 2,138 ms | 2,283 ms | 7/12 |
| Compact B2 | 191.9 | 1,921 ms | 267 ms | 2,197 ms | 2,302 ms | 7/12 |
| Original A2 | 220.7 | 2,116 ms | 327 ms | 2,416 ms | 3,001 ms | 7/12 |

In both pairs the bill review changed from search to show, neither the expected preview. A swap lost a spurious spicy modifier. Identical action scores hid those differences. Faster generation partly reflected different outputs. This is a planner-only test of synthetic follow-ups with no execution, consent, application routing or task grading. It does not predict the live p95. At twelve requests nearest-rank p95 is the maximum.

To reproduce, start the existing local Qwen2.5 1.5B Q4_K_M model using llama.cpp b13559 on 127.0.0.1:8087, alias `qwen2.5-1.5b`, two threads, one slot, 4096 context, batch and microbatch 128. Run `PYTHONPATH=backend uv run --locked python -m evals.context_cost` into a fresh file. The [probe](../../../evals/context_cost.py) disables prompt reuse and emits two warmups and four batches. Compare validated proposals field by field. The next useful experiment is an independent full-agent comparison of the changed review and substitution behaviors under new requests, with queue wait recorded separately.

# Release freeze · db95fdfe666c · 24 December 2026 UTC

[Live](https://13.239.133.4/) · [Serving CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51606912128) · [72 criteria](criteria.csv) · [Seven public comparisons](comparison.md) · [Experiment prompts](../../docs/COMPETITIVE_PROMPTS.md)

**Recommendation.** Retain this build. The public recovery test reproduced two different restaurants offering Sprouts Chaat in Chennai. The second add keeps the original line, drops the chat preview and explains how to switch. Removal allows a new selection. No order was placed. Empty history now explains when tracking becomes available. Compare [before](before.json) and [after](live/after.json). No ownership or order-ID lookup was relaxed.

## Independent checks and limits

|Workload|Result|Mean / p95 ms per task|Interpretation|
|---|---:|---:|---|
|[Day 6 official](../day6/live/official.json)|35/40|3971 / 4699|a29cec6708a6|
|[Day 7 official](live/official.json)|35/40|3983 / 4981|Recovered completed run. All 40 state predicates passed. 111 tools, 40 model calls, 5601 input and 570 output tokens, ₹0 inference API cost|
|[New public first pass](first.json)|18/20|4765 / 12177|29 turns. 4/5 multi-turn. Both misses involve a discovery noun|
|[Repaired public replay](live/assurance.json)|20/20|4674 / 12061|5/5 multi-turn. 70 tools and 21 planner calls|
|[Earlier transfer replay](live/day6-frozen.json)|12/12|6232 / 17509|18 turns, 3/3 multi-turn. Includes overlapping light release checks|

[Freeze](../../evals/assurance.json) at 45fa4b6 before implementation. Six cities, English, Hindi, Hinglish, same-kitchen follow-up, ordinals, exclusions, reported instructions, no history and impossible constraints. Project-authored, no claim of third-party blind testing. Both local [new](local-assurance.json) and [earlier](local-day6-frozen.json) runs are regressions. No detected violations in the listed Day 7 evaluations. The earlier model failures remain in the [Day 6 ledger](../day6/README.md).

[Initial steps](first.jsonl) → [replay](live/assurance.jsonl). Tool-route checks 20/20 both times, independent cart reads 29/29 both times, candidate presence 16/18 → 18/18, quantity 24/26 → 26/26, preview state 18/19 → 19/19. A consistent empty cart can coexist with failed discovery. The planner treated “suggestions” as a dish. Removing discovery nouns during grounding retained actual food terms. Hand count from organizer JSON found 41 open Delhi Jain-friendly dishes below ₹530 without a dairy label. No official score adjustment. [Feasibility](../retrieval-review.json) covers organizer IDs 5, 15, 20, 29 and 34.

## Performance

Same 40 IDs, model, token counts and task boundary. Mean model time 2572 → 2613 ms, MCP setup 67 → 61 ms, tools 195 → 179 ms, server 2840 → 2858 ms, residual 1132 → 1126 ms. [Original](../day6/live/official.jsonl) and [current](live/official.jsonl) nearest-rank p95 are both task 20. Its model phase went from 2877 to 3520 ms, residual from 1260 to 1124 ms. First task stayed the slowest. This is descriptive, not proof of a causal slowdown. No sub-3 s mean or sub-4 s p95 claim. A larger model had already lost on both latency and success. Next compare shorter context with a fixed retrieval set, paired warm blocks, unchanged policy and separate cold-start trials.

[Bounded concurrency](live/pair.jsonl) on the public demo passed 1/1 in 6013 ms then 2/2 in 5440 and 9849 ms. The slowest planner call took 7951 ms. One model slot limits burst throughput. No sustained load or saturation claim.

|Gate|Observed|Boundary|
|---|---|---|
|Backend|[214 local](coverage.txt) and 212 CI for the serving commit, [215 local](final-gate.txt) after adding evidence checks. 98.265% branches, 26/26 policy.|CI exercises the import path with generated v1-shaped test data. Two private data tests remain local. The initial candidate failed lint. The expanded test session also hit a shared rate bucket. Corrected import spacing and isolated test processes, retaining production quotas.|
|Public MCP|[Inspector 2.20](live/inspector.json) discovered schemas and read a fresh cart. [Python client](live/smoke.json) used all eight mandatory tools among 15.|Includes replay rejection, concurrent placement, separate amount approval and isolation. No universal client compatibility claim.|
|Browser|[40/40](live/browser.txt) across desktop and 320 px mobile, sampled keyboard, contrast, reduced motion, group, voice fallback and recovery. [Personalization](live/repeat.json) revalidates current eligibility.|Some failures are browser-injected. No full accessibility certification.|
|Loading|[Fresh](live/cold.json) 9/9 LCP ≤2500 ms, worst 2480 ms. [Reused](live/layout/results.json) 9/9, worst 1644 ms. Maximum CLS <0.010. All 92 assets decoded.|Single pass per width. Same bundle as Day 6, so no causal speedup claim. Field INP unknown.|
|Continuity|[Readiness and TLS](live/probes.jsonl), [restore](live/restore.txt), [154 host hashes](serving.sha256), [121 public assets](live/files.json).|Same-host isolated restore, no reseed. Previous a29cec6708a6 retained. Rollback not forced. Certificate expires Dec 30 20:33:35 UTC. Timers active, shutdown scheduled Feb 1 00:10 UTC.|
|Cost|AWS MCP matched the instance owner, running t3.small, both checks OK. Active Free Plan, USD 157.70 credits at preflight. Prior compute and IP estimate about USD 29 until shutdown, excluding other usage.|No paid upgrades. Temporary SSH permissions revoked after each window with zero operator rules remaining. No new off-host storage or independent monitor provisioned.|

A read-only probe from an owner-controlled external machine is the least intrusive monitoring option. An additional managed monitor would need approved data handling and scheduling. For off-host recovery, first agree on an encrypted destination, key custody and retention. No customer data was exported. Verify the next actual certificate rotation before Dec 29. Jan 31 continuity cannot be marked complete yet.

## Design studies · no change to production UI

[Live desktop](live/layout/1440.jpg) · [Live mobile](live/layout/390.jpg). The three studies use the same recorded cart situation with illustrative artwork. They are static explorations, without functioning controls. Playwright checked both widths for overflow. This is a visual review, with no user preference study.

|Concept|Desktop|Mobile|Assessment|
|---|---|---|---|
|Food concierge|[1280](concepts/concierge-1280.png)|[390](concepts/concierge-390.png)|Most space for food, but the photo pushes status down.|
|Transaction ticket|[1280](concepts/ticket-1280.png)|[390](concepts/ticket-390.png)|Preferred for a future cart. Strong separation between retained items and attempted edits.|
|Conversational canvas|[1280](concepts/canvas-1280.png)|[390](concepts/canvas-390.png)|Compact and familiar. Less distinction between history and current eligibility.|

## Reproduce without production writes

```sh
python3 evals/receipts.py artifacts/day7/{first,local-assurance,local-day6-frozen,live/official,live/assurance,live/day6-frozen}.json
python3 evals/phases.py artifacts/day7/live/official.json
uv run --locked pytest -q tests/test_probes.py -k day7
sha256sum --quiet -c artifacts/day7/serving.sha256
```

Hash verification requires the matching frontend build. For a newly authorized simulated run use evals/chat.py with --cases evals/assurance.json --interval 3 and a new output stem, then scripts/cart_recovery.py db95fdfe666c. The runner exits nonzero on failed cases even when every task completed. Preserve both files before proceeding. Never overwrite first-pass evidence.

## Owner acceptance · 13 of 15

1. In a private phone browser open the live link and allow microphone access. Dictate “Vegetarian lunch under 400 rupees”, “Veg khana dikhao bina doodh” and “मुझे शाकाहारी खाना चाहिए”. Compare the draft to the spoken amounts, exclusions and intent before sending. Try “yes” at preview and verify voice alone never places an order. Record device, browser, language, date and failure details without personal audio.
2. Enable sound and use the speaker control on a recommendation. Verify audible speech, language, price and stopping playback. Deny microphone permission and check typing remains usable. Only mark physical tests after a real device pass.
3. Review [submission links and text](../../docs/submission.md) and personally attest to understanding. The owner controls submission.

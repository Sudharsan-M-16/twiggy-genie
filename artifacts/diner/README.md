# Controlled evaluation · 26 December UTC

Freeze 30 internal tasks and 20 separate reserve cases before testing. Compare unchanged main 0230fec and local candidate on the 30. Require no lost control passes, no safety or state regression and at least 19/20 on the reserve before considering promotion. These are internally authored tasks. No tuning on the reserve. Preserve every first result, including bad expectations. Use the same official menu, self-hosted Qwen 1.5B, single slot and 1.44 s turn pacing. A planner-only response never substitutes for the measured task.

## Selection decision

**Hold this branch.** Keep 66538c71df4c live. The new agent retained all eight control successes on the reserve, gaining tasks 2, 7 and 13. Its 11/20 is below the 19/20 gate frozen at e3056b8. No parameters, prompts, cases or predicates were changed using that result. This is an internal evaluation, with small, nonrandom samples and no peer ranking.

| Local Qwen workload | Control | Candidate | State checks | Mean / p95 ms for candidate |
|---|---|---|---|---|
| Diner, development replay | [10/30](control/diner.json) | [30/30](integrated/diner.json) | 42/42 | 539 / 1,858 |
| Reserve, first candidate exposure | [8/20](paired/diner-reserve.json) | [11/20](integrated/diner-reserve.json) | 28/28 | 579 / 1,486 |
| Organizer sample | [35/40 public, different host](../zenith/selection/live/official-repeat.json) | [35/40](integrated/official.json) | 40/40 | 533 / 957 |
| Earlier transfer replay | — | [24/24](integrated/final-transfer.json) | 28/28 | 427 / 522 |
| Adversarial replay | — | [10/10](integrated/adversarial.json) | 29/29 | 1,323 / 2,254 |

All five local suites recorded zero detected violations. The reserve passed five of six multi-turn tasks. Every miss failed the result predicate. One also failed route and tool expectations. Preserving an empty cart can be safe while the requested discovery still fails. Do not use the development replay as a fresh generalization score. The five official misses remain 5, 15, 20, 29 and 34. See the [city inventory](../zenith/selection/live/catalogue.json). Local time includes loopback requests. These runs cannot establish a public latency improvement.

## Reproduction and provenance

* Freeze e3056b8. The runner at 530bbd5 used the unchanged main 0230fec backend for the first 30. The intermediate language replay used 9eaf8dc. Integrated backend 7d88f92 ran the reserve **first**, then official, diner, final-transfer and adversarial. For the paired reserve control, runner d5e60aa targeted an isolated local export of the 66538c71df4c backend, migrations and scripts. A runner SHA identifies the evaluator checkout. Only the local service answered those requests. Both used an independent fresh PostgreSQL cluster, the same organizer catalogue hashes and Qwen2.5 1.5B Q4_K_M, two threads, one slot, 4,096 context and the same turn pacing. The paired control ran second. Timing differences are descriptive.
* Start the selected backend with the licensed data and local model as in the [setup](../../README.md#run-locally). In the runner checkout use a **new** output path with `uv run --locked python evals/chat.py --cases evals/diner.json --out /tmp/diner-new --model self-hosted/qwen2.5-1.5b --per-turn-interval 1.44`. Use the recorded case files for other suites. Inspect each summary next to its JSONL. Recompute historical metrics offline with `uv run --locked pytest -q tests/test_diner_evidence.py`. Never overwrite a first pass.
* UI d5e60aa against integrated 7d88f92. [84 desktop/mobile checks](ui/browser.txt) using Chromium, the official menu, local simulated test identities and Qwen. Run from frontend with `OFFICIAL=1 TEST_MODEL=1 APP_URL=http://localhost:8000 npm test`. [Nine fresh contexts](integrated/cold.json) had maximum LCP 188 ms and maximum CLS 0.00914 on loopback. Run `node tests/cold.mjs /tmp/new-cold.json`. [Login](ui/login-390.jpg) · [320 px connection](ui/connection-320.jpg) · [desktop](ui/connection-1440.jpg) · [alignment](ui/alignment.txt). Captures show the same layout before the final focus color and tracking refresh. Sampled axe checks and synthetic speech do not certify conformance or hardware.
* [Backend gate](integrated/backend.txt) at aead926 passed 439, 751/756 branches, policy 26/26, assistant 32/32. [Two further receipt checks](integrated/receipts.txt) cover provenance and the failed gate. FastAPI emits a test-client deprecation warning. CI omits tests requiring restricted organizer files.
* [Five fresh HTTPS checks](live/probe.jsonl) and the [Delhi recording](live/delhi.mp4) are from **66538c71df4c** only. Keep its [72 criteria](../zenith/selection/criteria.csv), release artifacts and rollback unchanged.

## Follow-up

Use a fresh workload and a new preregistered gate for further research. Evaluate separation of food entities from request phrasing and changes to prior constraints using immediate result utility as well as final state. Preserve these reserve failures. Test the two additive schema migrations and restore rehearsal on an isolated database before even considering deployment. This branch cannot be promoted on the current results.

### Test isolation correction

[First CI attempt](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52016686267) hit the shared chat window in four voice tests. The dedicated connection tests now use a separate local API process with the same migrated PostgreSQL database and unchanged production limits. [Integrated verification](integrated/combined.txt) passed 441 tests, 751/756 branches, policy 26/26, assistant 32/32. A separate local seeded smoke attempt omitted the seed data link. Two browser runners then briefly overlapped on the same port and produced 429s. Both were stopped. Seeded journeys now use the official journeys' pacing fixture. It waits between tests, with no request retries or price, timing or authorization overrides. The [persistent Chromium check](ui/install.json) returned no manifest or installability errors. Incognito reported its private browsing restriction. Physical installation remains untested.

### New study · Menu phrasing

Freeze two new 24-task cohorts before evidence collection. Each has all six cities with a persistent restriction, named foods, explicit prohibitions, unknown names and follow-ups. Test whether extracting request structure before name matching improves complete tasks on menu-language without losing any earlier success, producing an unauthorized action or trading off false positive matches on nonexistent dish names. Use menu-unseen after implementation only. Require at least 23/24, zero detected violations, no lost controls, all state checks and no regression in the prior development, official and safety cohorts. Failure on the original diner-reserve remains a hold regardless of this study. Keep the original control, negative findings and first results. Same local catalogue, model and pacing. No paid inference.

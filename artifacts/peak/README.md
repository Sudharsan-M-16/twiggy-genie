# Twiggy Genie · phone and assistant study

**Keep [fabf1850ced1](../diner/release/README.md) live.** The integration branch gained 27 of 48 conversations without losing a previously successful task. Both initial suites missed their individual 23/24 thresholds. A later transfer cleared its own bar. That does not erase either miss. This is a local candidate, with no public OAuth or vendor purchase claim.

[All 72 serving criteria](../diner/release/criteria.csv) · [14 competitive gaps](../../docs/competition-review.md) · [Locked protocol](protocol.md) · [Recomputed results](summary.json) · [Branch CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions?query=branch%3Apeak%2Fintegration)

## What changes for a diner

| Judging build | Candidate | Candidate with a basket |
|---|---|---|
| ![Old phone home with two rows of prompts](../diner/release/live/concierge/welcome-390.jpg) | ![Phone home with illustrated shortcuts and visible dish names](gallery/welcome-390.jpg) | ![An extra portion would exceed the cap, while a second dish needs another kitchen](gallery/cart-shortcut.png) |

At 390 × 844 the first photos start about 103 CSS pixels earlier, near y=664 instead of 767. Two dish names now fit without scrolling. The [browser test](../../frontend/tests/mobile.spec.ts) asserts a first photo before y=680 on the phone widths sampled and checks 44 × 44 targets in the header, composer, prompt row, menu actions, category row and add controls. Review replaces a conflicting add and opens the basket without a write. A ₹341 portion against ₹159 remaining shows a ₹182 shortfall. The server still validates the next edit. This is an observed layout change. We have no human preference study.

| Local journey | Phone | Desktop |
|---|---|---|
| Welcome and full menu | [Welcome](gallery/welcome-390.jpg) · [Menu](gallery/discover-390.jpg) | [Welcome](gallery/welcome-1440.jpg) · [Menu](gallery/discover-1440.jpg) |
| Authentication | [390](gallery/auth-390.jpg) | [1440](gallery/auth-1440.jpg) |
| Listening, simulated | [390](gallery/voice-simulated-390.jpg) | [1440](gallery/voice-simulated-1440.jpg) |
| Conversation | [390](gallery/conversation-390.jpg) | [1440](gallery/conversation-1440.jpg) |
| Compare and plan | [390](gallery/compare-390.jpg) | [1440](gallery/compare-1440.jpg) |
| Ticket and checkout | [390](gallery/checkout-390.jpg) | [1440](gallery/checkout-1440.jpg) |
| Simulated tracking | [390](gallery/tracking-390.jpg) | [1440](gallery/tracking-1440.jpg) |

The 16 captures use the local build at b760d28. The extra cart image is from the earlier d737504 phone study, before the ETA label repair. Comparison can include a mild option and uses current eligible menu data. See [exhaustive small-table tests](../../frontend/tests/pairing.spec.ts). Results change neither the cart nor displayed ordinals. A shared meal comparison does not establish safety for every possible guest profile.

## What changed in language handling

A modal or introductory verb became part of the dish name in “chance salad”, “we re considering noodles” and “be noodles”. [Source span selection](language/README.md) improved the old opening-turn diagnostic from 21 to 24 of 24, preserving extracted limits. The model proposes an action. The parser keeps source terms in order, retains repeated words and evaluates exclusions across the full request. It does not silently relax unknown dishes. We kept the original Qwen runtime and existing deterministic purchase boundaries.

| Internal evaluation | Control | First exposure | Later development run |
|---|---:|---:|---:|
| Challenge | [10/24](serving/peak-challenge.json) | [22/24](integrated/peak-challenge.json) | [24/24](development/peak-challenge.json) |
| Reserve | [5/24](serving/peak-reserve.json) | [20/24](integrated/peak-reserve.json) | [24/24](development/peak-reserve.json) |
| Related transfer | No control | [23/24](development/peak-follow.json) | [24/24](verification/peak-follow.json) |
| Earlier qualifiers | [5/24](../diner/qualifiers/README.md) | [21/24](../diner/qualifiers/README.md) | [24/24](development/spoken-qualifiers.json) |

The first pair was frozen at d6f721b. Both sides ran locally, against the same catalogue with separate PostgreSQL data. The **serving** directory is the local copy of fabf1850ced1. The evaluator on both arms and the candidate runtime were 5ab0f5b. The runner field identifies the evaluator. Eight multi-turn cases per suite, all six cities, 70/70 authenticated state comparisons per arm. No lost successes or detected forbidden steps. One fixed-order run per arm. No independently recruited users or external blind assessment.

After those observations, 7ff17b6 froze a related transfer before bbcab29 adjusted Hindi inflections, scope for indirect questions and veto handling. The [transfer](development/peak-follow.jsonl) reached 23/24, with 8/8 extended tasks and 35/35 state checks. One request beginning “Mujhe batao” leaked framing into the dosa lookup. 4eb27df recognizes the embedded question. An observed 23/24 is 95.8% on this set only. A single different answer moves it by 4.2 points.

| Verification of 4eb27df locally | Result | Scope |
|---|---:|---|
| [Official](gates/official.json) | 35/40, 40/40 state, zero detected violations | [Same five misses](../diner/release/live/catalogue.json) on the unchanged catalogue. [Separate recovery](gates/recovery.json) 5/5. |
| [Retrieval](gates/retrieval.json) | 180 checks | Precision and all-pages recall 100%, recall@40 81.90% at the measured ceiling, 75 negative checks correct. |
| [Related transfer](verification/peak-follow.json), [spoken-style text](verification/market-voice.json), [table](verification/market-table.json), [adversarial](verification/adversarial.json), [earlier transfer](verification/final-transfer.json) | 106/106 replay, 171/171 state | 24 + 24 + 24 + 10 + 24 tasks. Zero detected violations. No physical speech test. |
| [External SDK](gates/smoke.json) | 15 tools on loopback | Missing credentials, foreign origin, allergen, budget, two simultaneous placements, stale consent, high-value approval and cancellation. [Delegated OAuth scope](delegation/README.md). |

[Audit code](../../evals/peak_summary.py) checks the runner, catalogue, model, target, pacing and completeness before [recomputing trace predicates](../../evals/receipts.py). [Negative controls](../../tests/test_peak_evidence.py) change individual protocol fields and inject a forbidden placement. Recorded tool names cannot prove that no unrecorded effect happened. The evaluator reads state and checks catalogue attributes online. The offline check cannot recreate missing observations.

## Performance and release gates

* Public measurements belong to the [judging build](../diner/release/paths.json). Repeat mean 3.043 s and p95 4.388 s still miss 3 s and 4 s. About 1.119 s per task was outside server processing, including evaluation setup and state reads. The [273-turn sample](../diner/release/turns.json) recorded 5.094 s turn p95 and 6.858 s for follow-ups. Retain the original workload labels when discussing other subsets.
* The local first pair used 46 model calls instead of 51 over 70 turns. Challenge full-turn p95 fell from 1,755 to 1,053 ms, reserve rose from 918 to 1,485 ms. No consistent tail improvement. [Local official](gates/official.json) mean 563.375 ms and p95 965 ms cannot predict public latency. Tool progress streams, final text follows tool validation.
* [Early](cold.json) and [final](browser/cold.json) separate Chromium contexts each passed 9/9 on loopback, 320–1920 px. Final LCP 76–148 ms, worst CLS 0.00230 rounded up. Longest sampled interaction 32 ms. This is a small local lab sample, with no field INP or public candidate claim.
* [Seeded](browser/seeded.txt) 74/74 and [licensed menu with local Qwen](browser/browser.txt) 98/98 share journeys. The latter covers 49 tests at each of 1440 and 320 px plus in-test resizes. Keyboard, focus return, sampled axe checks, reflow, reduced motion, error recovery and consent were exercised. Initial simulated speech failures exposed conflicting browser aliases. A subsequent 73/74 run caught the ETA label mismatch. The final build uses the visible “30 min” inside the accessible name. Blank or overlong transcripts preserve the draft. No physical audio, screen-reader certification, hosted OAuth or OS install claim.
* [Engineering gate](engineering.txt) and [migration rehearsal](../../tests/test_candidate_migrations.py) use synthetic data for restoration. Both archived applications read the upgraded copy. A destructive schema downgrade lost all three new histories on a disposable restore. See the [runbook](../../docs/OPERATIONS.md). Public DB schema remains ab130c93cb00.
* [Five public probes](production-check.jsonl) matched the IP, model, release and unsigned MCP rejection. Observed TLS expiry December 30 at 20:33:35 UTC. Recheck actual rotation by December 29. Preserve the single host and 66538c71df4c rollback. No approved off-host destination or independent alert channel. [Latest production recovery](../diner/release/live/restore.txt) was same-host. The 72 public statuses remain 58 verified including 49 mandatory, 3 tested, 10 implemented and 1 blocked. [Owner exercises](../../docs/WALKTHROUGH_GUIDE.md) remain pending.

## Reproduction

Use the locked environment and the [local setup](../../README.md#run-locally). The inference study used an i7-13620H, llama.cpp b13559, Qwen 2.5 1.5B SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`, CPU, two threads, one slot, context 4096, cache RAM 32, batch and microbatch 128, no repack. Follow [the protocol](protocol.md) for the paired study with licensed v1 data. Never overwrite first-pass files.

```sh
uv run --locked python -m evals.peak_summary | diff - artifacts/peak/summary.json
CHECK_PREVIOUS_RELEASE=1 make verify
cd frontend
npm ci
npm run build
node notices.mjs | diff - public/third-party-notices.txt
# With a disposable local service running on localhost port 8000
npm test
# In a separate session with the licensed menu and real local model
OFFICIAL=1 TEST_MODEL=1 npm test
node tests/cold.mjs /tmp/twiggy-cold.json
node tests/concierge.mjs /tmp/twiggy-new-gallery
```

# Project Zenith • 26 December 2026 UTC

[Open the concierge](https://13.239.133.4/) · [72 requirements](criteria.csv) · [Experiment register](protocol.md) · [Walkthrough](../../docs/WALKTHROUGH_GUIDE.md) · [Operations](../../docs/OPERATIONS.md)

## First Zenith promotion

This ledger binds the application at **dbaa5a4da2bf** to [its manifest](serving.sha256), [build gate](candidate/gate.txt) and [public receipts](live/). The prior application was [759e74333eea](../ascension/qualifiers/README.md). Use the [checkpoint](../../CHECKPOINT.md) for any subsequent release. Repository evidence commits advance separately. Only the owner submits.

### What changed for diners

* **Two at one table.** A diner choosing two portions can compare a mixed pair against two servings of the same dish. The comparison uses the lower spending limit after the current basket and considers up to 780 pairs among 40 already retrieved dishes. It checks the kitchen, line quantities and base names. It minimizes combined price, slower ETA or hotter spice level. It never reorders cards, reserves stock or places an order. Suggestions can include two desserts. This is decision support within the displayed results, with no claim of a balanced meal or individual taste prediction.
* **A change of mind.** A range like “two or three” now needs clarification. A known single-line review can take an explicit portion edit. A price-only correction can reuse the discovery state. Same-restaurant searches use that kitchen's menu. Excluding paneer conservatively excludes dairy. This can hide otherwise suitable meals. The agent stops when an authoritative cart snapshot is incomplete.
* **A shorter proposal.** The self-hosted planner can select one of four read-only labels on simple first turns. The model never supplies approval authority. Context, time windows, known allergy declarations and edit language keep the longer typed plan. See [architecture](../../ARCHITECTURE.md) for conditions and exceptions.

| Evidence | Before | Zenith | Target and interpretation |
| --- | --- | --- | --- |
| Organizer tasks | 35/40 | [35/40](live/official.json) with 40 completions, 40 state checks, 40 model calls, 2.775 tools/task, no detected violations | Same maximum observed under these filters. [5, 15, 20, 29, 34](live/catalogue.json) have zero city matches before price. Case 5 also expects a high-value challenge under a ₹400 limit. Preserve the original denominator. |
| Retrieval | 100% precision, 81.90% recall@40 | [180 filters](live/retrieval.json), 105 positive, 75 negative. 100% precision, 81.8988% capped recall, 100% all-pages recall, 75/75 no-match | Meets the measured ceiling from summing min(40, eligible) over the matrix. No unknown or unsafe hits. This cannot establish unrestricted natural-language relevance. |
| Fresh discovery and transactions | [5/12](first.json) before repairs | [12/12](repaired.json) replay and [12/12](holdout.json) local first pass at 66ca0e8. [14/18](live/zenith-public.json) fresh public, 29/29 state checks | Internal samples only. The ≥95% fresh objective remains open. The first range case added one line and preview without an unambiguous quantity. The older violation count missed that forbidden write. |
| Prior multilingual and compositional tests | Four predecessor public suites 32/32 | [Local candidate](candidate/) 56/56. Public 55/56 over 102 turns with 102 matching cart snapshots and zero detected violations | [Zenith](live/zenith.json) 12/12, [holdout replay](live/zenith-holdout.json) 12/12, [last-mile](live/last-mile.json) 12/12, [qualifiers](live/qualifiers.json) 6/6, [table-check](live/table-check.json) 6/6, [framing](live/framing.json) 7/8. One utility regression. |
| MCP and transaction integrity | 8 mandatory, 15 discovered | [Independent Inspector 2.20.0](live/inspector.json) listed 15 and read an empty cart. [Streamable HTTP](live/smoke.json) exercised 8/8, including separate approval and one winner for concurrent placement | Passed tested protocol and consent boundaries. External clients still have to obtain human approval. No claim that an independent AI judge ran the suite. |
| Cart, group and history | Revision-bound edits | [Race](live/edit-race.json) persisted two units and refused the competing edit. [Cross-kitchen recovery](live/cart_recovery.json), [repeat](live/repeat_check.json), [mobile group roles](live/mobile.txt) and local isolation checks | Verified selected actions. No measured long-term preference utility or production group load. |
| Tracking | Historical five-stage test | [Full public run](live/lifecycle-full.jsonl) reached delivery over eight stream connections. Expired quote rejected, persisted timeline verified and delivered cancellation refused | First [bounded run](live/lifecycle.jsonl) ended before completion. Separate full run took about 15 minutes. Real wall clock, simulated delivery. |
| Security and faults | 26/26 critical branches | [Policy and behavior gate](candidate/gate.txt) 26/26. Public missing bearer, foreign origin, invalid amounts, wrong owner, stale preview, replay, closed restaurant and unsafe or unaffordable adds rejected | Scoped assurance only. [Threats and residual risks](../../SECURITY.md) include untrusted clients, rate limits and recovery. Two [rate-limited local attempts](candidate/limited/) retained. |
| Backend | 256 local, 254 CI, 98.62% | At cutover 284 local, [282 CI and 46 browser checks](candidate/ci.txt), 665/670 branches, 99.25%. [CI 51975337075](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51975337075) | ≥98% achieved. Five edges remain, including missing static output, an optional action label and defensive fallthroughs. No fake paths added to hit 100%. |
| Frontend and accessibility | 66 project checks after corrections | [Desktop](live/desktop.txt) 36/36 and [mobile](live/mobile.txt) 36/36. Each includes two pure pairing checks, so 68 browser executions. [Nine layouts](live/layout/results.json) at 320–1920 px, zero broken images | Keyboard, reduced motion, draft recovery, ticket, contrast and reflow sampled. [Nine comparison audits](live/decision-loaded/comparison.json) returned no tagged axe findings or POSTs. Screen-reader and actual-device acceptance remain open. |
| Decision quality | [Single-dish comparison](local/compare-before.png) | [Independent enumeration](live/decision-loaded/comparison.json) found qualifying mixed pairs in four of six demo cities. Bengaluru had 151 within ₹500 and minimum ₹248. Chennai and Hyderabad missed by ₹14 | All tested objectives agreed with enumeration. The first captures could show the fallback while downloading. Updated harness waits for each actual food layer to decode. 20–25 unique images across 28–32 cards per city, zero adjacent duplicates. |
| Distribution and continuity | 116 public paths | [Initial](live/files.json) and [repeat](live/files-recheck.json) 116/116 including 92 WebP files. [TLS](live/certificate.txt) IP SAN and [five probes](live/probes.jsonl) passed | Expiry Dec 30 at 20:33:35 UTC. Recheck by Dec 29. Actual Dec 24 issuance and a successful Dec 26 timer check do not guarantee future renewal. |
| Operations | One Sydney host | [Fresh isolated restore](live/restore.txt) checked 120 restaurants, 3,000 dishes and ab130c93cb00. [AWS](live/host.json) healthy, Free Plan active, USD 155.81 credits, 11 GiB disk available, scoped temporary ingress removed | ₹0 inference API. Existing compute, disk and IP draw credits. No new service. Prior estimate ~USD 29 compute plus IP to shutdown. Monitor actual spend. Same-disk recovery, no live failback or external alert destination. Stop Feb 1, 00:10 UTC. |
| Owner and rubric | 13/15, 58 verified | 49/49 mandatory in scoped checks. [72 rows](criteria.csv) include 58 verified, 3 tested, 10 implemented and 1 blocked | Physical microphone and speaker required for 15/15. Rehearse and submit personally. No hidden-test score or comparative rank implied. |

### Timing measurements

[Same supplied workload, public HTTPS](phases.txt), one pass per release with identity creation, real model, MCP and independent cart reads. Local timings are separate. Means use all tasks, p95 uses nearest rank.

| Milliseconds | 759e74333eea | dbaa5a4da2bf |
|---|---:|---:|
| Mean / median / p95 | 3689.75 / 3635.5 / 4410 | 2999.125 / 2517 / 4416 |
| Model planning | 2819.43 | 1627.45 |
| MCP setup / tool execution | 65.50 / 190.68 | 60.02 / 180.80 |
| Server / outside measured server window | 3081.80 / 607.95 | 1873.95 / 1125.17 |
| First task / planning within it | 12772 / 11473 | 6100 / 4675 |
| Median first observed tool event | 198.5 | 328 |

Mean fell 18.7%, only 0.875 ms inside target. P95 missed 4,000 ms by 416 ms. Preserve both cold outliers. Network, authentication and independent reads contribute to the outside window. They were not separately controlled. Production preflight exercised both grammars before switching, so the first task is not a controlled cold-start comparison. [One then two simultaneous requests](live/pair.jsonl) finished in 2860 then 2450 and 2143 ms. A single two-user burst does not establish sustained capacity. The 18 fresh public cases include multiple turns and averaged 4552 ms per task. The inference server still has one slot.

* The [proposal screen](routes.json) measured 11/16 full, 10/16 label-only and 13/16 with examples. Use the runner at c5c6004 to reproduce the historical full baseline. A [rejected implementation](rejected.json) completed 38/40 and passed 28. Keep the original 429s. Local official mean / p95 went from [902.85 / 1256](baseline.json) to [536.30 / 998](candidate/official.json). Warmth and background CPU may differ.
* Public fresh-context LCP ≤2500 ms on [9/9](live/cold.json) then [8/9](live/cold-repeated.json), versus 18/18 before. The second 1920 px H1 painted at 2592 ms. The bundle finished at 2476 ms and the token response at 1967 ms. [Isolated repeat](live/cold-isolated.json) 9/9 including 2036 ms at 1920. Max CLS 0.00914, maximum recorded interaction entry 48 ms. These Chromium lab samples do not establish field INP. Preserve static-only caching and test connection overhead before changing authentication.

### Remaining language failures and comparison

The [Pune prompt](live/framing-probe.jsonl) failed twice in isolation. Dropping “late” or using a direct suggestion succeeded. The profile and cap allowed 365 rows. [Local proposal controls](meal-timing.json) showed time words can affect a read-only decision. They do not reveal the model's private reasoning. In the [public first pass](live/zenith-public.jsonl), changing a cap, a polite noun phrase beside a quoted instruction and asking about the active kitchen lost useful results. [Catalogue counts](catalogue-scope.json) show 33 eligible rows for the refinement, 82 for the Jain request and zero Mumbai rows at a Desserts kitchen. The latter returned three alternatives. This is a cuisine-label finding. Keep that task failed.

Use [the pinned seven-project matrix](../ascension/comparison.md) and [source inventory](../ascension/peers.json). Different treatment of no-match, turn count and final state limits comparison. In a walkthrough, demonstrate a priority switch with no cart write, the two-client edit race and a failed utility predicate even when state passed. These are reproducible differences in evidence and interaction. No shared hidden workload, latency comparison with competitors or exclusivity claim.

### Browser gallery and reproduction

[Welcome](live/screens/welcome-1440.jpg) · [Discovery](live/screens/discover-390.jpg) · [Conversation](live/screens/conversation-1440.jpg) · [Voice simulator](live/screens/voice-simulated-390.jpg) · [Two at one table](live/decision-loaded/pair-390.jpg) · [Desktop pairing](live/decision-loaded/pair-1440.jpg) · [Checkout](live/screens/checkout-390.jpg) · [Tracking](live/screens/tracking-390.jpg) · [Authentication](live/screens/auth-1440.jpg) · [All captures](live/screens/)

Run from the repository root. Local receipt checks use committed aggregates. Running the catalogue checks needs the owner's authorized v1 files. For a fresh online check, use the [current operations guide](../../docs/OPERATIONS.md). The [release tests](../../tests/test_zenith_receipts.py) recompute totals, forbidden operations, release identity, catalogue metrics and the observed cold miss.

```sh
uv run --locked pytest -q tests/test_zenith_receipts.py
uv run --locked python evals/receipts.py artifacts/zenith/live/{official,zenith,zenith-holdout,framing,last-mile,qualifiers,table-check,zenith-public}.json
uv run --locked python evals/phases.py artifacts/{ascension/qualifiers,zenith}/live/official.json
uv run --locked python evals/zenith_catalogue.py
```

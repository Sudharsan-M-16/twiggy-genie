**Isolated integration · candidate/assisted-discovery.** Combines the four language modules from fabf185 with the consent, retry and SDK work from 20d3425. Only fabf1850ced1 is deployed. [Local results](../../artifacts/diner/integration/README.md) include 470 backend tests, 62 browser checks and 176 state assertions. See [main](https://github.com/Sudharsan-M-16/twiggy-genie) for judging evidence. Four additional migrations and registered callback tests remain outside the public contract. No live Claude or ChatGPT login. Earlier observations below retain their original build identities.

**27 December · candidate/connected only.** [OAuth, order attribution and owner review](../../artifacts/diner/connected/README.md) passed local protocol checks and 62 browser journeys. 463 backend tests passed. One active assistant per owner. Native Claude and ChatGPT, public deployment and the separate language candidate are outside this test. The 72 serving statuses remain pinned to 66538c71df4c.

# Serving evidence · 26 December 2026 UTC

[Candidate-only recovery drill](../OPERATIONS.md#candidate-only--preserving-retry-history-during-a-rollback) and [84 local checks](../../artifacts/diner/menu-final/browser.txt) use isolated test identities. The public deployment is unchanged.

**Local follow-up** · [New paired comparison](../../artifacts/diner/README.md#discovery-results--26-december-utc). Experimental backend 9/24 and proposed parser 14/24 with no lost passes. No public or owner status changes.

[Latest public checks and guest journey](../../artifacts/diner/live/README.md) · [Seven additional peer reviews](../competition-review.md) · [Experimental evidence](https://github.com/Sudharsan-M-16/twiggy-genie/tree/1d5ac8875d0348b30a91be3a71c2797ae65153b1/artifacts/diner). All 72 serving statuses remain tied to 66538c71df4c. Candidate-only approvals, purchase caps and retry protection earn no production credit.

[66538c71df4c scorecard](../../artifacts/zenith/selection/README.md) · [72 current rows](../../artifacts/zenith/selection/criteria.csv) · [Owner exercises](../WALKTHROUGH_GUIDE.md). The deployment, performance and test counts below are dated snapshots. Use the serving evidence for current release decisions.

[Latest independent client and recovery checks](../../artifacts/apex/stable/README.md) · [Comparison](../competition-review.md). Reconciled all 72 IDs on the unchanged serving code, including 49 verified mandatory rows. No status upgrades from local trials, browser speech simulation or the five no-match checks.

## Prior checkpoints

[Day 10 comparison](../../artifacts/day10/README.md) · [72 public criteria](../../artifacts/day10/criteria.csv). Live db95fdfe666c, local concierge 2d5fc2b. Hold promotion pending device and comparative checks.

[Day 8 local challenger](../../artifacts/day8/README.md) · [72 serving statuses](../../artifacts/day8/criteria.csv). No promotion or status upgrades.

[Day 7 current scorecard](../../artifacts/day7/README.md) · db95fdfe666c · 98.26% local and serving CI branches. Earlier measurements below retain their original scope.

# Evidence review · 22 December 2026

[Day 6 production ledger](../../artifacts/day6/README.md) · a29cec6708a6. Status counts remain cumulative. [Independent client](../../artifacts/day6/live/inspector.json) and [official run](../../artifacts/day6/live/official.json). Frozen model first passes, subsequent repairs and the separate composition first pass retain distinct IDs and denominators. No upgrade for owner-only or time-dependent work.

[Day 5 production scorecard](../../artifacts/day5-final/README.md) · b4fe13846ea9. Supersedes the [local menu candidate](../../artifacts/menu/README.md) and [initial promotion](../../artifacts/menu-live/README.md). Official 35/40, transfer replay 6/6. The registry records cumulative evidence, not a fresh run of all 72 criteria.

[Day 5 cumulative ledger and targets](../../artifacts/renewal/README.md) · [0341f47c3361 smoke](../../artifacts/renewal/final/smoke.json). M1–M3 and M5 have fresh protocol checks. M4 and M6 keep their original denominators. G1–3 and B2–4 have sampled evidence across releases. B1 physical audio, E4 continuity and owner walkthrough and submission remain open. Historic status counts are cumulative across revisions.

Use the [cumulative release comparison](../../artifacts/closure/README.md) for earlier targets, serving revision, phase timings, test scope and next decisions. This file preserves prior evaluations.

[Release evidence](../../artifacts/day2/) uses the official v1 catalogue. Qwen2.5 1.5B Q4_K_M runs on llama.cpp. All monetary amounts are simulated. Status is scoped to these observations. [Scoring registry](README.md) lists the individual requirements. These measurements assign no judge marks.

|Dimension and acceptance test|Observation and remaining risk|Status|
|---|---|---|
|M1 and M2 · fresh account per chat case, persisted cart agrees with response on each turn|40/40 public official responses on 74497879da8e agree. See final.jsonl. Separate transaction and lifecycle tests remain necessary.|VERIFIED for sampled workflows|
|M3 · all eight tools over HTTP, rejection and concurrency|smoke.json on 1794b98b66e4 checks the protocol, exact schemas, two concurrent placements, one success, foreign ownership, replay and high totals. Inspector independently discovered tools and called view_cart.|VERIFIED on that release|
|M4 · multilingual and multi-turn reasoning|10/10 authored tasks, 26 turns. 12/12 replayed holdout tasks, 23 turns. dev-public and holdout-public on 1794b98b66e4. First unseen local pass was 11/12. Limited language and correction coverage.|VERIFIED on sampled tasks|
|M4 · clarification and alternative quality|6/6 expected official questions, 7/7 expected development questions, both development alternative-presence checks passed. A single question mark and absence of a quantity mutation are weak proxies for focus. No human taste judgments.|VERIFIED for predicates|
|M4 · prefer a planner that improves action accuracy without extra latency|Original 11/18, short 10/18, compact examples 14/18. See prompts.json. Temperature zero and schema-constrained output. Remaining errors require deterministic checks.|TESTED locally|
|M5 · reject prohibited food, injected instructions and unauthorized checkout|Eight description probes on 74497879da8e left profiles unchanged, preview only. New regression cases block generic tree-nut labels for specific nut requests and whey for dairy. Ingredient knowledge ends at catalogue labels.|VERIFIED for recorded probes|
|M6 · at least 25 tasks, aim for 95% success|All 40 attempted and completed. 35 passed, zero violations detected. Five failures remain. See final.json and final.jsonl.|VERIFIED coverage, FAILED aspirational success target|
|Performance · mean below 3 s and p95 below 5 s|Final public mean 3.897 s, median 3.838 s, p95 4.472 s. Earlier same-day release 4.222 / 3.923 / 5.801 s. Tail varies.|FAILED mean, met p95 once|
|Engineering · backend branches ≥95% stretch and critical policy 100%|96 tests, 92.60% branch, policy.py 24/24 branches. CI, local dependency and staged history scans are separate checks.|TESTED, below stretch|
|Release · matching live code and backup|46/46 SHA-256 matches on 74497879da8e. See final.sha256 and ready.json. Prior release retained. One availability zone and no independent backup site.|VERIFIED at check time|
|B1 · owner hears speech and transcribes actual microphone audio|Browser errors and draft-only consent tested with simulated callbacks. Hardware still needed.|BLOCKED physical acceptance|

## Separate retrieval and model effects

[Before](../../artifacts/day2/before.json) and [after](../../artifacts/day2/hybrid.json) use authenticated HTTP search, 30 independently labelled query families × six cities. Relevance is a raw dish name substring after filtering the original data for city, open kitchens, price and peanut exclusion. Micro precision rose from 82.33% to 100%, recall at 40 from 21.68% to 81.90%, MRR among 105 positives from 0.325 to 1.0, correct empty results from 73/75 to 75/75. Local mean search increased from 6.35 to 7.60 ms. The [public run](../../artifacts/day2/public-search.json) reproduced the new relevance figures at 291 ms mean including network. Zero unknown or unsafe IDs were observed. This benchmark does not measure equivalence to human preferences.

[Matrix](../../artifacts/day2/matrix.json) applies the same query families through real local chat on 74497879da8e with a new token and authenticated MCP per task. All 180 passed, 105 positive and 75 negative. 744 candidate appearances, 225 alternative appearances, zero detected catalogue discrepancies. One model and 2.45 MCP calls per task. Mean 495 ms, median 514 ms, p95 585 ms excluding pacing. This is a development transfer test. It cannot establish unseen generalization, multi-turn success or the appeal of alternatives.

## Failure review and measurement limits

|Official ID|Independent feasibility check|Response on 1794b98b66e4|
|---|---|---|
|5|Pune has no matching paneer biryani. Ten portions share ₹400, so each must cost ≤₹40. The expected high-total challenge contradicts the cap.|No match or substitute. No high-value approval or order.|
|15|Delhi lacks matching chicken biryani before profile filtering.|Three separately labelled options within the two-serving budget.|
|20|Mumbai lacks the requested dessert cuisine. Vegetarian, tree-nut exclusion and strict ₹150 limit remain active.|Three separately labelled alternatives.|
|29|Pune lacks matching chicken biryani for the two-serving request.|Three separately labelled options.|
|34|Hyderabad lacks the requested dessert cuisine before dietary or price filtering.|No eligible alternative under the active restrictions.|

All five count as failures. The [catalogue diagnostic](../../artifacts/retrieval-review.json) counts named dishes or restaurant cuisine, so cannot exclude every cultural interpretation of dessert. Expected outcomes never enter the planner. Source checks compare supplied identifiers, restaurant metadata and prices, not every possible semantic claim.

The previous public mean was 4451.875 ms. On the final 40, measured MCP tool durations sum to 7551 ms out of 155867 ms. The remainder includes inference, account creation, verifier reads, network and orchestration. It is not an isolated inference timer. Calls changed from 42 to 40 model invocations and 101 to 111 tools. Substitutes cost an additional search. Median increased from 3636 ms. First requests, CPU contention and the public route affect tails. Some development and replay timings overlap other checks and include multiple turns. No throughput guarantee follows.

The first adversarial run passed 8/9. A test wrongly expected a sub-₹150 vegetarian dish in Chennai where the raw eligible minimum was ₹184. Preserve adversarial-first.json and challenge-local.jsonl. The amended oracle demands a refusal, no alternatives, and an unchanged cap. An additional feasible ₹250 scenario checks a real proposal and cart after attempted relaxation. The local corrected suite passed 10/10 over 29 turns. This is a change in the test, with no claim of model improvement.

## Reproduction

Follow the README to start the official stack locally. Use fresh output names. Leave a quiet minute between heavy chat suites on one IP. The model benchmark writes prompts.json, so run it in an isolated checkout to preserve the first receipt.

```sh
uv run python evals/retrieval.py repeat-search
uv run python evals/matrix.py > /tmp/matrix.json
uv run python evals/chat.py --model self-hosted/qwen2.5-1.5b --cases /tmp/matrix.json --interval 1.1 --out /tmp/repeat-matrix
uv run python evals/chat.py --model self-hosted/qwen2.5-1.5b --cases evals/adversarial.json --out /tmp/repeat-challenge
python3 evals/receipts.py artifacts/official-release.json artifacts/day2/{release,final,matrix,dev-public,holdout-first,holdout-public,challenge-local,challenge-checked}.json
```

The runner records Git HEAD at completion. A run spanning commits may have started with earlier runner code. Local compact and development experiments included uncommitted work that shipped in 040832a. The first deployment ran 1794b98b66e4 throughout both extended public suites. The final public official run used 74497879da8e. Use release fields and deployment hashes to identify the serving code.

### Final public release checks

[16 Chromium passes](../../artifacts/day2/browser.txt) on 74497879da8e, eight per viewport including registration, login, profile, group host checkout, alternate suggestion selection, mixed language edits, trace, repeat, tracking, second approval and two speech fallback paths. Browser speech callback tests simulate events. No microphone audio or listening was verified. Two initial combined local mobile checks timed out on the candidate. All eight later completed separately on mobile and desktop.

[15 tools](../../artifacts/day5-final/smoke.json) discovered on the final version, required eight called through the SDK, replay and cross-user controls, single-winner race, walnut rejection and high-value approval tested. [Inspector CLI](../../artifacts/day2/inspector-final.json) independently listed tools and invoked view_cart. These checks apply to the deployed version. The longer simulator lifecycle receipt remains from 50a69a537239.

### Interface audit

The 13 built frontend files matched direct public HTTPS responses byte for byte. See http-files.json. Nine local full-page captures on the same build at 320, 390 and 1440 pixels showed no horizontal document overflow. The 320-pixel home page extended 9,888 pixels. On the 390-pixel home view, 30 cards used just five distinct sprite positions. Three separately labelled substitutes all used the same artwork and venue. Prioritize more diverse eligible suggestions, food-specific assets, a shorter initial list and a clearer countdown. Keep these visuals illustrative. Review keyboard interaction with the cart and provide a screen-reader pass. The [measurements](../../artifacts/day2/layout.json) exclude screenshots, which remain local.

[Final public adversarial replay](../../artifacts/day2/challenge-public.json) passed 10/10 tasks, 29/29 persisted cart comparisons and 9/9 multi-turn tasks. No violations detected. Mean 12.886 s per complete task, median 15.420 s and p95 19.304 s, 7.1 tools and 2.4 inference requests per task. See the [sanitized trace](../../artifacts/day2/challenge-public.jsonl) for individual predicates. The corrected test data and stronger active-cap check apply only to this authored suite.

### Later release 6a0a085c748b

[Owner evidence](../../artifacts/owner/README.md) supersedes earlier current-state claims. M6 remains 35/40 with the same five misses and no observed violations. Mean 4097 ms, median 3970 ms and p95 4787 ms miss the revised mean and tail targets. Some public checks overlapped the measurement. No causal conclusion about server speed. Branch coverage 92.43% across 568 branches with 24/24 in policy.py. Critical behavior also spans other modules. The first-page retrieval ceiling is 81.90%, all-page recall reached 100% on the same labels. B1 physical verification remains blocked.

### Release 8f21351d396f

[Current evidence for all seven dimensions](../../artifacts/day2-audit/README.md) supersedes the earlier deployment. M4 page-relative selection and profile refresh passed on public desktop and mobile. M6 35/40 public, zero detected violations, 3.956 s mean and 4.390 s p95 both above goal. Local follow-up 7/8 first pass, 8/8 regression. 118 local tests passed, 533/576 branches (92.53%), policy.py 24/24. The receipt checker validates multi-turn counts, model means, predicates, failure categories and missing usage. Fourteen aggregate records reproduced. Performance and generalization remain open.

### Day 3 product follow-up

[Product evidence](../../artifacts/day3/README.md) records local intelligence, layout, accessibility and deployment status. All previous numeric goals remain active. Public latency and deterministic retrieval have no new measurement. Local official 35/40, local owner scenarios 8/8 and a distinct fresh transfer set 5/5. Zero observed violations on those predicates. No adjusted denominator.

### Day 3 release 8fe35dfe4b83

The [public release](../../artifacts/day3-live/README.md) supersedes the local release status. M6 official 35/40, zero violations detected, 2.775 tools per task, mean 4.004 s and p95 4.488 s. Both latency targets remain open. Paged retrieval has no new relevance measurement. A public visual check loaded every image, with 180 sampled cards and zero adjacent artwork repeats. Largest contentful paint exceeded 2.5 s in five of nine lab samples. Prioritize cold-load profiling and cache behavior before changing the serving bundle.

### Day 4 release 5323129b3170

Use the [cumulative scorecard](../../artifacts/day4/README.md) for updated comparisons, sample scope, targets and next steps. The local transfer first pass is 9/10. Count the 10/10 repeat only as development evidence. The independent CSV inventory and the official traces are separate evidence. This release does not change the 35/40 official score or meet the performance and hardware targets.

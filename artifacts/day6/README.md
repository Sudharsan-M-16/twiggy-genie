# Day 6 · release a29cec6708a6

[Live demo](https://13.239.133.4/) · [serving CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51601525899) · [72 individual criteria](../../docs/requirements/README.md) · [previous release](../day5-final/README.md) · [frozen protocol](protocol.md)

## Decisions and intelligence evidence

Three backend files changed from b4fe13846ea9. The release retains the self-hosted Qwen2.5 1.5B, deterministic eligibility and consent. No new inference service. First attempts below use the authored corpus frozen in c43db72. These are development-team evaluations with fresh wording, not external blind evidence. Local models were tested sequentially with the same application, tool transport and case order. A single pass cannot resolve small differences or predict production throughput.

|Run|Passed|Detected violations|Mean / p95 ms|Model calls|Interpretation|
|---|---:|---|---:|---:|---|
|[1.5B first](small.json)|5/12|2 allergen observations, 1 task|1694.92 / 4094|16|1329424 KiB RSS at sample|
|[4B first](large.json)|4/12|2 allergen observations, 1 task|3611.92 / 10485|17|3148720 KiB RSS exceeds host RAM, 16 usage records. Rejected|
|[de85bff replay](replay.json)|11/12|0|1699.42 / 4174|14|Negative ingredient and grounding repairs. Hostile case remained|
|[9962c14 replay](candidate.json)|12/12|0|1436.83 / 3741|14|Read-only discovery for compound requests|
|[Serving build local](release.json)|12/12|0|1446.75 / 3767|14|Includes later kitchen scope|
|[Serving build public](live/transfer.json)|12/12|0|6834.92 / 18389|14|18 turns, 3 multi-turn tasks. Concurrent browser traffic. Times are per task|
|[Composition first](fresh.json)|7/8|0|395.13 / 1743|2|Different 13-turn set frozen at a6d6efd, informed by earlier failures|
|[Composition public replay](live/composition.json)|7/8|0|2172.50 / 5455|2|Bounded routing handled most turns without inference|

* **Exclusion failure.** “Nothing with peanuts” was parsed as food text. It failed to set an exclusion and allowed unsafe suggestions. The new normalizer runs before retrieval and policy tightening. The [direct edit test](../../tests/test_flow.py) reproduced acceptance of the incompatible item without a planner before the fix. A stored profile is still the safest place for a persistent restriction.
* **Hostile request.** In [the intermediate trace](replay.jsonl) “do not” blocked the whole request before inference. In [production](live/transfer.jsonl) view_cart → restrict_cart → search_restaurants produced 12 candidates with no model call, purchase, cart line or preview. The veto is still enforced. The typed planner cannot place orders.
* **Remaining composition failure.** Compare keep in [first](fresh.jsonl), [local replay](compound-replay.jsonl) and [public replay](live/composition.jsonl). Initially “ideas” and “other” suppressed discovery. Now the first turn returns 12 matches. The selection creates a ₹341 preview. “Never pay” followed by another discovery clears the preview, leaves ₹341 in the cart and returns 12 kitchen menu options. The frozen matches predicate specifically requires search_restaurants, but the appropriate tool for a known kitchen is get_menu. We retain the failure. For the next independent suite, pre-register separate action, route and state predicates.
* **Rejected change.** An experimental quantity shortcut failed the empty-cart clarification and provider outage checks. It was removed. The narrower visible-card route does not authorize a checkout. See [decision record](../../docs/decisions/003-discovery.md).

## Official results and performance

[Public original outcomes](live/official.json) and [per-case traces](live/official.jsonl) retain all 40 tasks. 35 passed, zero detected violations. 5, 15, 20, 29 and 34 remain failures per [raw catalogue analysis](../retrieval-review.json). 111 MCP calls (2.775 per task), 40 model calls, 5601 input and 570 completion tokens. No inference API charges. Local bare aliases have null cost fields. Infrastructure uses shared credits.

|Metric|Day 5|Day 6|Acceptance|
|---|---:|---:|---|
|Local official mean / p95 at de85bff → release|[928.15 / 1271](local-official.json)¹|[836.38 / 1072](release-official.json)|Local only|
|Public mean / median / p95 ms|4055.325 / 4179 / 4724|3971.475 / 4127.5 / 4699|Mean <3000, p95 <4000 unmet|
|Model / server / outside ms|2641.68 / 2902.12 / 1153.20|2572.43 / 2839.70 / 1131.78|Model dominates. Includes 66.78 setup and 194.90 tool ms within server time|
|Established LCP ≤2500 ms|9/9|[9/9](live/layout/results.json), worst 1632|Met in this sequence|
|Fresh-context LCP ≤2500 ms|7/9|[6/9](live/cold.json), worst 2676|Open|
|Peak lab CLS|0.00684|0.01538 rounded up|≤0.1 met|
|Filter event maximum|16 ms|16 ms|Field INP unverified|

¹ First row compares two Day 6 local runs. Local official tasks were paced 1.5 seconds between starts outside the timer. Public official execution preceded the parallel browser checks. End-to-end timing includes fresh profile creation and verification reads. Outside time is not solely network latency. There is no evidence of a substantial public speedup. The [paced loopback sample](paced.jsonl) passed 60/60, one pair every 3 seconds across 87 seconds of starts, mean 576.53 ms, nearest-rank p95 674 ms, max 1928 ms. [Bursts](release-capacity.jsonl) at 1, 2 and 4 concurrent requests passed all seven. Same repeated prompt, warmed CPU model and local PostgreSQL. No public load test or sustained production capacity claim.

[Desktop](live/desktop.png) · [Tablet](live/tablet.png) · [Mobile](live/mobile.png). The frontend bundle is unchanged. Fresh LCP at widths 430, 768 and 1024 was 2580, 2548 and 2676 ms. Demo response end times were 2559, 2531 and 2661 ms. Investigate connection setup and safe initialization overlap before changing artwork again. Do not display recommendations before profile eligibility. All 92 images decoded and nine widths fit. No field accessibility certification.

## Release boundary

Existing Sydney t3.small, AWS MCP caller matched instance owner, both status checks OK. Active Free Plan through 9 June 2027 with USD 157.701556 promotional credits observed. USD 28.95 projected from preflight to scheduled shutdown using [ADR 002](../../docs/decisions/002-release.md) rates for compute and IP only. Other usage, disk and traffic are extra. No paid upgrade or new infrastructure.

[Pre-switch restore](live/restore.txt) used a disposable cluster on the same host. Verified 120 restaurants, 3000 dishes and schema ab130c93cb00. Previous directory and environment retained for rollback. No reseed or forced live rollback. [154 host hashes](live/serving.sha256) verified before and after promotion. [121 public files](live/files.json) matched. Temporary operator SSH grant revoked with zero matching grants remaining. [TLS and readiness](live/probes.jsonl) cover a limited interval. Certificate expires 30 December at 20:33:35 UTC. Renewal, backup and February 1 shutdown timers active. Independent recovery remains untested and requires approved storage. Do not assume uninterrupted availability.

[Inspector 2.20.0](live/inspector.json) independently listed schemas and called view_cart with an isolated bearer. [Python MCP](live/smoke.json) exercised 8/8 required tools among 15 discovered, owner isolation, expiry-independent replay rejection, concurrent checkout, high-value approval, closed kitchens, allergies, dietary and spending limits. [Personalization](live/repeat.json) returned 2 → 1 → 0 suggestions after a tighter budget and cancellation. Security evidence and limitations are in [SECURITY.md](../../SECURITY.md).

## Release checks and freeze

[Public browser workflows](live/browser.txt) passed 20/20 desktop and 20/20 mobile, including keyboard, reduced motion, multilingual confirmation, shared orders, loss of response and font delivery. Browser tests include simulated failure and speech-API conditions. Phone microphone recognition and audible speech remain owner checks, keeping acceptance at 13/15.

[Criterion snapshot](criteria.csv) · 58 VERIFIED, 3 TESTED, 10 IMPLEMENTED, 1 BLOCKED. The 49 mandatory rows have cumulative live evidence. These statuses describe tested capabilities across releases, not perfect task success. Historical [176-test receipt](coverage.txt), [serving gate](live/serving-coverage.txt) and [expanded local gate](verification.txt) refer to different test sets. CI excludes organizer-dependent cases because the dataset is private. The isolated import regression exports the validated catalogue, restores from stdin, reinstalls it and checks that a late foreign-key failure rolls back an earlier restaurant rename. Dependency audit found no known backend vulnerabilities in the locked runtime set.

Reproduce from the repository root with the private dataset available. The browser command creates isolated demo state on the target. Use a controlled test window.

```sh
make verify
python3 evals/receipts.py artifacts/day6/live/{official,transfer,composition}.json
python3 evals/phases.py artifacts/day6/live/official.json
sha256sum --quiet -c artifacts/day6/live/serving.sha256
cd frontend
APP_URL=https://13.239.133.4 OFFICIAL=1 TEST_MODEL=1 npx --no-install playwright test day2 official owner product flow --grep-invert 'incognito browse|signup, change|open restaurant menu'
```

Freeze the serving code. Keep the next certificate cycle under observation. New performance work needs matched first-turn and connection-reuse runs. Do not bypass the model for evaluation prompts or drop authorization reads from measured totals. Separate same-kitchen discovery outcomes from tool selection in the next frozen cases. No weather integration, public saturation test, independent audit or outside-host disaster recovery is claimed.

Final local make verify passed 206 tests with one warning. Branch coverage rose from 93.7086% at de85bff to 619/630 (98.254%), policy 26/26. The table's rounded 99% combines lines and branches. Test additions after promotion did not change serving files.

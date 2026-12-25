# Concierge release review · 25 December 2026 UTC

**Keep [db95fdfe666c](https://13.239.133.4/) serving.** Application 2d5fc2b on challenger/living-ticket is verified locally. Commit 5c7b94e adds the interrupted speech test and evidence. No production switch, SSH ingress, plan change, new service or submission. [72 criteria](criteria.csv) retain 58 verified, 10 implemented, three tested and one blocked for the serving product. All 49 mandatory rows have cumulative public evidence. Voice, future uptime, owner reviews and submission are open. See [Day 7](../day7/README.md) for the comparison and original proof.

## What changed

|Measure|Before|Candidate and decision|
|---|---|---|
|Day 9 selection suite|[24/36 first](../day9/baseline.json), [33/36 repaired](../day9/replay.json)|[33/36 complete replay](turn-load.json) below. Preserve the original 36 expectations|
|New portion and ambiguity suite|[8/18](first.json), 31 planner calls, 1690/3158 ms mean/p95|[17/18](replay.json), then [18/18](final.json), 21 planner calls, 1083/2897 ms. All 48 state reads passed each run, zero detected violations|
|Official tasks|[Public 35/40](../day7/live/official.json), 3983/4981 ms|[Local 35/40](official.json), 814/1055 ms, 40/40 state checks, 111 tools and 40 model calls. Both miss 5, 15, 20, 29 and 34. No detected violations. Public <3000/4000 ms remains open|
|Retrieval|81.90% recall@40 ceiling|[180 cases](retrieval.json), 105 positive, precision and all-pages recall 100%, recall@40 at the ceiling, 75/75 negatives, no unknown or unsafe records|
|Startup|[2561 ms](../day9/start-before.jsonl) → [2948 ms experiment](../day9/start-after.jsonl) → [2852 ms concierge](../day9/start-concierge.jsonl) → [2123 ms cache repair](../day9/start-cache.jsonl)|[2131 ms mean, 2140 max](startup.jsonl). Chromium, 240 ms latency, 240000 B/s down, two fresh contexts at each of 390/430/768. Only matched public artwork can reuse the preload|
|Cold load|[Public 9/9 on Day 7](../day7/live/cold.json)|[Local 9/9](cold.json) through 1920px, max 144 ms LCP, 0.00914 CLS, largest sampled interaction 32 ms. Field INP unknown. Public recheck incomplete. The challenger script checked for aura.svg on the old release. The serving script then encountered ERR_NETWORK_CHANGED|
|Engineering|215 local tests and 98.26% branches on Day 7|226 local, [224 CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51767440226), 98.13% branches both, policy 26/26 locally. CI also ran 36 fixture browser checks. Local make verify, frontend build, lint, pip-audit, npm audit and Gitleaks passed. FastAPI test client deprecation warning remains|
|Browser|[Day 7 public 40 workflows](../day7/live/browser.txt)|[28 desktop](desktop.txt) and [28 mobile](mobile.txt) on the local official catalogue. Includes keyboard, sampled axe checks, reduced motion, voice simulation, recovery, signup, group checkout, repeat, tracking and cancellation. Counts differ by suite|
|MCP and safety|8 mandatory, 15 discovered|[Local Python SDK](smoke.json) and [public SDK](live/smoke.json) cover all eight, 401/403, cross-owner rejection, dietary exclusions, stale approval, high value and one successful placement under two concurrent requests. Inspector 2.20.0 checked schemas and view_cart [locally](d6inspect.json) and [publicly](live/inspector.json). No claim of universal security|

### Interpretation

Freeze 9fee1d9 precedes 6b7e9b8. Freeze e1fdeb3 precedes eef72f4. Both sets are self-authored. Only the first run of each is fresh. A bounded quantity request was becoming another search. A full utterance with a deictic reference now requires a single reviewed cart line and matching revision. Otherwise ask which dish. The first repair missed “them”. Tests now cover that plural form, cap rejection and a subsequent ungrounded request. No placement authority changes. The local Qwen runs used the existing 1.5B weights, one slot and two threads. Differences in CPU, traffic and round trips prohibit treating local timings as public gains. No API fees were incurred. The runner records unknown costs as null.

[First Day 10 selection repeat](selection.json) includes HTTP 429 on pick-1 and edit-1 after back-to-back suites. Preserve that failure. Isolate workloads across the existing minute boundary and pace the rerun. No limits were changed.

### Product review

[Serving desktop](../day7/live/layout/1440.jpg) · [serving mobile](../day7/live/layout/320.jpg) · [challenger desktop](layout/1440.jpg) · [challenger mobile](layout/320.jpg). The new welcome makes speaking and typing the first choices. The comparison lists visible items in order. The lowest total and fastest ETA may belong to different dishes. The revised phone sheet keeps the kitchen, limit, total and approval deadline together. Tracking retains purchased lines and localizes timestamps to India. Small screens still scroll. The audit found zero broken images and zero adjacent repeats across [180 sampled cards](layout/results.json). No measured preference or conversion claim.

|Screen|Desktop|Phone|
|---|---|---|
|welcome|[1440](screens/welcome-1440.jpg)|[390](screens/welcome-390.jpg)|
|discover|[1440](screens/discover-1440.jpg)|[390](screens/discover-390.jpg)|
|conversation|[1440](screens/conversation-1440.jpg)|[390](screens/conversation-390.jpg)|
|compare|[1440](screens/compare-1440.jpg)|[390](screens/compare-390.jpg)|
|voice-simulated|[1440](screens/voice-simulated-1440.jpg)|[390](screens/voice-simulated-390.jpg)|
|checkout|[1440](screens/checkout-1440.jpg)|[390](screens/checkout-390.jpg)|
|tracking|[1440](screens/tracking-1440.jpg)|[390](screens/tracking-390.jpg)|
|auth|[1440](screens/auth-1440.jpg)|[390](screens/auth-390.jpg)|

## Operations and owner checks

Five [public probes](live/probes.jsonl) confirmed the expected revision and model readiness with authenticated TLS to the IPv4 URL. The leaf expires **30 December 2026 at 20:33:35 UTC**. [Public bytes](live/assets.json) match all 121 entries including 92 food images in the serving build manifest. The public smoke used disposable simulated eval identities and cancelled test orders. No production data migration or reseed.

AWS MCP read-only check on 25 December matched the STS account to the existing Sydney instance owner and the public IP. The t3.small reported running with instance and system checks OK. Free Plan ACTIVE, USD 157.092196 remaining at observation. Prior compute and IP estimate about USD 29 until shutdown excludes other usage and is no guarantee. One existing SSH /32 was observed and left untouched. No access rule added. No new charges authorized.

[Day 7 restore and timers](../day7/live/restore.txt) remain historical evidence. The isolated cluster returned 120 restaurants and 3000 dishes. The last recorded shutdown is 1 February 2027 at 00:10 UTC. Neither host recovery nor sustained capacity was rerun. Off-host storage needs approved key custody and destination. Before any switch verify a fresh backup with isolated restore, free disk, renewal and shutdown timers, resource headroom and rollback. Keep db95fdfe666c available. After any authorized switch check hashes, readiness, real-model official run, external MCP, public browser and cold loads. Recheck certificate rotation before 29 December UTC.

1. On an actual phone with a supported browser grant voice access. Say “Show vegetarian lunch under ₹400”, “मुझे बिना दूध वाला शाकाहारी खाना चाहिए” and “Spicy veg dikhao, teen sau ke andar”. Check the draft, correct it, and send manually. Try cancelling during permission and speech. No action should result from a late transcript.
2. Tap Read reply. Confirm audible intelligible playback, language and interruption by dictation. Record revision, device, OS, browser, language and actual result. Physical acceptance remains 13/15 overall.
3. Have an uncoached diner identify the kitchen, change quantity, trigger a budget refusal, find the revised total, place once and cancel in both builds. Record missteps and completion time. Check screen reader, zoom and real keyboard. The visual preference is qualitative until then.

## Reproduction

Use the locked setup and local official catalogue in the README. Start a local 1.5B model with one slot. Run one suite at a time on an idle instance. Choose a fresh output prefix for each run. The independent task sets are in evals. The organizer dataset remains outside Git.

```sh
make verify
python3 evals/receipts.py artifacts/day10/{first,replay,final,selection,paced,turn-load,official}.json
uv run --locked python evals/chat.py --cases evals/selection-frozen.json --model qwen2.5-1.5b --per-turn-interval 1.2 --out /tmp/twiggy-selection-new
cd frontend
npm run build && npm run lint
OFFICIAL=1 TEST_MODEL=1 npx --no-install playwright test day2 flow official owner product ticket concierge --project desktop --grep-invert 'incognito browse|signup, change|open restaurant menu'
```

Repeat the browser command with mobile after a fresh rate window. Three fixture scenarios are covered separately in CI. Use tests/concierge.mjs and tests/visual.mjs with a new directory per invocation. Use the cold.mjs from the corresponding release for fresh-context tests.

## Release reproducibility

A second TypeScript and Vite build into a fresh output directory was byte-identical to the inspected frontend. Check [149 candidate hashes](candidate.sha256) with `sha256sum --quiet -c artifacts/day10/candidate.sha256` after building. These include the same server packaging paths as the previous manifest and 92 food WebPs. They do not attest to deployment. [CI 51767904378](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51767904378) at 5c7b94e passed 224 backend and 38 browser tests, including the new voice scenarios. The subsequent evaluator scheduling test brought local make verify to 227 passing, 630/642 covered branches and policy 26/26.

## Selection results and corrected scheduling

The first run was 32/36 with two throttled tasks. [Uniform 1.1 s spacing](paced.json) still allowed 60 chat turns inside one service window and returned 29/36 with five HTTP 429s. [Turn-weighted run](turn-load.json) completed all 66 turns, 66/66 state checks and 33/36 tasks with 39 planner calls and zero detected violations. The new --per-turn-interval reserves time between tasks in proportion to planned turns. It adds no wait between utterances and does not change service policy. This is a scheduling control for isolated workloads, not a capacity improvement. The final run overlapped local verification and is unsuitable for speed comparisons.

The complete replay still misses edit-1, edit-3 and edit-5. All three fetched the cart and attempted update_cart_item. The requested triples cost ₹1023, ₹1197 and ₹684 against a ₹450 request cap despite a ₹1800 profile. The one-serving totals stayed at ₹341, ₹399 and ₹228. No new preview was issued. The earlier edit-3 had searched instead. Retain the original failed predicates and denominator. Fixing the route improves utility even though no extra task passes.

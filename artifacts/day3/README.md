# Day 3 product review · 23 December 2026

[Local candidate 8fe35df](https://github.com/Sudharsan-M-16/twiggy-genie/commit/8fe35df) · [Design system](../../docs/DESIGN.md) · [Public host](https://13.239.133.4) still on 8f21351d396f. AWS MCP rejected the read-only host check twice. No release switch, credential change or cloud resource change was attempted. Backup freshness, live credits, host file hashes and rollback readiness need rechecking before deploying. No paid inference or new infrastructure. Existing promotional-credit infrastructure cost was not remeasured.

**Deployment update.** The [subsequent release](../day3-live/README.md) supersedes the initial authorization blocker and old live revision above. This file retains the original local observations.

## Screenshots and measured changes

[Before desktop](before/b1440.jpg) · [After desktop](after/1440.jpg) · [Before mobile](before/b390.jpg) · [After mobile](after/390.jpg) · [320px](after/320.jpg) · [Desktop preview](after/desktop-preview.jpg) · [Mobile preview](after/mobile-preview.jpg). Baseline home viewport captures cover 320, 360, 390, 430, 768, 1024, 1280 and 1440px. Final full pages include 1920px. Captures use local Chromium and the official menu. The initial screenshots show similar vector bowls, small controls and excess space separating the food from the composer.

|Dimension|Baseline → local finding|Acceptance and next check|
|---|---|---|
|Visual design|Green banner and repeated bowls → warm paper, saffron question, photographed-style illustrations and consistent evergreen controls|Review full pages with owner. Visual preference remains subjective.|
|Brand|Leaf bowl header → matching favicon, fallback and color roles|Inspect on real phones and high-DPI displays.|
|Food imagery|13/30 distinct → 25/30 in Chennai. [92 original files](assets.json), 1,983,978 bytes total, 3,000 mapped rows, 0 decode failures|80–150 target met. Two compositions per family still repeat. Inspect garnishes independently of eligibility.|
|UX|Mobile cart could reopen on delayed decline → explicit close respected. Account toggle and focus return tested|Check refresh and multi-device handoff. Sessions still live in memory and require login again.|
|Accessibility|Mobile cart visible count missing from accessible name, Escape lost focus → label and focus fixes|Axe scans on menu, sign-in and preview plus keyboard tests. Full WCAG, screen-reader and physical device audits pending.|
|Mobile|Earlier four widths → [nine widths](after/results.json) without horizontal overflow, compact rows at 320 and 360|Verify zoom and real software keyboards.|
|Frontend functionality|Earlier browser receipts → [release CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51248225191) green, 12 synthetic browser cases, container smoke and 117 backend tests. [Local gate](backend.txt) 118 tests, 92.53% branches, policy 24/24|CI omits the private catalogue test in tests/test_catalogue.py. 98% overall remains aspirational. Repeat after deployment.|
|Recommendation diversity|First implementation [three adjacent artwork repeats](first/layout.json) → zero in 180 displayed cards. Six distinct families and 2–4 kitchens in each city's first six|Preserved eligible IDs and rank. This measures presentation. No new relevance labels. Repeat on other budgets and diets.|
|Conversational grounding|Prior local follow-up 7/8 first pass → different [fresh set](product.json) 5/5, including 3 multi-turn cases. Page two first and second references tested|Distinct suites cannot establish an improvement rate. Expand blinded testing.|
|Perceived responsiveness|First design pass maximum summed eligible layout shift 0.525 → 0.012 after reserving loading space. Local LCP 72–152 ms|Lab sample meets 0.1 and 2.5 s thresholds. INP and field performance unknown. Profile real traffic separately.|
|Consistency|Cards and cart used coarse family art → one local manifest and explicit illustrative labels|Cart thumbnail may differ in composition. Check future catalogue additions against fallback.|

The [local layout measurements](after/results.json) use one headless Chromium session on loopback, no CPU or network throttling, a 900px viewport height, successive loads sharing cache, and observations through network idle. Layout shift is summed over non-input entries during that short interval. The page never sends metrics externally. The first pass here means the first instrumented redesign, not the previous deployment.

## Owner acceptance on the local candidate

Use a fresh demo per case. [Exact input and predicates](../../evals/owner.json) and [real Qwen turn receipts](owner.jsonl) cover eight chat tasks. Default profile is Chennai, vegetarian, no allergens, ₹600 except where overridden. These run over authenticated API, real MCP and persisted state checks. Browser tests cover complementary UI paths. Visual passes below refer to concrete checks, not a subjective rating.

|#|Input and expected result|Observation|
|---|---|---|
|1|Register unique demo email with Practice lane, peanuts and ₹875, sign out and sign in|Pass, profile values persisted.|
|2|Find spicy vegetarian food under ₹250.|Pass, eligible matches at spice ≥3 below cap.|
|3|I am allergic to peanuts. Find me something for lunch.|Pass, exclusion recorded and matches checked.|
|4|Suggest Jain food under ₹300.|Pass, only explicitly compatible matches below cap.|
|5|Find paneer biryani in Pune.|Pass, no direct matches, alternatives and question, empty cart.|
|6|Find vegetarian food. Add the first one. Make it three. Replace it with something milder.|Pass with ₹1,800 profile. Quantity and milder swap predicates passed.|
|7|Add two distinct dishes in one kitchen, decline each preview, say “make it two”|Pass, focused clarification, no preview or order.|
|8|Preview my order. Then “yes, but change the quantity” followed by “yes”|Pass, stale preview cleared, no premature placement.|
|9|Mujhe 300 rupaye ke andar spicy veg khana chahiye.|Pass, vegetarian, spice and cap checks.|
|10|मुझे बिना दूध वाला शाकाहारी खाना चाहिए।|Pass, dairy excluded and vegetarian matches.|
|11|Physical microphone dictation|Blocked on real device. Browser draft and permission failure tests only.|
|12|Audible reply|Blocked on real device. Speech API fallback tested.|
|13|Desktop discovery, chat, cart and checkout|Pass for screenshots, preview and order workflow.|
|14|320, 390 and 430px discovery|Pass for no horizontal overflow and six cards per page.|
|15|Inspect 30 Chennai cards|Pass for labelled artwork and file availability, 25 distinct images. Individual visual relevance remains subject to human review.|

For 11 and 12 use a supported browser with sound enabled, on localhost or HTTPS after release. Record device, browser, release and date. Choose Dictate message, allow microphone access if comfortable with the browser's speech service, and say “Find spicy vegetarian food under 250 rupees”. Check the transcript, number and dietary words and that nothing was sent. Send manually. Press Read reply and verify audible words, intelligibility and agreement with the visible response. Deny permission separately and confirm typing remains usable. Do not record credentials or private audio.

## Reproduce and interpret

Local [official results](official.json) and [traces](official.jsonl) give 35/40 with zero detected violations, 2.775 MCP calls per task, 40 model calls, 5,321 prompt and 605 completion tokens. Local mean / median / p95 were 639 / 642 / 772 ms. The five failures 5, 15, 20, 29 and 34 remain counted as in the [catalogue review](../retrieval-review.json). The prior public mean 3.956 s and p95 4.390 s still exceed 3 and 4 seconds. Loopback timing cannot establish a public improvement. [Day 2 retrieval](../day2/pages.json) remains the source for 100% precision, 81.90% recall@40 and 100% paged recall. Independent replication pending. The [local MCP](smoke.json) and [old public MCP](public-baseline-smoke.json) checks each discovered 15 tools and exercised all eight mandatory calls.

[Owner](owner.json) 8/8 over 15 turns. [Fresh product inputs](../../evals/product.json) 5/5 over 10 turns on local Qwen with 5.6 tool calls per task and 8 total model calls. Self-hosted inference API cost ₹0. No GPU or account changes. First combined browser run had 21 passes and three failures. The mobile error page included HTTP rate-limit feedback. Isolated reruns retained the same assertions and production limits. Additional regressions covered the password toggle and page-two focus.

Use the root setup and official seed instructions with the local model configured. Run each suite in a separate request window. The official runner exits nonzero for failed tasks. Supply fresh output names.

```bash
make verify
make audit
python3 evals/receipts.py artifacts/day3/{official,owner,product}.json
uv run python scripts/smoke.py http://localhost:8000
uv run python evals/chat.py --cases evals/product.json --model self-hosted/qwen2.5-1.5b --out /tmp/product-replay
uv run python evals/chat.py --cases evals/owner.json --model self-hosted/qwen2.5-1.5b --out /tmp/owner-replay
uv run python evals/chat.py --cases "$(find data/official -name intents.json -print -quit)" --model self-hosted/qwen2.5-1.5b --out /tmp/official-replay
cd frontend
npm ci && npm run build && npm run lint && npm audit
node tests/coverage.mjs ../data/official
node tests/visual.mjs /tmp/new-layout
OFFICIAL=1 TEST_MODEL=1 npx playwright test product owner official day2 --project=desktop
# Allow the per-IP chat quota to reset before the second project.
OFFICIAL=1 TEST_MODEL=1 npx playwright test product owner official day2 --project=mobile
```

[Final browser logs](browser.txt) show 13/13 desktop and 13/13 mobile after isolating request windows, including the additional second-item regression. [Earlier combined run](first/browser.txt) retains the failures. Local npm audit and pip-audit returned no known vulnerabilities for the checked packages. Gitleaks scanned history and staged changes. These checks cannot establish absence of all defects.

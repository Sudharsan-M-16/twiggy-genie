# Twiggy Genie

[Day 6 production evidence](artifacts/day6/README.md) · [72 criteria](docs/requirements/README.md) · [Model comparison](artifacts/day6/protocol.md). The latest release fixes missed negative ingredient phrases, separates discovery from prohibited actions and keeps read-only follow-ups within the active kitchen. Use the profile for persistent safety restrictions. Natural-language interpretation can miss unfamiliar wording.

[Day 5 production report](artifacts/day5-final/README.md) · [Desktop](artifacts/day5-final/desktop.png) · [Tablet](artifacts/day5-final/tablet.png) · [Mobile](artifacts/day5-final/mobile.png) · [Design system](docs/DESIGN.md). Public release [a29cec6708a6](artifacts/day6/README.md) includes the illustrated menu, 92 food illustrations and multi-dish repeat suggestions.

[Open Twiggy Genie](https://13.239.133.4) in a private window. Choose a city to browse immediately or use Sign in → Create account with unique demo details. This is simulated ordering. There are no payments or real deliveries. Safety decisions reflect catalogue labels only.

The public Streamable HTTP endpoint is `https://13.239.133.4/mcp`. Use the curl example below with the public origin in place of localhost. Configure a client that accepts a bearer header. [MCP Inspector](artifacts/inspector.json) discovered 15 tools and read a fresh cart. The [public release check](artifacts/renewal/final/smoke.json) exercises all eight required calls, cart edits, approval above ₹2,000, concurrency and ownership. Example IDs below are for local fixtures. On the public server use R001 or the restaurant_id from search and a returned eligible dish_id.

React streams actual tool activity and order events. Try “find spicy vegetarian options under ₹300”, “add the first one”, then review the total before saying yes. My usual rechecks one recent dish. Group links let guests propose items for host review. For right now uses Indian time. Voice depends on browser support and permission. Acoustic testing and broader Hinglish testing remain open. No weather source is connected.

### Current release · [cumulative evidence and open gaps](artifacts/renewal/README.md)

Cart history identifies the dish and add quantity. A follow-up such as “also avoid milk” keeps earlier exclusions without treating “also” as a food name. A generic nut warning now conflicts with either peanut or tree nut restrictions. The eight new project-authored tasks passed 7/8 on first inference and 8/8 on local replay. Physical audio remains unverified.

### Previous cart removal repair 0fa7c39a3634

[Repair evidence](artifacts/cart-delete/README.md). Quantity-one trash now removes the item and invalidates its preview. Desktop and mobile verified against production. Previous Day 4 intelligence measurements below remain attached to their original release.

### Previous application 5323129b3170 · Day 4

[Cumulative scorecard](artifacts/day4/README.md) · [public MCP](artifacts/day4/final/smoke.json) · [restore drill](artifacts/day4/final/restore.txt) · [verified assets](artifacts/day4/final/public-files.json)

The public eight-case test improved from 3/8 to 8/8 after multilingual constraint and quantity fixes. A separate ten-case cross-city test passed 9/10 locally on its first run and 10/10 locally and [10/10 publicly](artifacts/day4/final/transfer.json) after fixing plural meal searches and explicit doubling. Replays are development results. The official run below preserves all five catalogue misses. Mean and p95 latency targets remain open.

### Previous application 8fe35dfe4b83 · 23 December 2026

[Owner replay](artifacts/day3-live/owner.json) 8/8 · [Product replay](artifacts/day3-live/product.json) 5/5 · [Public browser tests](artifacts/day3-live/browser.txt) 18/18. These are development regressions. Physical voice checks remain open.

[Serving manifest](artifacts/day3-live/serving.sha256) · [Restore check](artifacts/day3-live/restore.txt) · [Release checks](artifacts/day3-live/README.md). Compact mobile discovery, visible-page selection, keyboard checkout and password visibility use the same authenticated backend. The prior release 8f21351d396f remains the rollback target. [Desktop](artifacts/day3-live/layout/1440.jpg) · [Mobile](artifacts/day3-live/layout/390.jpg) · [MCP checks](artifacts/day3-live/smoke.json) · [Browser measurements](artifacts/day3-live/layout/results.json).

### Previous application 8f21351d396f · 22 December 2026

[Owner acceptance and reproduction](artifacts/owner/README.md) · [Public chat](artifacts/owner/live.json) · [Browser checks](artifacts/owner/browser-live.txt) · [MCP](artifacts/owner/smoke.json) · [Backend verification](artifacts/owner/verify-final.txt)

The eight owner chat scenarios improved from 5/8 to 8/8 locally and passed 8/8 publicly. The new local first-pass transfer suite passed 8/8. Discovery shows six choices at a time and prioritizes variety across kitchens. Portion variants can share artwork. Physical audio needs device testing. [Retrieval audit](artifacts/day2/pages.json) measured 100% precision and 81.90% recall at 40, the maximum on these labels. Across all fetched pages recall was 100%. The official rerun was slower than the previous one. Both the 3 s mean and 4 s p95 targets remain open.

### Previous application 74497879da8e · 22 December 2026

[Release checks](artifacts/day2/operations.md) · [Quality and limitations](docs/requirements/quality-day2.md) · [Verification](artifacts/day2/verify.txt) · [Browser workflows](artifacts/day2/browser.txt) · [Authenticated MCP](artifacts/day2/smoke-final.json) · [Inspector CLI](artifacts/day2/inspector-final.json) · [Injected descriptions](artifacts/day2/injections.json)

Search now ranks multilingual name tokens and spelling variants. A bounded planner proposes one operation. Alternatives require selection and are evaluated separately from exact matches. The same code checks stricter allergy exclusions at checkout. A request for no walnuts blocks generic tree-nut labels.

Across 180 development searches on six cities, precision improved from 82.33% to 100% and recall at 40 from 21.68% to 81.90%. The [local real-model transfer suite](artifacts/day2/matrix.json) passed 180/180 using the same 30 search families. These cases cover discovery and abstention. They do not count as unseen order tasks. Ten authored conversations improved from [5/10](artifacts/day2/dev-before.json) to [10/10](artifacts/day2/dev-after.json). The separate [first holdout](artifacts/day2/holdout-first.json) scored 11/12. After correcting the polite request filter, [12/12 replays](artifacts/day2/holdout-public.json) and [10/10 authored tasks](artifacts/day2/dev-public.json) passed publicly on 1794b98b66e4. See the quality review for denominators, latency, scope and replay instructions.

The [public adversarial replay](artifacts/day2/challenge-public.json) passed 10/10 tasks on 74497879da8e with no detected violations across 29 turns. An earlier local challenge run scored 8/9 with an incorrect affordability expectation. Both versions are retained and explained in the quality review.

### Earlier release 50a69a537239

[CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50763401045) · [Live browser checks](artifacts/browser-50a69a.txt) · [Flagged menus](artifacts/release-injections.json) · [Backup drill](deploy/ops/README.md) · [Deployment, credits and release hashes](artifacts/host-check.md). The public repository was created at 05:22:36 UTC on 21 December 2026. The EC2 app serves the built frontend, PostgreSQL data and loopback model. Run the model and browser suites separately on this CPU-limited host.

The [real-time monitor](artifacts/lifecycle.jsonl) saw four stages across six SSE connections and rejected an expired preview. It terminated before delivery. A [host simulator read](artifacts/lifecycle-recovery.json) on that one test order recorded all five events. A [second independent monitor](artifacts/lifecycle-retry.jsonl) on release 50a69a537239 saw all five stages over eight authenticated streams, verified the timeline and confirmed that cancellation after delivery was refused. Repeat with `uv run python scripts/lifecycle.py https://13.239.133.4` and allow 16 minutes. The [repository guide](docs/WALKTHROUGH_GUIDE.md) explains why a preview cannot confer human consent on its own.

### Organizer v1 and measured results

Acquire the extracted v1 files from the organizer and place the folder anywhere under ignored data/official. No ZIP is needed. Redistribution rights are unconfirmed. [Checksums](artifacts/catalogue.json) cover six files. The loader verifies both CSV mirrors, preserves IDs and imports 120 restaurants and 3,000 dishes across six cities. Nine restaurants are closed. The availability flag governs checkout. We preserve 430 zero spice values despite the documented 1–5 range. Descriptions stay out of planner context.

```sh
(cd frontend && npm ci && npm run build)
PYTHONPATH=backend uv run python -m twiggy.official
# To enable chat, also set GENIE_MODEL and GENIE_MODEL_URL for a running
# local JSON-schema-capable server, for example qwen2.5-1.5b and http://127.0.0.1:8088/v1
CATALOGUE=official make dev
# From another terminal with organizer files, reproduce the public evaluation
uv run python evals/chat.py --base https://13.239.133.4 --cases "$(find data/official -name intents.json -print -quit)" --model self-hosted/qwen2.5-1.5b --out artifacts/repeat
uv run python scripts/smoke.py https://13.239.133.4
(cd frontend && npx playwright install chromium && APP_URL=https://13.239.133.4 OFFICIAL=1 TEST_MODEL=1 npx playwright test -g 'host reviews|official menu|signup|mixed language|keyboard fallback|high total|alternatives are|voice failures')
```

|One pass over 40 supplied development intents|Passed|Mean tools|Model calls|Mean / median / p95 ms|
|---|---:|---:|---:|---:|
|[Original local](artifacts/official-baseline.json) including erroneous search requirement on clarification|18/40|2.575|41|701 / 638 / 1029|
|[Corrected local baseline](artifacts/official-corrected.json) before agent changes|23/40|2.575|41|686 / 647 / 1079|
|[Local after retrieval fixes](artifacts/official-local.json)|35/40|2.575|42|739 / 650 / 1061|
|[Public HTTPS](artifacts/official-public.json) at 5a5f7d8763e5|35/40|2.525|42|4585 / 3607 / 6499|
|[Previous public rerun](artifacts/official-release.json) at 50a69a537239, with source checks|35/40|2.525|42|4452 / 3636 / 5252|
|[Day 2 public](artifacts/day2/release.json) at 1794b98b66e4|35/40|2.775|40|4222 / 3923 / 5801|
|[Earlier public](artifacts/day2/final.json) at 74497879da8e|35/40|2.775|40|3897 / 3838 / 4472|
|[Earlier public](artifacts/owner/official.json) at 6a0a085c748b|35/40|2.775|40|4097 / 3970 / 4787|
|[Day 2 final](artifacts/day2-audit/final.json) at 8f21351d396f|35/40|2.775|40|3956 / 3946 / 4390|
|[Day 3 public](artifacts/day3-live/official.json) at 8fe35dfe4b83|35/40|2.775|40|4004 / 3940 / 4488|
|[Day 4 initial](artifacts/day4/public-official.json) at f786d9c332dd|35/40|2.775|40|4119 / 4056 / 5280|
|[Day 4 public](artifacts/day4/final/official.json) at 5323129b3170|35/40|2.775|40|4072 / 4020 / 4549|
|[Previous public](artifacts/closure/official.json) at 2f3cda1b0035|35/40|2.775|40|4028 / 4042.5 / 4724|
|[Previous public](artifacts/renewal/final-official.json) at 0341f47c3361|35/40|2.775|40|3980.325 / 4142.5 / 4629|
|[Illustrated menu](artifacts/menu-live/official.json) at 081f20fac383|35/40|2.775|40|4132.7 / 4199.5 / 6202|
|[Day 5 public](artifacts/day5-final/official.json) at b4fe13846ea9|35/40|2.775|40|4055.325 / 4179 / 4724|
|[Day 6 public](artifacts/day6/live/official.json) at a29cec6708a6|35/40|2.775|40|3971.475 / 4127.5 / 4699|

[Day 2 follow-up](artifacts/day2-audit/README.md) covers visible-page references, profile refresh, local prompt comparisons and remaining latency gaps.

Public coverage 40/40, 40 completed, 35 passed (87.5%), five failed, no timeouts. [Latest per-case traces](artifacts/day6/live/official.jsonl) contain zero violations detected by the implemented checks. The CLI exits nonzero on failed tasks. Each timed task includes new identity, original chat turn, SSE, cart and order reads. Only MCP calls started by Genie count toward the average. Missing profile budgets default to ₹500. We check offered dishes or safe refusal, clarification, cart agreement and no premature placement. A recommendation awaiting a selection can pass without a checkout. The latest evaluator independently checks returned IDs, names, cuisine, city, availability, prep, rating, price, classification, spice and allergen labels against original JSON. These single-turn checks cannot establish every nuance of relevance, injection resistance or subsequent consent. Separate transaction and browser tests cover placement.

Failures 5, 15, 20, 29 and 34 remain counted. A raw catalogue cross-check found no matching open paneer biryani for 5, chicken biryani for 15 and 29, or qualifying dessert kitchen for 20 and 34 under those city and profile filters. Case 5 also supplies a ₹400 cap while expecting a high-value challenge. The app kept the cap. The same five IDs failed on all recorded public official passes. [Independent city and menu counts](artifacts/retrieval-review.json) can be reproduced with `uv run python evals/diagnose.py artifacts/official-public.json`. We did not change the oracle to count these as successes.

Self-hosted Qwen2.5 1.5B on the Sydney demo host used 5,601 prompt and 570 completion tokens in the final 40-task pass. Inference API cost ₹0 total and per case. EC2, storage and IPv4 consume promotional credits separately. The single host and credit balance limit availability. [Walkthrough guide](docs/WALKTHROUGH_GUIDE.md) · [Architecture](ARCHITECTURE.md) · [AI usage](AI_USAGE.md).


## Try it on Linux x86-64

Install uv, Python 3.12 and Node for Pyright. Run as an ordinary user. From the repository root run

```sh
make verify
make dev
```

The development launcher manages PostgreSQL in ignored .pg-local, migrates, upserts the demo and serves at http://localhost:8000. Keep it running. In a second terminal

```sh
curl -sS http://localhost:8000/api/eval/token -H 'Content-Type: application/json' \
  -d '{"diet":"veg","allergens":["peanuts"],"city":"Chennai","budget":500}'
uv run python scripts/discover.py
make evaluate
```

Each valid token request creates a separate account. Put the returned token in your client's private authorization settings as `Authorization: Bearer <token>` on http://localhost:8000/mcp using Streamable HTTP. Do not commit or share tokens. The discovery script gets its own token and uses the official Python client. For all eight calls run `uv run pytest tests/test_flow.py::test_mcp -q` on a disposable cluster. Clients need support for custom bearer headers. See [actual discovered input and output schemas](artifacts/tools.json).

For a reusable test login, POST /api/signup with your own email, password of 12–128 characters and nested profile containing the four fields above plus address. POST /api/login with email and password. Both return a 24-hour bearer. Use GET or PUT /api/profile with the bearer and a full profile for edits. No shared test credentials. Supported diets are veg, jain, eggetarian and nonveg. Demo cities are Chennai, Bengaluru and Mumbai with aliases Madras, Bangalore and Bombay. The official catalogue adds Hyderabad, Pune and Delhi. All use fixed city origins.

For an existing empty PostgreSQL database export the settings in [.env.example](.env.example) through your environment. Run `uv sync --locked`, `export PYTHONPATH=backend`, `uv run alembic upgrade head`, `uv run python -m twiggy.seed`, then `uv run uvicorn twiggy.app:app --no-access-log`. Seed accepts a canonical JSON file or a directory with restaurants.csv and dishes.csv matching [demo fields](data/synthetic/demo.json), including JSON-encoded allergen lists. Import is an upsert for demo only. Removed IDs are not retired. Never use this adapter on official data until mapped and licensed.

## Tool sequence

The same operations are available as POST /api/tools/{name} with bearer and JSON object body. HTTP authentication failures use 401. Tool refusals expose ok=false and error, with isError on MCP. Inspect the result before continuing.

| Tool | Example arguments |
|---|---|
| search_restaurants | `{"veg":true,"max_price":300,"max_eta_minutes":30,"min_rating":4,"cuisine":"South Indian","spice_level":4}` |
| get_menu | `{"restaurant_id":"r1"}` |
| add_to_cart | `{"dish_id":"r1-1","quantity":2,"max_price":300,"max_eta_minutes":30}` |
| view_cart | `{}` |
| preview_order | `{}` |
| place_order | `{"confirmation_id":"<from preview after consent>"}` |
| track_order, cancel_order | `{"order_id":"<from placement>"}` |

Discovery filters apply to single dishes. Pass active exclusions, diet, max_spice, ETA and max_price again on add to bind them through checkout. The lower of the cart cap and default budget wins. Inputs use inclusive rupees, results integer paise, no taxes or fees. Spice 0–5, rating 0–5, ETA in minutes, offset 0, limit 12 by default. Sort by rating descending then ETA, price and ID. Edit with update_cart_item, remove_from_cart, replace_cart_item or clear_cart. One restaurant per cart. Emptying resets extra limits. Show the exact preview to the user before placing. Above ₹2,000 obtain distinct additional consent and call approve_high_value with confirmation_id and total_paise before placement. IDs expire after five minutes. [Trust and limitations](SECURITY.md).

## Evidence from 21 December 2026 UTC

[Local verification](artifacts/verify.txt) covers PostgreSQL migrations, repeat seed, real HTTP SDK calls, safety and races. Run `make secrets` with Gitleaks and `make audit` for the locked runtime dependency audit. GitHub Actions runs make verify.

| Synthetic development suite | Passed / attempted | Violating observations / affected tasks | Mean calls | Mean / p50 / p95 ms |
|---|---:|---:|---:|---:|
| [First pass](artifacts/baseline.json) | 30/31 | 2 / 1 | 3.419 | 80.69 / 55.79 / 127.80 |
| [After alias fix](artifacts/synthetic.json) | 31/31 | 0 / 0 | 3.419 | 79.95 / 56.20 / 121.91 |

Run `uv run python evals/synthetic.py --base http://127.0.0.1:8000 --out artifacts/latest` against the demo only. [Runner](evals/synthetic.py) and [sanitized traces](artifacts/synthetic.jsonl). One run per case. Both completed 31, no timeouts. Elapsed monotonic time includes token issuance, SDK initialization, all calls and teardown per case. Calls include rejected tools and exclude handshake. Checks compare expected add outcome and cart, then preview, placement, tracking and replay for allowed cases. Violations count observed failed safety checks, so an unsafe add and subsequent unsafe read count twice. Coverage is limited to those predicates. No LLM calls, ₹0 provider spend. See the separate organizer results above.

[Architecture](ARCHITECTURE.md) · [Decisions](docs/decisions/001-foundation.md) · [Registry](docs/requirements/README.md) · [Walkthrough](docs/walkthrough/README.md) · [AI usage](AI_USAGE.md) · [Checkpoint](CHECKPOINT.md)

[Container CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50735065466) built the non-root image, migrated PostgreSQL 16, seeded, checked readiness and matched the real MCP schema before and after an app restart. [Container receipt](artifacts/container.txt) shows 31/31 synthetic tasks after restart. This runs on a disposable loopback network. The public host uses systemd and nginx.

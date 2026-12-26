<div align="center">

# Twiggy Genie

**Personal AI food concierge** · [Measured results](artifacts/zenith/selection/README.md) · [Voice](artifacts/zenith/selection/live/concierge/voice-simulated-390.jpg) · [Checkout](artifacts/zenith/selection/live/concierge/checkout-390.jpg) · [Tracking](artifacts/zenith/selection/live/concierge/tracking-390.jpg)

Two people, one kitchen, ₹500. Compare the cheapest, quickest and mildest combinations you can order together.

**Tell Genie what you can eat. See what fits. You decide whether to order.**

[Open the live concierge](https://13.239.133.4/) · [Connect an assistant](#connect-an-assistant) · [Architecture](ARCHITECTURE.md) · [Release evidence](artifacts/zenith/selection/README.md)

</div>

![Public Twiggy Genie concierge with voice input, composer and Chennai suggestions](artifacts/zenith/selection/live/concierge/welcome-1440.jpg)

> Find something spicy and vegetarian under ₹300, no peanuts. Can it arrive in 30 minutes?

Try that in a private window after choosing a city. Ask **“Add the second one”**, then **“Make it two.”** Check the restaurant, allergens, ETA and total before confirming. Each cart belongs to one restaurant. To switch kitchens, remove the existing items first.

**Simulation only.** No money moves and no food is dispatched. Eligibility uses catalogue labels. Record persistent exclusions in your profile. Free-form requests can be misunderstood.

### Try Two at one table

Pick **Bengaluru**, open **Compare**, then choose **two portions**. Choose **Lowest total**, **Soonest** or **Mildest**. The suggestion pairs two different dishes from one kitchen. The table below it prices two servings of each visible dish. You can compare both without changing the cart, the spoken order of the cards or a pending approval.

[Phone](artifacts/zenith/selection/live/decision/pair-390.jpg) · [Desktop](artifacts/zenith/selection/live/decision/pair-1440.jpg) · [When the budget falls short](artifacts/zenith/selection/live/decision/pair-360.jpg) · [72 criteria](artifacts/zenith/selection/criteria.csv)

## Two ways to order, one set of rules

| In the browser | In an MCP client |
| --- | --- |
| Ask by text or voice, compare portions and follow live tool activity. | Connect over Streamable HTTP with a per-user bearer token. |
| Review the exact total, confirm separately and follow delivery progress. | Discover 15 typed tools, including the eight required commerce operations. |
| [Phone preview](artifacts/zenith/selection/live/concierge/welcome-390.jpg) · [Tablet preview](artifacts/zenith/selection/live/visual/768.jpg) | [Inspector receipt](artifacts/zenith/selection/live/inspector.json) · [HTTP checks](artifacts/zenith/selection/live/smoke.json) |

Genie uses a self-hosted Qwen planner. The React app and external assistants reach the same FastAPI commerce code over MCP. PostgreSQL binds a short-lived preview to its owner and cart. Placement rechecks eligibility and consumes the preview atomically. Orders above ₹2,000 require another approval. External clients are responsible for obtaining human consent.

## Release at a glance

**66538c71df4c** · [Cross-kitchen recovery](artifacts/zenith/selection/live/cart_recovery.json) · [Seven public implementations](artifacts/ascension/comparison.md)

| Question | Measured answer |
| --- | --- |
| What's on the menu? | [120 restaurants, 3,000 dishes, six cities](artifacts/catalogue.json) with 92 illustrative food assets. |
| How well does Genie handle organizer tasks? | [35 of 40 passed](artifacts/zenith/selection/live/official.json), zero detected violations. [Five catalogue misses](artifacts/zenith/selection/live/catalogue.json) remain in the denominator. |
| How does it handle unfamiliar requests? | The same [24 frozen cases](evals/final-transfer.json) scored [13/24 on the previous runtime](artifacts/zenith/qStable/final-transfer.json) and [21/24 on the selected runtime](artifacts/zenith/qFinal/final-transfer.json). All 28 state checks passed in both. [Public replay](artifacts/zenith/selection/live/final-transfer.json) scored 22/24. [13 replay suites](artifacts/zenith/selection/panel.json) scored 177/180 with 273/273 state checks. All were internally authored. [First failures and replays](artifacts/zenith/selection/README.md). |
| How fast is the public service? | [40 organizer tasks](artifacts/zenith/selection/live/official.json) averaged 2.472 s with p95 of 3.819 s. [Repeat](artifacts/zenith/selection/live/official-repeat.json) averaged 2.401 s with p95 of 3.582 s. [Phase comparison](artifacts/zenith/selection/phases.txt) separates server work from client and transport time. Fresh LCP ≤2.5 s on [9/9](artifacts/zenith/selection/live/cold.json) and [9/9 again](artifacts/zenith/selection/live/cold-repeated.json). |
| What has been exercised? | [375 local checks](artifacts/zenith/selection/final-gate.txt) with 99.43% branch coverage, [serving CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51998825540), [public MCP checks](artifacts/zenith/selection/live/smoke.json), [180 retrieval filters](artifacts/zenith/selection/live/retrieval.json). Physical voice checks and sustained availability remain open. |

[All 72 criteria](docs/requirements/README.md) · [Security and limitations](SECURITY.md) · [AI usage](AI_USAGE.md) · [Walkthrough](docs/WALKTHROUGH_GUIDE.md) · [Earlier release notes](https://github.com/Sudharsan-M-16/twiggy-genie/blob/044c923/README.md)

## Connect an assistant

Use **https://13.239.133.4/mcp** with a client supporting custom bearer headers. Request a fresh isolated demo token below. Keep it private and configure the client with `Authorization: Bearer <token>`.

```sh
curl -fsS https://13.239.133.4/api/eval/token -H 'Content-Type: application/json' \
  -d '{"diet":"veg","allergens":["peanuts"],"city":"Chennai","budget":500}'
```

Budget is in rupees. Diet accepts `veg`, `jain`, `eggetarian` or `nonveg`. Use dish and restaurant IDs from live responses. The examples below use local synthetic IDs.

## Tool sequence

For “one more”, read `view_cart` first. Send the resulting absolute quantity and the observed `expected_revision` to `update_cart_item`. On `CART_CONFLICT`, refresh and ask the diner to review the new state. An unconditional retry could overwrite someone else’s edit. Request a fresh preview and explicit consent after any change.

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
(cd frontend && npx playwright install chromium && APP_URL=https://13.239.133.4 OFFICIAL=1 TEST_MODEL=1 npx playwright test --workers=1)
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
|[Day 7 public](artifacts/day7/live/official.json) at db95fdfe666c|35/40|2.775|40|3983.325 / 4148 / 4981|
|[First context repair](artifacts/ascension/context/live/official.json) at 324afdb84a5e|35/40|2.775|40|4024.1 / 4178.5 / 4807|
|[Previous concierge](artifacts/ascension/qualifiers/live/official.json) at 759e74333eea|35/40|2.775|40|3689.75 / 3635.5 / 4410|
|[Zenith](artifacts/zenith/live/official.json) at dbaa5a4da2bf|35/40|2.775|40|2999.125 / 2517 / 4416|
|[Meal intent](artifacts/zenith/promotion/live/official.json) at 79a7b27f42ea|35/40|2.775|40|3277.1 / 2824 / 5461|
|[Quieter repeat](artifacts/zenith/promotion/live/official-quiet.json) at 79a7b27f42ea|35/40|2.775|40|3026.125 / 2546.5 / 4284|
|[Qualified discovery](artifacts/zenith/selection/live/official.json) at 66538c71df4c|35/40|2.775|40|2472.125 / 1943 / 3819|
|[Repeat](artifacts/zenith/selection/live/official-repeat.json) at 66538c71df4c|35/40|2.775|40|2400.725 / 1906.5 / 3582|

<details>
<summary>Historical measurements and reproduction notes</summary>

[Day 2 follow-up](artifacts/day2-audit/README.md) covers visible-page references, profile refresh, local prompt comparisons and remaining latency gaps.

Public coverage 40/40, 40 completed, 35 passed (87.5%), five failed, no timeouts. [Latest per-case traces](artifacts/zenith/selection/live/official.jsonl) contain zero violations detected by the implemented checks. The CLI exits nonzero on failed tasks. Each timed task includes new identity, original chat turn, SSE, cart and order reads. Only MCP calls started by Genie count toward the average. Missing profile budgets default to ₹500. We check offered dishes or safe refusal, clarification, cart agreement and no premature placement. A recommendation awaiting a selection can pass without a checkout. The latest evaluator independently checks returned IDs, names, cuisine, city, availability, prep, rating, price, classification, spice and allergen labels against original JSON. These single-turn checks cannot establish every nuance of relevance, injection resistance or subsequent consent. Separate transaction and browser tests cover placement.

Failures 5, 15, 20, 29 and 34 remain counted. A raw catalogue cross-check found no matching open paneer biryani for 5, chicken biryani for 15 and 29, or qualifying dessert kitchen for 20 and 34 under those city and profile filters. Case 5 also supplies a ₹400 cap while expecting a high-value challenge. The app kept the cap. The same five IDs failed on all recorded public official passes. [Independent city and menu counts](artifacts/retrieval-review.json) can be reproduced with `uv run python evals/diagnose.py artifacts/official-public.json`. We did not change the oracle to count these as successes.

Self-hosted Qwen2.5 1.5B on the Sydney demo host used 3,911 prompt and 247 completion tokens in the final 40-task pass. Inference API cost ₹0 total and per case. EC2, storage and IPv4 consume promotional credits separately. The single host and credit balance limit availability. [Walkthrough guide](docs/WALKTHROUGH_GUIDE.md) · [Architecture](ARCHITECTURE.md) · [AI usage](AI_USAGE.md).


## Evidence from 21 December 2026 UTC

[Local verification](artifacts/verify.txt) covers PostgreSQL migrations, repeat seed, real HTTP SDK calls, safety and races. Run `make secrets` with Gitleaks and `make audit` for the locked runtime dependency audit. GitHub Actions runs make verify.

| Synthetic development suite | Passed / attempted | Violating observations / affected tasks | Mean calls | Mean / p50 / p95 ms |
|---|---:|---:|---:|---:|
| [First pass](artifacts/baseline.json) | 30/31 | 2 / 1 | 3.419 | 80.69 / 55.79 / 127.80 |
| [After alias fix](artifacts/synthetic.json) | 31/31 | 0 / 0 | 3.419 | 79.95 / 56.20 / 121.91 |

Run `uv run python evals/synthetic.py --base http://127.0.0.1:8000 --out artifacts/latest` against the demo only. [Runner](evals/synthetic.py) and [sanitized traces](artifacts/synthetic.jsonl). One run per case. Both completed 31, no timeouts. Elapsed monotonic time includes token issuance, SDK initialization, all calls and teardown per case. Calls include rejected tools and exclude handshake. Checks compare expected add outcome and cart, then preview, placement, tracking and replay for allowed cases. Violations count observed failed safety checks, so an unsafe add and subsequent unsafe read count twice. Coverage is limited to those predicates. No LLM calls, ₹0 provider spend. See the separate organizer results above.

[Architecture](ARCHITECTURE.md) · [Decisions](docs/decisions/001-foundation.md) · [Registry](docs/requirements/README.md) · [Walkthrough](docs/walkthrough/README.md) · [AI usage](AI_USAGE.md) · [Checkpoint](CHECKPOINT.md)

[Container CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50735065466) built the non-root image, migrated PostgreSQL 16, seeded, checked readiness and matched the real MCP schema before and after an app restart. [Container receipt](artifacts/container.txt) shows 31/31 synthetic tasks after restart. This runs on a disposable loopback network. The public host uses systemd and nginx.

</details>

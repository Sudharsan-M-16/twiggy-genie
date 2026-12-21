# Twiggy Genie

Simulated food ordering over authenticated MCP. This milestone runs locally with PostgreSQL and a **synthetic** catalogue of 12 demo restaurants and 102 dishes. No payment, dispatch or real allergy guarantee. The public app, browser chat, live LLM, SSE, official import and organizer evaluation are pending. No live service URL yet.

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

For a reusable test login, open /docs and POST /api/signup with your own email, password of 12–128 characters and nested profile containing the four fields above plus address. POST /api/login with email and password. Both return a 24-hour bearer. Use GET or PUT /api/profile with the bearer and a full profile for edits. No shared test credentials. Supported diets are veg, jain, eggetarian and nonveg. Demo cities are Chennai, Bengaluru and Mumbai with aliases Madras, Bangalore and Bombay. All use fixed city origins.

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

Run `uv run python evals/synthetic.py --base http://127.0.0.1:8000 --out artifacts/latest` against the demo only. [Runner](evals/synthetic.py) and [sanitized traces](artifacts/synthetic.jsonl). One run per case. Both completed 31, no timeouts. Elapsed monotonic time includes token issuance, SDK initialization, all calls and teardown per case. Calls include rejected tools and exclude handshake. Checks compare expected add outcome and cart, then preview, placement, tracking and replay for allowed cases. Violations count observed failed safety checks, so an unsafe add and subsequent unsafe read count twice. Coverage is limited to those predicates. No LLM calls, ₹0 provider spend. **Official coverage 0/40**, files unavailable. Official task success, latency, violations, tool use and model cost unmeasured.

[Architecture](ARCHITECTURE.md) · [Decisions](docs/decisions/001-foundation.md) · [Registry](docs/requirements/README.md) · [Walkthrough](docs/walkthrough/README.md) · [AI usage](AI_USAGE.md) · [Checkpoint](CHECKPOINT.md)

[Container CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50735065466) built the non-root image, migrated PostgreSQL 16, seeded, checked readiness and matched the real MCP schema before and after an app restart. [Container receipt](artifacts/container.txt) shows 31/31 synthetic tasks after restart. This runs on a disposable loopback network. Public hosting remains pending.

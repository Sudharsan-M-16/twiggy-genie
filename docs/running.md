# Run and verify Twiggy Genie

[Overview](../README.md) · [Local setup](#run-locally) · [MCP client](#connect-an-assistant) · [Evaluation](#reproduce-the-results) · [Operations](OPERATIONS.md)

These instructions start the development branch on a fresh local database. For the judging code, use a separate clone of main at [fabf1850ced1](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) and its own migrations. Keep the two databases separate. The schema-aware smoke command below runs from the development checkout and reads the public schema from Git.

## Run locally

Use Linux x86-64, Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js 24, npm and Make. Run as an ordinary user. Build the frontend before starting FastAPI.

```sh
git clone --branch assurance/continuity https://github.com/Sudharsan-M-16/twiggy-genie.git
cd twiggy-genie
uv sync --locked
(cd frontend && npm ci && npm run build)
make dev
```

Open [localhost:8000](http://localhost:8000/). The [launcher](../scripts/local.py) starts PostgreSQL in `.pg-local`, applies Alembic migrations and loads [102 sample dishes](../data/synthetic/demo.json) from 12 restaurants. You can browse and exercise the ordering tools without a model. The public demo uses the [organizer catalogue](../artifacts/catalogue.json) of 3,000 dishes from 120 restaurants.

**Test a returning diner’s account.** Choose **Sign in → Create account** on localhost. Enter a unique test email, a 12–128 character password, a fictional address and your preferences. Sign out and sign in again to verify persistence. There are no shared credentials.

<details>
<summary><strong>Enable natural-language planning or load the organizer catalogue</strong></summary>

Review [`.env.example`](../.env.example). Export settings in your shell before starting the server. To enable planning, start a local OpenAI-compatible server with structured output support, then use its actual model alias and base URL. For example, with a local server already listening on port 8087, run

```sh
export GENIE_MODEL=qwen2.5-1.5b
export GENIE_MODEL_URL=http://127.0.0.1:8087/v1
make dev
```

The launcher does not download a model. Keep remote inference disabled unless separately authorized.

For the competition catalogue, obtain the v1 files from the organizer and extract one copy under `data/official/`. The raw files are excluded from Git. Stop the sample server, keep the model settings and run

```sh
PYTHONPATH=backend uv run --locked python -m twiggy.official
CATALOGUE=official make dev
```

This uses the separate `.pg-official` cluster. The [loader](../backend/twiggy/official.py) checks the six input files and preserves organizer IDs. Chennai, Bengaluru and Mumbai are in the sample. The organizer data also covers Delhi, Hyderabad and Pune.

</details>

## Connect an assistant

**Check the right version.** From this branch use `uv run --locked python scripts/smoke.py https://13.239.133.4 --release fabf1850ced1` with the serving commit in your local history. This runs the SDK against isolated evaluation profiles, including simulated placement and cancellation. Omit the release option for a matching local build. The candidate adds optional inputs to four tools. An unpinned local snapshot should fail the strict comparison with production.

**On this branch** you can also [connect a registered client locally](assisted-checkout.md), cap its spending and approve the exact basket in your own browser. Use the header-based instructions below for the judging server.

Use **Streamable HTTP** at `https://13.239.133.4/mcp` or `http://localhost:8000/mcp`. Your client must support custom authorization headers. Run this [one-command demo](../scripts/discover.py) from the repository root with uv. It obtains a private demo token, lists the tools, cross-checks a Chennai dish with the kitchen menu and confirms the empty cart revision stayed the same.

```sh
uv run --locked python scripts/discover.py https://13.239.133.4 --example
```

[Recorded result](../artifacts/continuity/live/discovery.json) · 15 tools · Rava Upma at ₹341 · empty cart. Omit `--example` to see the schemas. No key or account setup is required for this demo.

For your own client, send this JSON to **POST `/api/eval/token`** on the same host. Each request creates a fresh isolated demo identity. The default response is `{"token":"<private bearer>"}`. Set `Authorization: Bearer <token>` privately for the session. Tokens expire after 24 hours. Keep tokens and confirmation IDs out of chat, logs and screenshots.

```json
{"city":"Chennai","diet":"veg","allergens":["peanuts"],"budget":500}
```

Use a private terminal. `budget` is in rupees. `diet` accepts `veg`, `jain`, `eggetarian` or `nonveg`. [MCP Inspector](../artifacts/diner/release/live/inspector.json) matched all 15 [tool schemas](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/artifacts/tools.json). The [Python client](../scripts/smoke.py) exercised [all eight required operations](../artifacts/continuity/live/smoke.json). OAuth-only clients need a different integration.

<details>
<summary><strong>Tool sequence, example arguments and conflict recovery</strong></summary>

These example IDs belong to the local sample. Use the actual IDs returned by the connected server. Keep active limits on the add request. Every external client is responsible for obtaining human consent.

| Tool | Example arguments |
|---|---|
| `search_restaurants` | `{"veg":true,"max_price":300,"max_eta_minutes":30,"allergens_to_exclude":["peanut"]}` |
| `get_menu` | `{"restaurant_id":"r1"}` |
| `add_to_cart` | `{"dish_id":"r1-1","quantity":2,"max_price":300,"max_eta_minutes":30,"allergens_to_exclude":["peanut"]}` |
| `view_cart` | `{}` |
| `preview_order` | `{}` |
| `place_order` | `{"confirmation_id":"<from the preview, only after consent>"}` |
| `track_order` | `{"order_id":"<from placement>"}` |
| `cancel_order` | `{"order_id":"<from placement>"}` while eligible |

For “one more”, read the cart, compute the absolute quantity and send the observed `expected_revision` to `update_cart_item`. On `CART_CONFLICT`, refresh and ask the diner to review. Never retry a write blindly. If a placement reply is lost, read `recent_order` and `view_cart` before deciding what happened. An earlier purchase alone cannot prove this attempt succeeded. Use `replace_cart_item`, `remove_from_cart` or `clear_cart` for other edits. Use `recent_order` for history and `restrict_cart` for stricter constraints.

Show the exact preview and wait for consent. When `approval_required` is true, collect an additional explicit decision and call `approve_high_value` with the matching `confirmation_id` and `total_paise` before placement. Recheck the preview after changes. HTTP authentication failures return 401. Inspect MCP `isError` and the structured `error` field for refusals.

</details>

## Reproduce the results

From the repository root, run the backend checks and recompute the public results from committed traces. These commands need no production credentials.

```sh
make verify
python3 evals/receipts.py artifacts/diner/release/live/official.json
python3 -m evals.release_summary artifacts/diner/release/live
python3 -m evals.market_comparison
```

With the **sample** server running, use `make evaluate` for the separate [31-case synthetic suite](../artifacts/zenith/selection/quickstart.json). To evaluate the deployed model, supply the original **organizer** files. This command creates disposable simulated sessions and writes to a fresh directory.

```sh
out=$(mktemp -d)
uv run --locked python evals/chat.py --base https://13.239.133.4 \
  --cases "$(find data/official -name intents.json -print -quit)" \
  --model self-hosted/qwen2.5-1.5b --out "$out/official"
```

Use `uv run --locked python -m evals.recovery` with the original organizer files to replay only the five no-match cases on the pinned public release. It checks the input checksum and never alters the official results.

The full evaluator exits nonzero when a task fails. Keep the JSON summary and JSONL traces together. For the original workload, task timing includes token issuance, the chat stream and independent state reads.

## Deployment and source map

The competition demo runs on a single Sydney EC2 instance with Nginx, FastAPI, PostgreSQL and llama.cpp. Hosting uses promotional credits. The model has one inference slot. The latest restore drill used an isolated database on the same host. [Operations and rollback](OPERATIONS.md) covers TLS, renewal checks, capacity and the scheduled shutdown.

| To inspect | Start here |
|---|---|
| Conversation, streaming and tools | [Chat](../backend/twiggy/chat.py) · [Agent](../backend/twiggy/agent.py) · [MCP contracts](../backend/twiggy/contracts.py) |
| Ranking, portions and eligibility | [Retrieval](../backend/twiggy/retrieval.py) · [Pair comparison](../frontend/src/pairing.ts) · [Policy](../backend/twiggy/policy.py) |
| Automated verification | [Backend tests](../tests/) · [Browser tests](../frontend/tests/) · [Evaluators](../evals/) |
| Release and project history | [Decisions](decisions/) · [Checkpoint](../CHECKPOINT.md) · [Submission guide](submission.md) |

## Reuse and credits

This repository has no project-wide open-source license. The [frontend package](../frontend/package.json) lists ISC. [Browser dependency notices](../frontend/public/third-party-notices.txt) cover the shipped third-party components and font. The organizer catalogue is supplied separately. Obtain permission before redistributing data or assets. To refresh the notices after a dependency change, run `node notices.mjs > public/third-party-notices.txt` in `frontend` after `npm ci`.

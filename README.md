**Isolated integration · candidate/assisted-discovery.** Combines the four language modules from fabf185 with the consent, retry and SDK work from 20d3425. Only fabf1850ced1 is deployed. [Local results](artifacts/diner/integration/README.md) include 470 backend tests, 62 browser checks and 176 state assertions. See [main](https://github.com/Sudharsan-M-16/twiggy-genie) for judging evidence. Four additional migrations and registered callback tests remain outside the public contract. No live Claude or ChatGPT login. Earlier observations below retain their original build identities.

**27 December · candidate/connected only.** [OAuth, order attribution and owner review](artifacts/diner/connected/README.md) passed local protocol checks and 62 browser journeys. 463 backend tests passed. One active assistant per owner. Native Claude and ChatGPT, public deployment and the separate language candidate are outside this test. The 72 serving statuses remain pinned to 66538c71df4c.

> **Local candidate only** · [Connect an assistant](docs/assisted-checkout.md) · [Comparison and release hold](artifacts/diner/README.md). The public links and public numbers below describe the retained release.

**Discovery experiment** · [23/24 on development replay and 14/24 on a fresh internal set](artifacts/diner/README.md#discovery-results--26-december-utc). Prior experimental code scored 9/24 on the same fresh set. Keep the public version.

<div align="center">

# <img src="frontend/public/genie.svg" width="32" alt=""> Twiggy Genie

**“Can we get two different dishes for ₹500?”**

In [one Bengaluru search](artifacts/zenith/selection/live/decision/pair-1440.jpg), Genie found a pair for **₹248** from one kitchen. Ask by text or voice in English, Hindi or Hinglish across six Indian cities.

[**Try as a guest**](https://13.239.133.4/) · [**Watch a 28-second order**](https://raw.githubusercontent.com/Sudharsan-M-16/twiggy-genie/main/artifacts/diner/live/delhi.mp4) · [Connect an MCP client](#connect-an-assistant) · [Run locally](#run-locally) · [See the results](#what-we-measured)

[**35/40 organizer tasks**](artifacts/zenith/selection/live/official-repeat.json) · **0 detected violations** · [**5/5 no-match recoveries**](artifacts/apex/stable/recovery.json)

Five requests had no matching dish in the selected city. In a separate check, Genie explained each miss, asked what to try next and left the basket empty. The score stays 35/40.

**“Pehla add karo” → “Do kar do” → “haan”**<br>
[Follow the Delhi order](artifacts/diner/live/README.md) from a search excluding dairy to a ₹184 review, explicit consent, tracking and cancellation.

[Evidence index](artifacts/README.md) · [Compare scoring methods](docs/competition-review.md) · [AI usage](AI_USAGE.md)

</div>

[![Twiggy Genie in Chennai with a voice orb, meal suggestions and a ₹500 vegetarian profile](artifacts/zenith/selection/live/concierge/welcome-1440.jpg)](https://13.239.133.4/)

> **“Show vegetarian lunch under ₹400.”**<br>
> “Add the first one.”<br>
> “Actually, make it two.”

The [first match in Chennai](artifacts/zenith/selection/live/concierge/conversation-390.jpg) was Rava Upma at ₹341. Two portions would cost ₹682. Genie explained why that exceeded the budget, kept one portion in the cart and cleared the earlier checkout preview.

**[Read the three-turn exchange](artifacts/zenith/selection/live/readme-demo.json)** to see the exact tool calls, replies and cart total after each turn.

**All orders are simulated.** No payments or deliveries take place. Food images are illustrative. Dietary checks use catalogue labels, which cannot establish real kitchen safety.

## Try it in a minute

1. **Find a meal.** Open the demo in a fresh window. Choose Chennai, set your dietary preferences and try the lunch request above. Tap the orb to dictate. You can edit or cancel the transcript before sending.
2. **Compare two portions.** In Bengaluru with a ₹500 budget, open **Compare** and select **2**. Switch between **Lowest total**, **Soonest** and **Mildest**. One [recorded menu](artifacts/zenith/selection/live/decision/pair-1440.jpg) paired two different dishes from one kitchen for ₹248. The table also prices two of the same dish. Comparing leaves your cart untouched.
3. **Review the order.** Check the kitchen, allergen labels, quantity, ETA and remaining budget. Confirm explicitly, then follow the simulated delivery or cancel while eligible.

<p align="center">
  <a href="artifacts/zenith/selection/live/concierge/voice-simulated-390.jpg"><img width="30%" src="artifacts/zenith/selection/live/concierge/voice-simulated-390.jpg" alt="Simulated listening state with an editable composer"></a>
  <a href="artifacts/zenith/selection/live/concierge/checkout-390.jpg"><img width="30%" src="artifacts/zenith/selection/live/concierge/checkout-390.jpg" alt="Order review showing one ₹341 portion and ₹58.99 left under the strict limit"></a>
  <a href="artifacts/zenith/selection/live/concierge/tracking-390.jpg"><img width="30%" src="artifacts/zenith/selection/live/concierge/tracking-390.jpg" alt="Placed order, five delivery stages and cancellation control"></a>
</p>

[Group dining and profiles](artifacts/zenith/selection/live/desktop.txt) · [Repeat suggestions](artifacts/zenith/selection/live/repeat_check.json) · [Switching kitchens](artifacts/zenith/selection/live/cart_recovery.json) · [All five tracking stages](artifacts/zenith/selection/live/lifecycle.jsonl)

## How Genie decides

The [React client](frontend/src/main.tsx) shows tool calls as they happen. A [self-hosted Qwen2.5 1.5B planner](backend/twiggy/planner.py) proposes a step. The [agent](backend/twiggy/agent.py) resolves references against the visible recommendations. It distinguishes a restaurant’s usual menu from **my usual order**. A repeat suggestion still has to qualify against the current menu and profile.

```mermaid
flowchart LR
    D[Diner] --> U[Voice or text]
    U --> A[Genie]
    A <-->|Propose one step| Q[Local Qwen]
    A --> M[Authenticated MCP]
    X[External client] --> M
    M --> P[Policy and commerce]
    P --> B[(PostgreSQL)]
```

Both the concierge and external assistants use the same authenticated MCP tools. Three rules matter at checkout.

- **One restaurant per cart.** [Policy checks](backend/twiggy/policy.py) apply the profile and stricter request limits. Prices come from the catalogue and totals use integer paise.
- **A yes belongs to one reviewed cart.** A preview expires after five minutes. A cart edit invalidates it. Totals above ₹2,000 require separate approval of the exact amount.
- **Two clicks can place only one order against a preview.** [PostgreSQL transaction code](backend/twiggy/commerce.py) locks and rechecks state before consuming the confirmation. The [public race check](artifacts/zenith/selection/live/smoke.json) recorded one success from two concurrent requests.

[Architecture and data flow](ARCHITECTURE.md) · [Security boundaries](SECURITY.md) · [Design system](docs/DESIGN.md) · [AI usage log](AI_USAGE.md)

## What we measured

Public release [`66538c71df4c`](https://github.com/Sudharsan-M-16/twiggy-genie/tree/66538c71df4c) · India AI Open · 26 December 2026

| Check | Result | What it covers |
|---|---|---|
| [Organizer tasks](artifacts/zenith/selection/live/official.json) | **35/40**, zero detected violations | All 40 completed and passed state checks. One model call and 2.775 MCP calls per task on average. [₹0 inference API cost and usage breakdown](docs/inference-cost.md). |
| [Frozen comparison](artifacts/zenith/qualification.md) | **13/24 → 21/24** | Previous and selected runtimes on the same new internal cases. [Public replay](artifacts/zenith/selection/live/final-transfer.json) scored 22/24. |
| [13 internal replay suites](artifacts/zenith/selection/panel.json) | **177/180**, 273/273 state checks | 57/58 multi-turn tasks. Replays include cases seen during development. |
| [Catalogue retrieval](artifacts/zenith/selection/live/retrieval.json) | **100% precision**, 100% all-pages recall | 180 labeled queries across six cities. Recall at 40 reached the measured 81.90% ceiling. |
| [Public timing](artifacts/zenith/selection/phases.txt) | **2.472 s mean**, 3.819 s p95 | [Second pass](artifacts/zenith/selection/live/official-repeat.json) 2.401 s and 3.582 s. Across the [replay panel](artifacts/apex/stable/turns.json), chat p95 was 5.778 s for all 273 turns and 6.684 s for the 93 follow-ups. |
| [Local gate](artifacts/apex/stable/gate-latency.txt) and [CI history](https://github.com/Sudharsan-M-16/twiggy-genie/actions?query=branch%3Amain) | **395 local**, 99.43% branch coverage | Critical policy coverage 26/26. Two checks require organizer files. [Earlier CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52012299201) passed 389 backend, 31 container and 48 browser checks before the four timing tests. |
| [Desktop](artifacts/zenith/selection/live/desktop.txt) and [mobile](artifacts/zenith/selection/live/mobile.txt) | **36/36 each** | Each run contains 34 browser scenarios and two pairing calculations. [Cold loads](artifacts/zenith/selection/live/cold.json) and [repeat](artifacts/zenith/selection/live/cold-repeated.json) met LCP ≤2.5 s at all nine widths. |

**Which five requests missed?** The [catalogue audit](artifacts/zenith/selection/live/catalogue.json) found no matching options in the requested cities for cases 5, 15, 20, 29 and 34. Those five remain failures. A safe empty cart can still mean Genie failed to find dinner.

The public release still misses a Hindi lunch phrase, one budget follow-up and a dessert request. A [separate experiment](https://github.com/Sudharsan-M-16/twiggy-genie/tree/f9e332d7831b02782e0806fad10c72223c769f69/artifacts/apex) improved the first two locally and missed the release threshold on new internal cases. Browser tests simulate speech events. Physical audio, full assistive technology coverage and sustained production capacity remain open.

[Current verification](artifacts/apex/stable/README.md) · [Release scorecard](artifacts/zenith/selection/README.md) · [72 criteria](artifacts/zenith/selection/criteria.csv) · [Evaluation history](docs/evaluation-history.md) · [20-minute walkthrough](docs/WALKTHROUGH_GUIDE.md)

**What we held back.** A [separate candidate](https://github.com/Sudharsan-M-16/twiggy-genie/tree/1d5ac8875d0348b30a91be3a71c2797ae65153b1/artifacts/diner) added safer retries and a human approval screen for connected assistants. On 20 previously unused internal tasks the local release backend passed 8 and the candidate passed 11. The required 19 passes were out of reach in that run. The live demo stays on the verified release. [Source comparison with seven entries](docs/competition-review.md).

## Run locally

Use Linux x86-64, Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js 24, npm and Make. Run as an ordinary user. Build the frontend before starting FastAPI.

```sh
git clone https://github.com/Sudharsan-M-16/twiggy-genie.git
cd twiggy-genie
uv sync --locked
(cd frontend && npm ci && npm run build)
make dev
```

Open [localhost:8000](http://localhost:8000/). The [launcher](scripts/local.py) starts PostgreSQL in `.pg-local`, applies Alembic migrations and loads [102 sample dishes](data/synthetic/demo.json) from 12 restaurants. You can browse and exercise the ordering tools without a model. The public demo uses the [organizer catalogue](artifacts/catalogue.json) of 3,000 dishes from 120 restaurants.

**Test a returning diner’s account.** Choose **Sign in → Create account** on localhost. Enter a unique test email, a 12–128 character password, a fictional address and your preferences. Sign out and sign in again to verify persistence. There are no shared credentials.

<details>
<summary><strong>Enable natural-language planning or load the organizer catalogue</strong></summary>

Review [`.env.example`](.env.example). Export settings in your shell before starting the server. To enable planning, start a local OpenAI-compatible server with structured output support, then use its actual model alias and base URL. For example, with a local server already listening on port 8087, run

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

This uses the separate `.pg-official` cluster. The [loader](backend/twiggy/official.py) checks the six input files and preserves organizer IDs. Chennai, Bengaluru and Mumbai are in the sample. The organizer data also covers Delhi, Hyderabad and Pune.

</details>

## Connect an assistant

Use **Streamable HTTP** at `https://13.239.133.4/mcp` or `http://localhost:8000/mcp`. Your client must support custom authorization headers. Run this [one-command demo](scripts/discover.py) from the repository root with uv. It obtains a private demo token, lists the tools, cross-checks a Chennai dish with the kitchen menu and confirms the empty cart revision stayed the same.

```sh
uv run --locked python scripts/discover.py https://13.239.133.4 --example
```

[Recorded result](artifacts/apex/stable/example.json) · 15 tools · Rava Upma at ₹341 · empty cart. Omit `--example` to see the schemas. No key or account setup is required for this demo.

For your own client, send this JSON to **POST `/api/eval/token`** on the same host. Each request creates a fresh isolated demo identity. The default response is `{"token":"<private bearer>"}`. Set `Authorization: Bearer <token>` privately for the session. Tokens expire after 24 hours. Keep tokens and confirmation IDs out of chat, logs and screenshots.

```json
{"city":"Chennai","diet":"veg","allergens":["peanuts"],"budget":500}
```

Use a private terminal. `budget` is in rupees. `diet` accepts `veg`, `jain`, `eggetarian` or `nonveg`. [MCP Inspector](artifacts/apex/stable/inspector.json) matched all 15 [tool schemas](artifacts/tools.json). The [Python client](scripts/smoke.py) exercised [all eight required operations](artifacts/apex/stable/smoke.json). OAuth-only clients need a different integration.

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
python3 evals/receipts.py artifacts/zenith/selection/live/official.json
python3 -m evals.release_summary artifacts/zenith/selection/live
```

With the **sample** server running, use `make evaluate` for the separate [31-case synthetic suite](artifacts/zenith/selection/quickstart.json). To evaluate the deployed model, supply the original **organizer** files. This command creates disposable simulated sessions and writes to a fresh directory.

```sh
out=$(mktemp -d)
uv run --locked python evals/chat.py --base https://13.239.133.4 \
  --cases "$(find data/official -name intents.json -print -quit)" \
  --model self-hosted/qwen2.5-1.5b --out "$out/official"
```

Use `uv run --locked python -m evals.recovery` with the original organizer files to replay only the five no-match cases on the pinned public release. It checks the input checksum and never alters the official results.

The full evaluator exits nonzero when a task fails. Keep the JSON summary and JSONL traces together. For the original workload, task timing includes token issuance, the chat stream and independent state reads.

## Deployment and source map

The competition demo runs on a single Sydney EC2 instance with Nginx, FastAPI, PostgreSQL and llama.cpp. Hosting uses promotional credits. The model has one inference slot. The latest restore drill used an isolated database on the same host. [Operations and rollback](docs/OPERATIONS.md) covers TLS, renewal checks, capacity and the scheduled shutdown.

| To inspect | Start here |
|---|---|
| Conversation, streaming and tools | [Chat](backend/twiggy/chat.py) · [Agent](backend/twiggy/agent.py) · [MCP contracts](backend/twiggy/contracts.py) |
| Ranking, portions and eligibility | [Retrieval](backend/twiggy/retrieval.py) · [Pair comparison](frontend/src/pairing.ts) · [Policy](backend/twiggy/policy.py) |
| Automated verification | [Backend tests](tests/) · [Browser tests](frontend/tests/) · [Evaluators](evals/) |
| Release and project history | [Decisions](docs/decisions/) · [Checkpoint](CHECKPOINT.md) · [Submission guide](docs/submission.md) |

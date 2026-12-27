<div align="center">

# <img src="frontend/public/genie.svg" width="32" alt=""> Twiggy Genie

**“Can we get two different dishes for ₹500?”**

In [one Bengaluru search](artifacts/zenith/selection/live/decision/pair-1440.jpg), Genie found a pair for **₹248** from one kitchen. Ask by text or voice in English, Hindi or Hinglish across six Indian cities.

[**Try as a guest**](https://13.239.133.4/) · [**Watch a 28-second order**](https://raw.githubusercontent.com/Sudharsan-M-16/twiggy-genie/main/artifacts/diner/live/delhi.mp4) · [Connect an MCP client](#connect-an-assistant) · [Run locally](#run-locally) · [See the results](#what-we-measured)

[**47/48 frozen conversational tasks**](artifacts/diner/discovery/README.md) · [**35/40 organizer tasks**](artifacts/diner/release/live/official-repeat.json) · **0 detected violations** · [**5/5 no-match recoveries**](artifacts/diner/release/live/recovery.json)

Five requests had no matching dish in the selected city. In a separate check, Genie explained each miss, asked what to try next and left the basket empty. The score stays 35/40.

**“Pehla add karo” → “Do kar do” → “haan”**<br>
[Follow the earlier Delhi order](artifacts/diner/live/README.md) from a search excluding dairy to a ₹184 review, explicit consent, tracking and cancellation.

[Evidence index](artifacts/README.md) · [Compare scoring methods](docs/competition-review.md) · [AI usage](AI_USAGE.md)

</div>

> **Live demo · [fabf1850ced1](artifacts/diner/release/README.md)** · This branch previews the [new phone menu](artifacts/peak/gallery/welcome-390.jpg), [cart review](artifacts/peak/gallery/cart-shortcut.png) and [owner-approved assistant ordering](docs/assisted-checkout.md). They run locally. The [release decision](artifacts/peak/README.md) explains why the public build stays frozen.

[![Twiggy Genie in Chennai with a voice orb, meal suggestions and a ₹500 vegetarian profile](artifacts/diner/release/live/concierge/welcome-1440.jpg)](https://13.239.133.4/)

> **“Show vegetarian lunch under ₹400.”**<br>
> “Add the first one.”<br>
> “Actually, make it two.”

The [first match in Chennai](artifacts/diner/release/live/concierge/conversation-390.jpg) was Rava Upma at ₹341. Two portions would cost ₹682. Genie explained why that exceeded the budget, kept one portion in the cart and cleared the earlier checkout preview.

**[Read the original three-turn exchange](artifacts/zenith/selection/live/readme-demo.json)** to see the exact tool calls, replies and cart total after each turn.

### Which version am I using?

**The public demo serves [fabf1850ced1](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1).** Try the guest button above. Sign in again after refresh to recover a registered account. To check out, open **Review order** and inspect the total before approving. The [owner’s 14 phone, voice and account checks](artifacts/owner/2026-12-27.md) include a real three-portion ₹684 order simulation, a missed checkout request and an inconsistent paneer search.

**This branch is a candidate.** [See the fixes and the tests that still fail](artifacts/continuity/README.md). It adds account resume, an explicit recording discard button and a fresh review for conversational checkout. Connected assistants need independent purchase approval. [Google sign-in](docs/account-continuity.md) is optional, disabled on the public IP and tested with a local identity fixture. The deployed MCP server uses bearer authentication.

[Judge checklist and tool contracts](docs/owner-compliance.md) · [Trace one dinner through the code](docs/owner-practice.md) · [Service recovery](docs/OPERATIONS.md)

**All orders are simulated.** No payments or deliveries take place. Food images are illustrative. Dietary checks use catalogue labels, which cannot establish real kitchen safety.

## Try it in a minute

1. **Find a meal.** Open the demo in a fresh window. Choose Chennai, set your dietary preferences and try the lunch request above. Tap the orb to dictate. You can edit or cancel the transcript before sending.
2. **Compare two portions.** In Bengaluru with a ₹500 budget, open **Compare** and select **2**. Switch between **Lowest total**, **Soonest** and **Mildest**. One [recorded menu](artifacts/zenith/selection/live/decision/pair-1440.jpg) paired two different dishes from one kitchen for ₹248. The table also prices two of the same dish. Comparing leaves your cart untouched.
3. **Review the order.** Check the kitchen, allergen labels, quantity, ETA and remaining budget. Confirm explicitly, then follow the simulated delivery or cancel while eligible.

<p align="center">
  <a href="artifacts/diner/release/live/concierge/voice-simulated-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/voice-simulated-390.jpg" alt="Simulated listening state with an editable composer"></a>
  <a href="artifacts/diner/release/live/concierge/checkout-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/checkout-390.jpg" alt="Order review showing one ₹341 portion and ₹58.99 left under the strict limit"></a>
  <a href="artifacts/diner/release/live/concierge/tracking-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/tracking-390.jpg" alt="Placed order, five delivery stages and cancellation control"></a>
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
- **Two clicks can place only one order against a preview.** [PostgreSQL transaction code](backend/twiggy/commerce.py) locks and rechecks state before consuming the confirmation. The [public race check](artifacts/diner/release/live/smoke.json) recorded one success from two concurrent requests.

[Architecture and data flow](ARCHITECTURE.md) · [Security boundaries](SECURITY.md) · [Design system](docs/DESIGN.md) · [AI usage log](AI_USAGE.md)

## What we measured

[Release fabf1850ced1](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) · India AI Open · December 27, 2026 · [Full scorecard](artifacts/diner/release/README.md)

**What changed?** A diner asked “क्या आप थाली दिखा सकते हैं?” (“Can you show me thali?”). The [old agent](artifacts/diner/peak-baseline/market-voice.jsonl) looked up past orders. The [current agent](artifacts/diner/release/live/market-voice.jsonl) searched the menu. Both left the basket empty. Checking which tools ran caught a failure a cart check alone would miss.

| Check | Result | Scope |
|---|---|---|
| [Paired first pass](artifacts/diner/discovery/README.md) | **22/48 → 47/48** | Internally frozen before implementation. Spoken-style text 23/24, extended conversations 24/24. [Public replay](artifacts/diner/release/paired.json) reproduced 47/48 with all 79 state checks passing. |
| [Organizer tasks](artifacts/diner/release/live/official.json) and [repeat](artifacts/diner/release/live/official-repeat.json) | **35/40 both times** | All 40 completed each time. Zero detected violations. One model call and 2.775 MCP calls per task on average. ₹0 inference API cost. |
| [13 public replay suites](artifacts/diner/release/panel.json) | **179/180**, up from 177 | 58/58 multi-turn tasks, 273/273 state checks. A dessert request still returned substitutes. |
| [Catalogue retrieval](artifacts/diner/release/live/retrieval.json) | **100% precision**, 100% all-pages recall | 180 labeled queries. Recall at 40 reached the measured 81.90% ceiling. |
| [Independent MCP client](artifacts/diner/release/live/inspector.json) | **15 schemas matched** | [Python SDK](artifacts/diner/release/live/smoke.json) exercised all eight required operations, stale previews, retries of placement and high-value approval. |
| [Desktop and mobile](artifacts/diner/release/live/browser.txt) | **36/36 each** | Each includes 34 browser scenarios and two pairing calculations. [Cold](artifacts/diner/release/live/cold.json) and [repeat](artifacts/diner/release/live/cold-repeat.json) met LCP ≤2.5 s across all nine widths. |
| [Public timing](artifacts/diner/release/paths.json) | **2.947 s mean**, 4.247 s p95 | Repeat 3.043 s and 4.388 s. Full evaluation includes session setup and independent checks. Chat request p95 alone was 3.464 s and 3.567 s. |
| [Local gate](artifacts/diner/release/receipt-gate.txt) and [source CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52061329132) | **461 local**, 99.44% branch coverage | Policy 26/26. [Deployed source](artifacts/diner/discovery/verify.txt) passed 444 locally and 442 in CI, plus 31 container and 48 browser checks. Two tests require organizer files. |

**Where does it fail?** The [independent catalogue count](artifacts/diner/release/live/catalogue.json) found zero city matches for tasks 5, 15, 20, 29 and 34. All five stay in the denominator. Separately, “Which thali would you recommend for lunch?” returned alternatives when direct matches were expected. The new sets are internal, with no outside blind assessment.

[72 criteria](artifacts/diner/release/criteria.csv) · [Comparison with seven projects](docs/competition-review.md) · [Evaluation history](docs/evaluation-history.md) · [20-minute walkthrough](docs/WALKTHROUGH_GUIDE.md)

**Can Genie answer the thali question?** On the live demo it returned alternatives. A [local experiment](https://github.com/Sudharsan-M-16/twiggy-genie/tree/c627adf/artifacts/diner/questions) found five direct matches. On 24 new meal questions the same change improved first-pass success from 12 to 23. A [second local study](https://github.com/Sudharsan-M-16/twiggy-genie/tree/947f06a/artifacts/diner/qualifiers) improved indirect requests from 5/24 to 21/24. It missed the 23/24 release threshold. The [combined candidate](artifacts/peak/README.md) improved from 15 to 42 successes across two further local trials, retaining every earlier success. Both trials missed the individual 23/24 threshold.

**Experimental branch.** [Connected assistants](https://github.com/Sudharsan-M-16/twiggy-genie/tree/20d3425/artifacts/diner/connected) demonstrates OAuth with the Python MCP SDK, explicit owner approval, spending limits and assistant order history on loopback. The public server uses bearer authentication. The [integrated local branch](https://github.com/Sudharsan-M-16/twiggy-genie/tree/7a903af/artifacts/diner/integration) preserved 47/48 on replay. Real Claude and ChatGPT orders remain unverified.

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

**Check the right version.** From this branch use `uv run --locked python scripts/smoke.py https://13.239.133.4 --release fabf1850ced1` with the serving commit in your local history. This runs the SDK against isolated evaluation profiles, including simulated placement and cancellation. Omit the release option for a matching local build. The candidate adds optional inputs to four tools. An unpinned local snapshot should fail the strict comparison with production.


**On this branch** you can also [connect a registered client locally](docs/assisted-checkout.md), cap its spending and approve the exact basket in your own browser. Use the header-based instructions below for the judging server.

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
python3 evals/receipts.py artifacts/diner/release/live/official.json
python3 -m evals.release_summary artifacts/diner/release/live
python3 -m evals.market_comparison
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

## Reuse and credits

This repository has no project-wide open-source license. The [frontend package](frontend/package.json) lists ISC. [Browser dependency notices](frontend/public/third-party-notices.txt) cover the shipped third-party components and font. The organizer catalogue is supplied separately. Obtain permission before redistributing data or assets. To refresh the notices after a dependency change, run `node notices.mjs > public/third-party-notices.txt` in `frontend` after `npm ci`.

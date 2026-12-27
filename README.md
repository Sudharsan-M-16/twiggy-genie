# Twiggy Genie

[**Try the live demo**](https://13.239.133.4/) · [Watch a 28-second order](https://raw.githubusercontent.com/Sudharsan-M-16/twiggy-genie/main/artifacts/diner/live/delhi.mp4) · [Judging source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/dcf657784711) · [Evidence](artifacts/voice-review/README.md)

**“Can we get two different dishes for ₹500?”** In [this Bengaluru search](artifacts/zenith/selection/live/decision/pair-320.jpg), Genie found two dishes from one kitchen for ₹248 and left ₹252 in the budget. Switch between price, speed and spice before adding anything.

Ask by voice or text in English, Hindi or Hinglish across six Indian cities. Orders, payments and deliveries are simulated. Food images are illustrative. Allergy checks use catalogue labels and cannot establish kitchen conditions.

<p align="center">
  <a href="artifacts/diner/release/live/concierge/voice-simulated-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/voice-simulated-390.jpg" alt="Simulated listening state with an editable composer"></a>
  <a href="artifacts/diner/release/live/concierge/checkout-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/checkout-390.jpg" alt="Order review showing one ₹341 portion and ₹58.99 left under the strict limit"></a>
  <a href="artifacts/diner/release/live/concierge/tracking-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/tracking-390.jpg" alt="Placed order, five delivery stages and cancellation control"></a>
</p>

## Try it in a minute

**Test access.** Open the demo as a guest for an isolated cart. To save preferences and orders, choose **Sign in → Create account** and use unique test details. No shared password is needed.

**Switch cities.** Guests can tap **Chennai ▾** in the header to start a fresh demo in Bengaluru, Mumbai, Delhi, Hyderabad or Pune. The header shows the current city. Switching discards access to the guest cart. Signed in? Finish or clear the cart first, then open **My profile → City → Save changes**. [Six-city browser check](artifacts/voice-review/live/cities.json).

1. In a fresh Chennai demo, ask “I have a tree nut and peanut allergy. Find me vegetarian food under 300 rupees.” Check the restrictions and expand the tool activity.
2. Add one dish and choose **Review order**. Change the quantity. Check the updated total or the budget refusal. Review again before confirming.
3. See [why the old confirmation fails](docs/WALKTHROUGH_GUIDE.md#show-the-safety-checks-in-90-seconds). The browser shows what changed. A separate MCP client tried the earlier confirmation and received `CART_CHANGED`.

**Live release `dcf657784711`** supports guest access, accounts, group meals, repeat suggestions, order tracking and cancellation. Sign in again after refresh to recover a saved account. Use **Review order** if checkout speech asks for another dish. Reset clears the search and price fields. The order reference stays visible after checkout.

**Try Hindi playback.** Choose Hindi under the composer, then ask “Mujhe Rs 300 ke andar Jain khana dikhao.” Read the [mobile reply](artifacts/voice-review/live/hindi-390.png), open Playback settings and tap the speaker. Voice options depend on the device. Only supported messages switch script.

## What we measured

| Public build | Result |
|---|---|
| [Organizer tasks](artifacts/voice-review/live/official.json) | **35/40**. All 40 completed, zero detected policy violations. |
| [Five unavailable requests](artifacts/diner/release/live/catalogue.json) | No eligible catalogue match. [5/5 recovery checks](artifacts/voice-review/live/recovery.json) passed separately. |
| [Earlier internal frozen tasks](artifacts/diner/discovery/README.md) | 47/48. One thali question returned alternatives. |
| [Earlier regression](artifacts/diner/release/README.md) | 179/180 tasks, 273/273 state checks. |
| [Public timing](artifacts/voice-review/live/official.json) | 2.948 s mean, 4.252 s p95 over 40 tasks. The p95 target is under 4 s. |
| [MCP](artifacts/voice-review/live/mcp.json) | 38 checks, 15 tools, all eight mandatory operations exercised. |
| [Public browser flows](artifacts/voice-review/live/browser.txt) | 18 targeted public checks and 82 local browser workflows. [Physical voice checks](artifacts/owner/2026-12-27.md) were performed by the owner on the preceding version. |
| [Earlier retrieval](artifacts/diner/release/live/retrieval.json) | 100% precision, 81.90% recall at 40, 100% across all pages on 180 labelled queries. |

**Where Genie struggles.** On a harder [six-city phrasing test](https://github.com/Sudharsan-M-16/twiggy-genie/blob/391722f4eff1/artifacts/continuity/field/README.md) the live backend scored **10/24 locally**. An informal greeting can become part of the dish name, and a budget change can lose the previous dish. Repeat the dish and cap together if needed. The 47/48 result above used different questions.

**Release boundary.** The [development build](https://github.com/Sudharsan-M-16/twiggy-genie/blob/4fe945f/artifacts/continuity/field/README.md) reached 24/24 on replay and **19/24** on a reserved internal test. We required 23/24 fresh, so its planner and account changes stayed off the live site. Only the separately tested browser patch shipped. Google sign-in and [delegated checkout](https://github.com/Sudharsan-M-16/twiggy-genie/blob/391722f4eff1/docs/assisted-checkout.md) remain experimental. [Feature status](artifacts/voice-review/README.md) · [72 criteria](artifacts/voice-review/criteria.csv) · [Test evidence](artifacts/README.md)

## How Genie decides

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


Self-hosted Qwen2.5 1.5B proposes a step. FastAPI resolves menu references and uses authenticated MCP tools. PostgreSQL locks and checks the cart, price, exclusions and five-minute preview before placement. Above ₹2,000 the diner also approves the exact total. A client using a public bearer token is responsible for collecting consent.

[Architecture and data model](ARCHITECTURE.md) · [Security](SECURITY.md) · [AI disclosure](AI_USAGE.md) · [Rehearse the code](docs/owner-practice.md) · [Owner checks](artifacts/owner/2026-12-27.md) · [Walkthrough](docs/WALKTHROUGH_GUIDE.md)

## Run locally and test sign-in

On Linux with Python 3.12, uv, Node 24, npm and Make, run these commands from a fresh checkout.

```sh
uv sync --locked
(cd frontend && npm ci && npm run build)
make dev
```

Open [localhost:8000](http://localhost:8000/). The local sample has three cities. The public demo uses all six. The launcher prepares a local PostgreSQL database with sample data. Guests need no login. Use **Sign in → Create account** with unique test details to verify a returning diner. There is no shared login. For chat, configure a local model using [the setup guide](docs/running.md) and [environment example](.env.example).

## Connect an assistant

The live endpoint uses Streamable HTTP at `https://13.239.133.4/mcp`. This example obtains an isolated demo token, lists tools and reads a menu and empty cart.

```sh
uv run --locked python scripts/discover.py https://13.239.133.4 --example
```

[Bearer setup and tool arguments](docs/running.md#connect-an-assistant) · [Reproduce the results](docs/running.md#reproduce-the-results) · [Operations](docs/OPERATIONS.md) · [Data and credits](docs/running.md#reuse-and-credits)

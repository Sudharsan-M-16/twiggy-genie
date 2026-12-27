# Twiggy Genie · development

[Eight owner issues and the cancellation fix](artifacts/continuity/voice/README.md) · [Source comparison](docs/competition-review.md) · [Practice the live version](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f1773f3/docs/owner-practice.md)

**For judging** use [main](https://github.com/Sudharsan-M-16/twiggy-genie/tree/main) and the public build below. This branch has a separate database schema, session handling and assistant experiments. Keep its database separate.

[**Try the live demo**](https://13.239.133.4/) · [Watch a 28-second order](https://raw.githubusercontent.com/Sudharsan-M-16/twiggy-genie/main/artifacts/diner/live/delhi.mp4) · [Judging source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) · [Evidence](artifacts/continuity/README.md)

**“Can we get two different dishes for ₹500?”** In [this Bengaluru search](artifacts/zenith/selection/live/decision/pair-320.jpg), Genie found two dishes from one kitchen for ₹248 and left ₹252 in the budget. Switch between price, speed and spice before adding anything.

Ask by voice or text in English, Hindi or Hinglish across six Indian cities. Orders, payments and deliveries are simulated. Food images are illustrative. Allergy checks use catalogue labels and cannot establish kitchen conditions.

<p align="center">
  <a href="artifacts/diner/release/live/concierge/voice-simulated-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/voice-simulated-390.jpg" alt="Simulated listening state with an editable composer"></a>
  <a href="artifacts/diner/release/live/concierge/checkout-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/checkout-390.jpg" alt="Order review showing one ₹341 portion and ₹58.99 left under the strict limit"></a>
  <a href="artifacts/diner/release/live/concierge/tracking-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/tracking-390.jpg" alt="Placed order, five delivery stages and cancellation control"></a>
</p>

## Try it in a minute

The [six public guest menus](artifacts/continuity/live/cities.json) are available from the current city next to the logo. A new guest city starts a fresh demo. Signed in on the live site, use **My profile → City → Save changes**. The [development UI](artifacts/continuity/city/README.md) also opens this field directly from **Change city**, keeps the old cart on cancellation and blocks switching a saved profile with a filled cart.

1. Open a fresh demo in Chennai. Choose vegetarian and ask “I have a tree nut and peanut allergy. Find me vegetarian food under 300 rupees.” Check the restrictions and expand the tool activity.
2. Add one dish and choose **Review order**. Change the quantity. Check the updated total or the budget refusal. Review again before confirming.
3. See [why the old confirmation fails](docs/WALKTHROUGH_GUIDE.md#show-the-safety-checks-in-90-seconds). The browser shows what changed. A separate MCP client tried the earlier confirmation and received `CART_CHANGED`.

**Live release `fabf1850ced1`** supports guest access, accounts, group meals, repeat suggestions, order tracking and cancellation. Sign in again after refresh to recover a saved account. Use **Review order** if checkout speech asks for another dish. After resetting, clear any old search text and price still shown in Filters.

## What we measured

| Public build | Result |
|---|---|
| [Organizer tasks](artifacts/diner/release/live/official-repeat.json) | **35/40**. All 40 completed, zero detected policy violations. |
| [Five unavailable requests](artifacts/diner/release/live/catalogue.json) | No eligible catalogue match. [5/5 recovery checks](artifacts/diner/release/live/recovery.json) passed separately. |
| [Internal frozen tasks](artifacts/diner/discovery/README.md) | 47/48. One thali question returned alternatives. |
| [Regression](artifacts/diner/release/README.md) | 179/180 tasks, 273/273 state checks. |
| [Public timing](artifacts/diner/release/paths.json) | 3.043 s mean, 4.388 s p95 on the repeat run. |
| [MCP](artifacts/continuity/live/smoke.json) | 38 checks, 15 tools, all eight mandatory operations exercised. |

**Development branch only.** The [checkout, paneer, session and filter fixes](artifacts/continuity/README.md) remain isolated. The [latest candidate](artifacts/continuity/field/README.md) passed 24/24 on a development replay and **19/24** on a fresh internal panel. The release gate requires 23/24 fresh. [Assistant OAuth, limits and owner approval](docs/assisted-checkout.md) and [optional Google login](docs/account-continuity.md) remain isolated.

## How Genie decides

Self-hosted Qwen2.5 1.5B proposes a step. FastAPI resolves menu references and uses authenticated MCP tools. PostgreSQL locks and checks the cart, price, exclusions and five-minute preview before placement. Above ₹2,000 the diner also approves the exact total. A client using a public bearer token is responsible for collecting consent.

[Architecture and data model](ARCHITECTURE.md) · [Security](SECURITY.md) · [AI disclosure](AI_USAGE.md) · [Owner checks](artifacts/owner/2026-12-27.md) · [Walkthrough](docs/WALKTHROUGH_GUIDE.md)

## Run locally

On Linux with Python 3.12, uv, Node 24, npm and Make, run these commands from a fresh checkout.

```sh
uv sync --locked
(cd frontend && npm ci && npm run build)
make dev
```

Open [localhost:8000](http://localhost:8000/). The launcher prepares a local PostgreSQL database with sample data. Use **Sign in → Create account** with unique test details to verify a returning diner. There is no shared login. For chat, configure a local model using [the setup guide](docs/running.md) and [environment example](.env.example).

## Connect an assistant

The live endpoint uses Streamable HTTP at `https://13.239.133.4/mcp`. This example obtains an isolated demo token, lists tools and reads a menu and empty cart.

```sh
uv run --locked python scripts/discover.py https://13.239.133.4 --example
```

[Bearer setup and tool arguments](docs/running.md#connect-an-assistant) · [Reproduce the results](docs/running.md#reproduce-the-results) · [Operations](docs/OPERATIONS.md) · [Data and credits](docs/running.md#reuse-and-credits)

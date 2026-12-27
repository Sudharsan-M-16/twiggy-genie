# Twiggy Genie · development

[Integrated branch review and reproducible checks](artifacts/release-review/README.md) · [Public judging evidence](artifacts/voice-review/README.md)

[Eight owner issues and the cancellation fix](artifacts/continuity/voice/README.md) · [Source comparison](docs/competition-review.md) · [Practice the live version](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f9ab4eb/docs/owner-practice.md)

**For judging** use [main](https://github.com/Sudharsan-M-16/twiggy-genie/tree/main) and the public build below. This branch has a separate database schema, session handling and assistant experiments. Keep its database separate.

[**Try the live demo**](https://13.239.133.4/) · [Watch a 28-second order](https://raw.githubusercontent.com/Sudharsan-M-16/twiggy-genie/main/artifacts/diner/live/delhi.mp4) · [Judging source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/dcf657784711) · [Live evidence](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f9ab4eb/artifacts/voice-review/README.md)

**“Can we get two different dishes for ₹500?”** In [this Bengaluru search](artifacts/zenith/selection/live/decision/pair-320.jpg), Genie found two dishes from one kitchen for ₹248 and left ₹252 in the budget. Switch between price, speed and spice before adding anything.

Ask by voice or text in English, Hindi or Hinglish across six Indian cities. Orders, payments and deliveries are simulated. Food images are illustrative. Allergy checks use catalogue labels and cannot establish kitchen conditions.

<p align="center">
  <a href="artifacts/diner/release/live/concierge/voice-simulated-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/voice-simulated-390.jpg" alt="Simulated listening state with an editable composer"></a>
  <a href="artifacts/diner/release/live/concierge/checkout-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/checkout-390.jpg" alt="Order review showing one ₹341 portion and ₹58.99 left under the strict limit"></a>
  <a href="artifacts/diner/release/live/concierge/tracking-390.jpg"><img width="30%" src="artifacts/diner/release/live/concierge/tracking-390.jpg" alt="Placed order, five delivery stages and cancellation control"></a>
</p>

## What this branch adds

The **local candidate 5d1d31e** lets a connected assistant prepare an order while the account owner keeps purchase approval. Try the [mobile controls](artifacts/assistant-hours/window-390.png). Set per-order and daily limits, require a rolling 24-hour check and allow purchases only during a chosen window in India. An allowed window can span midnight. A purchase arriving at closing time rolls back, including its confirmation and budget debit.

[Connect and test locally](docs/assisted-checkout.md) · [Model, transaction and browser results](artifacts/assistant-hours/README.md) · [Earlier language trials](https://github.com/Sudharsan-M-16/twiggy-genie/blob/c9cb223/artifacts/conversation-review/README.md)

Use an isolated database. The OAuth tests use local clients. A real hosted exchange, a production-scale migration rehearsal and new language qualification remain open. The public site uses bearer tokens. Account continuity, retry IDs, spending controls and the conversational checkout repair remain isolated.

## What judges can run

Open the guest demo, tap the active city to choose from six and ask for vegetarian meals below ₹300 without peanuts. Add one, tap **Review order**, change the quantity and review again. A change invalidates the previous approval. On the public build use the button if checkout speech is misunderstood. Refresh can require signing in again. Reset, recording discard, supported Hindi templates, playback controls and order references shipped in dcf657784711.

The [public results](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f9ab4eb/artifacts/voice-review/README.md) cover 35/40 organizer tasks, zero detected violations and **separate** recovery on five catalogue misses. Mean task time was 2.948 s and p95 was 4.252 s. The [public README](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f9ab4eb/README.md) lists the exact feature boundary and guest access instructions.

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

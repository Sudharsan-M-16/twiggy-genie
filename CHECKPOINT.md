# Continue from 21 Dec 2026 · first milestone

Branch main, [public repository](https://github.com/Sudharsan-M-16/twiggy-genie) created 2026-12-21T05:22:36Z with explicit approval to publish including the brief. No permission for public service deployment, payments, account creation or submission. No organizer data, LLM credentials or selected host. No secrets should be sent in chat. GitHub CLI authenticated. Development hardware has uv, Python 3.12, Node 24, Gitleaks, 16 CPUs and 15 GiB RAM. No local Docker. Existing uncommitted dependency setup preserved at bootstrap. No prior checkpoint. Local server stopped after verification.

## What runs

- 55fca09 schema, fixtures and tests. 98061b2 API, authentication, commerce and official MCP SDK. 5a10652 peanut alias repair and strict input fixes. 33ad0f0 verified baseline and schema contract. 75478bd added CI container smoke. Use git log -1 for the latest documentation checkpoint.
- Read AGENTS.md, docs/MASTER_SPEC.md, docs/requirements/README.md, SECURITY.md and docs/decisions/001-foundation.md. Inspect git status -sb, git log -6 --oneline, git diff, git diff --cached, tests and artifacts. No official results. See README and artifacts/verify.txt, tools.json, baseline.jsonl and synthetic.jsonl. One real synthetic failure and repair captured in docs/walkthrough.
- Run make verify, make audit, make secrets. Run make dev in one terminal, make evaluate in another. The latter creates new disposable demo accounts and orders. Read GET /ready and uv run python scripts/discover.py. CI uses actual PostgreSQL. Keep official files in ignored data/official pending rights. Demo aliases and catalogue classifications require reconciliation.

## Highest-value next slice

1. Prioritize organizer schema and intents if available. Otherwise build M4 and G1, with stricter M5 constraints. Start failing tests for profile-bound state, typed tool allowlist and actual authenticated HTTP MCP traces. Prevent model placement, approval and arbitrary profile changes. Persist pending preview separately from chat. Accept only exact fresh human consent with a distinct high-value step. Test quoted and negated yes, edits, expiry, two users, retries and MCP errors. Do not let an old UI authorize a new transaction.
2. Implement provider-independent bounded adapter, timeout and cost controls. No billable calls. Verify provider terms, availability and limits before configuration. Test doubles only in tests. Build same-origin React/TypeScript chat with honest provider unavailable state, profile, live cart, readable SSE trace, preview, tracking and Playwright. Prove one real model workflow only when authorized and configured.
3. Obtain hosting decision before public deployment. Confirm TLS, persistent DB and cold-start/credit risks through Jan 31. Test external clients, browser and full live gates. Extend evals to independent and organizer data including real model cost. Protect core before bonuses. No locked submission by agent.

Exit next milestone with tested genuine agent-to-MCP requests, human consent path and functional browser evidence, explicitly documenting any missing provider, deployment or official files. Update registry, AI log, checkpoint and evidence on each invocation. Never equate the local synthetic MCP suite with M6 completion.

Final local gate grew to 37 tests and 179/186 branches after adding safety regressions. Earlier CI had one variable minute-rollover branch in app.py. Container CI run 50735065466 passed 31/31 synthetic cases after restart. Docker unavailability is local only. CI includes the container job. Check gh run list -L 2 for the newest result.

## Continuous delivery, second invocation
The permanent directive supersedes all milestone exits. Owner authorized use of existing AWS Free Plan promotional credits for an isolated Sydney EC2 deployment, free machine ACME registration and automatic shutdown after January 31. Never upgrade plan, spend money or submit. Official data still unavailable. PostgreSQL conversation migration, MCP client, chat SSE, stricter cart limits, server-held consent and local structured model adapter passed 43 tests. Synthetic discovery schema snapshot expanded by two tools. Next integrate and verify the web UI, run language evaluations and validate TLS deployment. Check git and evidence for subsequent work.

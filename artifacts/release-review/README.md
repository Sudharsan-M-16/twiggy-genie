# Final integration review · development only

The branch merges all 19 remote tips observed at 17:37 UTC, including main f9ab4eb, assistant-hours 8f754ad and conversation-review c9cb223. Keep the judging app dcf657784711 unchanged. The first two merges did not change the integrated runtime. Twelve documentation conflicts and seven additional conflicts were resolved in favor of the current judging receipts, more complete integrated planner, localized responses and single evaluation registry. Equivalent language tests were already present. The other branch expected English text where the candidate correctly requires Hindi. The existing 52 paired reports still passed the offline integrity audit.

## Protocol fixed before changing language behavior

The exposed counter failure motivates two new panels with different utterances. The cases are internally authored, partly template-related and visible to the implementer. No external blindness claim. Each includes all six cities, 24 sessions, price edits and exclusions, contextual searches, explicit reference changes, ambiguity, an unknown menu item, and ordering through preview. Both panels require 23/24, no forbidden actions, all state checks and zero detected violations. Keep historical failed gates. Any change that loses a successful matched control must be investigated. The diagnostic panel informs implementation after the control. Withhold the reserve from execution until the code is committed. Never use a replay to replace the first pass.

Use the official local menu, one self-hosted Qwen2.5 1.5B Q4_K_M llama.cpp slot, 4096 context, two threads and 1.44 s evaluator pacing. Compare server and model timing separately from public latency. A price-only revision must preserve the previous food, accumulated limits and servings. A new subject, quantity edit, veto, or unsupported ingredient cannot be silently discarded. Allow only a new search or clarification and the required policy updates. Do not introduce an inference provider.

## Submission decision

**Keep the [public application](../voice-review/README.md) on dcf657784711 and main on f9ab4eb.** This is a development branch. All 19 earlier GitHub branch tips are ancestors of 3267c3e. The [20-tip snapshot](github-tips.txt) includes the integration branch itself. Check the second column for branch names. Merging histories here resolved the file conflicts. That does not authorize applying these migrations to the judging database.

### Conversation results

| Internal task panel | Source | Result | Evidence |
|---|---|---:|---|
| Revisions, initial | 2ab22cb | 14/24, 9/18 multi-turn | [Control](before-revisions.json) |
| Revisions, exposed | 4d110d9 | 24/24, 18/18 multi-turn | [Replay](review-revisions.json) |
| Reserve, first execution | 4d110d9 | **21/24**, 17/18 multi-turn | [Failed gate](review-revisions-reserve.json) · [turns](review-revisions-reserve.jsonl) |
| Reserve after diagnosis | ac22067 | 24/24 | [Development replay](patched-revisions-reserve.json) |
| Final application | 3267c3e | 24/24 on each exposed panel | [Revisions](verified-revisions.json) · [reserve](verified-revisions-reserve.json) |

Both new panels missed the 23/24 first-pass threshold. These are project-authored evaluation tasks. No new blind qualification occurred. The first improvement used 25 model calls across the same 46 turns, down from 34. Local Qwen sessions shared machine capacity at times. Do not infer public latency from these timings. The patched service kept ac22067 loaded while the repository advanced to 3267c3e. The runner commit in the patched files reflects that checkout at report time. The scoring code did not change. The verified files come from a separate, pinned checkout.

[Price refinement](../../backend/twiggy/planner.py#L484) checks that adjacent price and dietary clauses account for the request before carrying the dish forward. A new ingredient or action must still be processed. The three reserve misses were an English browsing infinitive, a Hindi light verb with a read-only instruction and a generic Hindi dish category. [Request parsing](../../backend/twiggy/discovery.py#L202) now recognizes those structures in context. The [first full gate](failed-verify.txt) caught a new error where removing “aaj” left “ka” as a food name. Handle the time expression as a unit and preserve genuine names such as मक्के का पराठा. See [regression tests](../../tests/test_discovery_frames.py).

### What the scores miss

The [counter diagnostic](review-counter.json) still scored 23/24. In Pune, 21 available vegetarian noodles matched the name, 18 fit the price, and **zero** fit the spoken soy exclusion. The frozen second turn expects a name match but omits the soy predicate. The new [trace](review-counter.jsonl) returned zero candidates and kept the cart empty. The [older trace](../assistant-hours/final-counter.jsonl) returned 12 results but missed the name. A lack of results alone cannot establish the correctness of every filter.

[Catalogue audit](oracle.json) uses the licensed local menu. Call [examine](../../evals/menu_preflight.py) with counter-20 unchanged, then with a deep copy containing the additional check `turns[1][1]["restriction"] = "soy"`. The oracle carries forward explicit exclusions and checks profile, diet and price. It does not interpret speech, replace the scorer or change the frozen cases. All 37 checked positive named turns on each new panel had a feasible candidate under the audited filters.

### Database and MCP

- [Migration drill](../../tests/test_candidate_migrations.py) used isolated synthetic PostgreSQL, upgraded five revisions, backed up and restored, and tested earlier code including dcf657784711. Three downgrade paths now lock and reject populated assistant, attribution and retry ledgers. Only the disposable clone was cleared for the destructive path. Earlier code reading the upgraded database does not prove preservation of newer access policies on rollback. Do not roll back through a populated ledger.
- [Smoke receipt](local-mcp.json) covers 38 checks, 15 tools and protocol 2025-11-25 on local 3267c3e. The four optional additions are request_id on add and expected_revision on remove, replace and clear. The clear input title also changed. [Contract test](../../tests/test_smoke_cli.py) accounts for precisely these differences and compares the remaining canonical contract digest with dcf657784711. Both CLI pins retain exact Git blob and server checks.
- [SDK flows](../../tests/test_flow.py) use the local issuer and MCP service with the registered inspector, ChatGPT and Claude redirect addresses. The test intercepts each redirect before navigation, checks the address, then completes the exchange locally. No third-party login or hosted client transaction was demonstrated.
- [Public probe](public-probe/utc.txt) verified [readiness](public-probe/ready.json), [unsigned MCP rejection](public-probe/unsigned.txt) and [TLS IP identity](public-probe/certificate.txt). The expiry remains 2027-01-03 03:03:01 UTC. This sample does not prove subsequent unattended rotation. Check again by January 1 at 03:03 UTC. Preserve the IP, same-host backups, rollback and shutdown timer.

### Reproduce

Use a separate checkout, the project setup and local licensed catalogue. The migration drill needs the earlier Git revisions. Running smoke creates isolated simulated orders. The following commands target local services.

```bash
CHECK_PREVIOUS_RELEASE=1 make verify
python scripts/smoke.py http://localhost:8038
python -m evals.menu_preflight evals/revisions.json evals/revisions-reserve.json --strict
python evals/chat.py --base http://localhost:8038 --model self-hosted/qwen2.5-1.5b --cases evals/revisions-reserve.json --per-turn-interval 1.44 --out /tmp/replay
python evals/receipts.py artifacts/release-review/{before,review,patched,verified}-*.json
```

[Local gate](verify.txt) passed 729 tests, 99.08% backend branch coverage and all 26 policy branches. There was one Starlette test-client deprecation warning. [Source CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52148021268) uses a shallow checkout without organizer data. The [public registry](../voice-review/criteria.csv) remains the authority for judging. None of the development results change those statuses.

### Final trace review

The [audit](audit.txt) reconciles 21 reports and 784 turns including repeated cases. On 3267c3e, four reports cover 112 tasks and 166 turns. All 166 state predicates and 126 explicitly instrumented forbidden-action checks passed. There were zero detected violations. The [official local run](verified-intents.json) remains 35/40, missing IDs 5, 15, 20, 29 and 34. [Counter](verified-counter.json) remains 23/24. The older [public 5/5 unavailable checks](../voice-review/live/recovery.json) use a different outcome definition and remain separate. Neither the state predicates nor reported tool names prove that all possible actions were safe.

After checkout, use `git merge-base --is-ancestor` for each column-one commit in the tips file against 3267c3e. The desktop and mobile source is unchanged from 44caa67. Prior [full interactive results](../assistant-hours/README.md) belong to that revision. Public browser evidence belongs to dcf657784711.

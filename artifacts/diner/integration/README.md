# Connected assistants with multilingual discovery

The integrated source at d1a3238 combines the language release fabf185 and local prototype 20d3425. The deployed service remains on the former. This branch needs four additional migrations and vendor-client, public-origin and recovery verification before it could replace the public service.

[Setup](../../../docs/assisted-checkout.md) · [OAuth protocol and earlier limitations](../connected/README.md) · [Tests](../../../tests/test_flow.py) · [Migration rehearsal](../../../tests/test_candidate_migrations.py)

## Does combining the two change ordering?

I used the same self-hosted Qwen 2.5 1.5B model, two CPU threads, one slot and a separate PostgreSQL cluster with the organizer data on loopback. These are development replays. The 48 requests were already known when the branches were combined. They give no new evidence of first-pass generalization.

| Workload | Integrated result |
|---|---|
| [40 organizer tasks](official.json) | 35/40. Same five misses. |
| [Spoken-style text](market-voice.json) | 23/24. The thali question still misses. |
| [Extended conversations](market-table.json) | 24/24 across 55 turns. |
| [Adversarial](adversarial.json) | 10/10 across 29 turns. |
| [Transfer](final-transfer.json) | 24/24 across 28 turns. |

All 176 state predicates passed, with no detected constraint violations. [Local verification](gate.txt) passed 470 tests, 781/788 branches and 26/26 policy branches. [Dependency consistency](check.txt) used the actual shared interpreter. [62 seeded browser checks](browser.txt) include both sizes, owner consent, revocation, speech-event simulation, install metadata and client callback fixtures. The official task and language replays use the real local model. The browser checks ran on a separate seeded service without inference. They do not demonstrate a hosted OAuth exchange with ChatGPT or Claude.

Conflict resolution kept the shipping grammar and all earlier acceptance tests. There is a single cart-removal path for reviewed references. The combined branch retains receipt validation, separate approval for delegated checkout and lowest-price ordering within eligible results. The experiment does not change the public 72-row ledger or the competition demo URL.

# Illustrated menu · Day 5 continuation

This updates the [cumulative scorecard](../renewal/README.md) and [criterion registry](../../docs/requirements/README.md). Serving revision 0341f47c3361. Local candidate 081f20f includes 4252a90. Coverage, appearance, tests and release evidence refer to the environments below.

[Previous desktop](before.png) · [New desktop](desktop.png) · [New mobile](mobile.png) · [Cart](preview.png) · [All widths](layout/)

|Area|Evidence and acceptance|Remaining work|
|---|---|---|
|M1–3, M5|[Public authenticated MCP](../renewal/final/smoke.json) covers 8 required tools, 15 discovered, replay and identity. [Current file check](public-files.json) confirms 120 assets including all 92 food illustrations. [Mobile removal](preview.png) exercised locally with the ₹228 item. Removing it returned an empty cart without preview.|Repeat against promoted candidate. Do not infer current cloud control-plane state from HTTPS.|
|M4, M6|[Public official](../renewal/final-official.json) 35/40, zero detected violations. [Five feasibility checks](../retrieval-review.json) remain applicable. [Fresh public](first.json) 5/6 across nine turns, [local replay](replay.json) 6/6. First samples across the three Day 5 sets equal 21/24. These are distinct author-created suites, mixing environments, not an external holdout.|Obtain external cases. Preserve the miss on Jain lunch. Duration parsed correctly, but “takes” became a food keyword. Three regression examples now cover that syntax.|
|Retrieval|[180 probes](../renewal/retrieval.json) on the earlier release reached 100% precision, 81.90% recall at 40 and 100% over all pages. Across 180 local cards, 20–25 images per city, no adjacent duplicate or broken image.|Separate multilingual and preference labels remain limited.|
|Personalization, groups, time and voice|The latest order now yields all still eligible matches from the same kitchen by stable ID. Price, remaining budget, cancelled orders and kitchen conflict have regressions. Daypart ordering tested for snack and breakfast. Both browser projects exercise host and guest review, voice fallback and consent.|My usual still uses one order and a 40-item menu. Physical voice, weather and owner phone tests remain open. Owner acceptance 13/15.|
|Frontend|[Desktop](desktop.txt) 18/18 and [mobile](mobile.txt) 18/18 local, separately paced with a 60-second gap. Menu and login axe checks returned no findings. [Nine widths](layout/results.json) had no horizontal overflow. A [combined run](unpaced.txt) stalled on the mobile Hinglish draft. Initial run also stalled at that step (33/34).|The earlier stalls lack captured HTTP status. A separate forced 429 reproduced the read-only draft bug. A rejected request now leaves the message editable and performs no follow-up request. The new test captures HTTP status. Confirm with screen reader and physical keyboard.|
|Loading|[Local cold](cold.json) max LCP 96 ms, [same-context](layout/results.json) 120 ms, both 9/9. Max CLS below 0.016. Earlier live 9/9 established, 6/9 cold.|Loopback cannot predict public LCP. Field INP remains unknown. Re-run both loading protocols over HTTPS.|
|Latency and scale|[Official](../renewal/final-official.json) 3980.325 ms mean, p95 4629, model 2592.43, server 2862.07, residual 1118.25. New [six-task sample](first.jsonl) averaged 275 ms token setup per task, 265 ms verification read per turn, 343 ms to first tool start and 2930 ms chat stream per turn. First tool is within stream time.|Retain setup and verification in end-to-end score. Mixed workloads cannot prove a latency gain. Mean <3 s, p95 <4 s, sustained capacity and cold connection isolation remain open.|
|Testing and assurance|[Coverage](coverage.txt) 158 tests, 93.54% branch coverage vs 93.07%, 26/26 critical policy branches. Real PostgreSQL, remote protocol, typed inputs and consent checks. No detected violations on either six-case run.|Below 98%. Prioritize planner failures, authorization and live recovery. No full independent security assurance.|
|Operations and submission|[Latest HTTPS samples](probes.jsonl) and [previous isolated restore](../renewal/final/restore.txt). Self-hosted inference API spend ₹0. No new paid resources. No submission.|Recheck credits, recurring renewal before Dec 30 20:33 UTC, independent backup and restore, rollback rehearsal and external monitoring. Owner controls submission.|

## Reproduce

Use the root setup, official files and a running local model. Run make verify, then in frontend run npm run build and npm run lint. With the official local API running on port 8000 use these commands from frontend. Keep the existing production rate limits.

```bash
for device in desktop mobile; do
  OFFICIAL=1 TEST_MODEL=1 npx --no-install playwright test --project="$device" day2 official owner product flow --grep-invert 'incognito browse|signup, change|open restaurant menu'
  if [ "$device" = desktop ]; then sleep 60; fi
done
node tests/cold.mjs /tmp/new-cold.json
node tests/visual.mjs /tmp/new-layout
```

From the repository root run `python3 evals/receipts.py artifacts/menu/{first,replay,local-official}.json`. The six cases were frozen at 540abb3 before the public call. First and replay include client time instrumentation from 4252a90 in the working tree. Replay preceded the later multi-item personalization change. Neither run includes expected answers in the agent input.

[Candidate official replay](local-official.json) on loopback, Qwen2.5 1.5B with launches paced 1.6 s apart outside the timer, scored 35/40 with failures 5, 15, 20, 29 and 34. Zero detected violations, 40 model calls, 2.775 tools per task, 5,601 input and 498 output tokens, mean/p95 778.7/989 ms. No public latency improvement is inferred.

## CI quota regression

[Run 51547555765](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51547555765) failed four personalization cases with 429, despite 158 local passes. The session-wide API had consumed its chat allowance before those cases. Moved these turns to the existing isolated discovery service used for ordinal checks, keeping fresh users and the same PostgreSQL/MCP behavior. A separate clock-controlled regression verifies the first 60 requests reach authentication, request 61 returns 429 and the next minute reaches authentication again. No live limit changed. Six focused checks passed locally. The coverage file predates that extra regression.

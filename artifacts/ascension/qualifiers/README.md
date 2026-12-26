# Serving release · 759e74333eea

**Freeze the [public concierge](https://13.239.133.4/) for judging.** The 26 December 2026 UTC promotion repaired three reproducible language failures. The two runtime changes are in [agent.py](../../../backend/twiggy/agent.py) and [planner.py](../../../backend/twiggy/planner.py). The new evidence and tests leave the deployed build unchanged. Retain 324afdb84a5e for immediate rollback.

[72 individual criteria](../criteria.csv) · [Previous release and experiments](../README.md) · [Seven-source comparison](../comparison.md) · [Owner practice](../../../docs/WALKTHROUGH_GUIDE.md) · [Operations](../../../docs/OPERATIONS.md)

## Measured decisions

| Dimension and gate | Prior release | Current evidence and status |
|---|---|---|
| Supplied official tasks, all feasible | 35/40 | [35/40 public](live/official.json) and [35/40 local](official.json). 40 completed, 40 state checks, zero detected violations, 2.775 tools and one model call per task. [Five catalogue misses](../catalogue.json) remain. No hidden-test claim. |
| Fresh generalization | [9/12 public](../context/live/last-mile.json), [9/12 local reproduction](before.json) | [12/12 public replay](live/last-mile.json), [12/12 local replay](last-mile.json). [Six distinct frozen tasks](../../../evals/qualifiers.json) passed [6/6 local first pass](qualifiers.json) and [6/6 public replay](live/qualifiers.json). Self-authored, related domains, no independent human grading. |
| Multi-turn and multilingual utility | 8/8 framing and 6/6 table | [8/8 framing](live/framing.json) and [6/6 table](live/table-check.json). Across these and the two preceding public transfer replays, 32/32 tasks and 58/58 state checks with no violations detected. Keep replays separate from original scores. |
| Precision, recall at 40, all-pages recall, abstention | 100%, 81.90%, 100%, 75/75 | [180 public checks](live/retrieval.json) maintained all four. Pooled hits 2,217/2,707 equal the sum of per-query page caps over eligible results. No unknown or unsafe rows. The [audit](../../../evals/receipts.py) checks completeness and recalculates metrics. |
| MCP and transaction integrity | Eight mandatory and 15 discovered | [Inspector](live/inspector.json) discovered 15 schemas and read the cart. [Protocol suite](live/smoke.json) exercised all eight mandatory tools, identity, peer isolation, origin, exclusions, expiry-sensitive approval flow, replay, wrong amount, concurrent placement and cancellation. [One edit committed](live/edit-race.json) and one stale write refused. |
| Personalization, group, history | Prior two-line recovery checks | [Two-line repeat](live/repeat_check.json), [empty history and kitchen conflict](live/cart_recovery.json), guest contribution and host approval passed. Two overlapping invocations of the recovery scripts used separate simulated sessions. The files retain the last successful output for each. Count each once. |
| Test depth and policy | 251 local, 98.62%, 26/26 | [Serving gate](gate.txt) 253 local, [CI 51929338456](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51929338456) 251 plus 40 browser checks, [CI excerpt](ci.txt). [Evidence gate](package-gate.txt) 256 local. 643/652 branches and all 26 policy branches. Two local checks use private organizer inputs. One test-client deprecation warning. |
| Security | Bounded threat-model tests | [Current controls](../../../SECURITY.md) and [smoke](live/smoke.json). No unresolved critical or high finding identified within these checks. No external penetration-test or universal safety claim. |
| Judge readiness | 13/15 owner acceptance | Still 13/15. Record actual phone speech input and audible output separately. The 72-row ledger includes 49 mandatory rows with cumulative verification. Overall 58 verified in scope, three tested, ten implemented, one blocked on owner submission. |

### Why the change was promoted

The original failures occurred before checkout. A comma prevented a price-only correction from repeating an eligible search. “Good” in a lunch suggestion and “limit” following a minute value became mandatory dish tokens. [One-change controls](../context/live/contrast.json) isolated the difference. Commit 1f78900 froze the next six cases before implementation. The repair restricts normalization to meal framing and time expressions with an extracted ETA, leaving names such as “Good Earth” intact. No model or authorization configuration changed.

On the same local model and 22 turns, mean time went from 1052.25 to 954.58 ms with 12 then 11 planner calls. Both p95 values were 1871 ms. In [veto](live/last-mile.jsonl), the previously unreachable first addition now produces a ₹92 preview. The contradictory refusal and subsequent “Yes” both call only view_cart. This distinguishes valid abstention from a search which happened to fail.

## User journey and loading

[Desktop](live/screens/welcome-1440.jpg) · [Mobile](live/screens/welcome-390.jpg) · [Tablet](live/layout/768.jpg) · [Checkout](live/screens/checkout-390.jpg) · [Tracking](live/screens/tracking-1440.jpg) · [All 16 captures](live/screens/)

* [Desktop first run](live/desktop.txt) passed 30/33. Three extra scenarios assumed Pepper Idli or Copper Leaf, which belong to the synthetic fixture. The updated public checks price two portions from a real card, inspect the removal request, require the preview to disappear, verify checkout and cancellation, and check every visible menu row belongs to the selected kitchen. [3/3 targeted desktop reruns](live/desktop-controls.txt) passed. [Mobile](live/mobile.txt) passed 33/33 with those checks. [10/10 affected local browser tests](fixture-ui.txt) retained synthetic assertions. The original desktop failure log is preserved.
* [Layout inspection](live/layout/results.json) found no overflow at nine widths, no broken images, 180 cards in six cities, 20–25 unique illustrations per city sample and no adjacent repeats. [All 116 public files matched](live/files.json), including 92 food images. The mobile transaction sheet makes the amount and deadline visible. Expanded comparison adds scroll. Reduced motion, keyboard fallback, focus and sampled axe checks passed. Manual assistive-technology review remains open.
* Cold Chromium contexts improved from 17/18 to [9/9](live/cold.json) and [9/9](live/cold-repeated.json) at 320–1920 px, with respective median / maximum LCP of 1396 / 1480 and 1344 / 1648 ms. Maximum CLS 0.00914. Longest sampled interaction 32 ms. Field INP is unknown. Bundle bytes matched the previous release. Different network timings prevent attributing this improvement to code.

## Performance, operations and residual risks

[Official traces](live/official.jsonl) give 3689.75 / 3635.5 / 4410 ms mean / median / p95 against the preceding 4024.1 / 4178.5 / 4807. Targets below 3000 and 4000 are open. Planning rose from 2628.93 to 2819.43 ms. Setup was 65.5 ms, tools 190.68 ms and server total 3081.8 ms. Outside-server time fell from 1140.72 to 607.95 ms. First tool event median was 198.5 ms. The first request took 12,772 ms including 11,473 ms planning. It stays in the result. Its cause has not been isolated. The local official mean / p95 was 833.7 / 1108 ms. The one-slot [public sample](live/pair.jsonl) took 4560 ms alone and 3886 and 6244 ms in a pair. Sustained public capacity remains unknown. Prioritize a controlled cold-model comparison and admission timing before any model change.

[Deployment](live/restore.txt) verified the rollback manifest, fresh isolated restore, unchanged migration, database counts, services and timers. [AWS MCP](live/host.json) verified healthy Sydney t3.small status, active Free Plan, USD 156.08 credits and temporary rule revocation. The existing unrelated /32 remains. ₹0 inference API cost, no new service or cash commitment. [Five HTTPS probes](live/probes.jsonl) passed. A [second series](live/pre-freeze.jsonl) and [all 116 public file hashes](live/files-recheck.json) passed again at 14:18 UTC. [Certificate](live/certificate.txt) matches the IP through 30 December 20:33:35 UTC. Recheck issuance before 29 December UTC. Daily backups share the host. Off-host custody, an external monitor, live failback drill and guaranteed service through 31 January remain open. See [operations](../../../docs/OPERATIONS.md) for the stop timer and rollback. The predecessor [full delivery timeline](../context/live/lifecycle.jsonl) and expiry check used unchanged commerce and tracking code. This build exercised live tracking and cancellation.

## Verification

Run from the repository root. The first two commands read only committed receipts. The third requires local dependencies. The last two contact production without mutating user state.

```sh
python3 evals/receipts.py artifacts/ascension/qualifiers/live/{official,last-mile,qualifiers,framing,table-check}.json
python3 evals/phases.py artifacts/ascension/qualifiers/live/official.json
make verify
uv run --locked python scripts/probe.py https://13.239.133.4 759e74333eea
uv run --locked python scripts/check_release.py
```

The [build manifest](serving.sha256) covers runtime sources and generated public files. The repository stores no organizer data or deployment key. Use [submission materials](../../../docs/submission.md) only after owner review.

# Day 2 verification · 22 December 2026

|Dimension and goal|Evidence|Remaining gap|
|---|---|---|
|Intelligence, all feasible intents|[Final public](final.json) 35/40, zero detected constraint violations, 2.775 MCP calls per task, 40 model calls, 5,321 input and 605 output tokens. Self-hosted inference API ₹0. Host credits separate.|5, 15, 20, 29, 34 still fail. [Catalogue review](../retrieval-review.json) found no qualifying matches. Case 5 also conflicts with the supplied spending cap. No adjusted score.|
|Retrieval, preserve precision and maximize recall|[Existing deterministic retrieval](../day2/pages.json) 180 queries, precision 100%, 75/75 empty cases correct. Micro recall@40 81.90% equals sum of min(40, relevant count) divided by total relevant count. Paging retrieved 100%.|Fixed relevance labels and cities. This audit did not remeasure the full retrieval matrix on public chat.|
|Evaluation integrity, reproduce aggregates|[Local official](local.json) 35/40. Initial [owner](owner.json) 5/8 and [transfer](transfer.json) 0/8 include HTTP failures. [Owner repeat](owner-repeat.json) and [transfer repeat](transfer-repeat.json) both 8/8, ten model calls each.|Initial HTTP status unavailable. Rate limiting plausible. Future errors capture status. Missing token records retain null.|
|Grounding, preserve references across turns|[Fresh local Qwen set](postfreeze.json) 7/8, multi-turn 5/6. The planner treated “Now” as food after a diet change. After correcting query extraction the [development repeat](regression.json) passed 8/8 including 6/6 multi-turn. Both 21 turns.|Fresh independent replication still needed. No claim of unseen success from a repeat.|
|Performance, mean under 3 s and p95 under 4 s|Public mean / median / p95 seconds [prior](../owner/official.json) 4.097 / 3.970 / 4.787, [intermediate](public.json) 3.892 / 3.883 / 4.422, [final](final.json) 3.956 / 3.946 / 4.390.|Both targets missed. Final tool durations sum to 7.597 s over 40 tasks. Remaining wall time includes HTTP and inference. Network and machine variability limit causal claims.|
|Acceptance, protect checkout and state|[Full gate](verify-final.txt), [public browser](browser-final.txt) 4/4 desktop and mobile, [earlier browser](browser-3220b1f.txt) 6/6. Profile edits clear stale substitutes. Scoped ordinals use visible IDs validated against authenticated results. Added concurrent turn, independent login and invalid scope checks.|Targeted browser rerun. Full suite first hit 429 sharing a test server. Isolated ordinal tests in a separate process with the same rate limits.|
|Public release, authenticated HTTP|[Readiness](final-ready.json) 8f21351d396f, 60 matching [file digests](final.sha256), [MCP client](smoke.json) 15 tools discovered, all eight mandatory tools called, stale, unsafe, unapproved and replayed requests rejected. [Release CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50972311316).|Point-in-time checks. Continued availability depends on host and credits.|

[Local Qwen prompt comparison](prompts.json) measured action selection over 18 inputs. Existing 14 correct at 364 ms mean, brief 12 at 327 ms, router 13 at 424 ms. Kept existing prompt. Exact ordinal additions can skip inference and still require separate checkout consent.

Recalculate aggregate records from the project root with Bash. This does not call a model or rescore the original oracle.

```bash
python3 evals/receipts.py artifacts/day2-audit/{local,owner,owner-repeat,transfer,transfer-repeat,postfreeze,regression,public,final}.json
make verify
```

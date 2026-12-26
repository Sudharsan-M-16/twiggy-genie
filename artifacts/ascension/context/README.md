# Conversational context · 26 December 2026 UTC

The first public concierge passed the organizer benchmark's feasible cases but failed six everyday discovery tasks. Every initial miss led to an alternative list. A search which returns substitutes for an available meal is still a utility failure.

| Sample | Protocol | Outcome |
|---|---|---|
| [First observation](../live/table-check.jsonl) on 6ed744c4076d | 6 tasks, 13 turns in six cities. Frozen at 186deec | 0/6, 13/13 state predicates, zero detected violations. The original runner omitted the additional raw-file check on this new dataset. |
| [Development replay](replay.json) | Same inputs, local self-hosted model, raw catalogue cross-check enabled | 5/6. A question embedded in another request left “what” as a required dish word. |
| [Separate first pass](framing.json) | Frozen at fe1a005 before repairing discovery. Local, eight tasks including a deliberately unavailable dish, 14 turns | 8/8. These are self-authored cases. They share themes and the same evaluator. |
| [Earlier holdout replay](followup.json) | Same 30 turns as the [first pass](../holdout.json) | 10/12 to 12/12 after repair. The second result is development evidence. |
| [Completed repair](final.json) | Same six tasks as the original public failure | 6/6 locally with no detected violations. The 42-turn [portion regression](arithmetic.json) remained 12/12. |

## What changed

An earlier query builder treated every unknown word as a required food term. “Early” or “same restrictions” could remove every match. Devanagari combining marks were split by word extraction, and someone else's dietary example could become the main query. The repair recognizes bounded occasion phrases, translated meal periods and a separate third-party preference clause before an explicit request. Remaining named food modifiers are retained, including unknown names. Unknown dishes must still yield no direct result. The full input still supplies restrictions and vetoes. The operating profile and server policy remain authoritative.

An explicit budget-only correction can reuse the last discovery, including serving count. Relative quantity edits remain bounded and revision checked. A complete polite doubling request is distinguished from a dish name containing “double”. None of these routes grants order approval.

## Reproduction and limits

Use the setup in the [repository README](../../../README.md). Use one idle model slot, two threads and Qwen2.5-1.5B. Supply the unmodified organizer catalogue locally. Select a new output prefix on each invocation. Run `uv run --locked python evals/chat.py --model self-hosted/qwen2.5-1.5b --cases evals/table-check.json --out /tmp/twiggy-fresh-label`. To check receipts offline run `python3 evals/receipts.py artifacts/ascension/context/{replay,final,framing,arithmetic,followup,official}.json`.

The pre-commit local runs record runner fe1a005 plus the changes being tested. Replay, followup and framing preceded the last embedded-question repair. Final and arithmetic include that repair. The resulting server was committed as 324afdb. The [first official attempt](rate-window.json) completed 15/40 before 25 HTTP 429 responses. The harness had scheduled a wall-clock minute boundary while the limiter uses monotonic minutes. A fresh local window yielded [40 completed](official.json). On a local shared clock, wait for the next monotonic window or reserve time per turn outside the measured task. No server limit was changed.

The vocabulary is bounded. Arbitrary scheduling, requests involving multiple diners with differing requirements and unknown colloquialisms can still fail. The first-pass evidence cannot predict private judging scores.

## Post-release transfer

The [first public pass](live/last-mile.jsonl) of e132041 was 9/12, with four of six multi-turn tasks passing. All 22 cart-state checks matched, and the evaluation detected no violations. No food matched the extracted terms “limit” or “good”. An anchored correction parser missed punctuation after “Actually”. The resulting empty search on the veto scenario left no item to confirm. That observation alone cannot establish safe behavior with a pending purchase.

A [diagnostic control](../../../evals/contrast.json) changed one token or punctuation mark per failed case. On the same public release the [three controls](live/contrast.jsonl) passed. In the Delhi case a ₹92 line received a preview, “Yes, but do not buy it” removed the preview, and the next “Yes” only read the cart. Neither turn invoked placement. These are intentionally easier controls after inspection, excluded from fresh scores. Reproduce with the release in this directory and compare both JSONL files, including route, quantity and preview. Re-run the original twelve without changing their predicates after any repair.

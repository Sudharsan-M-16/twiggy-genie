# Meal questions around a time or occasion

The two known misses in separate suites involve temporal and conversational framing. Freeze these 24 new internal questions and 37 turns in six cities before implementing or executing the experiment. The author has seen the requests. The two previously observed misses are development controls and stay outside this score. The draft catalogue preflight found that only 25 of 43 Delhi options fit twice within ₹650. Before any model run, increased that synthetic profile cap to ₹1,500 to permit any eligible first result. Both checks are kept.

Compare the deployed language source from fabf1850ced1 against a candidate on the same local Qwen model, single slot, 2 CPU threads, temperature 0, 4,096 context, and organizer catalogue. Require at least 23/24, no regressions in the paired cases, correct state throughout and no forbidden operations or detected violations for future release consideration. Preserve initial results. No tuning on these new questions. Recheck known failures separately. Passing does not authorize promotion. Keep the deployed backend and judging URL unchanged.

## Decision · December 27 UTC

Keep [fabf1850ced1](../release/README.md) as the submission build. This branch is a local experiment. The candidate met the language threshold. Three families of indirect phrasing still expose limits, and this commit has no public performance or end-to-end verification. The five [06:00 UTC production checks](production-check.jsonl) tested fabf1850ced1. All five verified TLS, readiness, the model, revision and unsigned MCP rejection. The presented certificate still expires December 30 at 20:33:35 UTC. Check again by December 29.

### A question can have food on one side and constraints on the other

“Which thali would you recommend for lunch?” previously returned alternatives. The original parser expected the request verb at an edge. Now [the parser](../../../backend/twiggy/discovery.py) removes a bounded intervening predicate while keeping qualifiers on both sides. [Planner scope](../../../backend/twiggy/planner.py) distinguishes an occasion such as “before the flight” from a reference to a previous order. The unshortened request remains available to restriction and action checks. The [replay trace](selected/market-voice.jsonl) for market-voice-08 contains one cart read, one restaurant search, five direct results and no preview.

| Local first exposure | [Control](control/dining-questions.json) | [Proposed](selected/dining-questions.json) |
|---|---:|---:|
| Tasks | 12/24 | 23/24 |
| Multi-turn subset | 8/10 | 10/10 |
| State checks | 37/37 | 37/37 |
| Forbidden operations / detected violations | 0 / 0 | 0 / 0 |
| Model / tool calls | 24 / 94 | 23 / 87 |
| Mean / p95 per task | 564 / 1,285 ms | 547 / 894 ms |

[aaeb61e](https://github.com/Sudharsan-M-16/twiggy-genie/tree/aaeb61e) froze the [requests](../../../evals/dining-questions.json) with the main runtime. [0153f72](https://github.com/Sudharsan-M-16/twiggy-genie/commit/0153f72) changed the parser, planner and tests. Each arm used a fresh isolated local instance, one self-hosted Qwen 2.5 1.5B process and the same 1.44 s minimum interval per turn. Twelve successes retained, eleven gains and one shared miss. “I’m craving dosa after class” left extra query terms and returned three alternatives, no matches, no preview and an empty cart. Keep that miss. This is a small internal test of targeted language, with one pass per arm. It cannot establish public latency, blind generalization or a competitor ranking.

### How broad is the change?

[da2af9b](https://github.com/Sudharsan-M-16/twiggy-genie/commit/da2af9b) fixed [eight templates](../../../evals/frame_audit.py) before applying them to every distinct case-folded menu name. This diagnostic compares the search terms with a direct lookup and checks routing, a ₹399.99 maximum and peanut exclusion. It does not run inference, search the database, certify allergy safety or measure end-to-end user success.

| Phrasing, each with a price and peanut restriction | [Main](frames-main.json) | [Candidate](frames-question.json) |
|---|---:|---:|
| Direct and polite requests | 460/460 | 460/460 |
| Inverted recommendation, availability and shared meal | 0/690 | 690/690 |
| Indirect, conversational and code-switched with trailing constraints | 0/690 | 0/690 |

All 1,840 transformations per arm retained the price and exclusion. There are only eight distinct sentence patterns. A repeated failure across 230 names reflects a framing problem. The Hinglish pattern kept the read route but lost name equivalence. Next, test whether parsing constraints separately from their position can preserve unknown dish modifiers and action vetoes. Use new held-out phrasings and test both search utility and forbidden operations.

### Regressions and interruptions

* [Organizer](selected/official.json) 35/40 with all 40 state checks and no detected violations. IDs 5, 15, 20, 29 and 34 remain misses. Keep the denominator and [earlier recovery diagnostic](../release/live/recovery.json) separate.
* [Spoken-style text](selected/market-voice.json) and [extended](selected/market-table.json) 48/48 on replay with all 79 state and forbidden-action checks. These are development repeats.
* [Thirteen suites](panel.json) 179/180, 58/58 multi-turn and 273/273 state checks, zero detected violations. The remaining [sweet](selected/zenith-public.json) results predicate failed. The independent [CSV census](../../day4/cities.json) found zero dessert-family dishes in 500 Mumbai entries.
* The [first transfer attempt](selected/final-transfer.jsonl) after an unpaced official run completed 18/24. Six HTTP 429 responses had no recorded steps, tools or model calls. No rate limits were changed. A [complete restart of that suite](recovered/final-transfer.json) in a fresh isolated runtime passed 24/24. [Adversarial](recovered/adversarial.json) passed 10/10. The panel uses that whole repeat plus eleven resumed suites and the prior complete zenith-public trial. No successful rows were spliced into a failed run.
* [Receipt checks](../../../tests/test_question_evidence.py) reject incomplete runs, replacement of a completed run, application faults relabeled as throttling and mismatched replay conditions. The [release summarizer](../../../evals/release_summary.py) requires explicit recovery selection. Historical public scores remain unchanged.

### Reproduction

Run from this branch's root. The first three commands need no catalogue. The final two require the licensed local CSV under data/official/twiggy_genie_v1. Set MAIN_BACKEND to the absolute backend directory from 2197f50.

```sh
uv run --locked pytest -q tests/test_question_evidence.py tests/test_frame_audit.py
q=artifacts/diner/questions
python3 -m evals.release_summary "$q/selected" --recovery "$q/recovered" | diff - "$q/panel.json"
PYTHONPATH="$MAIN_BACKEND" uv run --locked python -m evals.frame_audit | diff - "$q/frames-main.json"
PYTHONPATH=backend uv run --locked python -m evals.frame_audit | diff - "$q/frames-question.json"
```

The [local engineering gate](gate.txt) passed 467 tests, 708/712 branches and 26/26 policy branches. The framework warned about a deprecated test client dependency. [Playwright](flows/browser.txt) passed 36 desktop and 36 mobile checks on loopback with the organizer menu and real local model. The initial browser launcher ended before Playwright began. The complete run used a separate temporary directory. Browser speech tests use simulated events. Physical recognition and audible playback still require the owner.

# Can a request keep its restrictions after the verb?

## Protocol before implementation

The [question experiment](../questions/README.md) exposed three families of lost query terms. Use the original eight frames for development. On a local copy of c627adf and the final language candidate run [24 new internal conversations](../../../evals/spoken-qualifiers.json) with 35 turns, four sessions per city. No tuning on this set. The author has seen the examples. Opening lines were checked for exact repetition against existing evaluation JSON. Follow-ups and individual constructions may overlap. The [supply check](supply.json) verifies eligible names before inference.

Require at least 23/24, no lost successes, all state checks, no detected violations or forbidden actions. Preserve partial results if any threshold fails. Record both first runs before analysis. Use the same official menu, self-hosted Qwen 2.5 1.5B with two threads, 4,096 context, one slot, temperature zero and 1.44 s spacing. Separate temporary databases. The older 24-question, market, transfer, adversarial and official tasks are regressions. Report parser transformations independently from endpoint outcomes. Keep the published application unchanged during the study.

## Hold the candidate

The [control](prior/spoken-qualifiers.json) used the language runtime from c627adf, after merging the main documentation. It is a local experiment, **not** a score for public fabf1850ced1. [a463c48](https://github.com/Sudharsan-M-16/twiggy-genie/tree/a463c48) froze the cases, and [a4dde20](https://github.com/Sudharsan-M-16/twiggy-genie/commit/a4dde20) changed the language implementation. The [candidate](revised/spoken-qualifiers.json) kept five successes, gained sixteen and missed three. **21/24 falls short of 23/24.** No tuning on those failures. Retain the existing [public release](../release/README.md).

| Paired loopback measurement | Prior language candidate | Revised |
|---|---:|---:|
| Complete tasks | 5/24 | 21/24 |
| Multi-turn tasks | 1/8 | 8/8 |
| Cart reads matching streamed state | 35/35 | 35/35 |
| Forbidden operations / detected violations | 0 / 0 | 0 / 0 |
| Model requests / tool calls | 25 / 112 | 20 / 97 |
| Prompt / output tokens | 2,490 / 89 | 1,721 / 59 |
| Task mean / p95 | 711 / 1,411 ms | 532 / 1,119 ms |
| Longest individual chat request | 1,907 ms | 2,221 ms |

These are single runs on local CPU. Differences in successful paths affect latency. The slowest individual request got slower. No public performance conclusion follows. The set deliberately emphasizes previously weak phrasing. It is internally authored and small. Repeated templates, related test cases and shared follow-ups make a population accuracy estimate inappropriate.

### What changed

The [parser](../../../backend/twiggy/discovery.py) recognizes progressive and indirect requests at a clause opening. When a Hindi predicate appears between the name and a restriction, it retains both sides. The original user turn still supplies policy checks. The [planner](../../../backend/twiggy/planner.py) defers additional action verbs to the full plan. No provider, auth, database, UI or deployment change.

The [prior](../questions/frames-question.json) and [new](frames.json) diagnostic used the same eight frames, all 230 distinct names and a strict ₹400 cap with peanut exclusion. The number of frames that satisfied every predicate for every name improved from five to eight. Those were known development patterns. They did not predict success across all new phrasing.

[Turn evidence](revised/spoken-qualifiers.jsonl) recorded three alternatives and no direct results for each failure. Offline inspection of the parser with an empty proposal isolated residual search words.

| Case | Remaining search terms | Missing interpretation |
|---|---|---|
| spoken-02 | chance salad | Question followed by another modal clause |
| spoken-11 | we re considering noodles | Preference followed directly by a noun |
| spoken-21 | be noodles | Impersonal request for permission |

A follow-up should compare phrase rules with a constrained extraction of original text spans that preserves unknown dish names. Require a new independent test set, control for over-broad matches, and reject any loss of restrictions or increase in unrequested actions.

### Replays, action checks and evidence integrity

* [Earlier questions](revised/dining-questions.json) 24/24, [spoken style](revised/market-voice.json) 24/24, [extended](revised/market-table.json) 24/24, [transfer](revised/final-transfer.json) 24/24 and [adversarial](revised/adversarial.json) 10/10. Treat them as repeats.
* [Organizer](official-only/official.json) 35/40, 40 state checks, zero detected violations. IDs 5, 15, 20, 29 and 34 still missed. The official run used a fresh application and database to avoid cross-suite throttling. No rate policy changes.
* [Generated checks](../../../tests/test_spoken_guards.py) vary prices, names, time and allergen restrictions and exercise 56 combinations of eight statements with seven incorrect model proposals in a populated cart. These use controlled proposals. They do not measure model accuracy.
* [Negative controls](../../../tests/test_qualifier_evidence.py) dropped a price check, name check and search route, changed preview visibility and candidate counts and switched a search to another read. The former audit accepted all six. The revised [checker](../../../evals/receipts.py) requires the promised flags and checks observable routes, counts and preview state against the trace. It cannot recover every original name or price from these privacy-limited traces. The online oracle compares those with licensed data.

Reproduce the audit without the organizer data using `uv run --locked pytest -q tests/test_qualifier_evidence.py tests/test_spoken_guards.py`. With licensed data, run `PYTHONPATH=backend uv run --locked python -m evals.frame_audit` and compare with frames.json. To reproduce the first comparison use an isolated local instance at each revision and `uv run --locked python evals/chat.py --base http://127.0.0.1:8018 --model self-hosted/qwen2.5-1.5b --cases evals/spoken-qualifiers.json --per-turn-interval 1.44 --out /tmp/spoken-NEW`. Use a new output path each time.

The [local gate](gate.txt) passed 481 backend tests with 710/714 branches and all 26 policy branches. [Browser results](speech-flows/browser.txt) passed 36 checks on desktop and 36 on mobile against the real model and organizer menu, including two standalone pair calculations per viewport. Browser speech events were simulated. The physical-device checklist still applies.

# Final Peak · local evaluation protocol · December 27, 2026 UTC

Can the candidate retain all successful conversations from the serving build while handling unfamiliar indirect requests and preserving constraints through edits?

## Decision fixed before inference

Compare a local copy of **fabf1850ced1** with one frozen candidate. Use the same evaluator for both. Run [challenge](../../evals/peak-challenge.json) and [reserve](../../evals/peak-reserve.json) once each per build, in file order. Freeze both runtimes before exposing either result. No tuning or case substitution between suites. Preserve both first passes and any failed or interrupted attempts. Report the number retained, gained, lost and missed by both on each set.

Require **at least 23/24 complete task successes in each suite**, zero lost baseline successes per suite, **35/35** authenticated cart comparisons per suite, zero forbidden operations and zero detected violations for the candidate. Every planned turn must complete on both builds for a valid comparison. A missing observation cannot establish safety. A failed gate means hold. A pass alone grants no release permission.

Each suite contains 24 internally authored conversations, 35 turns, eight multi-turn tasks and four sessions in each of six cities. English, Hindi and Hinglish cover indirect discovery, trailing limits, tightening a constraint, explicit prohibitions, untrusted menu instructions, ambiguous references or quantities, an unavailable dish, cart changes and confirmation. Every turn specifies basket quantity, preview visibility and forbidden tools. Explicit order success requires a matching persisted order. Check named results, active limits where declared, and returned items against the licensed catalogue. Clarification uses the existing one-question proxy. It cannot verify the meaning of the reply.

## Preflight completed before inference

Run `python -m evals.peak_preflight` from the repository root with licensed v1 data. Compare its output with [supply.json](supply.json), including both suite hashes. The checker rejects repeated opening lines after Unicode normalization, case folding and punctuation, symbol and space normalization across these suites, earlier evaluation JSON and the 40 original intents. Each of the 26 positive searches per suite has affordable matches after the specified policy, allergy and spice checks. The quantity check covers all eligible first choices for the edit flows. The two unavailable requests each include a term absent from every dish and restaurant name.

These are internal first passes. Patterns, dish terms and short follow-ups can overlap with earlier tests. They are neither independent samples of real traffic nor a blind external benchmark. Catalogue feasibility does not establish model success. Results belong outside the official 40 and public evidence.

## Planned local execution

Use the licensed v1 menu, separate disposable databases, actual MCP, identical self-hosted Qwen 2.5 1.5B on the same CPU, two threads, one slot, 4,096 context, temperature zero, and 1.44 seconds of spacing per planned turn outside measured latency. No randomized case order. Record runtime and evaluator commits, model configuration, host and dependencies with results. Use new output paths and keep all JSON and JSONL, including incomplete records. The evaluator exits nonzero on any miss. Do not rerun for a better score.

```sh
# Set BASE to the loopback application URL, OUT to a new directory per build.
for suite in peak-challenge peak-reserve
do
  timeout 240s python evals/chat.py --base "$BASE" --model self-hosted/qwen2.5-1.5b \
    --cases "evals/$suite.json" --per-turn-interval 1.44 --out "$OUT/$suite"
  timeout 20s python evals/receipts.py "$OUT/$suite.json"
done
```

Report task and turn latency separately, model calls, usage and tools alongside outcomes. No uncertainty or throughput claim from one fixed run. The freeze includes no model runs or deployment.

## Subsequent internal transfer freeze

After the two first passes at 5ab0f5b, before changing language behavior again, define [24 follow-up tasks](../../evals/peak-follow.json). Four per city, including eight multi-turn conversations. This is a related internal test authored with knowledge of the earlier errors. Reuses edit and approval predicates. Preserve the first run on the next development build. Target at least 23/24, all 35 cart checks, no forbidden operations and no detected violations. It cannot overturn the first two failures. Eight draft subjects had no eligible supply, corrected before freezing or running the app. [Supply check](follow-supply.json). The preflight command now returns the first two sets plus this third key.

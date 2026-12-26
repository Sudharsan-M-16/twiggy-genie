# Comparing public evaluations · 26 December 2026 UTC

[Prior comparison with reported scores, architecture, MCP and interface sources](../day7/comparison.md) · [Pinned file inventory](peers.json). Rechecked 21 source files at seven fixed Git revisions by static inspection. The links below use immutable lines. No third-party services or code were run. The original README scores are self-reported. Hidden tasks, latency under the same network and judging outcomes are unknown.

| Source | Observed behavior | What to demonstrate in Twiggy |
|---|---|---|
|[the-a-s-show](https://github.com/the-a-s-show/twiggy-genie/blob/afd34b1ff3758b5097752e5b9ef5ce73e5cadddc/apps/server/src/evals/run_evals.ts#L632-L673)|Separate refusal and no-match branches.|Keep absence of a match separate from completion and demonstrate approval with a feasible basket.|
|[Chittalasailu](https://github.com/Chittalasailu/twiggy-genie/blob/9b645ebaae971ddfcb6be353199cf1660009a78d/evals/run_evals.py#L138-L142)|Refusal, alternative and no-match outcomes can satisfy the answered predicate.|Keep exact search success separate from safe recovery.|
|[AnshulModi007](https://github.com/AnshulModi007/twiggy-genie/blob/daaefff6aa5b68684605399e194abea0d8be1df3/scripts/eval.ts#L124-L130)|Tests order count after the first turn, additional approval and catalogue grounding.|Use persisted state and exercise the extra-approval path independently of the organizer sample.|
|[oshanmitkari](https://github.com/oshanmitkari/Twiggy_Genie/blob/37bb61af48e07b74076aa147849f518ce2c29140/evals/run_evals.py#L207-L210)|Specific refusal and alternative criteria.|Keep expected refusal distinct from an ordinary query yielding no results.|
|[abhi0007-tech](https://github.com/abhi0007-tech/Twiggy-genie/blob/427c4d1774ab293585efc01870bf30fe3c171bc5/evals/scoring.py#L153-L168)|Separates strict and adjusted outcomes.|Preserve five official misses and publish the independent catalogue recount.|
|[jobkshaji](https://github.com/jobkshaji/twiggy-genie/blob/cac0f8d243292b36b0d84bd6adc0a5b1fb18734f/scripts/eval.py#L151-L158)|Can add a numbered selection after the first reply.|Report tool usage and complete task time along with the number of turns.|
|[Makarand-Kulkarni1](https://github.com/Makarand-Kulkarni1/twiggy-genie/blob/896b6deabfcf23233d667fcffe2a2012b8c57a5d/backend/scripts/run_evals.py#L101-L124)|Counts pass and fail outcomes in the completed set.|Include attempted and completed counts so a timeout cannot disappear from view.|

## Differentiators with evidence

[Our 40 single-intent trials](live/official.json) include one planner call each. These do not exercise completed purchases. [Real MCP transactions](live/smoke.json) cover replay, high-value approval and cancellations separately. This distinction follows the state-based evaluation principle in [τ-bench](https://arxiv.org/abs/2406.12045). We did not run that benchmark or estimate repeated-trial success.

A diner can [compare the cost for two](live/screens/compare-390.jpg) before changing the basket. An external client can [bind an edit to the observed revision](live/edit-race.json). The checks inspect structured content and the error indicator together, following the [MCP tool result specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools). These features are verifiable here. This source sample cannot establish exclusivity or a winner.

The remaining valuable comparison is a shared consent-and-correction script with the same data, clients, inference hardware, and timeout policy. Obtain permission before running any third-party service. Time how quickly an uncoached diner detects an over-budget option, switches kitchen and cancels a simulated order.

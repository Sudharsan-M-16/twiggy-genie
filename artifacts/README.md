# Where to find the evidence

Start with the [release decision](apex/stable/README.md). Public **66538c71df4c** is the judging build. The folders are dated engineering records. Some contain failed experiments or earlier products.

| Question | Evidence |
|---|---|
| Can I watch an actual order? | [Delhi recording and transcript](diner/live/README.md) · [Live probes](diner/live/probe.jsonl) |
| What changed after the freeze? | [Seven project comparison](../docs/competition-review.md) · [Unpromoted branch and reserve result](https://github.com/Sudharsan-M-16/twiggy-genie/tree/1d5ac8875d0348b30a91be3a71c2797ae65153b1/artifacts/diner) |
| What should I try first? | [A real three-turn dinner request](zenith/selection/live/readme-demo.json) · [Screen gallery](zenith/selection/live/concierge/) · [Phone](zenith/selection/live/decision/pair-390.jpg) |
| Why 35/40? | [Individual tasks](zenith/selection/live/official-repeat.jsonl) · [Catalogue counts](zenith/selection/live/catalogue.json) · [Five independent recovery checks](apex/stable/recovery.json) |
| Did the tool calls work? | [External client](apex/stable/example.json) · [Schemas](apex/stable/inspector.json) · [Concurrent checkout, denial and replay](apex/stable/smoke.json) |
| Was the agent tested on new requests? | [Original frozen comparison](zenith/qualification.md) · [Public development replays](zenith/selection/panel.json) · [Separate experimental branch](https://github.com/Sudharsan-M-16/twiggy-genie/tree/f9e332d7831b02782e0806fad10c72223c769f69/artifacts/apex) |
| How fast and how reliable? | [Phase timings](zenith/selection/phases.txt) · [Public loads](zenith/selection/live/cold.json) · [Restore](zenith/selection/live/restore.txt) · [Readiness](apex/stable/probes.jsonl) |
| Which claims are still open? | [All 72 criteria](zenith/selection/criteria.csv) · [Scorecard](zenith/selection/README.md) · [Code comparison](../docs/competition-review.md) · [Owner checks](../docs/WALKTHROUGH_GUIDE.md#two-device-checks-for-the-owner) |

Each evaluation summary is paired with line-delimited task traces where available. Check the release, input hash, target and first-pass status before comparing results. For the longer history use [evaluation history](../docs/evaluation-history.md). The organizer catalogue and private tokens are excluded.

**Latest assurance branch** · [Operator certificate rotation, public checks and the candidate decision](continuity/README.md) · [Physical owner tests](owner/2026-12-27.md) · [Updated criterion ledger](continuity/criteria.csv). Older records retain the numbers and gaps at their original dates.

# Where to find the evidence

For the local integration branch start with the [paired results, phone captures and release decision](peak/README.md). The `peak/serving` folder contains a **local copy** of the public backend. Its timings are loopback timings.

Start with the [release decision](diner/release/README.md). Public **fabf1850ced1** is the judging build. The folders are dated engineering records. Some contain failed experiments or earlier products.

| Question | Evidence |
|---|---|
| Can I watch an actual order? | [Earlier Delhi recording and transcript](diner/live/README.md) · [Live probes](diner/release/live/probe.jsonl) |
| What changed after the freeze? | [Seven project comparison](../docs/competition-review.md) · [Separate assistant consent prototype](https://github.com/Sudharsan-M-16/twiggy-genie/tree/20d3425/artifacts/diner/connected) |
| What should I try first? | [A real three-turn dinner request](zenith/selection/live/readme-demo.json) · [Screen gallery](diner/release/live/concierge/) · [Phone](diner/release/live/concierge/compare-390.jpg) |
| Why 35/40? | [Individual tasks](diner/release/live/official-repeat.jsonl) · [Catalogue counts](diner/release/live/catalogue.json) · [Five independent recovery checks](diner/release/live/recovery.json) |
| Did the tool calls work? | [Earlier SDK example](apex/stable/example.json) · [Schemas](diner/release/live/inspector.json) · [Concurrent checkout, denial and replay](diner/release/live/smoke.json) |
| Was the agent tested on new requests? | [Paired first pass](diner/discovery/README.md) · [Public replay](diner/release/paired.json) · [Public development replays](diner/release/panel.json) · [Separate experimental branch](https://github.com/Sudharsan-M-16/twiggy-genie/tree/f9e332d7831b02782e0806fad10c72223c769f69/artifacts/apex) |
| How fast and how reliable? | [Phase timings](diner/release/phases.txt) · [Public loads](diner/release/live/cold.json) · [Restore](diner/release/live/restore.txt) · [Readiness](diner/release/live/pre-freeze.jsonl) |
| Which claims are still open? | [All 72 criteria](diner/release/criteria.csv) · [Scorecard](diner/release/README.md) · [Code comparison](../docs/competition-review.md) · [Owner checks](../docs/WALKTHROUGH_GUIDE.md#two-device-checks-for-the-owner) |

Each evaluation summary is paired with line-delimited task traces where available. Check the release, input hash, target and first-pass status before comparing results. For the longer history use [evaluation history](../docs/evaluation-history.md). The organizer catalogue and private tokens are excluded.

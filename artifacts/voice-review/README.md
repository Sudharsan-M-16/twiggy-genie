# Public release · dcf657784711

[Exact Git source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/dcf657784711) · [Release CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52134233022) · [72 criteria](criteria.csv) · [Operations](../../docs/OPERATIONS.md)

**Freeze this build.** It updates only the browser delivered to users. Keep fabf1850ced1 as rollback. All 35 non-frontend files in the [153-file manifest](serving.sha256) match the [previous release](../diner/discovery/serving.sha256). With the owner’s authorization, the operator checked the exact old target, took a fresh backup, restored it into a temporary PostgreSQL cluster and confirmed 120 restaurants, 3,000 dishes and revision ab130c93cb00. No schema or production data replacement. The initial transfer timed out before a receipt. The prior application remained ready. The retry used a rechecked operator address and five changed files with 148 verified unchanged files. Three loopback connection attempts failed during restart. [Cutover and recovery](live/restore.txt). Temporary narrow access was removed on both attempts. An unrelated existing SSH rule was preserved. No off-host recovery or live failback drill is claimed.

## Public checks on December 27

| Measurement | Result |
|---|---|
| [Official evaluator](live/official.json) · [40 rows](live/official.jsonl) | 35/40 passed, 40 completed, 40 state checks, zero detected violations. One local-model call and 2.775 tool calls per case on average. ₹0 inference API cost. |
| [Separate unavailable-request replay](live/recovery.json) | Cases 5, 15, 20, 29 and 34 had zero matches in the requested city in the catalogue audit. All five explained the absence, asked a follow-up and left the basket empty. The original misses remain. |
| [Public MCP](live/mcp.json) · [SDK discovery](live/discovery.json) | 38 checks, protocol 2025-11-25, 15 tools, all eight mandatory operations. Includes a two-client placement race, stale cart, high-value and isolation checks. |
| [Public timings](live/official.json) | Mean 2,947.825 ms, median 2,426 ms, p95 4,252 ms. First tool event p95 370 ms. Full chat p95 3,475 ms. This sample includes network and evaluator work. The earlier 3,043 / 4,388 ms measurements used the same backend. No causal speed gain is claimed. |
| [Cold load](live/cold.json) · [repeat](live/cold-repeat.json) | 17/18 fresh Chromium contexts within 2.5 s. At 768 px the first LCP was 2,736 ms and the bundle finished at 2,635 ms. The repeat was 2,128 ms. Maximum CLS 0.00914. No universal device or network guarantee. |
| [Browser](live/browser.txt) · [city selector](live/cities.json) | 9 desktop and 9 mobile journeys, including a real simulated purchase and cancellation, reset, order reference and editable draft protection. All six demo cities returned menus. Speech events were simulated. |
| [Assets](live/assets.json) · [health](live/probes.jsonl) | 118/118 file digests including 92 food images. Five HTTPS probes saw a ready app and model and unsigned MCP rejection. The certificate expires January 3 at 03:03:01 UTC. The observed issuance was operator-triggered. Verify the next automatic issuance separately. |
| [Local checks](local-tests.txt) · [browser](browser.txt) · [CI](ci.txt) | 461 local and 459 hosted backend passes with 99.44% branch coverage and 26/26 policy branches. 82 local and 56 CI browser passes. The release receipt tests were added afterwards. |

The registry retains 59 verified, 3 tested, 9 implemented and 1 owner-blocked. The 49 mandatory rows retain their prior scoped evidence. Earlier 47/48 and 179/180 results refer to the [previous identical backend](../diner/release/README.md). They are internally authored evidence. No fresh blind score or hosted assistant connection is claimed.

## What to try

[320 px](live/hindi-320.png) · [390 px](live/hindi-390.png) · [1440 px](live/hindi-1440.png). A simulated microphone supplied a Roman-script Jain request to the real public service. The UI renders supported replies in Devanagari and lets the user switch back to the original text. Where a matching installed voice exists, select it and try the speed control. Check the sound and interruption on a real device. Some replies and labels retain their original language.

**Known limits.** A refresh requires a fresh sign-in. Use Review order if a spoken checkout request asks for a dish. Conversational framing can still obscure paneer in Hinglish. Approval by an external bearer client is that client’s responsibility. The [development protocol](https://github.com/Sudharsan-M-16/twiggy-genie/blob/391722f4eff1/docs/assisted-checkout.md) has separate OAuth, owner review, withdrawal and lower limits. These require separate migrations and validation. Its 19/24 reserved language result missed 23/24. No new provider was enabled.

## Reproduce

Use the [setup instructions](../../README.md#run-locally-and-test-sign-in). Run the following from the repository root. The first two commands use recorded evidence or read-only HTTP. The smoke test creates disposable simulation state. The official evaluator requires an authorized local copy of the organizer catalogue.

```sh
uv run --locked pytest -q tests/test_voice_release.py tests/test_diner_release.py
uv run --locked python scripts/check_release.py
uv run --locked python scripts/smoke.py https://13.239.133.4
uv run --locked python evals/chat.py --base https://13.239.133.4 --model self-hosted/qwen2.5-1.5b --cases data/official/twiggy_genie_v1/intents.json --out /tmp/twiggy-current
```

# Voice and order review · December 27

[Scope and release criteria](protocol.txt) · [Chromium startup](cold.json) · [Browser assertions](../../frontend/tests/voice-review.spec.ts)

Isolated from the assistant and planner experiments. Server source, database schema, lockfile, deployment definitions and MCP contract remain identical to fabf1850ced1. A browser can choose a locally available voice and speed, read prices and render supported Hindi messages while keeping the server response. Untranslated messages remain in their original language. Voice availability and sound vary by browser. No new cloud provider. The new playback quality needs a human listening test.

On the licensed catalogue with local Qwen the 10 targeted desktop and mobile checks passed. The first full browser run passed 78 of 82 checks. Two tests in both viewports needed corrections. The menu assertion opened the first disclosure, now playback, so it explicitly opens the activity disclosure. The unsupported-browser fixture now removes both standard and prefixed recognition APIs. We retained the original behavior assertions. Local make verify passed 461 tests with 704 of 708 branches covered. Nine fresh local contexts passed the startup thresholds. These are loopback samples.

# One guest order in Delhi

[Play the 28-second recording](delhi.mp4) · [Readiness checks](probe.jsonl) · [116 served files](files.json) · [Judging release](https://github.com/Sudharsan-M-16/twiggy-genie/tree/66538c71df4c)

Captured in Chromium at 1280 × 850 on December 26 UTC. This is a real guest session on the public simulation. The driver checked the serving revision, model availability and simulation flag before and after the journey. It sent four typed turns, waited for the response after each, inspected the visible prices and cancelled the simulated order after it reached tracking. Audio is absent. The capture does not establish speech accuracy or physical-device usability.

| Typed turn | What to check |
|---|---|
| Mujhe 500 se kam mein veg dikhao, bina doodh | Delhi, vegetarian search with the dairy exclusion and a strict ₹499.99 cap |
| Pehla add karo | First recommendation appears in the review at ₹92 |
| Do kar do | Two portions cost ₹184. There is still no tracking panel |
| haan | Tracking appears after explicit approval. Cancel the simulated order |

Reproduce manually in a fresh demo. Switch to Delhi and wait until the composer is editable. The initial automation attempt started typing while the new city was loading. The captured run waited for an editable field and asserted each entire draft before sending. Menu changes can affect item names and totals. Always compare the preview to the visible price.

Run `uv run --locked python scripts/probe.py https://13.239.133.4 66538c71df4c` from the repository root and allow at least a minute. The five recorded checks cover the release, readiness response, unsigned MCP rejection and presented certificate. They are samples, with no guarantee of future uptime. The [operational handoff](../../../docs/OPERATIONS.md) describes renewal and backup checks.


### Reproducibility

The HTTPS asset check on December 26 matched 116/116 files including 92 food images. It checked readiness and the serving revision before and after the download. All 150 local files matched the [build manifest](../../zenith/selection/serving.sha256) after rebuilding the judging branch. Run from the project root with the pinned frontend dependencies installed.

```sh
(cd frontend && npm run build)
sha256sum --check artifacts/zenith/selection/serving.sha256
uv run --locked python scripts/check_release.py
uv run --locked pytest -q tests/test_selection.py
```

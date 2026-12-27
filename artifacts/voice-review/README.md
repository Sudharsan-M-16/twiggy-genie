# Voice and order review · December 27

[Scope and release criteria](protocol.txt) · [Chromium startup](cold.json) · [Browser assertions](../../frontend/tests/voice-review.spec.ts)

Isolated from the assistant and planner experiments. Server source, database schema, lockfile, deployment definitions and MCP contract remain identical to fabf1850ced1. A browser can choose a locally available voice and speed, read prices and render supported Hindi messages while keeping the server response. Untranslated messages remain in their original language. Voice availability and sound vary by browser. No new cloud provider. The new playback quality needs a human listening test.

On the licensed catalogue with local Qwen the 10 targeted desktop and mobile checks passed. The first full browser run passed 78 of 82 checks. Two tests in both viewports needed corrections. The menu assertion opened the first disclosure, now playback, so it explicitly opens the activity disclosure. The unsupported-browser fixture now removes both standard and prefixed recognition APIs. We retained the original behavior assertions. Local make verify passed 461 tests with 704 of 708 branches covered. Nine fresh local contexts passed the startup thresholds. These are loopback samples.

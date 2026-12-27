# Assistant connections · local trial, 27 December 2026 UTC

This branch extends 45f2b02. It has its own database migrations. No external account, vendor service, public OAuth session or production database participated.

| Exercise | Evidence |
|---|---|
| PostgreSQL and MCP | [Local verification](verify.txt) ran 463 tests, 777/784 backend branches and 26/26 policy branches. The SDK obtained an access token, initialized Streamable HTTP, discovered 15 tools and read an empty cart on loopback. |
| Owner control | [Flow tests](../../../tests/test_flow.py) cover both registered vendor callback configurations with simulated clients. They check denied and stale decisions, wrong verifier, simultaneous exchange, scope and resource checks, failed self-approval, placement after owner approval, revocation and history isolation. |
| Interaction | [62 Chromium tests](browser.txt) with a seeded menu at localhost:8016, including two OAuth journeys and targeted axe checks. The SDK test uses its own temporary port. No real vendor login or microphone. |
| Reflow | Playwright CLI measured equal scroll and client widths on the consent sheet. [320](connect-320.png) · [390](connect-390.png) · [1440](connect-1440.png). Screenshots stop before any callback. |
| Recovery | A first run failed 4/62 when a test database at the previous migration did not receive the receipt table. Splitting the migration and upgrading that database fixed all four. The separate [restore test](../../../tests/test_candidate_migrations.py) uses disposable synthetic records. |

Run `make verify` and build the frontend, then start a local seeded server with `make dev` and run `npm test` in frontend. App-specific button names and callback labels describe the local protocol fixtures only. The connected branch inherits its earlier language selection failure. Do not put it into production without a separate combined trial, production callback review, recovery rehearsal and native-client verification.

# Previous judging release · fabf1850ced1

See [the current public release](../voice-review/README.md) for the new voice controls, reset behavior and public results. This page preserves the earlier owner observations.

[Open Twiggy Genie](https://13.239.133.4/) · [Exact build](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) · [Scorecard](../diner/release/README.md) · [Requirement audit](../../docs/owner-compliance.md)

| Journey | Verified scope | Limits |
|---|---|---|
| Pick a city | [Six cities on mobile Chromium](live/cities.json). Every returned dish belonged to the selected city. The first six were visible, with a fresh empty cart. | The header shows one city at a time. Use the city dropdown as a guest or My profile when signed in. |
| Discover and compare | [Choose a pair from one kitchen](../../docs/WALKTHROUGH_GUIDE.md). [Search and retrieval](../diner/release/live/retrieval.json). | Some free-form requests produce alternatives. After a reset, clear any old values still visible in Filters. |
| Speak and edit | [Owner observations](../owner/2026-12-27.md) cover English, Hindi, Hinglish, playback and a real phone. | Recognition depends on the browser. The paneer example missed matches. Stop and clear unwanted dictation before sending. |
| Review or change a cart | [38 authenticated client checks](live/smoke.json) include two simultaneous placements, changed-cart rejection, allergies and high-value review. | Use Review order if a spoken checkout request asks for another dish. All orders are simulated. |
| Return to an order | The owner saw the same saved order on another phone. [Automated timeline](../diner/release/live/lifecycle.jsonl) covers delivery stages. | Sign in again after a refresh. Guest sessions are disposable. |
| Connect an assistant | [External client](live/discovery.json), 15 authenticated tools. | Public clients supply a bearer and collect consent. No public OAuth or native ChatGPT or Claude claim. |
| Availability | [Certificate rotation](tls/rotation.log), [served leaf](live/tls-after), [probes](live/probes.jsonl), [asset checks](live/assets.json). | One operator-triggered renewal. Future timer-driven issuance and January uptime still require monitoring. Backup restoration was on the same host. |

To repeat the public location check after installing frontend dependencies, run `node scripts/cities.mjs` at the repository root. It opens six temporary guest sessions on the pinned judging release and records counts. It never places an order. It checks the city on every item in each initial response and the names rendered on the first page. A maximum of 40 returned rows is a page limit.

[All 72 rows](criteria.csv) cover 59 verified, 3 tested, 9 implemented and 1 blocked. All 49 mandatory rows are verified within their stated scope. Bare receipt paths refer to [the release directory](../diner/release/) or its live subdirectory. This is an engineering assessment. Only the owner can complete the submission and declaration.

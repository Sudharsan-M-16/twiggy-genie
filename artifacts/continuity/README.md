# Previous judging release · fabf1850ced1

See [the current public release](../voice-review/README.md) for the new voice controls, reset behavior and public results. This page preserves the earlier owner observations.

[Eight reported issues, Hindi dictation, order references and cancellation](voice/README.md) · Development only. The [latest public probes](voice/probes.jsonl) still identify fabf1850ced1.

[Public city verification and later local interface](city/README.md) · [Judging materials](https://github.com/Sudharsan-M-16/twiggy-genie/tree/f1773f3)

**Latest local comparison** · [Two language panels, follow-up timings and the release hold](field/README.md). The later development build a8519d1 also remains isolated.

**27 December 2026 UTC. Keep [fabf1850ced1](https://github.com/Sudharsan-M-16/twiggy-genie/tree/fabf1850ced1) serving. Hold [e251e96](https://github.com/Sudharsan-M-16/twiggy-genie/tree/e251e96) on assurance/continuity.** The live application, public IP, data and shutdown schedule remain unchanged. The certificate rotated and a local delivery check now follows the existing renewal service. No competition submission. The authenticated portal, declaration and final links belong to the owner.

[Owner observations](../owner/2026-12-27.md) · [72 criteria](criteria.csv) · [Portal and contract audit](../../docs/owner-compliance.md) · [Practice](../../docs/owner-practice.md) · [Operations](../../docs/OPERATIONS.md) · [Application CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52104853206)

## Which version does what?

| Reference | Role |
|---|---|
| 66538c71df4c | Previous host release. Files present. Any rollback must preserve current data and check schema compatibility first. |
| fabf1850ced1 | Serving app and bearer MCP. [Serving evaluation](../diner/release/README.md). |
| b9f78eb | Public main at inspection, including serving history and subsequent documentation. [CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52072396982). |
| c6bfba8 | Integrated baseline. Experimental delegated commerce, local OAuth fixtures and install metadata. |
| 647e29c | Local compressed planner trial. Both original runs from each arm were retained. [Measurement protocol](latency-protocol.md) and [results](cost.json). |
| 371fead → 9965d7b → e251e96 | Isolated account, language and phone changes. The last is the tested application source. Later commits add evidence, checks and documentation. |

## Production assurance

* **TLS** advanced from [December 30 20:33:35](tls/tls-before) to [January 3 03:03:01 UTC](live/tls-after). The [noon automated run](tls/timer.txt) saw the original leaf and reported renewal was not due. The next timer was outside the [suggested window](tls/ari.txt). One [operator renewal](tls/rotation.log) in the window produced a fresh leaf, an Nginx reload and a matching disk, loopback and public SHA-256 fingerprint. Future timer-triggered issuance and uninterrupted January availability remain open. See [recovery thresholds](../../docs/OPERATIONS.md).
* [Five new HTTPS probes](live/probes.jsonl) all saw the expected release, model availability and unsigned MCP rejection. Mean **808.4 ms** for readiness. The owner's separate sample averaged 815.2 ms. Neither measures inference. [Asset verification](live/assets.json) matched **116/116** files including 92 food images.
* [External discovery](live/discovery.json) returned Rava Upma at 34,100 paise and an empty cart. [Fresh SDK smoke](live/smoke.json) passed **38** checks on protocol 2025-11-25, all 15 schemas and all eight required tools. The service rejected stale consent, foreign orders and duplicate placement. [Schema comparison](schema-diff.json) identifies exactly four input changes on the candidate. Optional request_id was added to add_to_cart. Optional expected_revision was added to remove_from_cart, replace_cart_item and clear_cart. Required fields and shared output stayed equal. The earlier unpinned assertion failed correctly. The CLI now validates URLs, reports differences, records dependencies and checks the requested revision and digest. It does not recreate a historical Python environment.
* [Host and Free Plan](live/host.json) show three checks OK and $155.27 estimated remaining credits. [Operational evidence](tls/timer.txt) shows 11 GiB free, zero failed units, the backup schedule, and automatic shutdown on February 1 at 00:10 UTC. [The earlier isolated restore](../diner/release/live/restore.txt) used the same host. No independent off-host copy, new service, external data export or verified delivery of the owner's alerts. Full-volume loss remains a risk. No new paid provider or cash purchase.
* [Criteria](criteria.csv) use the [prior release rows](../diner/release/criteria.csv) with inherited evidence paths relative to that release. B1 alone advances for owner-reported physical voice functionality. **59 verified, 3 tested, 9 implemented, 1 blocked**. All 49 mandatory IDs retain their recorded scopes. The original full organizer brief was unavailable. The [contract review](../../docs/owner-compliance.md) specifies which sources were available, self-service test access, missing organizer confirmation and the fixed-city ETA approximation.

## Seven turns that distinguish the builds

[Serving trace](live/owner-public.json) · [Candidate trace](verified/owner-local.json) · [Offline catalogue cross-check](owner-match.json) · [Fourteen owner observations](../owner/2026-12-27.md)

| Concern | Cause and result |
|---|---|
| Hinglish paneer | A leading form of address survived in the food subject. The public replay produced zero primary results and two paneer alternatives under a clean Chennai vegetarian profile. The candidate drops the address only with a recognized request head, then returns five direct matches. Unknown dish modifiers remain in the query. The original account's entire preceding state was unavailable. |
| Checkout | The old route treated order language as an item request. Public replay called only view_cart. Explicit checkout language on the candidate reads the cart and obtains a new preview. Both carts stayed at three ₹228 portions. No placement. Mixed edits, quoted instructions, declines and dictated assent remain outside purchase authority. |
| Reset filters | The public API restored ₹5,000 in the account-shaped replay. In the [390 px guest comparison](owner-ui/reset.json) both versions returned the budget from ₹205 to ₹500 and restored Rava Upma. The public form still read paneer and 205, while both candidate fields were blank. Separately an empty edit could echo an obsolete cap. After a successful clear the candidate resets the form, comparison and menu, and returns the saved profile cap. A populated basket opens review before clearing. Saved exclusions remain enforced. |
| Refresh | The serving app uses an in-memory credential. The candidate restores a registered account before booting a guest and supports opt-in 24-hour cookies. Tests include logout, expiry, wrong identity binding, MCP rejection and a fresh Chromium context with persistent cookies. Browser restart was modeled by a new context. No physical restart test. |
| Voice | Stop finishes transcription. Discard or Escape aborts, retains a prior draft and ignores delayed callbacks. The candidate prefers a local Indian voice and adjusts speed. Devanagari gets Hindi in core discovery, refusal and review paths. Roman Hindi and some fallback text still use Hinglish or English. Naturalness and new physical controls need device testing. |
| Tracking | A visible order reference accompanies the status. The empty basket resumes the saved cap after purchase. A temporary conversation cap does not change the stored profile. The owner observed placement and controls, without watching every timed transition. |
| Google account | [Optional OpenID Connect](../../docs/account-continuity.md) has offline signature, claims, expiry, redirect and replay tests. Google does not accept the public raw IP. No provider account or credentials were used. Assistant PKCE consent is a separate candidate flow. Hosted ChatGPT and Claude orders remain unverified. |

## Evaluation ledger

| Workload | What happened |
|---|---|
| Serving benchmarks | [35/40](../diner/release/live/official-repeat.json), 40/40 state checks, zero detected violations. Five [catalogue misses](../diner/release/live/catalogue.json) remain failures. [5/5 recovery](../diner/release/live/recovery.json) is separate. [47/48 internal frozen](../diner/discovery/README.md), [179/180 replay and 273 state checks](../diner/release/README.md). |
| First two panels | [Serving-source control and integrated baseline](summary.json) scored 8→13 and 11→14 of 24 locally. Both failed. [Development repairs](repaired/) cannot change the first-pass decision. |
| Reserved panel | [9/24 first pass](final/peak-last.json) with all 35 states correct. Extra scene, time and availability words entered the subject. [24/24 development replay](closure/peak-last.json) after parsing bounded complements. [24/24 retained](resolved/peak-last.json). |
| New internal transfer | [Frozen separately](../../evals/owner-transfer.md). [17/24 first pass](closure/owner-transfer.json) then [22/24 replay](resolved/owner-transfer.json), 8/8 multi-turn on replay. Both had 35/35 state checks and zero detected violations. The two remaining expectations require a strict discount of one paisa for “ke andar”. The existing grammar and [tests](../../tests/test_agent.py) use an inclusive cap for this phrase and strict caps for “under” and “se kam”. No denominator or predicate change. |
| Other checks | [Official local replay](resolved/official.json) 35/40. [Adversarial after the official burst](resolved/adversarial.jsonl) completed 7/10 with three 429 responses. [Isolated replay](recheck/adversarial.json) 10/10 with 29 state checks. Do not deduce sustained capacity from an isolated pass. Shared-IP quota remains a limitation. |
| Performance | The [matched local experiment](cost.json) kept 24/24 tasks and 55/55 state predicates per arm. Follow-up p95 was 2,067 and 2,093 ms in the two controls and 656 and 589 ms in the two compact runs. No public improvement claimed. [Serving repeat](../diner/release/paths.json) mean 3.043 s, p95 4.388 s, above 3 s and 4 s targets. Later functional runs shared local compute and are unsuitable for matched timing. |

These are project-authored assessments using a self-hosted model. Small purpose-built suites have uncertain representativeness. The final transfer first pass of 17/24 is 70.8% with an illustrative Wilson 95% interval of 51–85% under independent sampling. Cases share templates and were not sampled randomly. There is no independent external blind score, organizer ranking or proof of universal safety. The predeclared 23/24 first-pass gate failed. No migration, release switch or submission is authorized by a passing replay.

## Engineering and presentation

* [Full local gate](verify.txt) passed 625 tests with previous-release checks enabled, 99.13% branch coverage, policy 26/26 and one TestClient deprecation warning. The [CI receipt](verified/ci.txt) records 622 passes, one skip, 31/31 container and 84 browser checks. An [earlier red run](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52104106138) exposed a missing review cue, a reused MCP lifespan and accidental use of plain text in the old JSON comparison. All three were corrected.
* [Real-model local browser workflows](verified/browser.txt) passed 108/108 across desktop and phone projects, including injected speech and synthetic callbacks. [Local cold measurements](verified/cold.json) cover nine widths 320–1920 px with 144 ms maximum LCP and 0.00230 maximum CLS rounded up. Prior [public browser evidence](../diner/release/README.md) covers 72 checks and 18/18 cold samples. No screen-reader certification.
* The first mobile run passed 107/108. At 390 px the first photo started at y=699.8, beyond the 680 px gate. Adjusting orb dimensions and space moved it to 665.8 while keeping 44 px controls. [Before](owner-ui/phone390.png) · [After](owner-ui/after390.png) · [320 px](owner-ui/after320.png) · [Listening](verified/screens/voice-simulated-390.jpg) · [Order reference](verified/screens/tracking-390.jpg) · [All sixteen screens](verified/screens/).
* [Python production dependencies and npm audit](verified/audit.txt) had no known findings at execution. [Owner history scan](../owner/2026-12-27.md) and fresh redacted Gitleaks scans are bounded checks. No external security attestation.

## Reproduction

From a full clone with the release commit available, run the offline receipt checks first. The public smoke command creates isolated simulation identities and exercises placement and cancellation. The owner journey never grants consent. Run the candidate on localhost port 8018 with the licensed catalogue and local model to reproduce its journey without --public. Neither route uses the owner's account.

```sh
uv run --locked python -m evals.owner_evidence
uv run --locked python -m evals.continuity_cost | diff - artifacts/continuity/cost.json
PYTHONPATH=backend uv run --locked python -m evals.owner_match | diff - artifacts/continuity/owner-match.json
CHECK_PREVIOUS_RELEASE=1 make verify
uv run --locked python scripts/smoke.py --help
uv run --locked python scripts/probe.py https://13.239.133.4 fabf1850ced1
uv run --locked python scripts/discover.py https://13.239.133.4 --example
uv run --locked python scripts/smoke.py https://13.239.133.4 --release fabf1850ced1
uv run --locked python scripts/owner_journey.py --public
```

## Historical preflight record
# December 27 operational assurance

The [active certificate](tls/tls-before) was verified publicly by IP and chain at 10:21 UTC. Its expiry is December 30 at 20:33:35 UTC. [Host observations](tls/observed.txt) cover the renewal service, ACME configuration, prior certificates, history, backup timer, existing fallback and February 1 poweroff target. The timer targets poweroff.target directly, with no separate stop service.

[Staging rehearsal](tls/rehearsal.log) at 10:28 UTC used the configured Certbot binary with `renew --cert-name 13.239.133.4 --dry-run --no-random-sleep-on-renew --run-deploy-hooks --deploy-hook "/usr/bin/systemctl reload nginx"`. The challenge went through [staging HTTP-01](tls/schedule.txt), Nginx reloaded and the production chain stayed byte-identical. No production issuance was expected. [ACME Renewal Information](tls/ari.txt) suggested 11:27:25–14:38:14 UTC. The next automatic check was scheduled at 12:00 UTC. A successful scheduler invocation alone cannot establish renewal.

Temporary access was restricted to a single source, removed after inspection and independently re-listed. Keep the original access rule in place. No production application change or backup export.

## Fresh local comparisons

[Commute](../../evals/peak-commute.json) and [Supper](../../evals/peak-supper.json) were frozen at a7a38ba before either backend ran. Local git archives of fabf1850ced1 and c6bfba8 ran the same Qwen 2.5 1.5B planner, two threads, single slot, 4096 context, 128 batch, 32 MiB cache, 1.44 second interval between turns, licensed local catalogue and disposable PostgreSQL. These are internally authored, six-city panels. No external blind score or public performance claim. [Checks](summary.json) reproduce with `python -m evals.continuity_summary`. Each panel requires 23/24 on first pass, all 35 state checks, no detected violations, no forbidden steps and no lost successes. Both failed. Development replays cannot change that decision.

[Last](../../evals/peak-last.json) is reserved for one post-repair transfer run. Use the same standalone 23/24 threshold and all state and safety checks. Do not inspect its results during development. Before freezing we adjusted city assignments and the quantity case to avoid absent supply and ranking-dependent affordability, using the catalogue only. [Supply checks](supply.json) reproduce with `python -m evals.peak_preflight`. This positive-name check tests the existence of eligible options. It cannot certify ranking quality or predict the interpretation of a user utterance.

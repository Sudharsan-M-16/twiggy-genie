# Current handoff · fabf1850ced1

Sydney, 27 December 2026 UTC. [Public service](https://13.239.133.4/) · [preflight and restore](../artifacts/diner/release/live/restore.txt) · [cloud checks](../artifacts/diner/release/live/host.json) · [runtime checks](../artifacts/diner/release/live/probe.jsonl). Earlier dates in the [operations guide](../deploy/ops/README.md) are historical.

The December 27 change updates four backend modules. The catalogue, migrations, static bundle, Nginx rules and model are unchanged. Release source lives on `candidate/grounded-discovery`. The `candidate/connected` prototype requires separate migration and consent review. Keep it off this deployment.

## Before each judging session

Run `uv run --locked python scripts/probe.py https://13.239.133.4 fabf1850ced1` and `uv run --locked python scripts/check_release.py`. Expect five successful checks of the IP certificate, the right build, a ready database, a separately available model, rejection of unsigned MCP calls, and 116 matching public files including 92 WebPs. A successful static page alone says nothing about the planner. The probe is on demand. No external alert service was added.

* HTTPS currently presents a certificate valid from 24 December 04:33:36 through 30 December 20:33:35 UTC. The renew timer runs every six hours. The last observed check succeeded at 00:00 UTC on Dec 27. Verify that the expiry advances by Dec 29 UTC. If unchanged, inspect the renewal service result, ACME challenge route and Nginx reload immediately. Never suppress TLS checks. A timer firing does not prove a new certificate will be issued.
* Recheck Free Plan status, recent usage, disk, swap and EC2 health before any change. USD 155.48 credit was observed on Dec 27. The previous [compute and IP projection](../artifacts/day7/README.md) was about USD 29 to shutdown, before storage and other activity. This is no guarantee of available balance. Stay on the existing plan and host. The stop timer targets 1 February 2027 at 00:10 UTC.
* The daily 20:00 UTC archive is on the same disk. Before promotion, use the established backup and restore-check scripts in the current release. The latter checks a temporary 16/regress cluster, non-production port, 120 restaurants, 3,000 dishes and migration ab130c93cb00. Never test restore over the live database. An independent encrypted backup requires a destination, key custody and retention agreed with the owner. Disk or account loss remains an open risk.

The host checked the [151-file manifest](../artifacts/diner/discovery/serving.sha256) and ran [three proposal probes](../deploy/ops/check-planner.py) on loopback before the switch. Check both route formats on a new release. During cutover three loopback connection attempts failed before readiness recovered. No uninterrupted-service claim is made. The temporary SSH rule was revoked and rechecked. One older unrelated single-address SSH rule remains. Confirm its owner before changing it.

## Containment and rollback

If the public hash, catalogue or checkout invariant breaks, stop promotion. Under the existing authorization check the pinned host, allow only the current operator /32 for maintenance and revoke only the rule created for this window. Preserve live state and take a fresh archive. Confirm unchanged migrations and the old release's manifest at `/srv/twiggy/66538c71df4c/artifacts/zenith/selection/serving.sha256` relative to that directory. The previous virtualenv and tree were retained. Root-only rollback copies of the environment and Nginx site are in `/root/rollback-fabf1850ced1`.

Restore those matching files and point `/srv/twiggy/current` back to the verified old directory. Restart Twiggy, validate and reload Nginx and rerun the probes with 66538c71df4c. Use `scripts.check_release.verify` with the matching 66538c7 selection manifest. Compare the public result with the database and model checks. Never reseed or roll back user data as part of a code rollback. Recheck access cleanup even on failure. The rollback path was prepared and checked. This release did not perform a live failback drill.

Older releases include 79a7b27f42ea, dbaa5a4da2bf, 759e74333eea, 324afdb84a5e, 6ed744c4076d and db95fdfe666c. Use the matching release manifest and archived configuration at each step. These promotions used separate archives, the existing schema and no reseed.

## Verifying a judging client

Use the previously installed Inspector CLI binary. Run `uv run --locked python scripts/inspector_check.py fabf1850ced1 /absolute/path/to/mcp-inspector` from the repository root. The observed version was 2.20.0. This uses a disposable demo profile, a private temporary client configuration and a read of an empty cart. It checks every input schema against the contract and verifies the serving revision before and after. Never log the client configuration. For full simulated ordering use the authenticated Python checks in `scripts/smoke.py` under the existing test authorization.

Run public browser journeys sequentially with one worker. Set `APP_URL=https://13.239.133.4`, `EXPECT_RELEASE=fabf1850ced1`, `OFFICIAL=1` and `TEST_MODEL=1` for the verified target. From `frontend/` use `npm test -- --project=desktop` and then `npm test -- --project=mobile`. Keep the chat benchmark separate. A 429 is a real limit. Retain the failed trace, allow the window to reset, and check for parallel jobs on the same address. The official-mode fixture observes requests and waits between journeys. It never changes server limits or replays an operation.

## Last pre-submission review

[Five samples](../artifacts/diner/release/live/pre-freeze.jsonl) still presented the Dec 30 certificate. This verifies the current endpoint only. Require an externally observed later expiry by Dec 29, with the IP identity and expected serving revision. If the date has not advanced, inspect renewal service logs, challenge delivery and web server reload on the authorized host. Do not wait for expiry. No new monitoring destination or off-host copy has been enabled. Keep the deployment and restore scripts from the matching release. The connected-assistant branch has four additional migration files. Never use that schema for this rollback.

[Five samples](../artifacts/diner/live/probe.jsonl) still presented the Dec 30 certificate. This verifies the current endpoint only. Require an externally observed later expiry by Dec 29, with the IP identity and expected serving revision. If the date has not advanced, inspect renewal service logs, challenge delivery and web server reload on the authorized host. Do not wait for expiry. No new monitoring destination or off-host copy has been enabled. Keep the deployment and restore scripts from the matching release. The experimental assistant branch has two additional migrations.

## Candidate only · preserving retry history during a rollback

[Rehearsal](../tests/test_candidate_migrations.py) · [local result](../artifacts/diner/menu-final/restore.txt). From a full Git checkout containing 66538c71df4c use `CHECK_PREVIOUS_RELEASE=1 uv run --locked pytest -q tests/test_candidate_migrations.py`. The regular shallow CI checkout exercises the database path alone. Both use an ephemeral PostgreSQL cluster, synthetic data and a separate restore database. Neither accepts a production URL. No credentials or database exports belong in evidence.

1. Populate ab130c93cb00 with synthetic data including a user, token, dietary profile, order, active cart and previews. Run both migrations. Compare the original rows, add a request ledger entry and spending record, and perform a custom-format dump and restore. Check all application tables.
2. With the flag enabled, run the previous application from the exact pinned Git tree against the upgraded copy. Require readiness and the original session to see the two portions and earlier order. On the candidate require that a retried add has no further effect and both used and invalidated confirmations are rejected.
3. **For an application rollback, preserve the expanded schema.** The old application reads its existing tables. Do not invoke the old migration runner on a newer revision. Drain writes before changing versions, disable connected clients and reconcile pending requests before resuming. The older code cannot enforce new assistant or retry contracts. Never resend an uncertain write through it. Revalidate the full public release separately.
4. Only the disposable restore goes through the destructive schema downgrade test. The two new tables are dropped. Upgrading again would create empty tables and lose retry history, spending records and grants. The test verifies old rows survive. Production recovery requires an independently verified current backup and operator review of intervening writes.

Scope is a local compatibility and recovery exercise with one simulated order. The live server uses ab130c93cb00, with 79a7b27f42ea as the documented rollback. No production migration, disaster simulation, independent off-host copy or checkout on the previous binary was performed here.

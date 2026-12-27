# December 27 · confirmed certificate rotation

At 12:00:07 UTC [the persistent timer](../artifacts/continuity/tls/timer.txt) invoked Certbot. It reported that the old certificate was not yet due. The post-run checker confirmed the same December 30 certificate on disk and in Nginx. An earlier [staging rehearsal](../artifacts/continuity/tls/rehearsal.log) succeeded. Neither event issued the new certificate.

The CA [suggested 11:27–14:38 UTC](../artifacts/continuity/tls/ari.txt). The next timer fell at 18:00 UTC. At 12:01:26 UTC the operator checked the old fingerprint, two archived leaves, inactive renewal service, existing short-lived profile, webroot, production directory, hook, release and nginx configuration. One production Certbot renewal used the existing lineage, --cert-name 13.239.133.4, --no-random-sleep-on-renew, --force-renewal and the existing reload hook. Do not schedule forced renewals. [Issuance, reload and delivery](../artifacts/continuity/tls/rotation.log) succeeded at 12:01:36 UTC. The [public leaf](../artifacts/continuity/live/tls-after) matches the installed SHA-256 fingerprint and expires **3 January 2027 03:03:01 UTC / 08:33:01 IST**. [Five probes](../artifacts/continuity/live/probes.jsonl) and [MCP smoke](../artifacts/continuity/live/smoke.json) passed. The operator rotation proves the live issuance path. Observe the next automatic issuance separately.

### Through January 31

* Use the owner's existing check. Its configuration and alert delivery were unavailable here. No second poller or data destination was added. Verify that each observation checks valid HTTPS for the IP, /ready on fabf1850ced1 with the model available, and an unsigned /mcp 401. Record successive notAfter values and alert on drift or less than 48 hours left. By **1 January 03:03 UTC** require a later public expiry or inspect the service. Repeat the threshold check against each new leaf.
* Through the authorized operator session run `sudo systemctl list-timers --all 'twiggy-*'`, `sudo journalctl -u twiggy-renew.service --since '24 hours ago'` and `sudo /usr/bin/python3 -I /usr/local/sbin/twiggy-tls-delivery`. Match the external fingerprint, successful challenge and Nginx reload before recording automatic renewal. See the recovery steps below. Journal alerts require an operator to observe them.
* Check `systemctl --failed`, `df -h /`, `free -m` and backup success daily after 20:00 UTC. Investigate any failed service, memory pressure, missed daily archive, or free space approaching the backup guard of 3 GiB plus database size. Last observed 11 GiB free, 39% used, 1,210 MiB available and zero failed units. The newest local dump observed was from the 05:17 UTC drill. Use the [isolated cluster procedure](../deploy/ops/README.md) and never restore over the live database. An approved independent destination and key custody are still needed for host loss.
* [Free Plan](../artifacts/continuity/live/host.json) was active with about $155.27 in credits. Check remaining balance and expiry in Billing weekly. The ADR compute and IPv4 estimate of roughly $27 to shutdown excludes storage and other usage. No automatic paid upgrade. No Elastic IP is associated. **Do not stop or replace the instance**. Preserve the February 1 00:10 UTC timer and the previous application. Prior app compatibility does not authorize a database downgrade.
* The temporary single-source windows for [timer inspection](../artifacts/continuity/tls/access-timer.json) and [rotation](../artifacts/continuity/tls/access-rotate.json) were revoked and rechecked. No public SSH rule, role change, host replacement or new monitoring service was introduced.

## Earlier pre-rotation observations

# Current handoff · fabf1850ced1

### December 27 decision

[Five external probes](../artifacts/peak/production-check.jsonl) matched the serving revision, TLS identity, model readiness and unsigned MCP rejection. Keep fabf1850ced1 and rollback 66538c71df4c. Confirm a **later** presented expiry by December 29 and inspect the renewal journal and Nginx reload if unchanged. Keep the February 1 shutdown. The app and deployment paths stay unchanged.

### Renewal delivery check

The [existing unit](../artifacts/continuity/tls/observed.txt) runs Certbot every six hours. After each attempt, [60-tls-delivery.conf](../deploy/ops/tls-delivery.conf) runs [the delivery check](../deploy/ops/tls_delivery.py) even if renewal failed. It compares cert.pem with a new loopback connection validated for the public IP and trust chain. It retries during worker turnover. [Installation checks](../artifacts/continuity/tls/monitor-installed.txt) include deployed digests.

Inspect `sudo journalctl -u twiggy-renew.service --since '24 hours ago'` for a check every six hours. Warning at 48 hours left means inspect Certbot logs, DNS-independent HTTP-01 access on port 80 and the next timer immediately. A stale leaf, invalid chain, unreachable listener or 36 hours remaining fails the check. For stale delivery, first verify the newer disk certificate and key configuration, run `sudo nginx -t && sudo systemctl reload nginx`, then `sudo /usr/bin/python3 -I /usr/local/sbin/twiggy-tls-delivery`. Confirm independently from outside the host with `openssl s_client -connect 13.239.133.4:443 -verify_ip 13.239.133.4 -verify_return_error </dev/null` and run the public probe. For an issuance error repair the challenge route, rehearse on staging, then retry normal renewal once when due. Avoid repeated forced orders.

Journal entries are local. External notification and independent monitoring remain open. To roll back just this check, move the single drop-in out of /etc/systemd/system/twiggy-renew.service.d/, run `sudo systemctl daemon-reload` and verify the timer and original deploy hook. Preserve the service, certificates, original renewal configuration and shutdown target.

Before any future connected-assistant deployment, repeat a fresh isolated restore, test schema 25a5d989163a and exercise both the deployed fallback and the new code. [Local recovery tests](../tests/test_candidate_migrations.py) use synthetic data and a previous application. Preserve assistant, spending and request records. Do not downgrade tables as a rollback shortcut. No external backup, alert destination or new domain has been authorized.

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

## Candidate only · preserve history during rollback

Run [the rehearsal](../tests/test_candidate_migrations.py) with `CHECK_PREVIOUS_RELEASE=1 uv run --locked pytest -q tests/test_candidate_migrations.py` in a full clone containing fabf1850ced1 and 66538c71df4c. The shallow CI path exercises database recovery alone. This test always uses synthetic data and disposable PostgreSQL.

1. Seed ab130c93cb00 with a user, profile, order, cart and previews. Upgrade through all four migrations. Compare legacy rows and populate retry, grant, spend and attribution records. Dump and restore to a separate database. Verify every application row.
2. Run the two archived backends in turn against the upgraded copy. Each authenticates the restored session, reads quantity two and reads the previous order. Compare every table again. These checks cover read compatibility. Neither binary enforces new assistant limits.
3. The candidate must recognize a retried add, refuse a consumed preview and reject a preview invalidated by a cart change.
4. Only on this disposable copy, downgrade and re-upgrade. Prove legacy rows survive while cart_requests, assistants and assistant_orders return empty. A schema downgrade **loses retry history, grants, spending and order attribution**. Preserve the database and review intervening writes before any real recovery.

[Local gate](../artifacts/peak/engineering.txt). The judging deployment remains on ab130c93cb00. This exercise does not establish off-host recovery or a live rollback.

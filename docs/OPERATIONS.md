# Current handoff · 324afdb84a5e

Sydney, 26 December 2026 UTC. [Public service](https://13.239.133.4/) · [preflight and restore](../artifacts/ascension/context/live/restore.txt) · [cloud checks](../artifacts/ascension/context/live/host.json) · [runtime checks](../artifacts/ascension/context/live/probes.jsonl). Earlier dates in the [operations guide](../deploy/ops/README.md) are historical.

## Before each judging session

Run `uv run --locked python scripts/probe.py https://13.239.133.4 324afdb84a5e` and `uv run --locked python scripts/check_release.py`. Expect five valid IP certificates, the right build, a ready database, a separately available model, rejection of unsigned MCP calls, and 116 matching public files including 92 WebPs. A successful static page alone says nothing about the planner. The probe is on demand. No external alert service was added.

* HTTPS currently presents a certificate valid from 24 December 04:33:36 through 30 December 20:33:35 UTC. The renew timer runs every six hours. The last observed check succeeded at 06:00 UTC on Dec 26. Verify that the expiry advances by Dec 29 UTC. If unchanged, inspect the renewal service result, ACME challenge route and Nginx reload immediately. Never suppress TLS checks. A timer firing does not prove a new certificate will be issued.
* Recheck Free Plan status, recent usage, disk, swap and EC2 health before any change. USD 156.08 credit was observed on Dec 26. The previous [compute and IP projection](../artifacts/day7/README.md) was about USD 29 to shutdown, before storage and other activity. This is no guarantee of available balance. Stay on the existing plan and host. The stop timer targets 1 February 2027 at 00:10 UTC.
* The daily 20:00 UTC archive is on the same disk. Before promotion, use the established backup and restore-check scripts in the current release. The latter checks a temporary 16/regress cluster, non-production port, 120 restaurants, 3,000 dishes and migration ab130c93cb00. Never test restore over the live database. An independent encrypted backup requires a destination, key custody and retention agreed with the owner. Disk or account loss remains an open risk.

## Containment and rollback

If the public hash, catalogue or checkout invariant breaks, stop promotion. Under the existing authorization check the pinned host, allow only the current operator /32 for maintenance and revoke only the rule created for this window. Preserve live state and take a fresh archive. Confirm unchanged migrations and the old release's manifest at `/srv/twiggy/6ed744c4076d/artifacts/ascension/serving.sha256` relative to that directory. The previous virtualenv and tree were retained. Root-only rollback copies of the environment and Nginx site are in `/root/rollback-324afdb84a5e`.

Restore those matching files and point `/srv/twiggy/current` back to the verified old directory. Restart Twiggy, validate and reload Nginx and rerun the probes with 6ed744c4076d. Use `scripts.check_release.verify` with the first concierge manifest. Compare the public result with the database and model checks. Never reseed or roll back user data as part of a code rollback. Recheck access cleanup even on failure. The rollback path was prepared and checked. This release did not perform a live failback drill.

The earlier illustrated release db95fdfe666c is also retained. Use its own Day 7 manifest and matching archived configuration if the first concierge has to be rolled back as well. The two promotions used separate archives and revocation checks. Both used the existing schema and no reseed.

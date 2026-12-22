# Public checks · 2026-12-22 UTC

[Production](https://13.239.133.4) · [release CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50963939863)

The existing Sydney Free Plan account reported ACTIVE and US$159.556319 remaining at about 03:32 UTC. The returned plan expiration was 2027-06-09. This is an account-level reading subject to delayed usage. The [previous resource estimate](../host-check.md) is not an actual invoice. No plan changes, paid inference or new services. The CPU model shares the existing instance with PostgreSQL and nginx.

The service was updated from 50a69a537239 to 1794b98b66e4 and then 74497879da8e in separate directories. Both backup jobs returned success, the latest completed at 03:34:09. No migration changes or reseed. Each release ran the existing deploy/release.sh and reported its revision through /ready. Each manifest passed 46/46 checks on the host via sha256sum --strict -c - from /srv/twiggy/current. Only planner.py and policy.py differed between the two manifests. Manifests include the distributed synthetic seed, which was not installed on this existing DB. The real-model evaluations compared responses with the raw organizer data.

During the final public evaluation around 03:34:49, free -m showed 1905 MiB total, 1371 available and 237 MiB swap used. Model RSS was 1078988 KiB, including mapped pages. One-minute load was 1.31. The host showed twiggy-renew scheduled for 06:00 UTC, twiggy-backup at 20:00 UTC, and twiggy-stop at 2027-02-01 00:10 UTC. These observations do not establish future renewal, restore or uninterrupted availability. The temporary SSH rule restricted to the operator's current IP was revoked after verification. No private key or bearer is required to read these receipts.

Retain the prior release for rollback using [ADR 002](../../docs/decisions/002-release.md). No disaster restore was performed this run. Off-host backup, post-shutdown storage disposition and long-term address stability remain open.

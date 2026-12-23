# Demo host recovery

23 December UTC · [Recovery evidence](../../artifacts/closure/restore.txt) for 2f3cda1b0035. Previous target 0fa7c39a3634. Confirm actual symlink and manifest before rollback. Verify certificate expiry externally with `openssl s_client -connect 13.239.133.4:443 </dev/null 2>/dev/null | openssl x509 -noout -dates`. The observed certificate expires on 27 December at 20:45 UTC. Confirm a later expiry before then. A timer alone cannot demonstrate renewal.

The encrypted root disk stores both PostgreSQL 16 and local dumps. The backup timer runs at 20:00 UTC daily. Each successful archive is owner-only and passes a pg_restore read before rename. Keep these files off Git. This protects against application mistakes within the available space. Losing the volume loses both copies. Monitor free space and timer failures. No automatic removal is enabled.

On the authorized Ubuntu host install the timer with root privileges from this directory.

```sh
install -m755 backup.sh /usr/local/sbin/twiggy-backup
install -m644 twiggy-backup.service twiggy-backup.timer /etc/systemd/system/
systemctl daemon-reload
systemctl start twiggy-backup.service
systemctl enable --now twiggy-backup.timer
bash restore-check.sh
systemctl list-timers twiggy-backup.timer twiggy-renew.timer twiggy-stop.timer
```

The drill restores the newest archive into a temporary postgres cluster. It verifies the alternate port, cluster name, counts and Alembic revision. Update the revision assertion when deploying migrations. The [first drill](../../artifacts/restore.txt) used release ab612dbc7df7. No change to the running database.

For incident recovery, stop writes and preserve the damaged database. Verify a selected archive on an isolated server first. Restore to a new empty database using pg_restore --single-transaction --no-owner --no-privileges with an explicit destination. Check counts, migration compatibility and historical order snapshots. Invalidate restored sessions, confirmations and invites before switching the service configuration to the recovered database. Reconcile any post-snapshot orders with the owner first. Re-run the authenticated smoke and browser checks after switching. Never overwrite the only live copy.

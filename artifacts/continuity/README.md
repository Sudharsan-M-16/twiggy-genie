# December 27 operational assurance

The [active certificate](tls/tls-before) was verified publicly by IP and chain at 10:21 UTC. Its expiry is December 30 at 20:33:35 UTC. [Host observations](tls/observed.txt) cover the renewal service, ACME configuration, prior certificates, history, backup timer, existing fallback and February 1 poweroff target. The timer targets poweroff.target directly, with no separate stop service.

[Staging rehearsal](tls/rehearsal.log) at 10:28 UTC used the configured Certbot binary with `renew --cert-name 13.239.133.4 --dry-run --no-random-sleep-on-renew --run-deploy-hooks --deploy-hook "/usr/bin/systemctl reload nginx"`. The challenge went through [staging HTTP-01](tls/schedule.txt), Nginx reloaded and the production chain stayed byte-identical. No production issuance was expected. [ACME Renewal Information](tls/ari.txt) suggested 11:27:25–14:38:14 UTC. The next automatic check was scheduled at 12:00 UTC. A successful scheduler invocation alone cannot establish renewal.

Temporary access was restricted to a single source, removed after inspection and independently re-listed. Keep the original access rule in place. No production application change or backup export.

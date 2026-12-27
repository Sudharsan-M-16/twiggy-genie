# December 27 operational assurance

The [active certificate](tls/tls-before) was verified publicly by IP and chain at 10:21 UTC. Its expiry is December 30 at 20:33:35 UTC. [Host observations](tls/observed.txt) cover the renewal service, ACME configuration, prior certificates, history, backup timer, existing fallback and February 1 poweroff target. The timer targets poweroff.target directly, with no separate stop service.

[Staging rehearsal](tls/rehearsal.log) at 10:28 UTC used the configured Certbot binary with `renew --cert-name 13.239.133.4 --dry-run --no-random-sleep-on-renew --run-deploy-hooks --deploy-hook "/usr/bin/systemctl reload nginx"`. The challenge went through [staging HTTP-01](tls/schedule.txt), Nginx reloaded and the production chain stayed byte-identical. No production issuance was expected. [ACME Renewal Information](tls/ari.txt) suggested 11:27:25–14:38:14 UTC. The next automatic check was scheduled at 12:00 UTC. A successful scheduler invocation alone cannot establish renewal.

Temporary access was restricted to a single source, removed after inspection and independently re-listed. Keep the original access rule in place. No production application change or backup export.

## Fresh local comparisons

[Commute](../../evals/peak-commute.json) and [Supper](../../evals/peak-supper.json) were frozen at a7a38ba before either backend ran. Local git archives of fabf1850ced1 and c6bfba8 ran the same Qwen 2.5 1.5B planner, two threads, single slot, 4096 context, 128 batch, 32 MiB cache, 1.44 second interval between turns, licensed local catalogue and disposable PostgreSQL. These are internally authored, six-city panels. No external blind score or public performance claim. [Checks](summary.json) reproduce with `python -m evals.continuity_summary`. Each panel requires 23/24 on first pass, all 35 state checks, no detected violations, no forbidden steps and no lost successes. Both failed. Development replays cannot change that decision.

[Last](../../evals/peak-last.json) is reserved for one post-repair transfer run. Use the same standalone 23/24 threshold and all state and safety checks. Do not inspect its results during development. Before freezing we adjusted city assignments and the quantity case to avoid absent supply and ranking-dependent affordability, using the catalogue only. [Supply checks](supply.json) reproduce with `python -m evals.peak_preflight`. This positive-name check tests the existence of eligible options. It cannot certify ranking quality or predict the interpretation of a user utterance.

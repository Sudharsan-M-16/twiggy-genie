# Sydney release · 23 December 2026

[Live application](https://13.239.133.4) · [Serving commit](https://github.com/Sudharsan-M-16/twiggy-genie/commit/8fe35dfe4b839aa1e070f4e61f70535f944f787c) · [Local product evidence](../day3/README.md)

The read-only AWS MCP retry failed authorization. SDK sessions using the existing Sydney profile verified the STS account against the reservation owner and the named demo instance at the expected IP. No account or IAM changes. The [sanitized host record](host.json) shows both EC2 checks OK, standard-volume settings on the encrypted 18 GiB gp3 disk and the Free Plan balance. The instance uses standard CPU credits. Before release the host reported 11 GiB disk and 1,286 MiB memory available.

### Credit envelope

At 04:51 UTC the Free Plan was active through 9 June 2027 with USD 158.78 reported credits. The AWS Price List API for Sydney returned USD 0.0264/hour for shared Linux t3.small and USD 0.096/GB-month for standard gp3. [Public IPv4 pricing](https://aws.amazon.com/vpc/pricing/) adds USD 0.005/hour. For a rounded-up 961 hours through the 1 February 00:10 UTC shutdown, compute is USD 25.37, address USD 4.805 and storage about USD 2.27 using 730 hours/month. Estimated base total USD 32.45 leaves USD 126.33 before other usage. Even twice the base would leave about USD 93.88. Billing lag, traffic, shared account usage and future prices remain uncertain. No paid inference or new AWS services. Shutdown retains storage. Review retained data with the owner.

### Change and recovery

1. Verified the pinned SSH host and existing key. The first file check needed sudo to traverse the protected directory. Closed that attempt's rule before retrying with the established privileged operator. All 60 old release hashes matched. Service files, environment shape, nginx configuration, schema and prior symlink were checked before any switch.
2. Created a [fresh backup and isolated restore](restore.txt) at 04:49 UTC. PostgreSQL restored 120 official restaurants, 3,000 dishes and the current Alembic head. The disposable restore cluster was removed. Dumps stay private on the same encrypted host. Loss of the volume remains a risk.
3. Rebuilt the exact candidate with npm ci, lint, TypeScript and Vite. All files outside the built frontend matched the old manifest. Used deploy/release.sh with an existing current symlink. The seed branch did not run. The production database stayed in place. The locked dependency sync and Alembic head check ran without a schema change.
4. The service restart briefly refused loopback connections during readiness polling. The new symlink and model then passed readiness. [153 file digests](serving.sha256) matched before activation and [153 checks](host-check.txt) passed through the active symlink. The previous directory and executable remain available. On confirmed rollback, restore the prior symlink and RELEASE value together, restart twiggy and verify readiness. No database restore is needed for this frontend-only switch.
5. Only temporary operator /32 rules created by this deployment were revoked by returned rule ID. The existing SSH /32 was preserved. Verified after release through EC2. TLS matched the public IP. The observed cert expires 27 Dec 20:45 UTC. Renewal last succeeded 23 Dec 00:00 UTC. Renewal, daily backup and automatic shutdown timers were active after deployment. Verify the next certificate rotation before expiry. These checks do not guarantee future availability.

### Verification on the public address

- [MCP SDK smoke](smoke.json) negotiated 2025-11-25, discovered 15 tools and exercised the eight required calls. It checked anonymous and foreign origin rejection, cart edits, stale preview, cross-user access, concurrent placement, replay, high-value approval and cancellation. All [five short probes](probe.jsonl) observed the expected revision, an available model and rejection of unsigned MCP requests.
- [Official evaluation](official.json) and [40 traces](official.jsonl) used the live Qwen2.5 1.5B planner and authenticated tools. All tasks completed, 35 passed and zero constraint violations were detected. Cases 5, 15, 20, 29 and 34 remain failures. See the [catalogue investigation](../retrieval-review.json). Mean 4.004 s, median 3.940 s and p95 4.488 s compare with the previous public 3.956 / 3.946 / 4.390 s. No speedup established. There were 111 tool attempts, 40 model calls, 5,321 prompt tokens and 605 completion tokens. Self-hosted inference API cost ₹0. Infrastructure consumes credits separately.
- [All 120 public files](public-files.json) matched their build hashes over HTTPS, including 92 WebP assets. [Chromium results](layout/results.json) show zero decode errors, no horizontal overflow at nine widths, six families per first page and zero adjacent artwork repeats in 180 cards. The single-session 900px-high lab run recorded LCP from 1.94 to 6.912 seconds and maximum summed layout shift below 0.017. Only 4/9 LCP samples met 2.5 seconds. Browser caching and network conditions vary. Field INP and device audio remain unknown.
- [Desktop](layout/1440.jpg) · [320px](layout/320.jpg) · [390px](layout/390.jpg) · [430px](layout/430.jpg) · [Tablet](layout/768.jpg) · [Wide](layout/1920.jpg).
- [Local gate](verify.txt) passed Ruff, Pyright, dependency consistency and 119 tests including a new HTTP integrity regression. Browser instrumentation now loads axe via Playwright before navigation. Inline script insertion was rejected under the production CSP in a local reproduction. No serving files or CSP were changed for the tests.

After the owner's remote login, AWS MCP still returned “McpException - MCP invocation failed: Authorization error when sending message”. No EC2 API receipt, IAM denial or more specific upstream code was provided. The configured proxy profile matched. The same session profile worked independently through the Python SDK, including a second post-deployment check at 04:54 UTC. The unresolved connector problem does not require changing IAM to operate this release.

### Browser regression and scope

[18/18 public Playwright checks](browser.txt) passed, nine desktop and nine mobile. The runs exercised real HTTPS, demo entry, multilingual quantity edits, explicit consent, tracking, cancellation, repeat-order suggestion, alternatives, keyboard return, voice failure handling and both first and second recommendations on page two. Axe found no violations in the selected rules for menu, login and preview. This is sampled browser evidence. It does not certify WCAG compliance or physical audio. [Desktop preview](desktop-preview.jpg) · [Mobile preview](mobile-preview.jpg).

No signup or new cloud account was requested during this deployment. Four browser workflows per viewport that create persistent logins were excluded. Those remain covered by [earlier local evidence](../day3/browser.txt), including saved preferences and profile changes. Elevated checkout was independently verified via the live MCP flow. The evaluation endpoint provisions isolated simulated identities and the runs create simulated orders. Existing records were never replaced. Device verification still requires the owner's [microphone and playback checks](../day3/README.md).

### Reproduction

The first three commands read the existing evidence or public assets. Later commands generate new simulated activity. Run sequentially with the project environment installed and official files available privately. Use fresh paths for evidence and maintain per-IP quotas.

```bash
python3 evals/receipts.py artifacts/day3-live/{official,owner,product}.json
uv run python scripts/check_release.py
uv run python scripts/probe.py https://13.239.133.4 8fe35dfe4b83
export APP_URL=https://13.239.133.4
uv run python scripts/smoke.py "$APP_URL"
uv run python evals/chat.py --base "$APP_URL" --cases "$(find data/official -name intents.json -print -quit)" --model self-hosted/qwen2.5-1.5b --out /tmp/official-public-replay
cd frontend
node tests/visual.mjs /tmp/fresh-day3-layout
OFFICIAL=1 TEST_MODEL=1 CAPTURE_DIR=/tmp/fresh-day3-layout npx playwright test day2 official owner product --grep-invert "high total|owner account|two different|profile edit"
```

The official evaluator returns a nonzero exit when any task fails. Use evals/owner.json or evals/product.json as the case file with a different output prefix to repeat the separate development suites.

### Additional authenticated conversation replays

The [owner scenarios](owner.json) passed 8/8 over 15 turns, with 5.125 tools per task and 10 model calls. The [product scenarios](product.json) passed 5/5 over 10 turns, with 5.6 tools per task and eight model calls. Both used live Qwen, reported no detected violations and were independently recomputed from the [owner](owner.jsonl) and [product](product.jsonl) traces. These are repeats of local development cases. Mean whole-task times were 5.778 and 8.595 seconds respectively, including multi-turn tasks. They are separate from the 40 official single-turn intents.

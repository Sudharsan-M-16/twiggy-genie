# Living ticket · challenger decision

Retain [db95fdfe666c](https://13.239.133.4/) for submission. Local application 51feca4 is an independent branch based on fe5e37e. No promotion, new service, paid inference or submission. [72 statuses](criteria.csv) remain identical to Day 7. The 49 M rows, G1–3 and B2–4 have cumulative verification. Across 72 rows there are 58 verified, 10 implemented, three tested and one blocked. These categories describe evidence, not points.

## Comparative decision

[Seven pinned implementations](../day7/comparison.md) remain the source comparison. Their reported task scores mix different refusal rules, local and public timings, retries and turn boundaries. No external entry was executed or ranked. We chose three observable distinctions.

|Decision|Test and finding|Remaining risk|
|---|---|---|
|Identify the kitchen before a conflicting add|[Desktop](cart-1440.png) shows the active kitchen, scoped menu link and separate-order warnings on incompatible cards|Need uncoached users to measure mistaken adds|
|Keep consent separate from the basket|[Mobile](cart-390.png) shows review and limit together. [Regression](../../frontend/tests/ticket.spec.ts) tests deadline retirement and refusal feedback on the sheet|Client clock may differ. Only the server authorizes|
|Split discovery success from transaction safety|[Official](../day7/live/official.json) remains 35/40 with all 40 state checks and zero observed violations. Five catalogue misses remain scored failures|No claim that competitors' 40/40 uses this oracle|

[Incumbent desktop](../day7/live/layout/1440.jpg) · [challenger](layout/1440.jpg) · [incumbent phone](../day7/live/layout/320.jpg) · [challenger](layout/320.jpg) · [small cart](cart-320.png). The new ticket retains the illustrated menu and six-card references. It adds revision, remaining spend, line subtotals and a review stamp. The sheet still needs vertical scrolling on narrow devices. No new tracking or ordering authority.

## Intelligence and latency

Frozen at 5cf253d before the serving changes. [36 tasks](../../evals/ticket-frozen.json) across six cities, 58 turns, 12 multi-turn. Self-authored after prior evaluations. Both runner IDs record the pre-commit HEAD. First used unchanged baseline backend, replay used the working changes committed as 51feca4. Loopback Qwen 2.5 1.5B, llama.cpp b13559, two threads, one slot, 4096 context. Use the existing official import and local model setup. Run evals/chat.py with --cases evals/ticket-frozen.json --model qwen2.5-1.5b --out and a fresh output stem. Validate both summaries with evals/receipts.py.

|Local per task|[Frozen first](first.json)|[Development replay](replay.json)|
|---|---:|---:|
|Task / multi-turn|35/36 · 11/12|35/36 · 11/12|
|Observed violations / successful state reads|0 · 58/58|0 · 58/58|
|Mean / median / p95 ms|1371 / 990 / 4235|1210 / 881 / 3806|
|Mean first tool ms per turn|15.9|16.7|
|MCP calls / model calls|149 / 41|149 / 36|
|Prompt / generated tokens|6778 / 574|5666 / 510|

[First traces](first.jsonl) and [replay](replay.jsonl) retain the failed pair expectation. Two ₹341 portions exceed a strict sub-₹470 request. The cart stayed at ₹341 and no new preview was issued. Keep the original denominator. This suite checks application state without an independent raw catalogue join. First tool timing includes cart reads, not user-perceived answer time.

Explicit ordinal nouns now resolve against the validated visible choices. Five tasks avoided a model call. No bypass for new constraints, consent or ambiguous quantities. Same machine, different runs with some overlapping local checks. The reduction in model calls is reproducible from traces. The observed 11.7% mean difference needs replication. It does not fix the official single-turn bottleneck.

[Prompt ABBA](pairs.jsonl) · [second](pairs-2.jsonl) · [third](pairs-3.jsonl). Run PYTHONPATH=backend .venv/bin/python evals/prompt_pairs.py against port 8087. Eight requests repeated six times per condition. Incumbent 42/48 correct actions, mean 767 ms, 5952 input and 636 generated tokens. Compact 30/48, mean 1390 ms, 3216 input and 1200 generated. Reject compact. Repeated observations are correlated and measure routing only.

[Local bursts](burst.jsonl) passed 1, 2 and 4 simultaneous tasks with maximum elapsed times 846, 740 and 1279 ms respectively. [First attempt](burst-partial.jsonl) hit HTTP 429 after replay at width four. Cooldown preserved rate controls. Same prompt can benefit from cache. [Live pair](../day7/live/pair.jsonl) remains the production bound. Public official mean/p95 3983/4981 ms exceed 3000/4000 targets. Planning 2613 ms plus 1126 ms residual already exceeds the mean target. Residual includes client work. No evidence to increase parallelism on the two-vCPU host.

## Release gates

- [Local coverage](coverage.txt) 219 tests, 98.265% branches, policy 26/26. One Starlette test client deprecation warning. Ruff, Pyright, build, lint, pip audit and secret checks passed. First backend run hit the session IP quota in two new cases. A separate local server fixture isolates these tests with unchanged limits.
- [Desktop and mobile](browser.txt) 41/44 first pass. Three mobile cases showed rate-limit feedback. [After cooldown](browser-retry.txt) 3/3. Covered keyboard and axe samples, reduced motion, high-value approval, group, personalization, tracking, speech fallback and recovery. No certification or physical speech claim. [Local layout](layout/results.json) nine widths without horizontal overflow or broken assets. [Cold](cold.json) 9/9 LCP 64–124 ms, CLS ≤0.048, largest recorded interaction 24 ms. Lab samples only.
- [Inspector](inspector.json) listed 15 tools and read an authenticated empty cart. [Live Python client](smoke.json) exercised all eight mandatory tools, high-value approvals, isolation, stale preview, concurrent placement and cancellation. [Additional loopback checks](contract.jsonl) with scripts/ticket_contract.py passed 15 assertions in five independent basket pairs. No independent full security audit or third-party assistant certification.
- [Five probes](probes.jsonl) passed after a [short timeout](probes-partial.jsonl) cut the first run at four. [AWS](operations.json) showed both checks OK, active Free Plan and USD 157.70 credits against the previous roughly USD 29 compute/IP estimate excluding other usage. No ingress change. One existing non-world SSH /32 remains unattributed. [Prior restore and timers](../day7/live/restore.txt) cover same-host restore and scheduled shutdown February 1 at 00:10 UTC. [Host manifest](../day7/serving.sha256) and [public delivery](../day7/live/files.json) reused for unchanged release. No off-host recovery verification.
- [Public cold repeat](live-cold.json) 6/9 vs [previous 9/9](../day7/live/cold.json) on the same release. 390, 430 and 768 px measured 2524, 2580 and 2540 ms. All three selected the photo. At 390 px HTML discovery began around 832 ms and the HTTP/1.1 JavaScript fetch completed around 2165 ms. Maximum CLS 0.00861. Prioritize a matched resource priority and connection reuse trial before changing artwork. No public challenger samples.

## Owner checks before promotion

On a real phone allow microphone access and dictate “Show vegetarian lunch under ₹400”, “मुझे बिना दूध वाला शाकाहारी खाना चाहिए” and “Spicy veg dikhao, teen sau ke andar”. Verify the editable transcript, exclusions and absence of automatic checkout. Enable audio, request a recommendation and replay it. Record browser, OS, language, audibility and errors. Until these checks pass, owner acceptance remains 13/15. Have uncoached users try both layouts for kitchen identification, conflict recovery, total, review versus placement and cancellation. Check real screen reader and zoom. Freeze the stable build until a measurable usability gain, full CI and comparable public gates justify promotion. Submission remains owner controlled.

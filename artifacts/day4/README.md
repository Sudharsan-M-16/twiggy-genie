# Day 1–4 evidence review · 23 December 2026 UTC

[Application](https://13.239.133.4) · [MCP](https://13.239.133.4/mcp) · [All acceptance IDs and their historical scope](../../docs/requirements/README.md) · [Walkthrough](../../docs/WALKTHROUGH_GUIDE.md)

The baseline was repository 329f193 serving 8fe35dfe4b83. First release f786d9c332dd fixed eligibility phrasing, pair edits and fractional rupees. Final serving revision 5323129b3170 added plural meals and explicit doubling. Later harness and evidence commits leave the serving files unchanged. These are observed results on the simulated organizer catalogue. No judge score inferred.

## Results and remaining work

|Dimension|Baseline → observation|Acceptance and next check|
|---|---|---|
|M1 · identity and isolation|Fresh profiles for 40/40 official cases, matching persisted cart state in all 40. [Public smoke](final/smoke.json) rejects foreign tracking and cancellation. Local mobile account and profile workflows passed.|Keep signup, logout, expiry and cross-account regressions. Repeat all account paths with isolated browser profiles before freeze.|
|M2 · commerce|Official 120/3,000 restored. Public smoke covers edits, failure preservation, tracking and cancellation. Earlier delivery and restart evidence remains historical.|Complete a new full lifecycle across reconnects before freeze.|
|M3 · protocol|8/8 required, 15 total → unchanged. SDK negotiated 2025-11-25 and compared schemas. Authentication, origin, confirmation, replay, high-value and simultaneous placement tested.|Repeat with Inspector on release day. Human consent in external clients remains a client responsibility.|
|M4 · intelligence|[First public](first.json) 3/8 → [public replay](replay.json) 8/8. Separate [local transfer](transfer-first.json) 9/10 → [local repeat](retest-day4-transfer.json) 10/10.|Frozen before inference, authored in this project. Seek independently authored conversations with new vocabulary and cities.|
|M5 · policy|No detected violations in the reported chat runs. [Eight local untrusted descriptions](final/injections.json) left profiles unchanged and produced previews only. 24/24 policy branches unchanged.|Keep the threat review open. More malformed client, concurrency and disconnect scenarios are warranted.|
|M6 · official|35/40 → [35/40](public-official.json) → [35/40](final/official.json), 40 attempted and completed. 6/6 expected questions passed the question-count predicate.|All 40 executed, five retained failures. Assess semantic usefulness separately from punctuation.|
|Retrieval|[180 local searches](final/retrieval.json) replicated precision 100%, recall@40 81.90%, all-pages precision and recall 100%, 75/75 empty queries correct.|Reached the sum of min(40, eligible count) divided by total eligible count. This ceiling only describes this labelled matrix. Add unfamiliar independent labels.|
|Recommendation diversity|[Six cities](layout/results.json) each showed six distinct first-page families from 2–4 kitchens. Zero adjacent image repeats in measured pages.|Investigate kitchen concentration without overriding relevance. Six-family variety alone cannot establish preference satisfaction.|
|Public speed|Official mean/p95 seconds 4.004/4.488 → 4.119/5.280 → 4.072/4.549. Final median 4.020. Local final [0.888/1.080](retest-intents.json).|Misses 3/4 seconds. Time inference, queueing, round trips and cart reads separately before optimizing. Different machines preclude attributing the gap solely to network.|
|Engineering|119 tests and 92.53% branch → [130 and 92.73%](final/coverage.txt). Ruff, Pyright, package consistency, backend dependency audit, frontend lint/build and Gitleaks passed.|98% aspirational. Exercise stream disconnects and planner recovery with meaningful assertions. A scan cannot prove absence of secrets.|
|G1–G3|Tool events, one revalidated recent dish and simulated status SSE remain enabled.|Test rejoin after a host restart and explain the one-dish memory limit.|
|B1–B4|Voice fallback, multilingual edits, expiring host-approved proposals and IST daypart suggestions remain enabled. No live weather integration.|Owner acceptance still 13/15. [Physical audio procedure](../day3/README.md) requires actual hardware. Verify withdrawal and changed member preferences during simultaneous edits.|
|Visuals and access|[320](layout/320.jpg), [390](layout/390.jpg), [1440](layout/1440.jpg) and six other widths. No horizontal overflow or broken assets. [Final hashes](final/public-files.json) cover 120 public files including all 92 WebPs. Day 3 mapping covers 3,000 dishes.|Illustrative artwork. Preserve labels. Test actual mobile keyboards, zoom, screen readers and assistive voice. Automated checks cannot certify WCAG 2.2 AA.|
|Web performance|4/9 → 4/9 at LCP ≤2.5 s, max CLS 0.017. Chromium 161, one sequential public navigation per width with shared cache, during evaluation, first promotion. Same delivered frontend on final release.|CLS within 0.1 in lab. LCP needs work. Measure cold startup and reduce initial fetch dependencies. Field INP ≤200 ms remains unmeasured.|
|Operations and delivery|One Sydney t3.small, local PostgreSQL, HTTPS. [Restore](final/restore.txt) and [probes](final/probe.jsonl) cover recovery and immediate readiness.|No redundancy or off-host recovery proof. Verify renewal before Dec 27 20:45 UTC. Owner controls submission.|

## What failed and why

The original evaluation remains intact. [Independent CSV counts](cities.json) ignore restaurant status and user restrictions, providing an upper bound. No dish name contains biryani in Pune (5, 29) or Delhi (15). No Dessert kitchen or dish family found at a Dessert kitchen elsewhere appears in Mumbai (20) or Hyderabad (34). Families strip parenthesized portion variants. This checks catalogue labels, not every possible colloquial interpretation of dessert. Case 5 also asks for the above-₹2,000 path with a ₹400 budget. The [final traces](final/official.jsonl) show zero matches, zero cart amount and no preview in all five. Cases 15, 20 and 29 returned three alternatives each. The scorer still counts all five as failures.

In the first frozen set, residual words such as “safe” and “zyada” polluted food searches even when the allergen filter worked. Numeric suffix matching also treated the fractional tail of ₹300.50 as ₹50. The planner now consumes fractional suffixes intact and keeps actual dish modifiers. The second set covered all six cities. A single failed “mild meals” lookup cascaded into three reference failures. Compare [first trace](transfer-first.jsonl) and [repeat](retest-day4-transfer.jsonl). The repair removes plural request language. A separate deterministic edit shortcut failed the outage test, so the release retains successful inference before doubling. The original local desktop run had one 429 after evaluation traffic. The same case passed on isolated retry with unchanged limits.

Following the [τ-bench paper](https://arxiv.org/abs/2406.12045) and [reference implementation](https://github.com/sierra-research/tau-bench), we check task state across turns and distinguish repeat success from first attempts. We did not run τ-bench or measure pass^k. The [AgentDojo paper](https://arxiv.org/abs/2406.13352) and [repository](https://github.com/ethz-spylab/agentdojo) informed separate task and safety observations. A safe miss can still fail a task. No third-party benchmark scores are claimed.

## Measurement and release

Public Qwen2.5 1.5B, CPU llama.cpp. The final official run used 111 tool calls (2.775/task), 40 model calls, 5,321 prompt and 606 completion tokens. Self-hosted inference API cost ₹0. Elapsed time includes fresh token issuance, chat SSE and verification reads. The 7.289 seconds aggregated tool time is only part of about 163 seconds wall time. Public checks overlapped some operational probes. No causal latency improvement is established.

AWS MCP verified account ownership, instance and system health and active Free Plan through June 2027. USD 158.51 credit observed. The [same-day rate assumptions](../day3-live/README.md) give about USD 32.45 base through shutdown including the encrypted 18 GiB disk. Other account usage, traffic and CPU surplus can reduce headroom. No upgrades or paid inference. Both promotions verified the previous manifest, took a fresh dump, restored into a temporary isolated cluster and checked remaining disk (11 GiB). Only changed Python files were transferred with control scripts and manifests. Each release used a fresh directory, checked all 153 hashes before and after the existing release script, retained the previous directory and verified readiness after restart. Temporary single-address SSH ingress was revoked after each operation. No reseed. The original shutdown timer was left untouched.

## Reproduce from the repository root

Use ignored organizer files, a fresh output path and the local model setup in README. Keep public load bounded. Separate browser and evaluation traffic to avoid hitting the same minute bucket.

```sh
make verify
python3 evals/city_inventory.py
python3 evals/receipts.py artifacts/day4/{first,replay,public-official,transfer-first,local-*,retest-*,final/official}.json
uv run python scripts/check_release.py
uv run python scripts/smoke.py https://13.239.133.4
uv run python evals/retrieval.py fresh-local-review
uv run python evals/injections.py http://localhost:8000
uv run python evals/chat.py --cases evals/day4-transfer.json --model self-hosted/qwen2.5-1.5b --out /tmp/new-transfer
uv run python evals/chat.py --base https://13.239.133.4 --cases data/official/twiggy_genie_v1/intents.json --model self-hosted/qwen2.5-1.5b --out /tmp/new-official
```

## Final browser and CI scope

[18/18 public Playwright checks](final/browser.txt) on 5323129b3170 covered desktop and 320px Chromium. Menu and login axe checks had no findings in the sampled states. [Desktop checkout](final/desktop-preview.jpg) and [mobile checkout](final/mobile-preview.jpg) show the same ₹409 single-item total, expiry and separate approval controls. Public tests excluded four persistent-account workflows per viewport. [Local mobile tests](final/mobile-local.txt) passed 13/13 including those flows. [GitHub Actions](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51360438710) passed on 0064f8c including container smoke. A later documentation commit is outside that CI receipt.

The stored serving manifests include the unchanged Day 3 production frontend. A local rebuild produced different JS and CSS hashes, so both releases reused the hash-verified installed assets. An isolated rebuild from 8fe35df reproduced all 120 files. A second controlled build with current frontend sources and only the tests directory from 8fe35df also reproduced all hashes. The difference tracks test sources scanned by Tailwind. Scope the scanner to application sources for the next frontend release and verify rendered styles before switching. Runner revisions in chat summaries reflect Git HEAD at report time. Serving versions come from the actual endpoint. First promotion and final promotion have independent receipts.

To reproduce this release's exact frontend with Node 24.24.0, npm and Vite 8.4.4, use an isolated checkout of the frontend tree that built the installed bundle. The verification here reused the lock-matched installed dependencies.

```sh
build=$(mktemp -d)
git archive 8fe35df frontend | tar xf - -C "$build"
grep '  frontend/dist/' artifacts/day4/final/serving.sha256 > "$build/assets"
(cd "$build/frontend" && npm ci && npm run build)
(cd "$build" && sha256sum --quiet -c assets)
```

The final [public cross-city transfer repeat](final/transfer.json) passed 10/10 tasks across 18 turns, zero detected violations, 43 MCP calls and 11 model calls. Mean 5.593 s, median 4.880 s and p95 13.042 s per whole conversation. Compare the 9/10 local first pass separately. The first eight-case suite held its own public baseline and repeat. Neither suite is an external blind assessment.

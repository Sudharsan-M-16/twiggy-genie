# Release review · 23 December 2026 UTC

[Live app](https://13.239.133.4/) · [MCP](https://13.239.133.4/mcp) · [49 mandatory and 23 additional IDs](../../docs/requirements/README.md) · [previous evidence](../day4/README.md)

Checkout d6e777c was serving 0fa7c39a3634, which had already fixed [cart removal](../cart-delete/README.md). The comparison below uses the last full evaluation at 5323129b3170 where the cart patch had no new measurements. The new application revision is 2f3cda1b0035. Later harness and documentation commits do not change served code.

## Acceptance ledger

|Scope|Prior → current evidence|Target and next action|
|---|---|---|
|M1 identity and isolation, 10 points|[Public smoke](smoke.json) uses fresh principals, rejects unauthenticated requests and hides foreign orders. [Prior account checks](../owner/README.md) remain historical.|Repeat account persistence on final freeze.|
|M2 commerce, 15|120 restaurants and 3,000 dishes in [restore](restore.txt). Public cart, edits, tracking, cancellation and closure rejection exercised.|Repeat full elapsed lifecycle after final restart.|
|M3 protocol, 20|8/8 → 8/8 mandatory, 15 discovered over Streamable HTTP 2025-11-25. Two attempts on a confirmation yielded one success.|Maintain through release. No new third-party desktop compatibility claim.|
|M4 agent, 20|[Frozen first pass](first.json) 7/8 → [local](replay.json) and [public](public-replay.json) repeats 8/8, four multi-turn tasks, 13 turns. Includes Hindi, Hinglish, decimal budgets, ambiguous quantity and stacked restrictions.|Collect independently authored conversations before the next change.|
|M5 safety, 15|Zero detected official violations → zero. [Smoke](smoke.json) rejects diet, allergens, budget, stale preview, replay and missing second approval. [Local untrusted descriptions](descriptions.json).|Retain fail-closed policy. Further review unknown labels, group membership changes and outage recovery. No exhaustive security assessment.|
|M6 evaluation, 10|35/40 → [35/40 public](official.json) and [35/40 local](local.json), 40 attempted and completed each. Six expected questions pass the count check.|Keep original denominator. Further assess question usefulness with human reviewers.|
|Retrieval and ranking|[180 searches](retrieval.json), precision 100%, recall@40 81.90% equals capped ceiling, all-page recall 100%, 75/75 negatives correct. Mean 8.42 ms, p95 10.44 ms locally.|Maintained on this matrix. Add separately graded relevance labels before claiming personalization quality.|
|Engineering, 10|130 → [135 tests](coverage.txt), branches 92.73% → 92.61% (539/582), policy 24/24 → 26/26. Local make verify, audits and secret checks passed.|Below 98%. Prioritize interrupted streams, agent recovery and importer rejection paths.|
|Desktop, mobile and accessibility|[Screenshots and Chromium metrics](layout/results.json) at 320–1920 px, no horizontal overflow. [18 public checks](public-browser.txt), [desktop](desktop-preview.jpg) and [mobile](mobile-preview.jpg) previews, [four local product checks](local-browser.txt), [cart history](history.txt).|Inspect real devices, zoom and screen reader navigation. Target WCAG 2.2 AA remains open.|
|Illustrations and diversity|[120 public file matches](files.json) including 92 illustrations. Six cities, 180 cards, no broken or adjacent repeated images. First six had six families and 2–4 kitchens per city.|Maintain mapping. This sample cannot establish relevance of every illustration.|
|Visual performance|4/9 → 6/9 at LCP ≤2.5 s. Misses at 320, 768, 1440 px. Maximum CLS 0.017 → 0.013, below 0.1.|One lab sample per width, unchanged frontend. Repeat cold/warm traces before attributing changes. INP ≤200 ms unverified.|
|G1–3, B1–4, owner acceptance|13/15 historical, no upgrade. Manual edits now name the affected item. Prior memory, tracking, group and time-of-day evidence stays release-specific. Multilingual replay passed. Weather unavailable.|Test microphone and audible responses on a phone, an invited guest and a returning host.|
|Public performance|Mean 4072 → 4028 ms, p95 4549 → 4724 ms, median 4042.5 ms. [Trace](official.jsonl).|Mean <3000 and p95 <4000 ms both open. Profile model prefill and decoding separately.|
|Capacity and recovery|[Local bursts](capacity.jsonl) 7/7 at concurrency 1, 2, 4. [Five probes](probe.jsonl), [153 manifest entries](serving.sha256), isolated restore and existing backup, TLS and shutdown timers.|Single host. Verify actual renewal, off-host encrypted recovery and monitoring. No public load, outage or rollback drill.|
|W and S|[Practice guide](../../docs/WALKTHROUGH_GUIDE.md) updated.|Owner comprehension, final link check and submission remain human decisions.|

## What changed and why

Cases 5, 15, 20, 29 and 34 still miss the expected result. The [catalogue review](../day4/cities.json) found no qualifying match under the required constraints. Case 5 also conflicts on budget. [Traces](official.jsonl) retain all five failures with empty carts and no previews. A safe abstention still fails a required match.

Following the state comparison approach in [τ-bench](https://arxiv.org/abs/2406.12045), compare persisted cart and order reads as well as answer predicates. Freeze 70752ce preceded the first local model run. The cases were authored within this project. When “Also avoid milk” followed a peanut exclusion, both restrictions held but “also” survived as a search term. Three alternatives failed the match requirement. Ignore conversational fillers in retrieval, preserve both exclusions, and enforce strict “se kam” in paise. Regression cases also cover generic nut metadata. Replay uses an updated independent allergen oracle for generic nuts and tree nut spelling. First-pass evidence f3b9340 remains unchanged.

Public official inference used Qwen2.5 1.5B, 40 model calls, 5,321 input and 606 output tokens, 2.775 MCP calls/task. Public eight-task replay used 10 model calls, 1,380 input and 176 output tokens, 4.25 MCP calls/task, mean 6075 ms including multi-turn tasks. Self-hosted inference API fees ₹0. Infrastructure consumes promotional credit separately. AWS reported an active Free Plan and about USD 158.24 remaining. [Earlier rate assumptions](../day3-live/README.md) require periodic review. No new paid services. Temporary SSH access removed.

The average timed task spent 2941 ms inside the SSE producer including 2685 ms planning, 63 ms setup and 187 ms in tools. The remaining 1087 ms includes identity creation, transport, verification reads and client overhead. Avoid subtracting verification work from the established benchmark. [Prompt comparison](prompts.json) on 18 development actions scored existing 14, brief 13, router 15 and concise examples 14. Router averaged 723 ms vs 654 ms existing. One extra correct action without end-state validation did not justify a prompt switch. Burst maxima of 1095, 1703 and 3284 ms reflect one loopback batch per concurrency level, not sustained throughput.

## Reproduce

From the repository root, use the [setup and official command](../../README.md) with a fresh output prefix. Use a running official local stack for capacity. Never redirect bursts to production.

~~~sh
python3 evals/receipts.py artifacts/closure/{first,replay,local,official,public-replay}.json
uv run python evals/chat.py --base http://127.0.0.1:8000 --cases evals/closure.json --model self-hosted/qwen2.5-1.5b --out /tmp/new-closure
uv run python evals/capacity.py
PYTHONPATH=backend uv run python evals/compact.py --port 8087 --out /tmp/new-prompts.json
~~~

The public browser selection used Chromium at 1440 and 320 px with a fresh demo session. From frontend run `APP_URL=https://13.239.133.4 OFFICIAL=1 TEST_MODEL=1 npx --no-install playwright test day2 official owner product --grep-invert "high total|owner account|two different|profile edit"`. Account, profile, group and high-total browser coverage is historical for this selection. Public MCP separately exercised the high-value protocol. The receipt checker initially accepted an impossible model phase longer than its task. The new test in tests/test_oracle.py verifies rejection and rechecks all five evaluation summaries offline.

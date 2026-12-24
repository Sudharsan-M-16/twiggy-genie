# Day 5 production verification · 24 December 2026 UTC

[Live application](https://13.239.133.4/) · [Serving commit](https://github.com/Sudharsan-M-16/twiggy-genie/commit/b4fe13846ea996ab3c837d04b3ba61aa27494d54) · [Desktop](desktop.png) · [Tablet](tablet.png) · [Mobile](mobile.png) · [All widths](layout/)

Production advanced from 0341f47c3361 to [081f20fac383](../menu-live/README.md) and then b4fe13846ea9. The second promotion addressed an observed CSP font error and late opening artwork requests. The evidence commit updates documentation, tests and the verification target only. See [earlier Day 5 experiments](../renewal/README.md), [menu experiments](../menu/README.md) and [the 72 individual acceptance rows](../../docs/requirements/README.md).

## Cumulative scorecard

The registry counts the strongest evidence per criterion across releases. 58 VERIFIED, 3 TESTED, 10 IMPLEMENTED, 1 BLOCKED. All 49 mandatory rows have live evidence at some point. This records exercised capabilities, not a judge score or an assertion of flawless behavior.

|Criteria|Evidence and decision|Remaining gap|
|---|---|---|
|M1.01–08 · identity|[Browser](browser.txt) account persistence, [MCP](smoke.json) bearer, ownership and isolated fresh profiles|Sampled isolation and session flows|
|M2.01–11 · commerce|Official restore 120 restaurants, 3000 dishes. [Smoke](smoke.json) menu, cart edits, placement, tracking, cancellation. Browser covers group contributions and tracking|Five-state lifecycle also uses earlier timer evidence and local clock tests|
|M3.01–09 · protocol|Authenticated Streamable HTTP 2025-11-25, 15 discovered, 8/8 mandatory invoked. Two simultaneous placements gave one success|An external client can request approval. Human intent is enforced separately in Genie|
|M4.01–08 · agent|[Six public replays](menu-transfer.json) passed across nine turns including Jain ETA, Hindi dairy exclusion, a negated order and no match. [Browser](browser.txt) covers ambiguity, next-page references and mixed-language checkout|First menu pass 5/6. Across three Day 5 first attempts 21/24 in mixed environments. No new unseen claim|
|M5.01–05 · guardrails|[Smoke](smoke.json) allergen, diet, budget, closed kitchen, stale preview, extra approval, owner isolation and replay. [Adversarial](../menu-live/adversarial.json) 10/10 and [transfer](../menu-live/day5-transfer.json) 12/12 on 081f20fac383. test_illustrated_menu_release_evidence checks identical non-frontend manifests before carrying these results forward|No detected violations in these runs. Full security assurance and sustained load remain open|
|M6.01–08 · evaluation|[Official summary](official.json) and [trace](official.jsonl) 40/40 complete, 35 passed, zero detected violations. 2.775 MCP calls and one model call per task. Qwen2.5 1.5B used 5601 input and 570 output tokens. ₹0 inference API charges|5, 15, 20, 29, 34 remain failures. [Catalogue analysis](../retrieval-review.json) found no qualifying match. Case 5 also conflicts with its budget|
|Retrieval and relevance|Earlier [180-probe matrix](../renewal/retrieval.json) reached 100% precision, 81.90% recall at 40 (page ceiling), 100% all-pages recall and no-match accuracy|Carryover. Need independent graded relevance labels|
|G1–3|[Browser](browser.txt) real traces and tracking. [Repeat check](repeat.json) two eligible lines → one after narrowing budget → none after cancellation. No automatic additions|Latest eligible order and bounded menu only|
|B1–4|Keyboard and voice failure safeguards, Hinglish, host checkout and contextual suggestions exercised. IST daypart is the context source|13/15 [owner scenarios](../owner/README.md) cumulatively. Physical recognition and audible output open. Weather unavailable|
|E1–10|Git history, [CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/51555337658), [local gate](coverage.txt), [hashes](files.json), [probes](probes.jsonl), [restore](restore.txt)|Recurring renewal, continuity through January, off-host recovery and owner review remain open|
|W1–4, S1–2|[Rehearsal](../../docs/WALKTHROUGH_GUIDE.md) and [three lines](../../docs/submission.md)|Owner review, understanding and submission only|

## Timing and rendering

Public official mean / median / p95 went from 3980.325 / 4142.5 / 4629 ms to 4055.325 / 4179 / 4724 ms. The first promotion under overlapping release traffic recorded 4132.7 / 4199.5 / 6202 ms. Final official traffic preceded the verification browser runs. One pass per release cannot establish a causal change. Mean server 2902.12 ms includes 2641.68 ms model, 65.50 ms MCP setup and 189.03 ms tool work. The remaining 1153.20 ms includes account creation, transport, streaming and state reads. Mean <3000 and p95 <4000 remain unmet.

Chromium 161.0.8219.4, public HTTPS, no artificial throttling, one navigation per width per protocol. Browser and transfer traffic overlapped. [Reused context](layout/results.json) includes the first navigation and eight subsequent sizes. [Fresh contexts](cold.json) isolate browser caches. These are lab observations.

|Metric|0341f47c3361|081f20fac383|b4fe13846ea9|Target|
|---|---:|---:|---:|---:|
|Established LCP|9/9|9/9|9/9, max 1816 ms|9/9 ≤2500 ms|
|Fresh LCP|6/9|5/9|7/9, max 2636 ms|9/9 ≤2500 ms|
|Peak CLS across final protocols|—|—|0.00684 rounded up|≤0.1|
|Filter interaction duration|—|—|16 ms maximum recorded|Field INP ≤200 ms unverified|

At 390 px both hinted images started at 812 ms before the demo request at 1910 ms. The 430 and 768 px samples still painted at 2560 and 2636 ms. At 430 px the opening images finished by 1895 ms, JavaScript by 2159 ms, demo data by 2542 ms. Test delivery and initialization changes before adding further hints. The eligible menu must remain server-derived.

Playwright CLI screenshots show the title and composer clear of the plate, a side cart at desktop and a compact header cart on tablet and mobile. All nine widths from 320 to 1920 fit. The six-city sample covered 180 cards, 20–25 distinct images per city and zero adjacent repetitions. All 92 assets decoded. Menu and login axe samples, keyboard checks and reduced motion cover specific interactions only. Full WCAG 2.2 AA and real-device usability remain unverified.

## Operations and engineering

AWS MCP matched the caller account to the existing running Sydney t3.small at 13.239.133.4. Both EC2 status checks were OK. The Free Plan was ACTIVE with USD 157.701556 promotional credit before the switch, plan expiry 9 June 2027. At the [ADR estimate](../../docs/decisions/002-release.md), roughly 927 hours at USD 0.0314/hour would use about USD 29.11 before storage, traffic and other account usage. This is a snapshot and projection. No paid upgrade or new infrastructure. Shared credits and the single host remain risks.

The operator checked 11 GiB free, backed up production, restored into a disposable PostgreSQL cluster on the same host and confirmed 120 restaurants, 3000 dishes and migration ab130c93cb00. The release procedure retained the previous directory and settings for rollback. No reseed, destructive restore or forced rollback. The [manifest](serving.sha256) passed host checks before and after promotion. [121 public files](files.json) matched, including 92 WebPs. Temporary SSH access was revoked and the source rule count verified zero. No unrelated rule changed. Five check samples included model readiness, rejected unsigned MCP, release identity and TLS expiry 30 December 2026 20:33:35 UTC. The [timer snapshot](restore.txt) includes backup, renewal and scheduled 1 February 00:10 UTC shutdown. It cannot assure future renewals or recovery from host loss.

The [serving revision gate](serving-coverage.txt) measured 160 local tests and 93.71% branches. Serving CI ran 159 tests at 92.38%, 26/26 policy branches, 31 container checks and 24 browser tests. The ignored organizer inputs enable an additional local catalogue test. CI uses synthetic inputs. A local repeat after adding the evidence check measured 93.54% when IST crossed from lunch to snack. The diff was the rating sort in agent.py. The final test exercises the rating tie-break explicitly alongside breakfast speed and snack price. The [final gate](coverage.txt) includes the release evidence and daypart checks. Branch target remains 98%. Follow the [Actions workflow](https://github.com/Sudharsan-M-16/twiggy-genie/actions) for the exact checkout, separate from the serving revision.

## Reproduction

Run these from the repository root. They verify stored evidence without writing public orders.

```sh
python3 evals/receipts.py artifacts/menu-live/{official,menu-transfer,day5-transfer,adversarial}.json artifacts/day5-final/{official,menu-transfer}.json
python3 evals/phases.py artifacts/day5-final/official.json
uv run --locked pytest -q tests/test_probes.py
uv run --locked python scripts/check_release.py
```

For an authorized release check use the root README for official data and eval setup. Write new results to a fresh path. Use the same model and URL as official.json. Run the official pass before other traffic. Browser tests create simulated accounts and orders. From frontend run the following with a new output directory. The three excluded flows use synthetic catalogue assumptions and remain in CI.

```sh
export APP_URL=https://13.239.133.4 OFFICIAL=1 TEST_MODEL=1
OUT=$(mktemp -d)
node tests/cold.mjs "$OUT/cold.json"
node tests/visual.mjs "$OUT/layout"
npx --no-install playwright test day2 official owner product flow --grep-invert 'incognito browse|signup, change|open restaurant menu'
```

## Day 6 operational handoff

The rollback target for b4fe13846ea9 is 081f20fac383, with identical backend and migration hashes. Verify current identity, credit balance, schema and a new isolated restore before switching. Check the actual certificate after renewal, including the IP SAN through a verified HTTPS client. The observed expiry is 30 December at 20:33:35 UTC. Escalate before 24 hours of remaining validity. Off-host storage remains outside this run's permissions.

## Final local and browser gates

make verify passed 162 tests with 93.71% branch coverage and 26/26 policy branches. The only warning concerns the Starlette TestClient httpx deprecation. The 98% target is open. Public Chromium ran 20 desktop and 20 mobile cases, all passing, including the deployed font and 390 px request-order tests, reduced motion, profile refresh, linked group order, language and high-value consent. Fault paths use browser interception for the lost response and 429. Real-device speech and sustained load were not measured. [Full test names](browser.txt).

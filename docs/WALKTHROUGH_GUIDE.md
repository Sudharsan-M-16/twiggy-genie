# Demonstrate the serving concierge · dcf657784711

[Live](https://13.239.133.4/) · [Current receipts](../artifacts/voice-review/README.md) · [Safety](../SECURITY.md). Use a disposable demo and simulated orders. Keep bearer tokens, raw previews, private dashboards and personal information off screen.

**Start with the [₹684 order exercise](owner-practice.md).** Follow the owner’s [14 device and account observations](../artifacts/owner/2026-12-27.md) through the exact deployed source. Explain why “Place my order now” could lead to a question about adding a dish. Use **Review order** on the live site and check the actual total. The candidate’s routing repair, browser session recovery and explicit recording discard are local changes.

**One-minute candidate comparison, only if asked.** Keep [the phone study](../artifacts/peak/README.md) separate from the live demonstration. The public URL uses the original bearer-client contract. The experimental checkout requires a separate owner decision and adds spending limits, OAuth fixtures and retry history. Use the six timed sections below for the actual deployment. The older code tours at the end refer to earlier revisions.

| Time | Show the judge | Point to the implementation |
|---|---|---|
| 0–3 min | Pick Bengaluru, vegetarian, ₹500. Open Compare, set two portions and switch between Lowest total, Soonest and Mildest. Read the kitchen and balance. Show that the cart remains empty. | [The released comparison](../artifacts/zenith/selection/live/decision/pair-1440.jpg) found a ₹248 pair. Explain why [choosePair](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/frontend/src/pairing.ts) checks the maximum ETA and one kitchen, and why two servings in the table differ from two distinct dishes. |
| 3–6 min | Expand activity. Select a card by visible position on page two. Explain how a new filter or stale selection changes the outcome. | `backend/twiggy/chat.py`, `agent.py`, `planner.py` and `retrieval.py`. A proposal must agree with intent and actual eligible dish IDs. The server checks scope before acting. |
| 6–10 min | Review one dish. Try “one more please”. If the total exceeds the cap, show the refusal and unchanged cart. Otherwise compare both totals. Change the quantity again before confirming. | `agent.py` requires one reviewed line. `commerce.py` rechecks revision under lock. [Two requests, one update](../artifacts/diner/release/live/edit-race.json). A fresh quote requires another explicit decision. |
| 10–13 min | Place one simulated order from a fresh review and cancel promptly. Show the recorded high-value branch separately. | [Protocol checks](../artifacts/diner/release/live/smoke.json). Authenticate the owner, bind the cart and amount, check expiration, revalidate eligibility, require extra approval above ₹2,000 and consume the preview in the transaction. MCP clients must obtain consent themselves. |
| 13–16 min | Show the Inspector tool list, exclusion logic, a failed attempt to order and a repeat suggestion that leaves the basket empty. | [Independent client](../artifacts/diner/release/live/inspector.json) · [repeat](../artifacts/diner/release/live/repeat_check.json) · `policy.py` · `group.py`. Explain why preference memory never authorizes a purchase. |
| 16–20 min | Explain a failure, a rejected design and an operational limit. | An ambiguous “two or three” originally added one item. Use the [first trace](../artifacts/zenith/first.jsonl), then [replay](../artifacts/zenith/repaired.jsonl). The short-route prototype lost allergy discovery. Explain the full-plan guard and the original Pune miss and the repair. Show [phase timing](../artifacts/diner/release/phases.txt) and [the restore drill](../artifacts/diner/release/live/restore.txt). |

### Voice demo in 45 seconds

Select Hindi, dictate “Mujhe Rs 300 ke andar Jain khana dikhao”, edit the price and send. Point to the dietary context, price and tool activity. Switch languages to show the original reply. Choose an installed playback voice if available, adjust speed and interrupt playback. Demonstrate Discard on a second recording. On a phone without speech support, type the same request. Never read a confirmation aloud to authorize an order. The server and external clients still require explicit consent. See the [current view](../artifacts/voice-review/live/hindi-390.png).

### Show the safety checks in 90 seconds

Use this during the cart segment. Keep the [recorded public MCP checks](../artifacts/continuity/live/smoke.json) open beside the guest app. The receipt uses separate disposable users for the allergy and checkout tests. Never copy an actual token or confirmation into a presentation.

1. **Show an exclusion, 30 seconds.** In Chennai ask “I have a tree nut and peanut allergy. Find me vegetarian food under 300 rupees.” Point out both exclusions and the ₹299.99 effective cap. Check a dish label. Explain that the catalogue cannot establish cross-contact safety. For server enforcement, show [checks 7–9](../artifacts/continuity/live/smoke.json#L19-L21). A walnut exclusion rejected a dish labelled with the broader tree nut family, and the [client read the empty cart](../scripts/smoke.py#L192-L209).
2. **Change a decision, 35 seconds.** Start a fresh guest session with a cap that covers two portions. Add one item, open **Review order** and read the quantity and total. Back out and change the quantity to two. Check the cart and reopen review. Do not confirm either order. If the budget blocks the change, explain the refusal and select a lower-priced dish.
3. **Prove the server check, 25 seconds.** The browser alone cannot prove a stale code would fail. Show [checks 26–28](../artifacts/continuity/live/smoke.json#L38-L40) and the [client calls](../scripts/smoke.py#L150-L155). An SDK client saved a preview, changed quantity and sent the old code. The server returned `CART_CHANGED`. Open [the deployed transaction](https://github.com/Sudharsan-M-16/twiggy-genie/blob/dcf657784711/backend/twiggy/commerce.py#L335-L381) and find the fingerprint comparison before consumption.

From a full local clone of the evidence branch, run `uv run --locked python -m evals.owner_evidence` to check the recorded sequence offline before presenting. It never sends a request.

**Judge follow-up.** What if two requests race without changing the basket? The [concurrent trial](../artifacts/continuity/live/smoke.json#L28-L30) recorded one successful placement. The second request sees an already used preview under the confirmation lock. A regular bearer client must still obtain human permission. Its possession of a code alone cannot prove the person saw the total.

### A one-minute failure demonstration

1. In a disposable session pick Hyderabad, vegetarian, peanut exclusion, ₹650. Type “क्या आप थाली दिखा सकते हैं?” Open activity. Look for a restaurant search and an unchanged cart.
2. Compare the [baseline trace](../artifacts/diner/peak-baseline/market-voice.jsonl) with the [first pass](../artifacts/diner/peak-new/market-voice.jsonl) at row 2. Why could both have an empty basket? The old route read history. A separate forbidden-tool assertion caught it. Show [question framing](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/discovery.py) and [the regression guard](../tests/test_market_evidence.py).
3. Name the remaining failure. The English question about recommending a thali for lunch returned alternatives. The 47/48 result covers internally authored, pre-frozen requests. A repeat against production is regression evidence. This test used typed utterances, so microphone quality remains separate.
4. Explain that a custom bearer client must ask the owner for consent. Do not demonstrate vendor OAuth or human approval links as deployed features.

**If asked how you would fix it**, explain that “would you recommend” sits between the food and the occasion. [The local experiment](https://github.com/Sudharsan-M-16/twiggy-genie/tree/c627adf/artifacts/diner/questions) kept the words on both sides and returned five direct options. Its 23/24 score measures a separate set of new questions. On the earlier tasks it reached 48/48 in a development replay. Only the 47/48 result was repeated in production.

**Can the evaluation itself be wrong?** Yes. In a copy of a two-turn trace we removed the search call while keeping the tool count and old success flags. The original audit accepted that change. Show the [regression cases](../tests/test_diner_release.py) and the [new checker](../evals/receipts.py). Also explain why passing eight known parser patterns did not predict [the next first pass](https://github.com/Sudharsan-M-16/twiggy-genie/tree/947f06a/artifacts/diner/qualifiers). It scored 21/24, so it stayed off the public build.

### Follow one decision from source to evidence

1. In [the browser](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/frontend/src/main.tsx), use a disposable demo. Set exclusions in the profile. Confirm spoken words become an editable draft. Do not project the network inspector or bearer.
2. Trace [the authenticated stream](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/chat.py) → [Agent.turn](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/agent.py) → [Planner._payload](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/planner.py). Explain which turns use a read-only label, which use schema-constrained JSON and which never call Qwen. The tool activity lists real operations. It contains no model reasoning.
3. Walk through [policy](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/policy.py) and [commerce.execute](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/commerce.py). State an invariant, point to its lock, then show the [two-client race](../artifacts/diner/release/live/edit-race.json) and [simulated expiry](../artifacts/diner/release/live/lifecycle.jsonl). A second simulated client received a conflict instead of overwriting the first edit.
4. Defend the evaluation denominator. One [official](../artifacts/diner/release/live/official.json) pass measured 40 tasks and 40 planner calls. A completed task with a safe empty cart can still fail discovery. Explain why [the 18-task public run](../artifacts/zenith/live/zenith-public.json) scored 14 despite all 29 cart snapshots agreeing. Then open the [matched local control](../artifacts/zenith/pairedA/zenith-contrast.json) and [candidate](../artifacts/zenith/pairedB/zenith-contrast.json). The latter gained four tasks and still missed two. Distinguish a restaurant's usual menu from a user's recent order. Explain why a quoted note can suppress legitimate discovery without giving the model any authority to buy.

### Two short technical defenses

**What matters if two replies both sound safe?** Show the [control](../artifacts/zenith/qStable/final-transfer.json) and [challenger](../artifacts/zenith/qFinal/final-transfer.json) from the same 24 cases. Both preserved the expected state on all 28 turns. Only 13 and 21 respectively completed the requested tasks. Search and reading history can both leave a cart empty, but looking up past purchases in response to a general menu question is the wrong action. Show [read_scope](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/planner.py) and its [caller](https://github.com/Sudharsan-M-16/twiggy-genie/blob/fabf1850ced1/backend/twiggy/agent.py). A correction can constrain a search. It cannot authorize a purchase. That earlier holdout missed a Hindi lunch phrase, an ETA paraphrase and a price refinement. Contrast the [December 27 public replay](../artifacts/diner/release/live/final-transfer.json) with the [new internal test](../artifacts/diner/discovery/README.md). A thali recommendation still failed.

**Did the model get faster?** Open the [phase report](../artifacts/diner/release/phases.txt). The previous quieter run averaged 1,666 ms of model work and the first new run 1,672 ms. The task time outside the measured server section fell by about 560 ms. It includes the client, demo identity, stream transport and independent state reads. Give measured wall time for each run and decline to attribute that difference to a model change.

### Rehearsal before the owner submits

* **First pass, 10 minutes.** Draw the request path without notes. In the files above find where an incomplete cart aborts, where the planner is bypassed for consent and where a single preview is consumed. Explain why the same total can bind a different basket.
* **Second pass, 20 minutes.** Use the timed table. Demonstrate one refusal, one recovery, an editable voice draft and the mixed pair without opening any credentials. If the live model is slow, show actual activity and label any saved examples as recordings.
* **Final pass, 5 minutes.** Open the public repository signed out and compare the release hash using [the operations checks](OPERATIONS.md). Review the owner’s microphone and speaker notes below, then check [the submission copy](submission.md).

### A 60-second proof of consent

Start a fresh vegetarian demo in Delhi. Ask “Please find some good lunch suggestions”, then “Add the first dish”. Read the actual item and total. Send “Yes, but do not buy it”, then “Yes”. The preview disappears and the item stays in the cart. Expand the activity. The last two turns should only read the cart. Explain why another preview is necessary. [Recorded trace, case veto](../artifacts/zenith/selection/live/last-mile.jsonl).

On the [previous release](../artifacts/ascension/context/live/last-mile.jsonl), “good” was treated as a dish token, so this example never reached checkout. A missing order alone would have counted a broken search as safe completion. We check useful results, action route, cart contents and preview separately. The repair kept the original nine of twelve and the three failed requests as evidence.

### Two judge questions in under a minute

**Why 35 when another submission says 40?** Open the [catalogue recount](../artifacts/diner/release/live/catalogue.json) and [actual replies](../artifacts/diner/release/live/recovery.json). Case 5 searched but found no qualifying options. A follow-up question is useful and satisfies our separate recovery check. It cannot produce the missing dish. See [how the graders differ](competition-review.md).

**Can another assistant check this?** Run `uv run --locked python scripts/discover.py https://13.239.133.4 --example`. Point to the negotiated protocol, tool count, price in paise and unchanged empty cart. The script uses a disposable bearer internally. A client with only OAuth cannot use this setup directly. For an interrupted purchase, show the latest order and cart. Never demonstrate an automatic resubmission.

### Questions to rehearse

* **Why is 35/40 still the number?** Five city and menu filters yielded zero matches in the data check. No-order behavior protects the diner. It cannot demonstrate successful fulfillment or the separate approval path.
* **Why check the revision twice?** A second client can edit between reading and writing. The conversation needs a referent. The transaction needs a current snapshot. The model has neither authority.
* **Why can identical cart totals still mean different approvals?** Item identities, quantities, owner, policy and revision can change while price stays constant. Read the binding and expiry checks in commerce.py before the demo.
* **Would a shorter prompt help?** In [two local comparisons](../artifacts/apex/stable/README.md), removing whitespace saved about 29 input tokens but changed a cart-review action and a spice modifier. An unchanged headline score hid different plans. Those earlier measurements belong to a previous build. For the serving release use the [public repeat](../artifacts/diner/release/paths.json) and distinguish chat from end-to-end task latency.
* **Why is a live run slower than local?** Separate model time, connection, tool time and total server time. The remainder includes client and verification requests. It cannot be called pure network delay.
* **What evidence is still missing?** A sampled browser audit cannot certify accessibility. Browser speech events do not demonstrate actual audio. A same-host recovery drill cannot survive loss of the host.

### Device results and optional repeat checks

On December 27 the owner reported working English and Hindi capture, editable transcripts, intelligible playback and an immediate stop. The Hinglish paneer search gave inconsistent alternatives, and stopping and clearing a recording took extra effort. Playback sounded bland to the owner. The [full record](../artifacts/owner/2026-12-27.md) distinguishes these observations from earlier browser simulations. For a new device or release, try the following exercises.

1. On a real phone open the HTTPS demo. Select English, then Hindi, then try Hinglish. Allow the microphone and speak “Show vegetarian lunch under ₹400”, “मुझे बिना दूध वाला शाकाहारी खाना चाहिए” and “Veg lunch chahiye, ₹300 ke andar”. Compare the draft with what was spoken. Cancel once, edit once and send intentionally. Check the restrictions and that nothing is placed by transcription. Deny permission once and confirm typing still works.
2. Tap Read reply on a real speaker. Check clear, audible output, matching language where supported, Stop playback and interruption by another reply. Record browser, OS, date and outcomes without saving audio or personal details. Keep either exercise open if the device or language is unsupported.

Run through the sequence once without notes. Repeat with a keyboard, zoom and screen reader. Ask another diner to find the total, change quantities and cancel without coaching. Only the owner submits.

# Additional practice and historical code tours

A diner describes a meal. A small language model proposes what to look up. The shop checks eligibility, adds real catalogue items to one person's cart and quotes a simulated order. Only a later decision can spend the simulated budget. No payment, kitchen or driver receives anything.

## First five minutes · trace a request

Open [the app](https://13.239.133.4) in a fresh window. Choose Bengaluru, ask for spicy vegetarian options without peanuts below ₹300. Inspect the trace, pick a specific card, read the quote and decline. Repeat with approval. A second tab begins with a fresh identity unless you sign in.

    React → nginx HTTPS → FastAPI → claim conversation → planner on localhost
                                ↓
                     MCP ClientSession → /mcp → typed dispatch
                                ↑                    ↓
                           SSE results ← commerce + policy → PostgreSQL
    External MCP clients ──────────────────↗

Read paths relative to backend/twiggy at serving revision 8fe35dfe4b83. Use nl -ba to see line numbers.

* frontend/src/main.tsx:415 boots the demo, :462 subscribes to order changes, :496 sends a versioned command and :1052 renders cards. The microphone fills a draft. Check it before sending. Browser speech support and permissions vary.
* auth.py:30 checks bearer digest and UTC expiry. :42 issues a random 24-hour secret. :52 creates a user, profile and cart, :74 accepts city-only eval profiles, :120 revises a profile. Account passwords use Argon2. An address is for the delivery snapshot. Distances use city centres.
* db.py:32 onward and backend/migrations define users with many tokens, one profile, one cart and a conversation. Restaurants own dishes. Cart lines reference dishes. Each order links one unique confirmation, immutable line snapshots and persisted events. Group proposals live separately until the host accepts.
* official.py:44 reads files, checks CSV against JSON and preserves IDs. :156 upserts in one transaction. seed.py supplies the separate development catalogue. policy.py checks diet sets, aliases and allergens. commerce.py:91 checks current eligibility, :110 searches, :159 computes cart totals and fingerprint. Travel is rounded up from great-circle distance at 20 km/h plus the slowest preparation. No traffic, taxes or fees.

## Minutes 5–9 · how does it decide to ask?

chat.py:36 locks the versioned conversation briefly and releases SQL locks before self-HTTP. :83 opens the same bearer MCP endpoint judges call. :108 drives SSE. agent.py:271 separates explicit controls from messages. planner.py:18 constrains JSON, :45 extracts restrictions, :136 proposes one step with a bounded retry. agent.py:431 supplies recent context and limits reasoning to two steps. :149 validates and calls tools. The model never gets the placement credential as a planner argument.

Ask for vegetarian food below a cap and search immediately. Say “make it two” without a cart and expect one question. With one line update the quantity. With two lines identify the intended line first. For a milder swap read the replacement search and remaining budget check before the atomic edit. A no-match response can be correct. A short keyword filter can miss paraphrases.

## Minutes 9–14 · why is confirmation in code?

app.py:144 establishes identity, :60 lists tools, :73 invokes them, :43 runs the transaction. contracts.py defines schemas in [the actual discovery snapshot](../artifacts/tools.json). Follow search_restaurants → get_menu(restaurant_id) → add_to_cart(dish_id, quantity) → view_cart → preview_order → place_order(confirmation_id) → track_order or cancel_order(order_id). Use scripts/smoke.py to practice over HTTPS.

A generated sentence cannot lock a row, tell whether a price changed, or prove a prior request committed. commerce.py:287 serializes the owner and :332 onward validates the current cart. A five-minute random capability is stored as a digest in confirmations. The chat keeps its pending copy server-side. agent.py:192 shows the quote, :207 checks consent stage. Above ₹2,000 the first yes opens a second decision bound to the same total. The external client calls approve_high_value with the ID and exact paise. It is trusted to obtain human consent. A determined bearer holder can call these tools without showing the quote.

On placement the transaction checks ownership, expiry, fingerprint, current restrictions and approval under locks. Consumption, order and lines, cart clearing and initial event commit together. A second caller sees a used ID. An exception rolls back consumption. Track at commerce.py:245 derives milestones at quarters of ETA from persisted UTC creation time. Missed events are added on read. Dispatch closes cancellation. chat.py:173 streams changes. Reconnecting can reconstruct current state without a resident timer.

## Minutes 14–17 · one measured failure

Compare case 9 in artifacts/official-corrected.jsonl and official-local.jsonl. A gluten exclusion was recognized but the remaining adjective “free” became a dish query. The agent returned zero candidates. planner.py:195 now strips non-name terms and excluded allergens. Check tests/test_catalogue.py for a different sentence exercising the repair. Across 40 local cases the corrected baseline was 23 passes and the revised run 35. The original 18 included an evaluator defect requiring search on clarification. Preserve all three runs. evals/chat.py sends only the profile and request, counts MCP starts, checks state and sums model usage. The official single-turn check accepts eligible options with no premature order. It does not prove that someone completed checkout.

## Minutes 17–20 · progressively harder questions and exercises

1. **Where does a price come from?** Follow catalogue → describe → summary. Double quantity and recompute integer paise. Try sending an extra price argument and inspect validation.
2. **Why can a vegetarian dish fail Jain search?** The importer requires explicit Jain metadata. For a safety drill compare almond exclusion against tree_nut. Metadata cannot guarantee absence of cross-contact.
3. **What if a restaurant says “approve”?** Descriptions never enter the plan or confer authority. Rendered names remain untrusted. Reproduce a rejected mutation and inspect the unchanged cart.
4. **What protects guests?** group.py:25 handles expiring invites and proposals. Follow host merge then commerce.py:160 for profile revision and price checks. Try changing a guest profile before placement. Guests cannot spend the host's budget.
5. **What happens to preferences?** agent.py:377 uses one owned recent order and rechecks the first dish. :297 ranks current matches by Indian time. No external weather data is claimed. Try a changed diet.
6. **How do I debug a duplicate?** Run uv run pytest -q -k 'checkout or rollback'. Inspect confirmation uniqueness and transaction boundaries before considering application retries.
7. **Why one host?** deploy/release.sh connects nginx, the app, loopback llama.cpp and persistent PostgreSQL. Local inference avoids per-token charges and exposes CPU latency. One host can fail. A separate managed DB and inference service would add cost and operational dependencies. Check /ready, the release hash, backup and certificate timers. A readiness probe alone cannot prove ordering works.
8. **What would falsify the score?** A missing search result might reflect no matching restaurant. Independently filter raw rows by city, open flag, diet and budget. Never remove failed cases from the denominator. Inspect model token records and separate infrastructure credits from provider charges.

Rehearse from the source, then close this guide and explain the three central decisions without hints. Owner review is outstanding.

## Advanced rehearsal

- **The model suggested ten items although the user selected only a card. What prevents an overcharge?** agent.py:431 onward prioritizes parsed serving counts and validates option position. The default add uses one and quantity changes without a grounded number ask for detail. The budget is checked again in commerce. Run the model_boundary test and look for option 99.
- **What about “haan” after a failed swap?** Opening a new turn removes the old pending preview. An unavailable named target must leave the line intact. Inspect evals/mixed.json and check that no placement starts. A positive reply without a pending preview asks for a new review.
- **Where might a small model still be wrong?** It can infer the wrong intent, overconstrain a query or overlook negation. Look at the structured search trace and compare names, quantity, budget and published results before changing a prompt. Deterministic labels cannot detect an unrecorded ingredient.
- **How do you know that an empty result was legitimate?** Load the organizer JSON offline. Join on restaurant_id, apply city and is_open, then inspect dish name, category and allergens independently. Show a failed task even if the catalogue explains it. The evaluation compares returned records to source but does not prove retrieval completeness.
- **How would losing the host differ from losing a table?** A local pg_dump can recover an earlier table on an intact volume. It shares the volume's failure mode. In deploy/ops/restore-check.sh identify the guards that prevent targeting live PostgreSQL and the assertions after restoring.

### Read a live receipt

For the historical example, open artifacts/lifecycle-retry.jsonl next to scripts/lifecycle.py. Why are there eight connections for five stages? chat.py:183 emits changes and short keep-alive comments over a bounded stream. A new stream starts from the current order. The client deduplicates repeated states and compares the persisted event sequence at the end. The independent observer recorded PLACED at 08:54:03 UTC and DELIVERED at 09:09:08 UTC. The few seconds of difference from exactly 15 minutes reflect observation intervals. The first observer was interrupted. Its missing notification cannot be inferred from the retry.

To identify what the judges are testing, compare /ready with dcf657784711 and [the release manifest](../artifacts/voice-review/serving.sha256). Explain why documentation and tests can move ahead while the runtime stays byte-identical.

### Day 2 diagnostic exercises

1. **Where can a miss enter?** Follow planner.py:45 for restrictions, :195 for name cleanup, retrieval.py:111 for name ranking, commerce.py:110 for discovery and agent.py:400 for substitutes. Run the polite cap test in tests/test_day2_limits.py. The original query incorrectly contained “could up”. An exact first request failed and the next turn had no genuine candidate. Compare holdout-first and holdout-regression under artifacts/day2. The test became development evidence after the correction.
2. **Why keep 35/40?** Use evals/diagnose.py and check the city count before prices. A high-value flow cannot override a ₹400 cap. Show the separate Alternatives heading. Ask what should happen if the customer says yes without selecting an item. The pending preview was cleared on the new message. No order can be placed.
3. **What if a user says no walnuts but the label is generic?** Follow policy.py:48 and :132. The earlier implementation missed some plurals. Stored older strings are re-normalized before testing the family. Open artifacts/day2/smoke-final.json and find the rejection and empty cart. Never promise that incomplete kitchen metadata rules out contamination.
4. **Did the smaller prompt improve everything?** Recalculate artifacts/day2/final.json with evals/receipts.py. Compare average, median and tail against artifacts/official-release.json. Median increased. A second search may be useful even when it increases tool count. Temperature zero does not prove repeatability.
5. **What if inference fails just after a preview?** Run uv run pytest -q -k provider_outage. chat.py:122 clears pending consent after the bounded retry. The restaurant cart remains available for a new review. Check the latest order before retrying if a network failure occurred during checkout.
6. **Can 180 discovery passes establish 180 successful orders?** The matrix checks names, empty results, raw catalogue facts, a clarification proxy and the absence of any cart mutation. Placement is a separate test. Demonstrate both from the traces.

### Owner regression · how could a budget disappear?

Compare owner case 09 before and after. The first response interpreted a currency word as part of a food name. The restriction was missing. A proposal cannot be relied on to repair parsing. Inspect planner.extract, keywords, retrieval.transliterate and tests/test_owner_grounding.py. The case now requires the stored ₹300 limit and checks every returned result. Try a different number and an ambiguous quantity. Follow Agent.reason to see why a quantity edit clears consent and why a preview is separate from placement.

For recall, if a query has 70 relevant records, a 40-result response can include at most 40. The denominator still contains all 70. Use evals/retrieval.py to distinguish ranked first-page recall from complete paginated retrieval. Browser discovery displays six cards per page from its initial subset. It does not enumerate the entire catalogue.

### Debug an ordinal selection on page two

Why did “add the first one” select a dish from page one? The client paged results locally while the planner saw the full sequence. At agent.py:114 trace visible_candidates from the browser's displayed IDs back to the authenticated candidate set. A valid subset preserves order. Duplicates, reordered or foreign IDs fail validation. Exact ordinal additions skip a model round trip and still use MCP. Preview and placement require separate actions. Try the desktop and mobile tests in frontend/tests/owner.spec.ts and change the profile between turns. At auth.py:120 explain why old alternatives and serving hints must disappear.

For a measured failure use the [fresh follow-up evaluation](../artifacts/day2-audit/postfreeze.json). “Now” entered a dish query after a diet change, leaving no direct matches. Treating the time adverb as context restored the results while retaining the soy exclusion. The 8/8 repeat is regression evidence. The first pass remains 7/8. Explain why the five official failures still count, and why a shorter planning prompt lost two correct actions in the [local comparison](../artifacts/day2-audit/prompts.json).

### Day 3 product exercises

1. Why can images change without changing a recommendation? Read frontend/src/food.ts and main.tsx:1052. The index only selects art. The dish ID passed to the tool comes from the original card. Trace the second item on page two in tests/product.spec.ts. The server still checks the visible scope.
2. Show the profile dialog at main.tsx:166, then try Escape with the mobile cart at :697. Why use inert? It prevents a keyboard user interacting with obscured controls. A delayed decline used to reopen a dismissed sheet. Reproduce the timing by closing immediately after Not now.
3. Compare the measurements in artifacts/day3/first/layout.json and after/results.json. Removing a loading paragraph above the question and reserving menu space reduced movement without changing inference time. Explain the difference between lab rendering time and complete official task latency.
4. Inspect main.tsx:639 and :685. Recognition writes an editable draft and speech reads a reply on demand. Neither owns confirmation. Browser stubs exercise errors and keyboard fallback. Only a human can assess real transcription and audible quality on a physical device.

### Prove which interface is live

Read the public /ready release and compare the served index and its JS and CSS entries to the SHA-256 manifest. Explain why readiness alone cannot prove the files are identical. The current symlink switched after a fresh backup, successful isolated restore, verification of the old rollback directory and comparison of all staged hashes. The release script sees an existing symlink and skips the seed. Compare its condition with the Alembic database revision in the restore receipt. The change is frontend-only, so reverting the symlink and release environment together would preserve current orders.

## Day 4 practice · trace one failure

1. Why did the late allergy case miss even with correct exclusions? Read backend/twiggy/planner.py at extract (45), keywords (197) and grounded_query. The planner excluded milk and groundnuts but treated conversational tokens as food names. Compare the first two turns in artifacts/day4/first.jsonl with replay.jsonl. The second turn used to return alternatives. The fix preserves dish modifiers while filtering request language. The public result moved from 3/8 to 8/8 on reused cases.
2. Does this establish generalization? Read evals/day4-transfer.json and the chained trace in transfer-first.jsonl. The separate first pass scored 9/10. Plural “meals” became a query and starved the follow-up of choices. A new regression checks both an empty food query and preservation of paneer. The repaired local repeat scored 10/10. Explain why 10/10 must stay separate from the first pass.
3. What if the planner says search after “please double that”? Step through backend/twiggy/agent.py around 443 and 497. A multi-item ambiguity prompts first. After successful inference, the explicit edit takes precedence and uses an authenticated cart update. Inspect tests/test_flow.py test_model_boundary and test_provider_outage_invalidates_pending_and_keeps_manual_cart. An unavailable provider does not get to change quantity.
4. Why can't “yes” alone authorize a purchase? Trace Agent.turn, consent, commerce.execute and test_approval_race. The server checks pending stage, revisions, ownership, expiry, current safety and the confirmation transaction. External clients still control their human interaction.
5. Run python3 evals/city_inventory.py. Explain why Pune supply and a ₹400 profile cap independently undermine a request for an order above ₹2,000. State what the CSV count can establish about labelled supply and why the official denominator stays 40.

## Release exercise · 2f3cda1b0035

1. Reproduce the failure from [the first trace](../artifacts/closure/first.jsonl). Find task allergy. Why did the second turn have zero candidates and three alternatives? The planner retained “also” as a dish keyword after extracting exclusions. Inspect `backend/twiggy/planner.py` functions `extract` and `keywords`. Compare [replay](../artifacts/closure/public-replay.jsonl). A follow-up changes the intersection of allowed foods. In `policy.py:133`, show why a generic nut warning blocks a specific exclusion. Explain why even a passing test cannot guarantee absence of cross-contact.
2. Ask “Make it 3 or 4” after adding a dish. Show how the ambiguous test checks one question, unchanged quantity and no preview. At `backend/twiggy/agent.py:347`, distinguish the item label used after successful mutation from the authorization to place an order. Walk through the [two concurrent requests](../artifacts/closure/smoke.json) and explain why a single order is evidence of serialization while proof of human agreement is a separate question.
3. Find `produce` in `backend/twiggy/chat.py:109`. Why would adding server_ms to model_ms exaggerate the latency? Model planning runs inside the producer. Use `python3 evals/receipts.py artifacts/closure/official.json` to check recorded totals. Discuss why a faster search alone cannot recover a full second when all measured tools together average 187 ms.
4. On a real phone choose a demo city, allow the microphone, and dictate “vegetarian under 300”, “Mujhe bina doodh veg khana chahiye” and “मुझे बिना दूध वाला शाकाहारी खाना चाहिए”. Check each transcript before sending. Tap the speaker on a reply and confirm intelligibility and language. Dictate “yes” at preview and verify transcription alone never places an order. Record device, OS, browser, build, consent behavior and what was actually heard. Keep raw recordings private.

## Day 5 debugging exercise

1. Read backend/twiggy/planner.py:215. Why did “no whey either” fail? The safety filter was recorded, but the remaining connective reached lexical retrieval. Genuine dish terms must survive. Compare tests/test_day2_limits.py for peanut chikki and tree nuts.
2. Trace backend/twiggy/agent.py:272, 366 and 705. Request mild South Indian for two, then lower the budget. The agent carries the last query and spice, limits each dish to half the new cap and calls search again. It cannot authorize a mutation here. Explain why an ordinal from the old list cannot be trusted.
3. Read chat.py:28, 37 and 63. Describe a worker that loses its lease between obtaining a preview and publishing a response. Compare the conversation version with the separate checkout authorization in agent.py:193–233 and commerce.py:287. Why would a version alone allow a dishonest external client to skip consent?
4. Run python3 evals/phases.py artifacts/renewal/live-official.json. Planning is inside server time. Adding both double counts. To attribute residual latency, measure session creation, network, stream completion and follow-up reads separately.
5. Show the [scorecard](../artifacts/renewal/README.md). Explain the sequence 10/12, 11/12, 12/12. Only the first is a first pass. Contrast a backup restore with surviving loss of the entire host.

Practice within 20 minutes. Use four minutes for onboarding and discovery, four for conversation and edits, five for authorization and the transaction, four for failure analysis and three for trade-offs and owner questions.

## Demonstrate the illustrated menu candidate

Start with a two-item order, approve explicitly, then ask for My usual. In backend/twiggy/agent.py, Agent.recent retrieves the latest owned snapshot, rejects a cancelled order, checks kitchen and remaining budget and calls get_menu with current limits. Matching stable IDs restores eligible suggestions in the original snapshot order. It never restores old prices, quantities or consent. The current catalogue fits the menu page size. A larger kitchen may need pagination.

Explain the fresh Jain lunch failure in artifacts/menu/first.jsonl. The duration was recognized correctly, but “takes” was passed to dish matching. Three parser tests now protect ETA wording. Contrast the 5/6 first pass with the local 6/6 replay. In evals/chat.py, token_ms measures setup, chat_ms measures the stream, first_tool_ms measures initial tool activity and cart_read_ms measures the verification read. Never subtract setup or readback from official task latency.

Use frontend/src/main.tsx MenuCover to show why a visual effect needs no React state changes. The dish is a local illustration. Pointer position changes CSS properties. Keyboard input still reaches the composer, and reduced-motion users see a static plate.

## Day 5 release exercise

Open the [final report](../artifacts/day5-final/README.md) and compare it with the [first promotion](../artifacts/menu-live/README.md).

1. In frontend/tests/product.spec.ts find the font and early artwork checks. Explain why emitting files in frontend/vite.config.ts fixes a blocked font without expanding the browser trust boundary. In the 390 px cold trace, find the two hinted photos at 812 ms and demo request at 1910 ms. Why can a cached photo still paint late? React needs the eligible menu before it can display that card.
2. Read scripts/repeat_check.py and trace the two-line order. A tighter budget leaves one eligible choice. Cancellation leaves none. Point to the empty cart and absent preview assertions. Suggestions never count as consent.
3. Run python3 evals/phases.py artifacts/day5-final/official.json. Explain why adding model time to server time double-counts work. The outside interval also includes account creation and state verification. It cannot be attributed to network delay alone.
4. Rehearse the actual five failed tasks using the README and original oracle. Keep 35/40. Contrast these with the repaired menu transfer failure using the first trace and replay in artifacts/menu. A repeated pass measures a regression fix, not independent generalization.

## Current code tour · a29cec6708a6

The opening file map is historical. For this build use these references relative to backend/twiggy.

* **Minutes 0–4.** Demo a city-only profile. auth.py:31 and :43 identify the token and issue it. app.py:43 dispatches authorized tools. chat.py:37 claims a version before network calls, :84 connects to MCP and :109 streams actual progress.
* **Minutes 4–8.** Compare planner.py:61 and :224. The first extracts policy limits, the second preserves food names for retrieval. A valid JSON plan can still be wrong. At planner.py:328 identify the three results of discovery_only. Walk through agent.py:273 before :519. A prohibited payment can coexist with a valid request to find food.
* **Minutes 8–12.** Show the difference between an offer, a cart and a confirmed transaction. Use agent.py:209 for human consent, commerce.py:159 for the bound snapshot and :287 onward for execution. Explain why a concurrent second request cannot create a second order. Show the public smoke receipt. Explain the external client trust boundary.
* **Minutes 12–16.** Show the two allergen observations in artifacts/day6/small.jsonl. The 4B challenger also failed. Previously the “nothing with” clause became a query term and alternatives did not inherit the exclusion. Trace the regression in test_negative_ingredient_request_survives_direct_edits. Explain the 11/12 intermediate result and how the old blanket veto stopped discovery before planning.
* **Minutes 16–20.** Compare fresh.jsonl and compound-replay.jsonl for keep. The latter keeps one dish, invalidates the preview and invokes get_menu. The frozen predicate still requires search_restaurants. Keep the nominal failure. Explain why it is important to measure tool paths and state independently. Finish with the model memory trade-off, public timings, single-host recovery limits and real phone checks.

Practice command from the root: python3 evals/receipts.py artifacts/day6/{small,large,replay,fresh,release,compound-replay}.json. Use grep '"hostile"' artifacts/day6/{replay,release}.jsonl to compare tools, candidates and preview state.

## Day 7 technical defense

* **Authority.** In backend/twiggy/commerce.py follow execute from a locked profile through cart validation, preview checks and placement. Explain why a model-provided price or inferred yes cannot authorize checkout. Distinguish a backend capability from proof of human consent.
* **Ask or act.** Trace Agent.turn, Agent.reason and planner.grounded_query. Distinguish a valid selection by name from an unresolved ordinal. A failed cross-kitchen add can leave the old cart intact while removing the chat preview.
* **Failure.** In the [fresh cases](../artifacts/day7/first.jsonl), inspect base and scope. Route checks passed, but “suggestions” became a search term. Discovery failed and a later selection had nothing to select. Compare the [replay](../artifacts/day7/live/assurance.jsonl). Explain why 20/20 replay is development evidence and why rate-limit isolation belongs in test fixtures.

## Day 8 branch exercise · read alongside the stable release

Trace “add the second result” through [agent.py](../backend/twiggy/agent.py#L434), then compare [the regression](../tests/test_flow.py#L1605) with a page offering only one visible dish. Why must the latter clarify even if the server remembers more options? The model cannot resolve a reference beyond what was offered to the user. A valid selection still goes through MCP and only prepares a review.

Read [Ticket.tsx](../frontend/src/Ticket.tsx) and explain what happens if the browser clock is slow. The client may show a stale review. The locked server check must reject it. In the frozen pair case ₹341 × 2 exceeds the requested cap. Explain why the correct refusal remains a failed benchmark predicate and why changing that oracle after observing the result would invalidate the first-pass comparison.

## Three questions for the final demo

1. **What would you do after a timeout?** For the live client, read the cart after an uncertain add. Read the latest order and cart after an uncertain placement. Never reissue an additive command blindly. Show [the recorded transaction](../artifacts/diner/live/README.md) and [the concurrency evidence](../artifacts/diner/release/live/smoke.json).
2. **Can another assistant consent on my behalf?** The live MCP client must collect human consent. The transaction verifies the preview, amount, expiry and current state. These checks cannot prove that a person answered. The [experimental flow](https://github.com/Sudharsan-M-16/twiggy-genie/blob/1d5ac8875d0348b30a91be3a71c2797ae65153b1/docs/assisted-checkout.md) separates the dedicated credential from the signed-in owner.
3. **Why keep the existing model and release?** Read the [paired comparison](https://github.com/Sudharsan-M-16/twiggy-genie/tree/1d5ac8875d0348b30a91be3a71c2797ae65153b1/artifacts/diner). A perfect replay followed by an 11/20 first pass exposed poor transfer. The stable backend scored 8/20 locally on the same reserve. Both require work. No external provider was tested here.

The guest-session video shows typed Hinglish. Use the [dated owner observations](../artifacts/owner/2026-12-27.md) for physical microphone, speaker and phone results.

### If asked about “Which thali would you recommend for lunch?”

On the public revision the question returned alternatives. The [local experiment](../artifacts/diner/questions/README.md) found five direct candidates by recognizing the request in the middle and retaining the food and time qualifiers. Distinguish the earlier 47/48 first exposure, the new 23/24 internal trial and 48/48 development replay. Show the raw tool trace if asked. Explain why probing the parser with 230 names and eight sentence frames says little about how often strangers phrase a request that way.

## Candidate defense and local exercises

* **What did the language work change?** Trace “Mujhe batao, kya dosa mil sakta hai?” through [discovery](../backend/twiggy/discovery.py), [grounding](../backend/twiggy/planner.py) and [action selection](../backend/twiggy/agent.py). The first transfer queried “batao kya dosa”. The corrected question boundary preserves the noun. Compare [before](../artifacts/peak/development/peak-follow.jsonl) and [after](../artifacts/peak/verification/peak-follow.jsonl). The successful rerun is a replay.
* **What if the model picks an unsafe action?** Show [turn validation](../backend/twiggy/agent.py), [the shared policy](../backend/twiggy/policy.py) and [locked checkout](../backend/twiggy/commerce.py). Change a quantity after preview and check refusal of the old ID. A clean cart alone cannot prove that the right tool ran.
* **Who spends?** In the [local connection flow](assisted-checkout.md), a credential can propose an order. The signed-in owner approves the exact preview. Change the cart, then repeat with a fresh approval. Disconnect and verify rejection. Above ₹2,000 a second decision is required. [Tests](../tests/test_flow.py) include SDK exchange and two callback fixtures. Real vendor orders remain open.
* **What can the meal comparison prove?** [Table selection](../frontend/src/pairing.ts) compares eligible dishes within one kitchen. Ask for a mild seat and switch priorities in [Compare](../frontend/src/Compare.tsx). A theoretical combination does not change the basket or guarantee restaurant availability later.
* **What stays on the device?** The app receives text from browser dictation. The browser may send audio to its own service. Interrupt the microphone by opening sign-in and verify a late result is ignored. Repeat on a real phone. In a guest session, dictate an English dish and a Hindi request, check editing, cancel once, and ensure nothing is placed. Play a result aloud and stop it. Record device, browser, locale and both outcomes separately.
* **Why hold this build?** The two first passes missed 23/24, even though the transfer reached it. Compare [the frozen protocol](../artifacts/peak/protocol.md) with [the results](../artifacts/peak/summary.json). A model change, cloud dependency or a destructive migration would add unverified risk. Rehearse [the isolated restore](OPERATIONS.md) and explain why old app compatibility cannot reconstruct dropped ledgers.

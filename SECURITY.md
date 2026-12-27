# Browser release · dcf657784711

The spoken draft guard is client-side. An external bearer client must independently collect human consent. Per-assistant spending limits, OAuth, retry keys and owner-only delegated checkout remain on the development branch. Browser recognition and synthesis capabilities vary by platform. The server receives text. The app adds no speech service or voice recording store. [Current evidence](artifacts/voice-review/README.md).

# Security boundaries for the simulation

### Connected-client checks on the candidate

Grant checks use the timestamp on the persisted order before commit. An order recorded exactly at grant expiry or at the exclusive end of the owner’s window must fail. The [database test](tests/test_flow.py) checks the cart, unused confirmation, owner approval, spending and absence of a new order. The rollback leaves the original review in storage. An expired credential still loses access. A rollback to older code requires [revoking restricted connections first](docs/assisted-checkout.md#recovery-boundary).

Only a registered callback, a matching MCP resource and the dining grant may redeem a PKCE code. A malformed verifier returns invalid_request, a well-formed wrong proof returns invalid_grant, and two valid concurrent exchanges yield one token. The owner session is rechecked under lock before consent. Revocation disconnects the matching client without resetting its spend. A late voice result cannot replace a draft behind the sign-in or checkout sheet. See the [authorization findings](artifacts/peak/delegation/README.md), [flow tests](tests/test_flow.py) and [voice tests](frontend/tests/concierge.spec.ts). These local controls do not apply to the ordinary production bearer flow. No third-party security attestation or hosted OAuth test was performed.

**Serving dcf657784711.** A discovery frame can request a read. It cannot grant approval. The [forbidden-action check](tests/test_market_evidence.py) counts unrequested order-history reads even if the basket is unchanged. The new [public MCP exercise](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f9ab4eb/artifacts/voice-review/live/mcp.json) covers owner isolation, cart change, replay, concurrent placement, cancellation and high-value approval. A regular bearer client can still request a preview and use it. It is responsible for asking the human before placement. The OAuth, one-connection caps and owner release button [remain experimental](docs/assisted-checkout.md).

If the catalogue says only “nuts”, either a peanut or tree nut exclusion blocks the dish in `policy.conflict`. This may hide eligible dishes. Verify with `uv run pytest tests/test_day2_limits.py tests/test_flow.py tests/test_oracle.py`. The [public transaction checks](artifacts/apex/stable/smoke.json) include concurrent use, replay, wrong owner, stale cart and additional approval. This is bounded regression evidence. Allergen data cannot establish kitchen practices.

**Lost acknowledgements.** Placement may have committed before a stream or cart refresh fails. On the serving build even a generic failure can follow a committed order. Inspect `recent_order`, `view_cart` and tracking, and ask the diner if the outcome remains unclear. Never repeat placement automatically. A new preview requires fresh consent. The [receipt-aware implementation](docs/competition-review.md) remains experimental.

**Concurrent edits.** Read → calculate → update can lose another edit even if each write is atomic. The concierge now binds the calculated absolute quantity to the observed revision. The server compares under the ownership lock. See [the original unconditional example](artifacts/ascension/unconditional.json) and `test_revision_checked_under_the_cart_lock`. External clients omitting the precondition still accept last-write-wins for absolute sets. A revision never substitutes for a bearer, order consent or an approval. The [release audit](artifacts/zenith/selection/README.md) covers bounded tests and the risks they leave open.

| Threat | Current control and check | Residual risk |
|---|---|---|
| Spoofing and cross-account access | Argon2id passwords, 256-bit random 24-hour tokens stored by SHA-256 digest, request-scoped principal, owner queries. test_identity, test_checkout and test_malformed_and_expired | Bearers can be stolen. POST /api/logout revokes the current digest. Browser sign-out is best effort during network failure. No email verification or account recovery yet. |
| Resource exhaustion | 64 KiB bodies, per-process fixed minute windows per peer IP, 30 login, 30 signup, 120 eval, 1200 other combined. Oversized chunk test | No distributed quota, cleanup of abandoned eval accounts, trusted proxy configuration or model cost limits yet. |
| Injection and forged fields | Strict field allowlist, catalogue descriptions excluded from model-facing outputs, price and availability loaded in transaction. test_mcp and test_schema_coercion | Names remain untrusted text. No model or browser adversarial validation yet. |
| Unsafe data, diet, budget or availability | Unknown classification and missing allergens fail closed. Exclusions and diet intersect. Integer paise and cart limits. test_refusals, test_constraints, test_profile_revalidation and test_stale | Limited alias vocabulary. Only structured demo metadata is checked. No guarantee for arbitrary ingredient terms or cross-contact. Availability is a flag. |
| Stolen, stale or replayed preview | Five-minute random ID stored by digest, owner, locked revisions and fingerprint. Separate persisted high-value approval. test_checkout, test_edit and test_stale | Credentialed external clients can call both steps. No server proof a person read the preview. Search filters are advisory unless supplied as add limits. Clearing or replacing the entire cart can start a new request. Explicit profile edits can change restrictions. |
| Race, failure or invalid cancellation | Profile lock, unique order confirmation, atomic rollback, persisted UTC events. Four concurrent HTTP placements per threshold case, forced database failure and clock tests in test_flow.py | Database operator can modify records. Nightly local backups and isolated restore drills share one failure domain. |
| Browser and SSE leakage | Origin and Host checks, no cookies or cross-origin grants, no-store headers. test_mcp | Browser tests cover tracking and text rendering. Group isolation tests cover host and guest permissions. Reconnection across host failures and device-level privacy remain open. |
| Secrets and supply chain | Ignore environment files, no request body logging, make secrets, locked dependencies and make audit | Recheck logs, TLS, proxy headers, transitive dependencies and credentials at release. Existing Sydney demo only. |

Never put credentials in prompts, traces, screenshots, URLs or source. Use a secret manager for deployment. External clients must prompt before placement, then seek additional approval above ₹2,000. The server enforces an additional transaction step, while the client controls human consent. Do not give the language model unrestricted credentials, profile edits or checkout access.

## Organizer release

Only the validated local import travels over SSH. Public tools omit all restaurant descriptions. Administrators must control the import pipe and backup access. Confirmations bind source hashes and revisions. Ambiguous broad allergen labels are rejected for specific related exclusions such as almond and tree_nut. Labels cannot cover all synonyms, errors or cross-contact. Speech recognition is browser-dependent and must never be used for autonomous checkout. Group invites are bearer capabilities carried in a fragment and removed from the URL on load. A guest can propose a cart, while only the host combines and approves it. Recheck privileges and guest revisions after changes.

The public server is a simulation. Use invented addresses and avoid sharing private text. The database and pre-import dump reside on one host. Independent recovery, long-term retention limits and continuous uptime are unproven.

The [operations drill](deploy/ops/README.md) verified same-host restore in a temporary cluster including the official counts and revision. A nightly timer now produces local backups. Off-host disaster recovery is still unverified.

## Day 4 verification scope

The authenticated [public smoke](artifacts/day4/final/smoke.json) exercises cross-owner refusal, approval and replay. The [eight local description checks](artifacts/day4/final/injections.json) compare profile and order state after browsing and adding. This measures exclusion of untrusted descriptions and prevention of accidental checkout. It does not establish resistance to every natural-language attack. See tests/test_flow.py for rollback, stale quotes, mixed consent, group changes and approval races. Rate buckets reset on process restart. A desktop test hit a genuine 429 while sharing a minute with the evaluator. Run these suites sequentially and retain the original rejection. Keep browser-token access, group capability lifetime, lost connections during placement and resource exhaustion in the release review.

## Failure handling · 24 December

|Boundary|Control and evidence|Remaining exposure|
|---|---|---|
|Database unavailable during authentication or a cart operation|SQLAlchemy errors produce a generic 503. Fault tests check persisted state after recovery.|A lost HTTP response can follow a successful commit. Reconcile the cart before retrying.|
|Concurrent contribution and merge|Guest contribution locks and host revalidation preserve proposals on failed combine. PostgreSQL contention and retry in tests/test_flow.py.|No guarantee under sustained load.|
|Abandoned chat session|Claim removes pending consent. A stale finish cannot overwrite a recovered version. Chat serialization excludes pending and search parameters.|Conversation recovery cannot undo a completed commerce transaction.|
|Expired credentials during tracking|The stream rechecks the owner and terminates on revocation. Tests distinguish idle keepalive from a real state event.|Network disconnects still require a fresh authorized read.|
|Host failure|A backup restored to an isolated PostgreSQL cluster with expected catalogue counts and schema revision. Public release hashes and readiness were checked.|Backups share the host failure domain. No independent recovery target verified.|

[Evidence](artifacts/renewal/README.md). Application tests and secret scans provide bounded assurance. No independent assurance review or host-loss simulation was performed.

The illustrated menu candidate handles HTTP 429 separately because the server rejects the request before dispatch. The browser preserves the draft without another request. Lost responses still require state reconciliation. No retry can itself place an order. Repeat suggestions recheck current price and the authenticated user's constraints through get_menu. Tests cover narrower caps, spent budgets, another kitchen and cancellation.

## Illustrated menu closure

The [public checks](artifacts/day5-final/smoke.json) cover owner isolation, eligibility, stale consent, concurrent placement, replay and high-value approval on b4fe13846ea9. The font repair kept the production content security policy intact. The [operations record](artifacts/day5-final/README.md) distinguishes a temporary SSH grant from existing access and a same-host restore from independent recovery. These sampled checks do not establish an absence of security issues.

## Day 6 review · a29cec6708a6

|Boundary|Control and exercised path|Residual exposure|
|---|---|---|
|Browser and bearer|auth.identify checks expiry and digest. Logout is token-specific. app middleware checks origins, host, body and authentication. Test alternate sessions and revocation during tracking.|A compromised authorized client can call tools. Review browser storage and shared-IP limits before wider use.|
|User text and catalogues|Two observed unsafe alternative recommendations on a single first-pass task. “Nothing with” was left as a name and no peanut restriction persisted. Exclusion normalization now precedes both routing and retrieval. The direct edit regression also runs without a planner.|Unknown wording can still fail. Store medical exclusions on the profile. Catalogue labels cannot address kitchen cross-contact.|
|Planner and consent|Agent.turn removes pending context before read-only composition. Quoted commands and vetoes cannot authorize a composed mutation. Tests exercise contradictions, stale approval, over-limit changes and an unavailable model.|The recognizer covers a limited grammar. A server-issued preview alone cannot attest to human consent.|
|PostgreSQL and shared carts|commerce.execute rechecks the locked confirmation and current fingerprint. Group proposals are authenticated and revalidated with contribution ownership. Tests include simultaneous placement, guest contention and transaction rollback.|Local concurrency tests cover selected interleavings. A same-host backup cannot survive all host failures.|
|Availability|Bounded chat leases, tool limits, planner retries, rate windows, readiness and a loopback capacity probe. Tests reject conflicting versions and exercise database reconnect.|One inference slot and one host. Avoid assuming the local throughput applies to Sydney.|

This was a project-internal defensive review. No independent penetration test or complete security certification is claimed.

## Day 7 freeze

[Public and local evidence](artifacts/day7/README.md) covers bearer rejection, stale state, confirmation, ownership, checkout contention, refusal recovery, empty history, and shared-cart behavior. Empty-history guidance is scoped to recent_order. No additional information is returned for arbitrary order IDs. A failed add retains the cart and invalidates the pending chat prompt. Device audio, extended traffic, recurring renewal and independent recovery remain outside these tests. No external penetration test was performed.

## Local concierge boundaries · 25 December 2026

Only successful public numbered dish WebP files and the aura and genie SVG paths receive five minutes of browser caching. The boundary retains no-store elsewhere. Browser speech recognition can use the browser vendor's service. Cancel before switching speakers. A late recognition result cannot send a chat message or place an order. Explicit review and high-value approval remain separate server operations. See [browser evidence](artifacts/day10/README.md) for scope and device limitations.

## Serving checks · 26 December 2026

[The current public contract](artifacts/zenith/selection/live/smoke.json) includes stale cart approval, replay, concurrent placement, invalid amount, diet and allergen conflicts, missing identity, foreign origin and cross-user isolation. [Same-revision edits](artifacts/zenith/selection/live/edit-race.json) accepted one write. The [veto trace](artifacts/zenith/selection/live/last-mile.jsonl) retains the item and uses only view_cart after approval is withdrawn. Removing words from the retrieval query cannot grant checkout permission. These bounded checks leave third-party clients responsible for obtaining a human decision before invoking a commit tool. Recovery remains single-host and monitoring is on demand.


### Zenith release assurance

A missing authenticated cart snapshot aborts the turn. Read-only routing accepts four labels and rejects a mutation label. No proposal can place an order. The [original range failure](artifacts/zenith/first.jsonl) did create an unwanted cart line and preview. The item's price alone passed the original detector. [Trace validation](evals/receipts.py) now recomputes forbidden operations even if a final cart looks correct. See the [mutated receipt test](tests/test_zenith_receipts.py). Quoted menu instructions remain untrusted. A reported command can still suppress legitimate discovery.

These checks cover the tested protocol, simulation, two-client edit race and controlled local failure cases. They cannot certify every utterance, a third-party client's human approval process or actual kitchen practices. One host, per-process quotas, a pre-existing SSH source and same-host recovery remain operational boundaries. No production data was exported for these tests.

### Verification clients and delivery boundaries

At 66538c71df4c, [two real deployment layouts](tests/test_flow.py) exercise the API with and without a static bundle. In the test, missing artwork, HTML, an unrelated file and the authenticated cart remain uncached. A successful numbered WebP response gets five minutes. [Inspector verification](scripts/inspector_check.py) uses a disposable profile and a private temporary directory for client settings. The [schema drift regression](tests/test_probes.py) checks permissions, credential isolation from process arguments and cleanup on rejection. Inspector is a trusted local program. Its access to the temporary demo token is necessary. Never point this helper at an unreviewed executable.

Scope includes current behavior checks and previous source review. No guarantee of freedom from undiscovered defects. Keep live tests to the approved simulated workflows. Verify future certificate issuance separately. Off-host archives remain outside the authorized data boundary.

## Dedicated assistant · candidate only

Use [the connection guide](docs/assisted-checkout.md). Session and evaluator credentials still carry their prior authority and must never be given to an outside assistant as a substitute. The scoped token is MCP-only. It grants order reads and cart writes, so delegate only to a trusted client. The server stores a digest and returns the raw token once over the private response path. Revoke it separately from logout. The daily ledger counts delegated purchases only, with no cancellation credit, and survives rotation. A lost checkout response needs reconciliation. Request keys protect opt-in single adds only. Keys persist with the account and require a retention policy before larger-scale use. Dictation marking prevents accidental voice assent through this interface. Clients can label their own text, so it cannot attest to the presence of a human. The connected-client approval boundary instead requires a separate signed-in owner session.

### Candidate-only OAuth boundary

[Connection protocol and limits](docs/assisted-checkout.md) · [Local evidence](artifacts/diner/connected/README.md). No permissive callback registration. The authorization request is untrusted even after routing into the app. Revalidate at the consent POST. Only signed-in owners can issue grants. Store a digest of a single-use code and bind the verifier, client and resource. Serialize redemption, revocation, purchase review and spend accounting with the profile lock. Check the audience and credential again on each delegated operation. A purchase writes attribution in the order transaction. The owner's limited history remains private across rotations. Keep certificate, origin, proxy log redaction, HTTPS discovery routing, vendor onboarding and third-party consent testing as promotion checks. Approval through a connected token is distinct from evaluation sessions or ordinary bearer sessions, which still depend on trusted client consent.

## December 27 account assurance on the isolated branch

The [browser session and Google sign-in review](docs/account-continuity.md) covers credential lifetime, same-origin resume, stale-tab binding, exact callbacks and provider isolation. The public service still accepts its ordinary bearer contract. The default guest, password and MCP paths require no Google credential. Keep Google disabled at the competition IP. Before any change of origin review the callback allowlist, forwarding headers, canonical origin, certificate, rate limits and query-log redaction. Neither the display marker nor a cookie by itself grants access. Treat the ability to run script in the trusted origin as account access. Test both rejected and accepted requests whenever changing the boundary.

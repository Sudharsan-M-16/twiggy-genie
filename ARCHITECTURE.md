# Serving concierge · dcf657784711

### Changes confined to the integration branch

The public release uses the [judging architecture](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f9ab4eb/ARCHITECTURE.md). This branch adds a second authorization decision inside the same database transaction. In `backend/twiggy/assistant.py`, `delegated` checks the locked grant, owner decision and spend, calls commerce, then rechecks authority using the new order’s persisted timestamp. Only then does it record attribution and debit the matching IST day. Counting previous assistant orders before attribution avoids double-counting the current one. A refusal rolls back every write. See [time boundaries and rollback](docs/assisted-checkout.md#make-midnight-predictable).

`backend/twiggy/discovery.py::parse_request` separates tentative browsing from a request to edit. The checkout route requests an authoritative preview. No parsing result supplies purchase consent. A price edit combined with an exclusion can still lose the food subject. See [measured limitations](artifacts/assistant-hours/README.md).

[Discovery](backend/twiggy/discovery.py) locates an affirmative request inside the user’s original clause. [The planner](backend/twiggy/planner.py) retains the ordering and repetition of food words. The agent evaluates constraints and prohibitions over the full turn. An embedded question can name a dish even when a conversational lead-in is present. A proposed query cannot grant an edit or override an allergy. This bounded parser can still misread unfamiliar syntax. [Paired results and failure examples](artifacts/peak/README.md).

The local [authorization server](backend/twiggy/oauth.py) exchanges single-use codes for resource-bound dining credentials. [The owner decision](backend/twiggy/assistant.py) and checkout share a profile lock. The [browser](frontend/src/main.tsx) displays kitchen conflicts and additional-portion shortfalls from the current snapshot. The server revalidates the cart before any purchase. The public endpoint still accepts ordinary bearer clients.

### Judging release only

[December 27 release checks](artifacts/voice-review/README.md) · [Live asset manifest](artifacts/voice-review/serving.sha256)

The browser patch keeps the backend, model, deployment files and database schema from fabf1850ced1. In [main.tsx](frontend/src/main.tsx), a recognition session owns its callbacks. Discard or Escape abandons the recording without sending. Finishing recognition creates an editable draft. During a pending review the composer blocks dictated approval. The server continues to accept explicit text confirmation. A bearer client remains responsible for collecting consent.

[voice.ts](frontend/src/voice.ts) selects supported Hindi messages for display without rewriting the server history. Matching device voices, rupee pronunciation and playback speed are presentation choices. Unsupported replies retain their source text. Browser speech services may depend on the user's platform. Order references come from the server receipt. A pending stream temporarily disables cancellation until the client can accept another command.

### How a spoken question reaches the menu

A request such as “क्या आप थाली दिखा सकते हैं?” used to trigger an order-history lookup on the local control. The unchanged cart hid the routing error. [The new discovery parser](backend/twiggy/discovery.py) recognizes the words around the dish. [The planner](backend/twiggy/planner.py) retains the full request for dietary, price and exclusion checks, and treats the extracted subject as a search hint. A price-only correction can refine the previous search when the cart is empty. A bare edit such as “Woh hata do” needs one line and the same reviewed cart revision. The ordinary commerce tools still enforce ownership and policy.

[Controlled results](artifacts/diner/discovery/README.md) include a genuine miss on an English recommendation question. The public build uses the existing self-hosted Qwen model and authenticated MCP contract. A separate [connection experiment](https://github.com/Sudharsan-M-16/twiggy-genie/tree/20d3425/artifacts/diner/connected) changes the authorization and data model. It has no role in this deployment.

[Release measurements](artifacts/zenith/selection/README.md) · [Transaction checks](artifacts/zenith/selection/live/smoke.json)

[External client example](scripts/discover.py) uses the same authenticated endpoint. With `--example` it reads the cart, queries one eligible dish, compares the complete row with the filtered menu and reads the cart again. A missing row, tool error or changed revision fails the example.

The [comparative trial](docs/competition-review.md) is separate from the serving code. Production still uses one configured planner. A remote URL does not configure a local failover model.

### Decisions in the serving path

[Planner._payload](backend/twiggy/planner.py) sends a short grammar only to the configured loopback Qwen 1.5B when the turn is short, has no cart, history or candidate context and passes the language guards. The four outputs are search, track, usual and clarify. They supply no identity, price or dish ID. Prior state, known edit and allergy language, numerical delivery windows and multiple sentences use the bounded typed plan. Rule-based operations can avoid inference. One proposal is usual on the organizer tasks. See [phase measurements](artifacts/zenith/selection/README.md).

[Agent.turn](backend/twiggy/agent.py) retrieves the cart through authenticated MCP. Incomplete snapshots stop the turn. Full-text restrictions precede any extraction of a safe search clause. A request for two **or** three portions needs a quantity decision. Relative edits require an unambiguous line and current review. An explicit paneer exclusion conservatively excludes dairy, which can hide other dairy dishes. A [previous public miss](artifacts/zenith/live/framing.jsonl) distinguished a clarification from an empty search. For a short route proposal, a temporal adjective directly modifying a meal suggestion can be removed. A late delivery question retains that adjective. The full text still governs constraints. In the read-only path an affirmative suggestions noun can survive a separate reported command. An explicit discovery verb takes precedence over an ingredient exclusion. Two different requests remain ambiguous.

[choosePair](frontend/src/pairing.ts) compares at most 780 unordered pairs from up to 40 already filtered rows. Each pair uses different base names and one kitchen. It checks existing quantities and remaining paise. The client ranks a projection and issues no tool calls. It cannot authoritatively reserve eligibility or perform checkout. A separate [browser oracle](frontend/tests/decision.mjs) enumerates the menu returned to that session.

In React, a recognition result becomes an editable draft. Typing and voice use the same submit path. Stopping playback clears the active utterance. Late events must still belong to the active session. The portion comparison in `frontend/src/Compare.tsx` projects cost using integer paise and keeps the existing item order. It issues no writes. Tracking uses the purchased lines returned by the service.

### Disambiguating a lookup

After extracting the turn’s hard limits, the agent can qualify a **read** as a catalogue lookup, personal history or an unresolved reference. [read_scope](backend/twiggy/planner.py) recognizes menu framing separately from personal references. An underspecified “find it” without a referent warrants clarification. [The caller](backend/twiggy/agent.py) limits the correction to the read path. Real tools still resolve IDs, enforce eligibility and authorize every operation. No classification grants consent.

Time and price spans also inform serving interpretation. The name tokenizer preserves Unicode combining marks with the preceding letter. The [retrieval normalizer](backend/twiggy/retrieval.py) separates Hindi address phrases from food terms. Spelling variants and open-ended refinements remain imperfect. See [paired state and utility evidence](artifacts/zenith/selection/README.md).

For “Actually, under ₹360 please”, a price-only refinement can reuse a previous search with an empty cart. It cannot reuse authority to edit or submit. A minute-based delivery limit is parsed before removing its wording from the search string. A modifier like “good” only drops immediately before a meal or request noun. Named ingredients remain query terms. [Tests](tests/test_owner_grounding.py) include names that must survive this step.

In discovery, only the search projection strips time-of-day and conversation framing. The raw turn still supplies exclusions, prohibitions and caps. Language normalization maps common Devanagari meal terms before tokenization. A price-only correction can reuse the preceding food query and serving count. A named modifier stays in the query even if the planner drops it. This conservative choice leaves occasional false negatives. [Observed retrieval failures and trials](artifacts/ascension/context/README.md).

A model can propose an action. The server owns the transition. In `backend/twiggy/planner.py`, `portion_delta` interprets a bounded relative request only when the entire turn matches. In `agent.py`, a single line and matching pending cart revision are required for a contextual edit. Missing or ambiguous context prompts a question. The agent computes an absolute quantity in 1–20 and sends the revision through authenticated MCP.

`commerce.execute` checks the optional `expected_revision` after acquiring the cart lock. One of two simultaneous updates based on the same revision wins. The other returns `CART_CONFLICT`. Old clients can still set an absolute quantity without a precondition and should migrate for read–modify–write sequences. An edit invalidates prior consent. Preview, additional high-value approval and placement retain separate server checks. See `test_revision_checked_under_the_cart_lock` in [the integration suite](tests/test_flow.py).

# Ordering path

Release 2f3cda1b0035 adds aggregate timing fields to the final chat event. In `chat.produce`, server time includes MCP setup and model planning. These phase durations overlap the server total. Manual edits get a descriptive history label from the cart data in `agent.py`. The planner receives the action verb for those prior turns so a catalogue name does not become a user instruction. [Measurements](artifacts/closure/README.md).

```mermaid
flowchart LR
  Client[Python MCP client] -->|Bearer POST /mcp| Boundary
  HTTP[API client] -->|Bearer POST /api/tools/name| Boundary
  Boundary -->|request.state.uid| SDK[Stateless MCP SDK]
  SDK --> perform
  Boundary --> perform
  perform --> execute[commerce.execute]
  execute --> policy
  execute --> PG[(PostgreSQL)]
  Signup[Signup, login or eval] --> auth --> PG
  Browser[React] -->|HTTPS via nginx| Agent[Genie chat and MCP client]
  Agent -->|typed JSON plan| Qwen[loopback llama.cpp]
  Agent -->|SSE| Browser
  Agent -->|Bearer POST /mcp| Boundary
```

One Uvicorn service. app.py authenticates before transport dispatch. The official SDK manages protocol negotiation and lifecycle at the exact path. contracts.py supplies discovery and Pydantic input validation. Each synchronous transaction runs in a worker thread. Both adapters call perform. The deployed planner calls self-hosted Qwen over loopback. The browser receives tool events through SSE.

## Data and placement

db.py declares users with unique normalized emails, tokens keyed by digest and foreign keys to users, one profile and one cart per user, cart items unique by user and dish, restaurants and related dishes with source metadata. A confirmation belongs to one user. Orders uniquely reference confirmations. Order items snapshot names, metadata, prices and quantities as JSON, independent of later catalogue edits. Orders preserve city, address, total and ETA. Application routes never edit snapshots. Events are unique by order and status. See backend/migrations/versions for the initial schema.

```mermaid
sequenceDiagram
  participant C as External client
  participant S as Commerce
  participant D as PostgreSQL
  C->>S: preview_order
  S->>D: Lock profile and read cart with shared catalogue locks
  S->>D: Validate and store digest, fingerprint, expiry
  S-->>C: Exact preview and random ID
  Note over C: Client must ask the human
  opt Above 200000 paise
    C->>S: approve_high_value with ID and total
    S->>D: Revalidate and mark approval
  end
  C->>S: place_order with ID
  S->>D: Lock profile, recalculate and lock confirmation
  S->>D: Check owner, time, unused, fingerprint, safety and approval
  S->>D: Consume, insert order, snapshots and PLACED, clear cart
  D-->>S: Single commit or rollback
  S-->>C: Order or typed refusal
```

Profile row locking serializes operations for one owner, including independent requests with the same bearer. The profile revision, cart revision, limits, line details, total and source versions enter the fingerprint. A second caller sees a used confirmation. A failed insert rolls back consumption. Profile edits immediately return cart eligibility. Catalogue edits are detected at checkout. This approach trades per-user parallelism for understandable invariants.

ETA uses fixed city coordinates, Haversine distance with radius 6371 km at 20 km/h rounded up to minutes, plus maximum prep. All items cook in parallel in this simulation. PLACED, ACCEPTED, PREPARING, OUT_FOR_DELIVERY and DELIVERED start at 0, 25, 50, 75 and 100 percent of ETA. track materializes due events on read from persisted UTC creation time. Cancellation before dispatch is terminal. Authenticated SSE clients receive persisted transitions through the order events route. No separate worker is needed.

## Agent and operations

A versioned per-user conversation holds bounded history, candidates, tighter filters and pending approval. A 65-second lease prevents overlapping turns without holding a database lock during a self-HTTP request. The server removes pending consent from durable state when claiming a turn. Planner JSON is validated against a restricted action set. Clear requests trigger search, an unresolved reference prompts a question, and a deterministic path handles a separate affirmative response. The browser receives a redacted preview. Provider failure leaves manual browsing available.

The host can merge guest proposals through an expiring invite. Group restrictions apply across the merged cart. Guest revisions and prices participate in checkout checks. Tracking streams reconnect and derive current milestones from saved times. This avoids a separate worker but progression is materialized on reads.

One Sydney EC2 instance runs nginx, systemd services for Uvicorn and llama.cpp, and PostgreSQL on the encrypted volume. No external model bill or laptop dependency. Memory pressure, CPU saturation and host failure can interrupt the demo. See deploy/release.sh for migrations, service switch and readiness. Back up first. On the prepared host a private operator can pipe validated output of PYTHONPATH=backend uv run python -m twiggy.official --export over authenticated SSH into python -m twiggy.official --stdin under the service environment. This trusted admin pipe is never an HTTP endpoint. The transaction closes old synthetic restaurants while retaining customer records. Do not run the synthetic seed on this database.

### Discovery and recovery on release 74497879da8e

The conversation carries separate lists for eligible matches and substitute suggestions. The server extracts restrictions before invoking the planner. One schema-constrained proposal gets a bounded context including at most three current candidates and the previous user turn. One retry is possible on transient failures. The second pass in Agent.reason resolves a name against search results locally. A turn stops after 12 MCP calls. The planner has no checkout action. A connection failure clears consent, preserves committed cart mutations and offers manual recovery. Re-read the cart before retrying.

Commerce ranks normalized names and regional aliases with a limited typo fallback. Profile policy and persisted request restrictions still decide eligibility. For multiple servings the agent divides remaining paise by the quantity before searching. Zero matches can trigger another eligible search without the food name or cuisine preference. A specific numbered kitchen blocks this fallback. Substitutes appear under Alternatives and require a new selection. Consent to an earlier preview cannot approve them. This extra search trades calls for an actionable response. Candidate truncation and incomplete vocabulary can still exclude relevant items. See [ADR 003](docs/decisions/003-discovery.md).

### 8fe35dfe4b83 · display order and references

The initial browser feed interleaves kitchens, defers portion variants and displays six dishes per page. The pager works within the fetched subset. It never rewrites the agent candidate order. For chat recommendations the browser sends up to twelve visible IDs alongside a message. The server checks membership, uniqueness and relative order against the current user’s candidates or alternatives. Exact ordinal additions resolve in that scope and call MCP directly. Clients omitting the scope retain the server list order. Profile changes clear stale substitutes and serving hints. Agent.diverse_options separately selects eligible alternatives across kitchens and excludes repeated portion families. The public Day 3 client uses local WebP illustrations mapped by frontend/src/food.ts as described in [Design](docs/DESIGN.md). An allowlist maps names to local assets. Illustrations have no role in eligibility.

### 5323129b3170 · multilingual discovery and edit grounding

The agent reads the authenticated cart, resolves exact consent separately and tightens limits before planning. The planner's extract function parses fractional rupee suffixes as a single amount. Its keywords function drops conversation words and excluded allergens, while grounded_query retains named modifiers even when the model omits them. For an explicit doubling command the agent still requires a successful planner response, then resolves the operation against cart state and uses MCP to update and preview. An ambiguous multi-line edit needs a choice. A shortcut that skipped inference for simple edits failed the provider outage regression and was removed. The receipt auditor checks both Day 4 case hashes, sequence, turn counts and predicate consistency against committed files. These are reproducibility checks, not signed attestations.

## Budget refinements and reconnects · 0341f47c3361

An explicit price-only follow-up after discovery with an empty cart repeats the stored query, cuisine and spice through MCP. The agent divides the current integer budget by the previous serving count before fetching candidates. The conversation stores the search parameters privately for the immediate follow-up. This path cannot add, approve or place. A new restriction invalidates previous visible choices. A follow-up with a new food name still needs planning.

The browser requests the initial eligible menu with the fresh demo token via the optional discovery query flag. The standard evaluator receives the original token-only response. Lost write responses trigger a read of authoritative state. If the read fails, retrying recovery never resends the mutation. A short-lived conversation lease serializes generation. A superseded writer fails the version check in chat.finish. The checkout lock and single-use check in commerce remain necessary even when no chat turn is active.

## Illustrated menu candidate

The browser expresses motion through CSS perspective and an inline geometric ornament with no new network dependency. A rate-limit refusal preserves the draft. For repeat suggestions, Agent.recent joins the last owned order to eligible current get_menu results by dish ID. Candidate generation never calls add or place. Cancelled orders, incompatible kitchens and exhausted budgets produce no choices. The current one-page menu lookup is bounded at 40.

## Illustrated menu release b4fe13846ea9

The browser loads static illustration hints in parallel with the app. The authenticated demo response determines the opening menu and cart. A preloaded image confers no eligibility. The production build emits same-origin fonts to satisfy the existing CSP. See [measured waterfalls](artifacts/day5-final/cold.json).

For a repeat request Genie uses view_cart, recent_order and eligible menu data. The current kitchen, stable dish IDs, restrictions and remaining budget govern the choices. Suggestions do not grant authority to mutate the cart or approve checkout. [Public repeat trace](artifacts/day5-final/repeat.json). The two illustrated-menu promotions have identical backend and deployment file hashes. Their browser results and evaluation receipts are kept separate.

## Day 6 · intent and authority

In a29cec6708a6 a chat message has at most one consent decision. The server removes pending state from the persisted conversation on claim. Only an exact subsequent affirmative or matching explicit approval can enter Agent.consent. Discovery and order placement cannot be combined by the model.

    versioned turn → authenticated cart → check exact consent
         ↓ non-consent message
    extract tighter limits from full text → restrict_cart if changed
         ↓
    discovery_only → veto | one search | normal bounded routing
                       ↓         ↓                   ↓
                    return   menu/search        typed proposal if needed
                                 ↓                   ↓
                           display options      verified MCP operation

Negative ingredient phrases such as “nothing containing” are normalized for both constraint extraction and lexical retrieval. Restrictions remain effective for direct tool calls after the conversation. For a recognized checkout prohibition or reported command, discovery_only isolates only an affirmative discovery clause. An empty veto does no search. With an existing cart this path queries get_menu for the same kitchen under the remaining budget. It removes active dish IDs for “other” requests. This is a conservative grammar, not a general semantic parser. See [ADR 003](docs/decisions/003-discovery.md) for the comparison and limitations.

## Day 7 · db95fdfe666c

The cart holds one kitchen even if two restaurants use identical dish names. In commerce.summary the restaurant ID set determines CART_CONFLICT. Agent.call maps this code only for failed adds. The earlier cart remains authoritative. Agent.turn removes the pending chat preview before the mutation, so an unsuccessful edit cannot reuse previous chat consent. The external preview token follows its own transaction checks. A NOT_FOUND from recent_order means the caller has no previous orders. Foreign track_order IDs retain the generic refusal. The serving frontend is unchanged. [Before and after](artifacts/day7/README.md).

## Branch experiment · 51feca4

The [ticket](frontend/src/Ticket.tsx) reads the cart revision, amounts and expiry from existing responses. Browser expiry can hide approval, never extend it. The database transaction remains authoritative. The displayed kitchen is derived from the cart line and the spend meter uses the tighter effective limit. The profile label describes recorded preferences, without certifying ingredients.

In [agent.py](backend/twiggy/agent.py) the ordinal route first intersects previously offered choices with the validated visible scope. A full positive selection can name the dish, option, result or item. Missing positions prompt clarification. Compound clauses stay outside this shortcut. Both paths use the same mutation and preview flow. No placement capability was added. See [measurements](artifacts/day8/README.md).

## Optional external assistant connection · candidate only

[Connection sequence](docs/assisted-checkout.md). A signed-in owner issues a distinct, revocable MCP credential. The boundary authenticates the digest and the worker takes the profile lock before checking it again, including expiration. A dedicated connection cannot call owner REST operations. The latest preview on that connection stores its digest, profile and cart revisions, total and approval stage. The owner sees the current basket. A second approval is a separate transition with its own expected stage. The ordinary transaction still rechecks the full fingerprint and consumes confirmation exactly once. Spend advances in the same commit. A per-user request ID ledger lets a lost add response be retried without reviving an old basket.

Language changes retain a prior discovery separately from checkout state. A price refinement reuses eligible search context and divides remaining paise by serving count. Lower-price ranking reorders the eligible results returned by that lookup. It makes no global minimum claim. See the [matched replay and failed reserve gate](artifacts/diner/README.md).

## December 27 account and request changes on assurance/continuity

[Public source](https://github.com/Sudharsan-M-16/twiggy-genie/tree/dcf657784711) still starts with an ephemeral browser identity. See [account continuity](docs/account-continuity.md) for the candidate session handshake and optional Google identity provider. The session binding resolves to the existing token lookup at the API boundary. The MCP endpoint never authenticates from the browser cookie. Google subjects use a separate user ID namespace and reuse the existing profile, cart and token tables. This path requires no new tables. The separate connected-assistant work has its own schema and migration gates.

The [request parser](backend/twiggy/discovery.py) separates bounded conversational clauses from the dish. Dietary, price and transaction rules still inspect the original text. A request to check out reads the cart and generates a fresh preview. A subsequent explicit decision is required. Editing invalidates previous consent. Resetting an empty cart removes temporary limits and reloads the profile-filtered menu. If items remain, the UI opens review before allowing a destructive clear. [The order exercise](docs/owner-practice.md) walks through the serving implementation and its limitations.

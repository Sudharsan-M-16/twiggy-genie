# Security boundaries for the simulation

| Threat | Current control and check | Residual risk |
|---|---|---|
| Spoofing and cross-account access | Argon2id passwords, 256-bit random 24-hour tokens stored by SHA-256 digest, request-scoped principal, owner queries. test_identity, test_checkout and test_malformed_and_expired | Bearers can be stolen. POST /api/logout revokes the current digest. Browser sign-out is best effort during network failure. No email verification or account recovery yet. |
| Resource exhaustion | 64 KiB bodies, per-process fixed minute windows per peer IP, 30 login, 30 signup, 120 eval, 1200 other combined. Oversized chunk test | No distributed quota, cleanup of abandoned eval accounts, trusted proxy configuration or model cost limits yet. |
| Injection and forged fields | Strict field allowlist, catalogue descriptions excluded from model-facing outputs, price and availability loaded in transaction. test_mcp and test_schema_coercion | Names remain untrusted text. No model or browser adversarial validation yet. |
| Unsafe data, diet, budget or availability | Unknown classification and missing allergens fail closed. Exclusions and diet intersect. Integer paise and cart limits. test_refusals, test_constraints, test_profile_revalidation and test_stale | Limited alias vocabulary. Only structured demo metadata is checked. No guarantee for arbitrary ingredient terms or cross-contact. Availability is a flag. |
| Stolen, stale or replayed preview | Five-minute random ID stored by digest, owner, locked revisions and fingerprint. Separate persisted high-value approval. test_checkout, test_edit and test_stale | Credentialed external clients can call both steps. No server proof a person read the preview. Search filters are advisory unless supplied as add limits. Clearing or replacing the entire cart can start a new request. Explicit profile edits can change restrictions. |
| Race, failure or invalid cancellation | Profile lock, unique order confirmation, atomic rollback, persisted UTC events. Four concurrent HTTP placements per threshold case, forced database failure and clock tests in test_flow.py | Database operator can modify records. No backup or restore drill. |
| Browser and SSE leakage | Origin and Host checks, no cookies or cross-origin grants, no-store headers. test_mcp | Browser, CSRF session design, XSS escaping, SSE reconnect and guest isolation still need tests. Group and agent tools absent. |
| Secrets and supply chain | Ignore environment files, no request body logging, make secrets, locked dependencies and make audit | Recheck logs, TLS, proxy headers, transitive dependencies and credentials at release. No public service approved yet. |

Never put credentials in prompts, traces, screenshots, URLs or source. Use a secret manager for deployment. External clients must prompt before placement, then seek additional approval above ₹2,000. The server enforces an additional transaction step, while the client controls human consent. Do not give the future language model unrestricted credentials, profile edits or checkout access.

## Organizer release

Only the validated local import travels over SSH. Public tools omit all restaurant descriptions. Administrators must control the import pipe and backup access. Confirmations bind source hashes and revisions. Ambiguous broad allergen labels are rejected for specific related exclusions such as almond and tree_nut. Labels cannot cover all synonyms, errors or cross-contact. Speech recognition is browser-dependent and must never be used for autonomous checkout. Group invites are bearer capabilities carried in a fragment and removed from the URL on load. A guest can propose a cart, while only the host combines and approves it. Recheck privileges and guest revisions after changes.

The public server is a simulation. Use invented addresses and avoid sharing private text. The database and pre-import dump reside on one host. Independent recovery, long-term retention limits and continuous uptime are unproven.

The [operations drill](deploy/ops/README.md) verified same-host restore in a temporary cluster including the official counts and revision. A nightly timer now produces local backups. Off-host disaster recovery is still unverified.

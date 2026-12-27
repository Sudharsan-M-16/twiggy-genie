# Ordering through a connected assistant

**Local integration only.** [Connection and revocation checks](../artifacts/peak/delegation/README.md) cover the Python SDK and registered callback fixtures. A registered public client may send its own client_id and token as form fields to POST /oauth/revoke. Treat disconnect as idempotent. Reconnect explicitly after expiry. A hosted ChatGPT or Claude purchase has not been demonstrated.

This candidate requires the database at `25a5d989163a`. These instructions apply to this branch locally. The judged release still uses its original MCP interface.

1. Start the local app and open [Your assistant](http://localhost:8000/#assistant). Sign in with a local test identity. The same entry is in the profile and cart. Set an order and daily limit in rupees. The stricter profile budget still applies.
2. Create a connection. Copy the endpoint and one-time token into a trusted Streamable HTTP client’s private credential storage. Set the Authorization header to Bearer followed by the token. Never share the account session, put tokens in URLs or send them in chat. One connection per account, 24 hours, revocable even after approval. Losing the token requires revoking and reconnecting.
3. Discover tools. Search for eligible dishes and call `add_to_cart` with a returned dish ID, quantity, applicable limits and a fresh `request_id`. Reuse the same ID only to retry an identical operation. IDs are scoped to the owner, including across connections. Legacy calls without IDs remain additive. A repeat returns the **current** cart, even if empty after checkout. Changed inputs return `REQUEST_CONFLICT`. A rejected add consumes no ID.
4. Call `preview_order` once and keep that confirmation locally. Follow the fixed owner link in the result. Sign in to the same account if necessary and press **Refresh review**. Verify the restaurant, dishes, quantities and total. Press **Approve**. Above ₹2,000 use the second decision too. Any new preview from the connected client replaces its previous request. An edit invalidates the binding. A preview lasts five minutes.
5. The assistant uses `approve_high_value` for an approved high-value purchase with the exact total in paise, then `place_order`. For ordinary purchases call only `place_order`. An early call returns `OWNER_APPROVAL_REQUIRED`. Do not loop or generate another preview while waiting. After a lost response read `recent_order` and `view_cart` before deciding what to do. Only the owner can cancel. Closing the panel refreshes the ticket and tracking.
6. Revoke access. The next MCP request must fail. The connection can read order details and mutate the cart until revoked or expired. Disconnecting does not clear today's gross spend. The cap resets at midnight in India. Sign-out ends that browser session, and the assistant has a separate lifetime.

[Real HTTP client tests](../tests/test_flow.py) · [Browser and protocol journey](../frontend/tests/assistant.spec.ts) · [Authority checks](../backend/twiggy/assistant.py). Run `uv run --locked pytest -q tests/test_flow.py -k 'delegate or delegation or add_key or dictation or voice_never'`. For a fresh copy of the seeded local app run `npm test -- assistant.spec.ts` inside frontend.

## OAuth client setup for this branch

Start at the MCP resource on the same origin, for example `http://localhost:8000/mcp`. A 401 advertises protected resource metadata. Use the discovered authorization server with the public client IDs below. Use authorization code, S256, a fresh state, scope `dining`, token endpoint authentication `none` and the exact MCP resource on both requests. Verify the returned state and issuer. The local [SDK exercise](../tests/test_flow.py) is executable with `uv run pytest tests/test_flow.py -k sdk_oauth`.

| Public client | Exact callback | Coverage |
|---|---|---|
| twiggy-local | http://127.0.0.1:6274/oauth/callback | SDK test with local callback handler, enabled only on loopback |
| twiggy-claude | https://claude.ai/api/mcp/auth_callback | Server and browser fixtures only |
| twiggy-chatgpt | https://chatgpt.com/connector_platform_oauth_redirect | Server fixture only |

Allow access only if you initiated the request from the displayed destination. The grant replaces one active connection. Codes expire in two minutes. Reconnect after 24 hours or revoke in **Your assistant**. A redirect starts a new browser page and may require signing in again. Review caps and approve the purchase separately. The private history shows the five most recent assistant placements, even if a connection has since been revoked. The client label records the registered redirect configuration. It cannot certify which application ran on the user's device.

This is a preregistered subset of [MCP authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization). There is no dynamic registration, client metadata URL, confidential client authentication or refresh token. A hosted app can require other client or redirect settings. Check the [OpenAI setup](https://developers.openai.com/apps-sdk/build/auth/) and [Claude configuration](https://platform.claude.com/docs/en/agents-and-tools/mcp-tunnels/claude-enterprise/oauth) for the exact client before judging compatibility. Never paste an owner login token into an assistant.

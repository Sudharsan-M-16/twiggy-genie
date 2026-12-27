# Assistant authorization and recovery · 27 December 2026 UTC

Local candidate based on `7a903af`. The tests use synthetic food, temporary identities, loopback HTTP and disposable PostgreSQL. The existing four candidate migrations remain at `25a5d989163a`. This change adds no migration. No public OAuth login, external account or live deployment was exercised.

**[Local gate](verification.txt)** · 471 passed and one organizer-only test skipped in 65.30 seconds. Coverage measured 802 of 808 branches. Starlette emitted a TestClient deprecation warning. The first full run ended with signal 15 at 61% without a test result. The temporary cluster was stopped and the single retry used an isolated temporary directory. Ruff and Pyright passed.

## What happens if an assistant retries after a disconnect?

The [Python SDK test](../../../tests/test_flow.py) exercised discovery, S256 authorization, initialization, 15 discovered tools, a keyed add, preview and a separate simulated owner approval. It revoked that grant and attempted to use the old preview. The SDK received a 401, went through the signed-in consent fixture again, acquired a new token and retried. The server returned `OWNER_APPROVAL_REQUIRED`. There was no order. Repeating the add with its original key preserved both the cart revision and the ₹150 total.

An owner can still revoke through the [assistant panel](../../../docs/assisted-checkout.md). A connected OAuth client can also discover `revocation_endpoint` and send a form POST to `/oauth/revoke` with its registered `client_id`, the access token in `token` and optionally `token_type_hint=access_token`. Never put the token in a URL. The server uses the [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009.html#section-2) response convention and [RFC 8414](https://www.rfc-editor.org/rfc/rfc8414.html#section-2) discovery fields. The registered public clients use authentication method `none`.

The [revocation handler](../../../backend/twiggy/oauth.py) resolves the token digest, locks the same profile as checkout and compares the current digest, client and resource again. For a registered client, a valid form receives an empty 200 even when no matching grant remains. Old requests and other clients cannot disconnect the replacement through this endpoint. The owner session, daily spend, order history and keyed adds survive. A placement that already committed stays committed. After a lost response read the order history and cart before considering another purchase.

## Regression evidence

| Observed before the change | Verified behavior |
| --- | --- |
| An approval could succeed when logout had already committed after initial authentication. | [Owner decisions](../../../backend/twiggy/assistant.py) recheck the session under the profile lock and take a shared token lock. The test removes the session before the decision and checks 401 for both approval and replacement. Existing connections have a separate lifetime. |
| An OAuth row with a missing audience passed authentication as a manual grant. | The SDK test injects a wrong audience and then a null audience. Both receive 401. Only a grant without either OAuth field is manual. |
| A request containing trusted and foreign Origin headers received a 303 redirect. | [Request middleware](../../../backend/twiggy/app.py) rejects multiple origins. The loopback test simulates a public authority, checks discovery and challenge URLs, and rejects the local callback on that authority. |
| A new registry entry reached commerce through an existing connection. | The fixed `dining` grant explicitly lists 14 allowed tools. Owner-only cancellation and newly registered controls are refused. Mixed or unknown scopes return `invalid_scope`. |
| A client disconnect request returned 404. | Both registered callback fixtures exercise revocation after approval, duplicate disconnect, wrong-client isolation, preserved spending and an add retry across rotation. |

## Integration limits

Set [PUBLIC_ORIGIN](../../../backend/twiggy/origin.py) to a single HTTPS authority for this deployment. Only `localhost` and `127.0.0.1` support HTTP development. The supported host syntax is ASCII DNS or IPv4. Explicit default ports, host case and a single root slash normalize consistently for discovery, consent and the MCP resource. Public TLS termination, exact proxy routing and access-log suppression still require deployment checks.

The [MCP authorization contract](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) informs the audience and scope checks. The two-minute authorization code and 24-hour delegated token remain unchanged. The [OpenAI guide](https://developers.openai.com/apps-sdk/build/auth/) ties the stable callback to issuer identification and describes client registration options. [Claude's setup](https://platform.claude.com/docs/en/agents-and-tools/mcp-tunnels/claude-enterprise/oauth) documents its own-client callback. Server fixtures only validate these exact preregistered routes. This candidate lacks dynamic registration, client metadata document support, confidential client authentication and refresh tokens. Native client onboarding, vendor scope requirements, browser consent and public interoperability remain unverified here.

## Reproduce

Use the locked environment and a checkout with the archived compatibility commit available. The [local gate](verification.txt) records the results. The previous-release check reads the restored database from the archived `66538c71df4c` application. It does not exercise a production rollback.

```sh
timeout 30s ruff format --check .
timeout 30s ruff check .
timeout 60s pyright
CHECK_PREVIOUS_RELEASE=1 timeout 180s pytest -q -rs --cov --cov-report=term-missing --cov-report=json:.coverage.json
```

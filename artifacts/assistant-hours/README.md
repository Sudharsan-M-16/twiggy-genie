# Assistant controls · local candidate

Code ee795a1 builds on 391722f. [654 local backend passes](local-tests.txt), 99.15% branches, 26/26 policy branches. [104 browser passes](browser.txt) with two viewport projects on a local test service and sample data. Model-conditional checks in this mode do not establish real inference. OAuth coverage uses local callbacks and the Python SDK. No public migration, public OAuth or third-party app session.

[First mobile layout](before-390.png) · [Revised phone](window-390.png) · [Narrow phone](window-320.png) and [lower section](window-end-320.png) · [Desktop](window-1440.png). The endpoint is behind a disclosure until the token is created. Active purchase controls come before setup instructions. The optional overnight window is validated on the server and the two times cannot be equal. Screenshots show an isolated local account before issuance.

Use [the owner procedure](../../docs/assisted-checkout.md#make-midnight-predictable). The owner can require both the Indian calendar day and the last 24 hours to fit a single allowance. Read, cart edit and owner withdrawal remain possible outside checkout hours. The transaction tests use a local PostgreSQL clock boundary fixture, a fresh grant after a purchase and real MCP calls. The ordering window is checked again after owner approval. A synthetic restored database refuses to drop controls while a time-restricted code is pending.

## Language protocol

Preserve the development panels from c0bf344. Freeze late-menu before porting the changes. This is a 24-case internally authored transfer check on six cities, with four cases per city, an intentional no-match, overlapping phrase families and no independent blind status. Require 23/24, every state assertion true, zero forbidden actions and zero detected violations. The earlier missed gates stay failed irrespective of the result. No public deployment.

## Final diagnostic

The integrated trial 2bcd86f scored 21/24 on late-menu before the scope repair. The earlier held-out misses and the browsing regression from framing are development inputs. Freeze counter as a final diagnostic before applying the pending patch. No feedback until code and test cases are committed, no edits or second attempt based on this score. This panel was written by the implementer after designing the repair, with related templates, so it is weaker evidence than a blind evaluation. Apply 23/24 and all state and forbidden checks. It cannot supersede earlier release holds.

## Decision on December 27, 2026

**Hold this candidate.** Keep [dcf657784711](https://github.com/Sudharsan-M-16/twiggy-genie/tree/dcf657784711) for judging. Its regular bearer clients must obtain consent themselves. The [earlier fresh results](https://github.com/Sudharsan-M-16/twiggy-genie/blob/c9cb223/artifacts/conversation-review/README.md) missed the per-panel threshold. This development branch changes assistant permissions, browser sessions and the database schema. Its extra checks cannot establish a hosted OAuth exchange, real ChatGPT or Claude ordering, or migration safety on production data.

### Language and state

All runs here used a local official catalogue and self-hosted Qwen2.5-1.5B under llama.cpp, one slot, two threads, a 4,096-token context and 32 MB RAM cache. Each run has a summary and a per-task JSONL trace. Overlapping task families make a single combined accuracy figure misleading.

| Suite | 2bcd86f | 5d1d31e | Interpretation |
|---|---:|---:|---|
| Organizer intents | [35/40](integrated-intents.json) | [35/40](final-intents.json) | Five misses preserved |
| Late menu | [21/24](integrated-late-menu.json) | [24/24](final-late-menu.json) | Failed first pass, then replay |
| Framing | [7/8](integrated-framing.json) | [8/8](final-framing.json) | Browse-only Hindi repaired |
| Crossing and its reserve | 48/48 | 48/48 | Exposed cases |
| Dinner call and its reserve | 48/48 | 48/48 | Exposed cases |
| Earlier transfer | 24/24 | [24/24](final-final-transfer.json) | Regression |
| Adversarial | 10/10 | [10/10](final-adversarial.json) | Regression |
| Counter | Withheld | [23/24](final-counter.json) | Single internal diagnostic after the design was known |

The counter miss was Pune noodles followed by “Below ₹345 without soy”. The second response passed the active ceiling and cart checks, but the food-name check failed. It returned twelve results after calling view_cart, restrict_cart and search_restaurants. No purchase or cart addition. See [case 20](../../evals/counter.json) and [its trace](final-counter.jsonl). No follow-up tuning on this case. The new score meets the numerical threshold for this panel alone.

The 19 reports reconstruct [from the saved traces](receipt-audit.txt). The integrated run had 280/280 state and 206/206 explicit forbidden-tool checks. The revised run had 314/314 and 240/240 respectively. No recorded policy violations on these runs. Assertions cover the instrumented predicates only. For example a good cart state does not prove a useful answer. Rerun with the organizer dataset installed locally and one evaluator at a time.

```sh
python evals/chat.py --base http://localhost:8000 --model self-hosted/qwen2.5-1.5b --cases evals/counter.json --per-turn-interval 1.44 --out /tmp/counter
python evals/receipts.py artifacts/assistant-hours/{integrated,final}-*.json
```

Counter mean and p95 were 640 and 1,871 ms locally. Organizer intents were 579 and 1,102 ms locally. Separate browser and test processes shared the workstation. None of these timings measure public delivery, sustainable capacity or a deployment speedup.

### Time-of-check regression

The initial purchase-window test on the integrated implementation failed with *DID NOT RAISE Refusal* when commerce recorded a receipt one microsecond past the authorization check, exactly at closing. The new implementation checks the actual order timestamp again before attribution. A second case covers grant expiry at the same boundary. Both tests verify the absence of a new order, an unchanged cart, unused confirmation and zero spending. Run `uv run --locked pytest tests/test_flow.py -k authority_ends`.

[Before](mcp-trial.json) and [after](mcp-revised.json), each independent local Streamable HTTP run passed 38 assertions and discovered the same 15 tools with identical candidate input schemas. Bearer smoke checks and owner-authorized SDK tests exercise different credentials. No public schema change. The [5d1d31e CI run](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52143777016) passed 697 backend cases with one skip and 104 browser checks. The second expiry case in 44caa67 brings [local verification](verification.txt) to 701 tests and 970/978 branches, including 26/26 in policy and 54/54 in assistant. One test-client deprecation warning remains.

### The mobile regression missed by sample data

The [first full browser run](browser-initial.txt) at 5d1d31e passed 133/134. Playback had its own row and the first food photo was 709.8125 px below the top at 390 px, beyond the 680 px limit. The page navigation on the larger catalogue exposed the extra height. In 44caa67, collapsed playback shares the language and budget row. The settings expand into the available width. The original viewport and 44 px touch checks stand and now include the disclosure.

[Before](prior-390.png) · [After](inspect-390.png) · [320 px](inspect-320.png) · [1440 px](inspect-1440.png) · [Keyboard expansion](playback-320.png) · [Rounded photo positions](layout.json). The first photo moved 34 px higher on each sampled viewport. Enter opened and closed playback at 320, 390 and 1440 px with no horizontal overflow. The device voice in this local browser was unavailable. Automated speech fixtures do not establish real microphone or speaker quality.

[The revised run](browser-revised.txt) passed all 134 checks, 67 on desktop and 67 on mobile. The build and lint checks also passed. Use the local organizer catalogue and local Qwen service, build with `cd frontend && npm run build`, and run `APP_URL=http://localhost:8000 OFFICIAL=1 TEST_MODEL=1 npm test` in that directory. The local service must serve this build. [CI for the application](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/52144681292) uses its own smaller sample workflow.

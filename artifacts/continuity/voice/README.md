# Owner issues, voice and order cancellation · December 27

[Live order trace](../live/owner-public.json) · [Local replay](replay.json) · [Test output](results.txt) · [Owner's fourteen observations](../../owner/2026-12-27.md) · [Walkthrough for the public build](https://github.com/Sudharsan-M-16/twiggy-genie/blob/f1773f3/docs/WALKTHROUGH_GUIDE.md)

**Use fabf1850ced1 for judging.** Development started from ce2588a here. No deployment, schema migration or new provider. None of these local results replaces the public evaluation or the 19/24 [reserved first pass](../field/README.md) against the 23/24 target.

| Concern | Public behavior and fallback | What passed in development |
|---|---|---|
| Checkout | “Place my order now” can ask for a dish. Use Review order. | Three ₹228 portions stayed ₹684. Only view_cart and preview_order ran on that turn. Voice approval cannot consume the preview. |
| Reset | The API clears temporary restrictions but old text can stay visible. Clear both fields. | Form, menu and saved profile checked independently. Reset does not erase saved exclusions. |
| Spicy paneer | The longer Hinglish request returned alternatives. Use a direct paneer query and check the spice, price and diet. | The same Chennai request produced five direct paneer matches and zero alternatives. All five met the ₹200 cap, vegetarian profile and minimum 4/5 spice. This is a regression case. |
| Reload | Sign in again to restore the saved order. | Reload restores the account. A separate browser context with the remembered cookie restored it too. Logout survived refresh. A copied cookie tests restoration, not an OS restart. |
| Discard | Stop and erase the transcript before sending. | Discard and Escape retained the earlier draft. Late callbacks cannot submit. |
| Reference | Use the latest order details. | The visible reference equals the server order ID after confirmation and after cancellation. |
| Hindi | A Roman transcript may elicit a Roman reply. | Selected Hindi dictation now carries its language through an edit. Jain, paneer and review examples rendered in Devanagari. Typed Hinglish and some fallbacks still use Roman text. UI labels remain largely English. |
| Voice quality | Owner heard intelligible speech and found it bland. | Browser fixture selected an installed hi-IN voice ahead of other voices, requested rate 0.96 and stopped playback. Naturalness still needs the listener's judgment on a real device. |

## What changed and what failed first

[Before](before.jsonl) and [after](after.jsonl) use fresh Chennai vegetarian identities with ₹5,000 saved budgets in local PostgreSQL. Each transcript was sent as a dictated turn at version zero. The updated request adds voice_locale hi-IN. Both versions returned the same tool sequence, restrictions, candidate counts and independently read empty carts. This is a presentation fix. The five direct paneer matches already worked on the earlier development branch. The [server tests](../../../tests/test_owner_acceptance.py) also check malformed hints, typed input, the extra approval action and switching to English.

The browser originally lost the language selection before sending an edited transcript. The server only inferred the language from text. The [updated chat interface](../../../frontend/src/main.tsx) retains the recording locale with the draft. [Turn validation](../../../backend/twiggy/agent.py) permits that hint only on dictated messages. It does not authorize a tool. The production MCP snapshot is unchanged.

After correcting the text, Chromium still drew [missing glyphs on a font-poor client](hi-390.png). We now serve the unmodified Devanagari weight subset of [Noto Sans Devanagari](https://registry.npmjs.org/@fontsource-variable/noto-sans-devanagari/-/noto-sans-devanagari-6.0.0.tgz), [OFL notice](../../../frontend/public/third-party-notices.txt), SHA-256 `8021eedd4ce3c5e285871651842e0bced255681d89efb492abab8a751f1276c3`. An initial fix fetched 116,888 bytes even on English startup because of a hidden language option. The chooser now says Hindi in English and हिन्दी when selected. A browser check asserts that the font loads for Hindi and stays unloaded on the English screen. Replies mark the script for assistive technology. See [320 px](readable-320.png), [390 px](readable-390.png) and [1440 px](readable-1440.png). No horizontal overflow in these samples.

The first full browser run passed 117/118. A mobile ₹2,046 order still showed placed after Cancel. That trace alone did not capture the cause. A separate [controlled test](../../../frontend/tests/flow.spec.ts) held the final response open after the real receipt arrived. The active button allowed a click that the busy guard would discard. Cancel now stays disabled until the guard releases. The [high-value test](../../../frontend/tests/official.spec.ts) also checks the cancel request and transport status before the final state. No automatic replay of a write.

## Reproduce

- `CHECK_PREVIOUS_RELEASE=1 make verify` passed 651 tests, 922/930 branches and all 26 policy branches. One Starlette test-client deprecation warning. `uv run --locked pytest -q tests/test_owner_acceptance.py` passed 40.
- Under frontend run `npm run lint` and `npm run build`. With the authorized local catalogue, PostgreSQL and Qwen service running, use `APP_URL=http://localhost:8027 OFFICIAL=1 TEST_MODEL=1 npm test`. Final Chromium run passed 122/122 across 1440 and 320 px. The microphone and speech APIs are simulated. The application, catalogue and checkout path are real local code. The four new catalogue checks exercise the owner's two known requests on both widths.
- `scripts/owner_journey.py` function `run(client, "local")` returned the same seven-turn trace as [the earlier replay](../verified/owner-local.json). Never point candidate writes at the judged app.
- [Five read-only checks](probes.jsonl) via `uv run --locked python scripts/probe.py https://13.239.133.4 fabf1850ced1` verified current readiness, release, TLS and unsigned MCP refusal. They do not remeasure chat latency or prove another unattended renewal. Check for a later certificate by January 1 at 03:03 UTC.

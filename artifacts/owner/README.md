# Owner acceptance · 2026-12-22

[App](https://13.239.133.4) · [release CI](https://github.com/Sudharsan-M-16/twiggy-genie/actions/runs/50969823967) · serving 6a0a085c748b. The update used the existing Sydney host, no paid inference or new service. A pre-release backup succeeded, the 60 manifest hashes matched and the latest snapshot restored into a temporary PostgreSQL cluster (120 restaurants, 3,000 dishes, expected revision). Temporary operator SSH access was revoked. Backup, renewal and shutdown timers were active. The short read-only readiness check covers only the recorded interval. It provides no continuous alerting or off-host protection.

|Owner check|Observation|Evidence|
|---|---|---|
|1|Fresh registration, profile saved, sign-out, login, address, allergy and budget persisted|browser-live.txt|
|2–4|Spicy veg below ₹250, peanut restriction and Jain below ₹300 matched. Prices and candidate fields compared with raw official data.|live.jsonl|
|5|No Pune paneer biryani match. Three separately labelled alternatives, empty cart.|live.jsonl|
|6|First result added, quantity three, lower spice replacement with three portions and fresh preview.|live.jsonl|
|7|Two dishes at one kitchen prompted a focused question. Setup used ₹875 because two ₹341 items exceeded the normal ₹500 demo budget.|browser-live.txt|
|8|Preview produced, mixed edit cleared approval, a subsequent yes placed nothing.|live.jsonl|
|9–10|Hinglish spending cap and Hindi vegetarian dairy exclusion persisted.|live.jsonl|
|11–12|Simulated failure handling and unsent transcription tested. No real microphone or speakers available.|browser-live.txt|
|13–15|Desktop, 320, 390 and 430 px checked. No horizontal overflow in sampled screens. Home height at 320 fell from 9888 to 2333 px. Thirty cards shared 13 distinct plates, with repetition across portion variants.|checked-layout.json|

Public browser checks initially passed 6/8. Chromium reported network change and a signup fetch failure on desktop. Both passed in individual retries. Earlier local runs passed 22/22 across two viewports. The initial owner prompt run passed 5/8. Cases 08–10 failed due to preview routing, currency extraction and Hindi tokenization. The local and deployed reruns passed 8/8 across 15 turns. The public mean covers complete conversations, including account and cart checks. It cannot be compared directly with single-turn official timing. The new first-pass transfer suite passed 8/8 locally across 17 turns. These are authored probes with limited generalization evidence.

Run the following from the root after installing the official data and starting the local model and app as in README. Use a new output prefix to preserve evidence.

```sh
uv run python evals/chat.py --model self-hosted/qwen2.5-1.5b --cases evals/owner.json --out /tmp/owner-check
uv run python evals/chat.py --model self-hosted/qwen2.5-1.5b --cases evals/transfer.json --out /tmp/transfer-check
uv run python evals/retrieval.py repeat-pages
(cd frontend && OFFICIAL=1 npx playwright test owner.spec.ts)
uv run python scripts/probe.py https://13.239.133.4 6a0a085c748b
```

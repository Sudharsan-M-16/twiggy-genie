# 003 · Bounded multilingual discovery and one planner proposal

The original substring search missed regional spellings and matched some irrelevant names. Use Unicode normalization, a small reviewed vocabulary and bounded edits on longer tokens. Score dish and kitchen separately so unrelated words cannot combine across them. Exact matches outrank fuzzy ones. The [retrieval comparison](../requirements/quality-day2.md) uses independent raw labels. It measures a development set and cannot show general language understanding. Embeddings would add model memory and index maintenance on a shared 2 GiB instance. We have no head-to-head embedding benchmark and no demonstrated need to add that dependency.

Keep the self-hosted Qwen model and [llama.cpp schema constraints](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md). In a local 18-message action experiment the original prompt scored 11, shorter instructions 10 and compact examples 14. The last averaged 341 ms, compared with 391 and 686 ms. Sampling order, caching and the small set limit inference. Deterministic parsing and eligibility checks are necessary even with valid JSON. The second pass resolves references without repeating inference. Preserve explicit refusal when no eligible suggestion fits. Evaluate alternate models on identical prompts and hardware before replacing this one.

## Day 6 · reported instructions and read-only intent

On the [paired trials](../../artifacts/day6/protocol.md) the larger local challenger exceeded host RAM in resident memory alone. Keep Qwen2.5. The [Qwen3 model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) identifies the non-thinking variant. Trial-specific data comes from the local GGUF files. Structured generation shapes syntax, while application code independently authorizes each edit. Following the [τ-bench paper](https://arxiv.org/abs/2406.12045) emphasis on resulting state, use cart reads, tool observations and preview status. This harness uses scripted turns and does not estimate repeated-trial pass^k.

The old reason() veto caught “do not” anywhere and stopped even a standalone search. For recognized compound turns, discovery_only now returns one affirmative clause, an empty veto, or None for normal routing. Extract stricter constraints across the full message before choosing a path. Quoted directives cannot become approval. A cart constrains read-only recommendations to the existing kitchen and remaining money. “Other” excludes the same dish IDs. No model action list or chained mutations. Explicit text consent remains a full-turn match tied to pending state. This is bounded grammar. Unknown languages, scope, quotes, reported limits and conflicting clauses can still be misunderstood. Preserve the first-pass failures and test actual state.

### Parsing spoken questions · December 27

[Request framing](../../backend/twiggy/discovery.py) strips bounded introductions and question endings around a subject, preserving unknown dish names. Constraints still come from the original request. [Planner](../../backend/twiggy/planner.py) handles price-only revisions separately. [Agent](../../backend/twiggy/agent.py) applies a single-item edit only to the matching reviewed revision. This keeps inference out of consent. [Matched trial](../../artifacts/diner/discovery/README.md) records a remaining inverted question failure and the two baseline history reads.

### Candidate 0153f72 · scope and qualification

An inverted question can put a request verb between two meaningful spans. Remove only the recognized predicate after a leading question, preserve both spans and test action words against the original request. Share the bounded occasion matcher between history routing and keyword extraction. Bare “before” can still mean history. [Paired local results](../../artifacts/diner/questions/README.md) retained all controls and gained eleven tasks. Indirect speech and modifiers following a Hinglish verb still need evaluation. No changes to writes, authentication, transaction checks or model settings.

### December 27 · retain both sides of a Hindi request verb

The [language candidate](../../artifacts/diner/qualifiers/README.md) retains names before the verb and limits following it. Indirect English verbs are interpreted only at the beginning of a clause. All eight known framing checks passed on all 230 distinct names. Three new indirect phrasings still failed in real conversations. End-to-end evidence takes precedence, so keep this research branch outside the release.

## Local candidate · 26 December 2026

[Matched study](../../artifacts/diner/README.md#discovery-results--26-december-utc). Parse an outer request and its optional topic change before extracting names. Keep unfamiliar modifiers and Indic combining marks. The remaining text still goes through the sensitive language check. A budget alone can refine a prior search only with the existing empty-cart and parsed-money checks. A lookup never authorizes an edit. Keep the original text for consent, allergy and budget processing. The five gains on a fresh internal comparison do not clear the acceptance threshold. Retain the serving backend.

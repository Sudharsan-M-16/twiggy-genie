# Indirect discovery in the local parser

The [21/24 first pass](../../diner/qualifiers/README.md) is preserved. Those conversations now serve as regression cases. The independent sets were frozen at d6f721b before production edits. The parser implementation did not inspect them. Runtime changes stop at 4ff8ef1.

## Opening requests only

Can the parser recover all three known misses while keeping every earlier correct name, route and extracted limit? The [diagnostic](diagnostic.py) takes just the first turn of each old conversation, passes an empty model query and checks the query against the supplied name with exact equality. It requires either an explicit search scope or an affirmative discovery clause. It records extracted conditions from the whole message for comparison. The evaluator sees expected names only after extraction.

| Local parser | Correct name and route | Changes in parsed limits |
|---|---:|---:|
| [947f06a](prior.json) | 21/24 | reference |
| [4ff8ef1](frozen.json) | 24/24 | 0/24 |

The only changed records are spoken-02, spoken-11 and spoken-21. Each lacked an explicit read and carried stray words into retrieval. The second still retains a strict ₹449.99 cap. One deterministic pass per version, Python 3.12.16 and the repository environment. No model, MCP, catalogue or network calls. This comparison measures known inputs and cannot establish conversation success, production performance or generalization.

## How the fix is bounded

[Discovery](../../../backend/twiggy/discovery.py) selects a predicate according to the opening clause. It can accept a preference followed directly by a noun, a finite clause with its own subject and modal, or an infinitive with a recognized verb. An inverted question can retain spans on both sides of a predicate. [Planner](../../../backend/twiggy/planner.py) uses the original query terms in order, including repetitions. A candidate suggested by a model previously could change word order or multiplicity when the sets of words matched. The model still proposes the action and restrictions. Full-turn constraints, checkout, consent and transaction checks have no new permissions.

The [first tests](baseline.txt) failed in all 14 cases on 947f06a. The initial patch [passed 236 tests](targeted.txt), then [a direct noun phrase](boundaries.txt) exposed excessive gerund removal. After narrowing it, [237 passed](checked.txt). A further [inverted question](inversion.txt) could obscure “get me”. The final predicate shares the same transaction exclusion as the other openings. [238 passed](final.txt) including the [regressions](../../../tests/test_request_spans.py) with mocked model actions and a populated cart. Ruff lint and format checks passed on the changed Python files.

Limits remain. A name starting with a gerund after “considering” can still look like a predicate. The existing descriptor list and 64-character query limit also affect name retention. Negation scope and unrelated embedded speech remain open-ended. The test doubles do not exercise authenticated writes.

## Reproduce from the repository root

Use the existing locked Python environment. For the baseline run the diagnostic with PYTHONPATH pointing to the backend at 947f06a. The candidate uses 4ff8ef1. Both JSON files include hashes of the diagnostic, both modules and the fixed cases.

```sh
PYTHONPATH=backend python artifacts/peak/language/diagnostic.py
python -m pytest -q tests/test_request_spans.py tests/test_spoken_guards.py tests/test_owner_grounding.py tests/test_agent.py tests/test_day2_limits.py
```

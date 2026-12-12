# Related-Work Gap Map

Review date: 2026-09-16. Sources below are publisher/venue pages or author preprints. This file proposes coverage; it does not edit the manuscript bibliography.

## Snapshot correction

The task description refers to “the current 12 references,” but the current read-only manuscript snapshot at commit `885b1288e3809b0aaa96c5c4c49a70b6853fee6b` contains **18** bibliography entries (references blob `f25430e0d1722f7de942dae32383eb7f7e6092f5`). The existing coverage is stronger than the stated premise: SWE-bench, SWE-agent, Codex, AlphaCode, intentional/projectional programming, Unison, Coccinelle, CODESTRUCT, EditLord, grammar/type-constrained generation, TyFlow, Cordon, IR2Solve, and correctness-guaranteed generation are already represented.

## Coverage map

| Topic | Existing coverage | Verified gap / candidate | Why it matters to Paper 1 | Priority |
|---|---|---|---|---|
| Coding-agent interfaces | SWE-agent, CODESTRUCT | [OmniCode](https://aclanthology.org/2026.findings-acl.2020/) | Broadens repository-agent evaluation beyond patch generation and helps bound the controlled-testbed claim. | Medium |
| Structured action spaces | CODESTRUCT, EditLord, grammar/type constraints | Existing coverage is adequate | The manuscript already distinguishes structured interfaces from universal utility. | Keep |
| Compiler/execution feedback | Local constraints and compiler checks are discussed, but agent feedback loops are thin | [Self-Debugging](https://openreview.net/pdf?id=KuPixIqPiq), [TDFlow](https://aclanthology.org/2026.eacl-long.70/) | Directly contextualizes the finding that compiler-valid states may remain behaviorally open and that iterative feedback workflows matter. | High |
| Program-repair guidance | Coccinelle/EditLord cover transformations, not agent repair-closure presentation | [MapCoder](https://aclanthology.org/2024.acl-long.269/) | Provides a concrete planning–coding–debugging workflow comparator without implying equivalence to ALVA closure. | Medium |
| Transactional agents | Cordon | Existing coverage is adequate for transaction boundaries | The paper should contrast task-level transaction containment with end-to-end intention restoration. | Keep, sharpen |
| Multi-agent coordination | RQ3 is central, but only Cordon is adjacent | [CodeAgent](https://aclanthology.org/2024.emnlp-main.632/), [CodeCRDT](https://arxiv.org/abs/2510.18893), [CoAgent](https://arxiv.org/abs/2606.15376) | Adds explicit multi-agent communication, convergence, and concurrency-control comparators. CodeCRDT/CoAgent are recent preprints and should be labeled as such. | High |
| Semantic patches/refactoring | Coccinelle, EditLord | Existing coverage is adequate, but explain “collateral evolution” relevance to S02/S07 | Prevents the RQ2 discussion from appearing unaware of established multi-site transformation work. | Keep, sharpen |
| Negative results/tool-use failures | No direct failure-attribution citation | [TraceElephant](https://aclanthology.org/2026.acl-long.912/), [LongCLI-Bench](https://aclanthology.org/2026.findings-acl.1497/), [FAIL-TaLMs](https://aclanthology.org/2025.naacl-long.149/) | Supports full-trace failure attribution, long-horizon completion gaps, and the distinction between model/tool/environment failures. | High |

## Minimum recommended additions

If space is tight, add four clusters rather than every candidate:

1. **Compiler/test feedback:** Self-Debugging or TDFlow.
2. **Multi-agent coordination:** CodeAgent plus one concurrency-specific recent preprint (CodeCRDT or CoAgent), clearly marked as a preprint.
3. **Failure attribution:** TraceElephant.
4. **Long-horizon agent failure:** LongCLI-Bench.

OmniCode and MapCoder are useful but secondary to the four gaps above. Do not inflate the bibliography with multiple near-duplicate benchmark citations.

## Suggested positioning

- Keep the manuscript's controlled-isolation claim: it is not a leaderboard comparison.
- Add that prior feedback and debugging workflows show the value of iterative external signals, while Paper 1 isolates whether a specific structured signal improves task-level outcomes.
- Position RQ3 against both semantic transaction containment and multi-agent coordination/concurrency work. The distinguishing endpoint is restoration of both intentions, not merely conflict detection or convergent storage.
- Use negative/tool-use work to justify full observable trajectories and to frame this failure analysis as exploratory attribution rather than a new confirmatory effect.

## Verification boundary

Only bibliographic identity, venue/preprint status, and the claims stated on the linked primary pages were used. No citation is recommended as proof of ALVA's mechanism; each is a comparator or framing source.

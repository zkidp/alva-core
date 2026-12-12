# Related-Work Delta for RR-00.5

Audit date: 2026-09-16. This supplements, rather than rewrites, RR-00. It is a bounded primary-source audit and cannot prove universal absence.

## Five-part recovery-result test

| System | 1. request-derived intent witness | 2. completed-but-unresolved visible outcome | 3. already-satisfied vs unresolved no-op | 4. changed-but-intent-unsatisfied state | 5. coding-agent utility isolation |
|---|---:|---:|---:|---:|---:|
| Mnemosyne / ATP | Partial: proposals, executable constraints, active obligations | No exact match identified | No exact match identified | Safety admission may reject violations, but no matching result enum found | No; pilots evaluate admission/safety, not outcome wording alone |
| Cordon | Partial: tool intents and result lineage | No exact match identified | No exact match identified | Validation/commit boundary overlaps, not the proposed result taxonomy | No matching isolation study identified |
| REVISE | Dependency/validity witness, not an operation-request predicate | No exact match identified | No exact match identified | Invalidated/reusable workflow work is distinguished | No matching coding-operation result study identified |
| Wink | Specification-drift detector, not a revision-bound operation witness | Intervention status rather than operation outcome | No | No | Utility study exists for course correction, not the proposed treatment |
| Git merge/rebase/cherry-pick/rerere | Patch, index, and lifecycle state | Conflicted/paused states are visible, but not completed-with-false-operation-witness | Empty/already-applied situations partly overlap | Changed files and conflict state exist, not explicit request-intent failure | No coding-agent isolation study identified |
| SafeMerge | Semantic preservation relation over base and variants | Verification failure is explicit | No matching no-op split identified | Strong overlap: semantic conflict can be detected despite textual merge | No agent-visible result-semantics utility study identified |
| Durable agent runtimes | Checkpoints, interrupted/error/aborted/completed states | Some expose interrupted or unknown-outcome states | Some distinguish duplicate/already-resolved operational delivery | Usually lifecycle/effect status, not a public code-operation witness | No matching isolation study identified |

## Delta finding

Mnemosyne is a materially closer comparator than recorded in RR-00. It treats proposals as non-authoritative, validates them against a current effective state and executable constraint set, preserves obligations/evidence, and bounds reactive repair. That substantially overlaps the proposed authority and witness boundary. Its published result model and pilots nevertheless do not, in the reviewed material, isolate an agent-visible distinction among applied, already satisfied, completed-but-unresolved, and changed-but-intent-unsatisfied for the same recovery transition.

Cloudflare durable fibers expose `completed`, `error`, `aborted`, and `interrupted`, including leaving uncertain recovery interrupted. This is relevant operational precedent for refusing false completion. It does not itself derive a program-change witness from an authorized coding operation.

No reviewed work fully covered all five requested properties. Therefore the bounded gap remains open. The claim is only that the exact conjunction was not identified in the named primary sources as of the audit date.

## Primary sources

- Mnemosyne / Agentic Transaction Processing, arXiv v3: https://arxiv.org/abs/2607.00269
- Cordon: https://arxiv.org/abs/2606.17573
- REVISE: https://arxiv.org/abs/2609.00643
- Wink: https://arxiv.org/abs/2602.17037
- Git merge: https://git-scm.com/docs/git-merge
- Git rebase: https://git-scm.com/docs/git-rebase
- Git cherry-pick: https://git-scm.com/docs/git-cherry-pick
- Git rerere: https://git-scm.com/docs/git-rerere
- SafeMerge: https://www.microsoft.com/en-us/research/publication/verified-three-way-program-merge/
- Cloudflare durable execution: https://developers.cloudflare.com/agents/runtime/execution/durable-execution/

Verdict: `BOUNDED_NOVELTY_DELTA_OPEN`.

# Related-Work Recovery Map

Audit date: 2026-09-16. This is a bounded primary-source search, not a systematic review or an absolute novelty claim.

## Recovery success in existing systems

| System | Success boundary | Operation/state/intent distinction | Machine-readable unresolved state for an LLM agent? |
|---|---|---|---|
| Git merge/rebase/cherry-pick/rerere | A patch/history operation applies or stops at textual conflicts; continue/abort/skip and unmerged-index states expose lifecycle status. Git explicitly advises checking reused rerere results for mismerges. | Distinguishes applied/conflicted/empty operations and changed files, but does not verify a user-level operation predicate such as “the requested rename now holds.” | Conflict/index state is machine-readable, but it is not an operation-intent outcome enum. |
| Structured/semantic merge | Syntax-aware systems reduce spurious textual conflicts and detect structured interference. | Usually distinguishes clean versus conflicted integration; intent restoration depends on the chosen structural model. | Tool diagnostics can be machine-readable; no general request-derived `UNRESOLVED` intent state was identified. |
| SafeMerge / Verified Three-Way Program Merge | A merge candidate is verified for semantic conflict freedom relative to base and variants. | Goes beyond state change and textual success by checking semantic preservation of variant changes. This is the strongest conventional overlap. It verifies a merge relation, not an agent tool's explicit operation contract or five-way recovery status. | Verification result is machine-consumable in principle; the work is not framed as an agent-visible recovery-outcome API. |
| Cordon | A task-scoped semantic transaction validates composed execution before commit/release and records recovery metadata. | Binds tool intents, lineage, reversible state, authority, and audit metadata. It substantially overlaps transactional safety and semantic validation. The public paper does not present the exact operation-level `APPLIED/ALREADY_SATISFIED/UNRESOLVED/REJECTED/INFRA_ERROR` distinction audited here. | Recovery metadata exists; exact agent-visible unresolved-intent semantics were not established from the public description reviewed. |
| REVISE | Invalidated work is stopped/recomputed; unaffected progress is retained and revalidated, matching a latest-version oracle in its evaluation. | Separates stale validity from reusable progress, but its public framing is workflow validity/recomputation rather than satisfaction of an explicit code-operation witness. | Structured dependency/validity state exists; no equivalent operation-intent outcome comparison was identified. |
| Wink | An asynchronous intervention detects agent misbehavior categories and nudges the trajectory back to productive behavior. | Specification drift is represented as a misbehavior and recovery success as resolution after intervention, not as a revision-bound operation witness. | Agent-visible guidance is delivered, but this is course correction rather than an operation-result contract. |
| MultiAgentBench and coding-agent coordination work | Success is end-task quality and coordination milestones/tool outcomes. | Measures coordination and final accuracy, but does not isolate false-positive recovery-operation success versus explicit intent restoration. | Coordination messages/status exist; the audited benchmark does not define the candidate recovery enum. |

## Direct answers

**A. How is recovery success defined?** Mostly as operation completion, absence/resolution of merge conflicts, safe transaction commit, latest-version-valid recomputation, or repaired agent trajectory. SafeMerge is closer to semantic preservation than ordinary Git.

**B. Are operation completion, state change, and intent restoration distinguished?** Git distinguishes lifecycle and content state; verification systems distinguish semantic safety; recent agent transaction runtimes track richer metadata. The exact three-layer distinction is not consistently exposed as one agent-facing operation result.

**C. Is there machine-readable `UNRESOLVED` state?** Git exposes conflicts and unmerged paths; systems expose validation or recovery metadata. The search found no documented agent-facing state whose precise meaning is “the procedure completed without infrastructure error but the explicit authorized operation predicate remains false.” This is a bounded negative finding.

**D. Has an agent study compared false-positive recovery success with intent-aligned outcomes?** No direct comparison was located in the reviewed primary sources. Cordon, REVISE, Wink, and coordination benchmarks are close comparators but evaluate different boundaries. Absence in this audit is not proof of global absence.

## Primary sources

- Git merge: https://git-scm.com/docs/git-merge
- Git rebase: https://git-scm.com/docs/git-rebase
- Git cherry-pick: https://git-scm.com/docs/git-cherry-pick
- Git rerere: https://git-scm.com/docs/git-rerere
- Sousa, Dillig, Lahiri, *Verified Three-Way Program Merge*, OOPSLA 2018: https://www.microsoft.com/en-us/research/publication/verified-three-way-program-merge/ and https://doi.org/10.1145/3276535
- Cordon: https://arxiv.org/abs/2606.17573
- REVISE: https://arxiv.org/abs/2609.00643
- Wink: https://arxiv.org/abs/2602.17037
- MultiAgentBench: https://aclanthology.org/2025.acl-long.421/

## Search limitation

Queries covered the named systems plus semantic/structured merge, agent transactions/recovery, and multi-agent coding coordination. Rapidly evolving 2026 preprints and proprietary agent runtimes may expose additional status models; therefore the result supports a research gap gate, not a priority or ownership claim.

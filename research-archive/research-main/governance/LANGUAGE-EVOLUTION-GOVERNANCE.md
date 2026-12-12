# Language Evolution Governance

> Status: **FROZEN（2026-08-20）** · opens the **Language Maturity Track**.
> This governance extends `RESEARCH-GOVERNANCE.md` (agent/control-plane rule);
> it does not replace it.

## 1. Core principle

> **Agent capability is frozen; language capability may continue to be
> explored. Language features must be driven by real-workload expression
> pain, never by a single agent failure or by CONFIRMATORY-01 outcomes.**

Two tracks are deliberately separated:

```text
Agent / control-plane semantic capability
→ new held-out failure packet required
→ ≥3-task reopen gate (RESEARCH-GOVERNANCE.md §1-§2)

Language expressiveness / static semantics
→ new workload evidence packet required (LANGUAGE-EVIDENCE-01)
→ CONFIRMATORY-01 outcome must not be used to tune features
```

The language question and the agent question are independent:

```text
Language question:
Can Alva express complex systems cleanly and safely?

Agent question:
Given that language, does the compiler-owned interface help agents modify them?
```

The agent question remains **FROZEN** while the language question may proceed.

## 2. Anti-circumvention boundary

**Language support ≠ agent exposure.**

- Track A (language-side capability): semantic specification, AST/AIR,
  checker, codegen, canonical source projection/import, diagnostics,
  compiler regression, workload cleanup — governed by language evidence.
- Track B (agent-side exposure): any new AEP endpoint, construction kind, or
  semantic construction primitive that agents can call — **re-triggers
  `RESEARCH-GOVERNANCE.md` §1** (new held-out failure packet required).

“I didn’t write RFC-0009, I just added a language feature” is **not** a valid
way to add control-plane capability. If the language feature also needs to be
reachable by agents, both gates apply.

## 3. Allowed without a new evidence packet

Only capability-neutral hardening (unchanged from `RESEARCH-GOVERNANCE.md` §3):

```text
registry → agent docs auto-generation
CI / reproducibility
telemetry
extractor schema / null handling
runner fail-closed behavior
artifact provenance
test / harness hygiene
public research package polishing
```

## 4. Evidence-triggered maturity ladder

```text
                ALVA LANGUAGE MATURITY

Stage L0   Spec / compiler / AIR stability
           canonical spec · deterministic diagnostics · regression corpus ·
           language evidence protocol
Stage L1   Common data semantics          ← current position
           record update · minimal collection/query
Stage L2   Rich data modeling
           payload enums · pattern binding · optional data model (WATCHLIST)
Stage L3   Parametric abstraction
           generics only when duplication pressure proves need
Stage L4   Resource / system semantics
           ownership/resources · concurrency · async
Stage L5   Stronger verification
           refinements · richer invariants · protocol/state verification
Stage L6   Language independence
           native backend experiments · partial → deeper self-hosting
```

This is an **evidence-triggered maturity ladder, not a feature roadmap**.
Stages beyond L1 are not implemented without their own workload evidence.

## 5. Re-validation requirement

`record update` and `minimal collection/query` carry strong historical
cross-workload evidence (Workflow ~18 full-record construction sites; Build
~10 sites; hand-written `fold`/`contains`/dependency scans). They are
**L1 candidates, not granted features**: they must be reconfirmed under a new
`LANGUAGE-EVIDENCE-01` workload packet before implementation, and every
implemented feature must quantify workaround reduction (e.g.,
`full-record reconstruction: 28 sites → 4 sites`), not just “tests green”.

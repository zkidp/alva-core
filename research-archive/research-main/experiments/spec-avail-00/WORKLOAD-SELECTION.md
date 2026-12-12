# SPEC-AVAIL-00 — Workload Selection (rules before tasks)

> Selection rules are frozen BEFORE any concrete task is chosen. The six
> concrete workloads are NOT selected in this document.

## Rules (frozen)

```text
R1. Six new independent held-out tasks.
R2. The six tasks span at least three distinct semantic domains.
R3. Each task must have a preservable pre-T0 artifact bundle (e.g., any
    subset of: issue/task brief, README, schema, examples, acceptance tests,
    API signature, existing types, call-site context).
R4. Selection must NOT depend on anticipated specification richness,
    anticipated checker failure, or a desired diagnostic outcome.
R5. Independence definition (frozen): two tasks are independent only if they
    exercise distinct task specifications and base programs and are not
    parameter renamings, literal substitutions, duplicated variants, or
    mutations derived from the same original failing case.
R6. BEHAVIORAL-ABSTRACTION-00 W1-W4 are excluded as confirmatory workloads
    (their specifications were deliberately authored as complete frozen
    domain semantics). They are calibration-only.
R7. Each task's pre-T0 artifact bundle is frozen (commit + hashes) before
    obligation extraction begins.
```

## Selection procedure (frozen)

```text
S1. Candidate pool assembled from pre-existing, non-Alva-authored task
    material; no candidate is created for this packet.
S2. The candidate pool MUST contain 8-10 eligible tasks before selection.
S3. Exactly 6 tasks are selected.
S4. Selection uses ONLY: domain distinctness, pre-T0 bundle preservability,
    determinism of acceptance material (existence only), bounded scope,
    task completeness, temporal provenance availability.
S5. All non-selected candidates and their rule-based reasons are preserved.
S6. Final six identities (domain + task) are recorded here at Phase A
    freeze, with per-R7 bundle hashes.
```

## Selection visibility boundary (frozen)

```text
Before final workload selection, the selector may inspect ONLY a frozen
candidate manifest containing:
- task identity
- semantic domain
- provenance / creation source
- artifact types present
- artifact timestamps sufficient to establish pre-T0 provenance
- approximate artifact size / scope class
- whether deterministic acceptance material exists

The selector must NOT inspect:
- semantic obligation contents
- specification richness
- compiler checkability
- expected bottleneck class
- detailed acceptance semantics
- implementation artifacts
```

```text
Phase A = candidate-manifest inspection only (selected bundles remain sealed)
Phase B = selected bundles unsealed for obligation extraction
```

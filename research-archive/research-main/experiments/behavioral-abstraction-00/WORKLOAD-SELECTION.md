# BEHAVIORAL-ABSTRACTION-00 — Workload Selection

> Selection rules are frozen **before** concrete workloads are chosen.
> Workload specifications and acceptance sets are authored and frozen before
> any implementation in System L.

## Selection rules (frozen)

```text
R1. Four new held-out workloads.
R2. Each workload comes from a distinct semantic domain.
R3. The four workloads collectively cover at least 3 of these 6 semantic
    shapes:
      - ranking / scheduling
      - transformation / normalization
      - reconciliation / merge
      - validation / routing
      - aggregation / deduplication
      - dependency / planning
R4. No Resolver, Policy, Event, or JSON-Schema-derived workload may be used
    as a confirmatory workload (Paper-2 corpus excluded).
R5. Workloads are not selected merely because comparator/predicate pressure
    is expected; selection is domain-first.
R6. Independence definition (frozen): two workloads are independent only if
    they exercise distinct task specifications and base programs and are not
    parameter renamings, literal substitutions, duplicated variants, or
    mutations derived from the same original failing case.
R7. Each workload's specification and acceptance set is frozen (commit +
    hashes) before it is implemented in System L.
```

## Selection procedure (frozen, before any workload is authored)

```text
S1. Candidate pool: at least 6 candidate domains, one per frozen semantic
    shape, are enumerated in WORKLOAD-CANDIDATES.md BEFORE selection.
S2. Candidate entries record domain, real task objective, input/output,
    independent usefulness, and source/rationale. They record NO expected
    behavioral-pressure prediction.
S3. Selection uses a deterministic rule based ONLY on:
      - domain distinctness;
      - semantic-shape coverage (final set covers >= 3 of 6 shapes);
      - executable with deterministic acceptance cases;
      - bounded implementation scope.
    Anticipated comparator/predicate/key/transform pressure is NOT a
    selection criterion.
S4. Preference: unless S3 independently selects otherwise, the final set
    must include at least one workload from `validation/routing` or
    `dependency/planning` so the confirmatory set is not composed solely of
    collection/pipeline shapes.
S5. Rejected candidates and their exclusion reasons are preserved in
    WORKLOAD-CANDIDATES.md.
S6. The four selected identities (domain + shape) are frozen here (with
    per-R7 spec/acceptance-set hashes) before any implementation.
```

The final four-workload selection is recorded in this document at Phase A
freeze; it is not predetermined here.

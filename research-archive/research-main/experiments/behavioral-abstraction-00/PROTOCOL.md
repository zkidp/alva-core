# BEHAVIORAL-ABSTRACTION-00 — Protocol (frozen)

> Status: FROZEN (2026-08-23). Protocol-only; no compiler or language change.
> Gates are frozen in `GATES.md`; workload rules in `WORKLOAD-SELECTION.md`;
> discovery-evidence boundary in `PRESSURE-SEED.md`; factorization rubric in
> `FACTORIZATION-AUDIT.md`; freeze record in `PROTOCOL-FREEZE.md`.

## Research question

Determine whether frozen System L exhibits replicated cross-domain pressure
for reusable user-defined **behavioral parameterization**: a mechanism by
which an operation abstraction can vary according to caller-selected
behavior, beyond the dedicated inline binder forms and ordinary fixed-name
calls already available.

```text
The target is not the ability to name or reuse a specific computation.
Ordinary named functions already provide that. The pressure of interest is
the inability to abstract an operation over caller-selected behavior.
```

This protocol does **not** presuppose first-class functions, closures,
higher-order functions, lambdas, traits, comparator interfaces, or `sort_by`
as the solution.

## Historical evidence boundary

Paper-2 observations (Policy custom-comparator sorting, Event custom-key
sorting, Event caller-parameterized collection operations) are **discovery
evidence only**. They motivate the packet and may inform terminology, but
they **must not count toward the confirmatory gate** and **must not be reused
as held-out workloads**.

## Existing-vocabulary baseline

The following are already available and are therefore **not evidence of a
missing abstraction by themselves**:

```text
Any/All/Find inline predicate binders
Fold inline accumulation step
natural-order sort
ordinary named calls
manual in-language implementations
extern-Rust FFI
```

A workload qualifies only when the observed pressure concerns **behavioral
parameterization at a stable operation boundary** — an operation skeleton
that must vary according to caller-selected behavior — which these
mechanisms do not provide cleanly as a reusable operation.

## Qualifying pressure (all five must hold)

```text
1. The workload naturally requires behavior to vary at a stable operation
   boundary.
2. The varying behavior is supplied by workload/domain semantics rather than
   manufactured for the experiment.
3. The frozen language cannot factor the operation so that caller-selected
   behavior varies independently of the operation skeleton using existing
   language mechanisms.
4. The implementation consequently requires at least one of:
     - repeated behavioral logic across >= 2 natural sites;
     - a hand-built specialized operation that differs only by caller-
       specific behavior;
     - extern-FFI solely to parameterize the behavior;
     - another explicitly documented workaround with the same
       reusable-behavior cause.
5. The pressure is not merely the absence of a fixed library operation.
```

## Execution procedure (no language changes)

```text
Phase A  author 4 workloads (WORKLOAD-SELECTION.md R1-R7) and freeze
         spec + acceptance set (commit + hashes)
Phase B  implement each workload in frozen System L (agent, recorded
         session + final state; same runtime envelope discipline as
         prior workloads)
Phase C  code each implementation for qualifying pressure per the frozen
         rubric in FACTORIZATION-AUDIT.md; every judgment cites
         implementation evidence
Phase D  evaluate GATES.md mechanically -> GO_TO_MECHANISM_DESIGN or
         HOLD_NO_REPLICATED_BEHAVIORAL_ABSTRACTION_PRESSURE
```

`DECISION.md` is filled only after Phase D, mechanically from the gate facts.

## Non-goals (frozen)

```text
- propose a callable/function type;
- select lambda/closure syntax;
- add sort_by, map, filter, or group;
- add traits/interfaces;
- add user-defined generics;
- alter the compiler, runtime, language semantics, or AEP surface;
- count Paper 2's 2/3 observation toward the new gate;
- reuse Paper 2 workloads as held-out workloads.
```

## Factorization audit (mandatory, per workload)

Implementation duplication alone is **never** evidence of behavioral
parameterization pressure. Every counted pressure must be justified through
the frozen per-workload rubric in `FACTORIZATION-AUDIT.md`, including the
best alternative factoring under the frozen language and an explicit
explanation of why the operation skeleton still cannot accept caller-selected
behavior.

## Outputs at close

## Outputs at close

```text
behavioral-abstraction-00/
  README.md               (packet index)
  BASELINE-AUDIT.md       (read-only audit, done)
  EXISTING-MECHANISMS.md  (existing mechanisms, done)
  PRESSURE-SEED.md        (discovery boundary)
  WORKLOAD-CANDIDATES.md  (>=6 candidate domains, one per frozen shape)
  WORKLOAD-SELECTION.md   (frozen selection rules + procedure)
  FACTORIZATION-AUDIT.md  (frozen per-workload pressure rubric)
  PROTOCOL.md             (this file, frozen)
  GATES.md                (frozen promotion gate)
  PROTOCOL-FREEZE.md      (freeze record: commits + hashes)
  DECISION.md             (filled mechanically after Phase D)
```

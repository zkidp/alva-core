# SS2 Repair-Closure Treatment-Fidelity Admission

## Two independent oracles

SS2 uses two distinct artifacts that cannot be substituted for one another.

### Oracle 1 — Mechanical Impact Oracle

This oracle contains only sites mechanically implied by the frozen compiler and
program graph at the treatment-delivery state: callers, signature dependents,
effect-propagation sites, contract-dependent sites, and dependent modules. Each
entry records the graph rule, source entity, target entity/site, and evidence
edge. It contains no completed edit, replacement text, expected final state, or
functional-verifier result.

It is built independently of the repair-closure generator, frozen before model
calibration, hidden from every study arm, and used only to admit or reject the
generated closure.

### Oracle 2 — Task Correctness Oracle

This oracle contains the authoritative task obligations and final-state
predicates used by the verifier. It may describe correctness beyond mechanical
dependency reachability. It is hidden from the closure generator and all model
sessions.

No correctness-oracle field may be copied into, used to construct, or used to
repair the Mechanical Impact Oracle or the treatment payload.

## Generator allowed-input contract

The frozen generator may read only:

- the program/AIR state legally visible to the agent at that moment;
- compiler-owned entity, dependency, type, effect, and contract graphs derived
  from that state;
- the current compiler diagnostic object and public compiler configuration.

It may not read the Author-A hidden task structure, reference solution, wrong
variants, Task Correctness Oracle, Mechanical Impact Oracle, verifier, model
transcript/outcome, gold completion state, arm label, or formal seed. File and
API access is deny-by-default and mechanically logged. The generator binary,
allowed paths, schema, and input hashes must freeze before candidate content.

## Per-task fidelity PASS

Let `M` be the set of in-scope sites in the Mechanical Impact Oracle and `C` the
sites emitted by the closure generator.

```text
recall = |M intersect C| / |M|
precision = |M intersect C| / |C|
false positives = |C - M|
```

Admission requires, for every pilot, formal, and reserve task:

```text
recall = 1.0
precision >= 0.75
false positives <= 2
all emitted sites carry valid compiler evidence
no forbidden generator input was accessed
```

Both precision and the absolute cap apply. Conservative supersets are allowed
only within those bounds. If `M` is empty, the task is outside the SS2
coordination population and is ineligible. Any failure is
`HOLD_SS2_REPAIR_CLOSURE_TREATMENT_FIDELITY`; it cannot be repaired after pilot
or formal outcome access. Aggregate averages cannot rescue a failing task.

# Independent Oracle and Mutation Qualification Specification V2

Status: `DESIGN_ONLY_DRAFT / ZERO CANDIDATE EXECUTIONS`.

## Implementation separation

Every frozen transformation specification feeds two disjoint code paths:

```text
Transformation Spec
├── Construction Builder → P0 and canonical reference evidence
└── Independent Oracle Builder
    ├── structural predicates recomputed from compiler/AIR state
    ├── independently generated behavioral inputs and expected observations
    └── obligation predicates
```

The two builders must be separate executables/modules with separate source
hashes. The oracle builder may read declarative transformation semantics, but
it may not import or call construction-builder implementation code.

The verifier may read frozen oracle predicates and behavioral test vectors. It
must not read the canonical reference tree, compare expected source bytes, or
treat reference equality as correctness. Structural predicates are recomputed
from the candidate's compiler/AIR output, not copied from construction.

SS3's T* is canonical reference evidence only. Correctness is determined by I1,
I2, structural predicates, behavioral predicates and compiler success.

## Zero-model oracle qualification

Before membership and any evaluated-model call, every candidate must pass:

1. canonical reference: all predicates PASS;
2. every targeted wrong variant: intended obligation FAILS while frozen
   non-target controls retain their required values;
3. random malformed states from the committed mutation grammar: FAIL closed;
4. unrelated valid edits from the committed neutral mutation grammar: no false
   failure;
5. structural predicates regenerated from compiler/AIR state for every case;
6. behavioral observations produced by execution over independent inputs,
   never source-byte comparison.

Records bind builder, oracle, verifier, mutation grammar, fixture, compiler,
reference and result hashes. A failure rejects the candidate under the frozen
rule; an auditor cannot repair it. Aggregate performance cannot rescue it.

## Common-mode fault audit

Static dependency inspection must prove no construction-builder module is
reachable from the oracle/verifier runtime. A fault-injection rehearsal must
show that perturbing construction output without changing oracle semantics is
detected. This zero-model gate closes before generator execution authorization.

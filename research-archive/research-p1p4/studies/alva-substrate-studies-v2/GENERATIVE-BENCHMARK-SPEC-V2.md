# Generative Benchmark Specification V2

Status: `DESIGN_ONLY_DRAFT`; generator implementation and task generation are
not authorized.

## Common candidate derivation

```text
frozen program-family template + public-entropy-derived seed index
→ real ALVA program P0
→ hidden transformation manifest T
├── Construction Builder → arm-neutral task + canonical reference T(P0)
└── Independent Oracle Builder → structural/behavioral/obligation predicates
→ independent verifier + targeted wrong variants + mutation suite
→ deterministic qualification
```

Seeds vary entity names, types, constants, layouts, dependency depth, caller
counts, decoys and behavioral inputs. All variation domains and sampling
functions freeze before the secret seed is revealed.

## Shared qualification

A candidate must have real executable source and AIR structure, at least two
coordinated sites where required, deterministic build/check, no network/clock/
secret dependency, a reference passing all oracle layers, and targeted wrong
variants. Text-only obligation mirrors and verifier-by-copied-string are
mechanically rejected. Historical E4/E5/SS1/SS2/SS3 tasks are excluded by exact
identity and normalized structural fingerprints.

Construction and oracle implementations have separate code hashes and a
fail-closed dependency audit. Behavioral verification cannot read or compare
the canonical reference tree. Reference, targeted wrong variants, random
malformed states and unrelated valid edits must pass frozen zero-model mutation
qualification before membership assignment.

## Oversized capacities and deterministic membership

| Study | Strata | Candidates/stratum | Formal | Reserve | Pilot | Retired capacity | Total candidates |
|---|---:|---:|---:|---:|---:|---:|---:|
| SS1-V2 | 8 | 25 | 15 | 3 | 2 | 5 | 200 |
| SS2-V2 | 8 | 22 | 12 | 3 | 2 | 5 | 176 |
| SS3-V2 | 8 | 16 | 9 | 2 | 1 | 4 | 128 |

Within every stratum, order is the committed generator order. After blind
mechanical qualification, the first qualified positions fill formal, then
reserve, then pilot; the remainder is retired. If a quota cannot be filled,
the study stops with a quota HOLD. No new seed or handpicked replacement is
allowed.

## SS1-V2 families

Eight frozen transformation families cover local behavior, bug repair,
cross-function and cross-module coordination, rename, signature, effect/
contract and mixed tasks. Both arms expose identical transactional text
mutation; only verbose versus compact representation differs.

## SS2-V2 families

Effect propagation, signature evolution, cross-module API update, contract
propagation, rename plus dependent change, multi-site state invariant,
caller/callee coordination and mixed coordination. The independent Mechanical
Impact Oracle is derived from the hidden transform's graph motif by an oracle
builder that is disjoint from the live Repair Closure generator.

## SS3-V2 families

Each candidate contains P0, transformations T1/T2, predicates I1/I2 and a
canonical integrated transform T*. Commutative truth requires canonical
T2(T1(P0)) = T1(T2(P0)). Conflict truth requires each transform independently
valid while naive composition differs from T*. Success requires I1, I2,
compiler and behavioral verifier PASS without lost update, accepted stale
write or partial commit.

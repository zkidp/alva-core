# P7 — Fresh Study Concept (design only)

**Record:** `E5_P7_STUDY_CONCEPT_01`

**Research question.** When a semantic signature-migration treatment (`migrate_signature`) is mechanically functional, does its incremental benefit over TEXT increase with structural coordination burden?

**Primary estimand.**

```text
Gamma = (HYBRID − TEXT)_HIGH / (HYBRID − TEXT)_LOW
```

where each difference is the task-level pass-fraction mean over matched variants from the same underlying problem. Gamma = 1 means the HYBRID benefit does not scale with coordination burden; Gamma > 1 supports the burden-scaled benefit hypothesis.

**Design spine.** Each underlying problem yields a LOW and a HIGH coordination variant that preserve, as much as possible, the semantic goal, domain, base code complexity, and verifier semantics, while changing coordination/propagation burden (number of propagation sites, chain depth, cross-function coupling).

**Estimand requirements.**

- LOW/HIGH variants derived from the same problem (matched pairs), not independent task sets.
- TEXT-only difficulty calibration before admission; HYBRID outcomes never inspected during admission.
- Calibration sessions never enter the formal estimand.
- No admission by simple significance testing; an explicit LOW→HIGH burden contrast rule is used (see admission protocol).
- Problems whose interaction is non-identifiable (structural floor/ceiling) are excluded.

**Sessions (planned, depends on power).** Formal estimate per problem: LOW/HIGH × TEXT/HYBRID × 3 replicates. Calibration (TEXT-only) is separate.

**Status.** Design only. No repair of migrate_signature, no model calls, no formal schedule, no admission.

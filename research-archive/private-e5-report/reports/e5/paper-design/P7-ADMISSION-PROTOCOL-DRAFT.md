# P7 — Admission Protocol Draft

**Record:** `E5_P7_ADMISSION_PROTOCOL_DRAFT_01`

## Purpose

Admit matched LOW/HIGH problem pairs into a future formal study of a repaired `migrate_signature` treatment. Admission must be completed **before any HYBRID exposure** and must never use HYBRID outcomes.

## Required pre-admission gates (per candidate problem pair)

1. **Reference solvability:** canonical TEXT reference passes the frozen verifier; fixture fails `alva project check` for the intended reason.
2. **Deterministic replay:** reference and fixture runs are deterministic across 3 isolated copies (identical verifier identity strings).
3. **Verifier concordance:** statement, obligation set, reference, and verifier predicates map one-to-one; targeted wrong variants fail only their target obligation.
4. **Obligation alignment:** LOW and HIGH variants share the same obligation structure; only propagation/coordination burden differs.
5. **Bidirectional canonical treatment-fidelity validation (P4 protocol):** canonical valid invocations accepted with all postconditions; invalid invocations rejected. This gate must pass before any model session for that problem.

## TEXT-only difficulty calibration

- Difficulty is measured in TEXT arm only.
- Calibration sessions never enter the formal estimand and are excluded from the power analysis sample.
- Proposed calibratability rule (explicit, not significance-based):
  - median TEXT PASS on the LOW variant ≥ 0.60;
  - median TEXT PASS on the HIGH variant ≤ LOW − 0.20 (absolute task-score contrast) or a predeclared burden index increase;
  - both variants between 0.10 and 0.95 PASS so the interaction is identifiable.
- HYBRID data are not collected or inspected until the problem pair is admitted.

## Exclusion rules

- Structural floor (TEXT LOW < 0.10 or ceiling > 0.95 under calibration) → excluded.
- Non-identifiable interaction (LOW ≈ HIGH difficulty, or variance too low to separate) → excluded.
- Any fidelity-gate failure → candidate-local exclusion (do not weaken the rule).

## Admission decision

Apply the explicit calibratability rule above to a pre-registered pool. Admission is deterministic on TEXT calibration outputs and fidelity-gate results; no significance test is used to admit or drop problems.

## Status

Draft for the future study; requires separate authorization and preregistration before execution.

# Existing Mechanisms — pre-gate expressibility checks

> Rule: a candidate capability is checked against the existing language before
> any evidence gate applies.

## Candidate: newtype / nominal wrapper

```text
candidate: newtype / nominal wrapper
status:   EXISTING_MECHANISM
evidence:
  empirical (alva v0.14.1-rfc0008 binary, frozen sha256
  23213D914911A5385C55BE3C567CC0BD40BE8FC6E7D9DD2A8D2AAD52AF9A1B9D):
    (type Hours (record (field v (prim i64))))
    (type Rate  (record (field v (prim i64))))
    call f (expects Hours) with (record Rate (v (int 5)))
    -> E_TYPE_001: "argument type mismatch for 'f': type mismatch
                    (Hours vs Rate)"      [expected Hours, actual Rate]
    control: call with (record Hours ...) -> no diagnostics
  representation:
    checker Ty::Named(String) with #[derive(PartialEq)]  (check.rs:41)
    -> record types are nominal (compared by name), not structural
  call-site enforcement:
    E_TYPE_001 at check.rs:724, 739, 751, 2494, 2529
research implication:
  G6b cannot currently justify a new nominal-type capability.
  The friction is modeling/use, not missing language ability.
```

## Candidate: payload variant (typed payload in enums)

```text
candidate: payload variants
status:   NO-GO (frozen under LANGUAGE-EVIDENCE-01)
reopen:   only via a new independent evidence packet that meets the
          RESEARCH-GOVERNANCE reopen gate
          (>=3 independent tasks + same recurring failure shape +
           compiler-known missing information + measurable repeated
           cost/error + current stack cannot expose it)
```

## What this means for SPEC-WEIGHT

Neither candidate is part of any future treatment arm. If SPEC-WEIGHT-00 goes
GO, the only intervention is **restricted static contract discharge**
(compiler semantic feedback through the existing `check_transaction` path),
with both arms sharing the identical runtime behavior and control plane.

# Fixed RQ2 case: a verifier-location mismatch

POST-HOC illustration, fixed by the user: SS2-V2R1-S02-C000, replicate 1. R session LUNA-V2-FORMAL-34ECF3B2743E2B7446CB624A; paired S session LUNA-V2-FORMAL-C7E28DBE180C48D05D24BDE4. See FIXED-CASE-EVIDENCE.json for source-row SHA, history ordinal, exact argument/output SHA and unabridged selected tool records. No reasoning content is used.

The public request requires `compute` to retain two parameters, pure effect, x >= 0, observable x + step, and callers to pass deterministic step 30. Initially `dependent(x)` calls `compute(x)` and `run()` calls `dependent(0)`; the compiler reports E_CALL_003. R additionally sees affected sites `demo.app.run` and `demo.logic.dependent`, transitive-caller evidence and that dependency order. The payload identifies mechanically affected sites, not a proved behavioral repair.

At function-call ordinal 2 R changes app to `dependent(0,30)`; the edit is applied with check FAIL. At ordinal 3 it changes the logic source, including these exact body lines and declaration (surrounding module/export/effect/precondition lines omitted here, retained in JSON):

```lisp
  (fn dependent (params (param x (prim i64)) (param step (prim i64))) (returns (prim i64))
    (pure)
    (body (call compute (ref x) (ref step))))
```

Ordinal 3 and the explicit ordinal-4 check return PASS. The final verifier reports COMPILER, ARITY, DEPENDENT_CONSISTENCY, EFFECT, PRECONDITION, ROOT_CHANGE_PRESERVED and TARGET_ENTITY true, but BEHAVIOR false.

The paired S session instead leaves `dependent(x)` unary and edits its call body to `(body (call compute (ref x) (int 30))))`; its frozen `BEHAVIOR` predicate passes. Both inspect the same initial source hash. The concrete distinction is the location of the literal 30, not executable behavior: invoking the R final `run()` returns 30, exactly as the public task requires.

The formal predicate does not execute a hidden example. It sums nonzero integer literals in selected function bodies, so it misses a value passed from `app.run`. The complete post-hoc executable rescore in `correction-01/RQ2-SEMANTIC-RESCORE.json` reconstructs all 576 R/S final source trees: all 49 frozen R failures and all other R/S sessions satisfy the public executable semantics (R 288/288; S 288/288). This correction invalidates the negative-direction interpretation while leaving the historical positive-gain disposition unchanged.

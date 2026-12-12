# P2-02 Resume 01

This additive package resumes the zero-model S1 capability evaluation after
P2-01 Correction 01. The historical P2-02 HOLD remains correct and unchanged.

The operative program authority is exact source bytes. The runner reuses the
frozen `p2_02_external_ledger` implementation, processes both eight-step chains
without resetting, and writes canonical JSON/Markdown results plus a manifest.
AIR is consulted only after all operative S1 rows have been sealed, in the
separate `SHADOW_AIR_AUDIT_ONLY` result.

Run from the study repository root:

```text
python studies/alva-p2-program-evolution/p2_02_resume_01/run_capability_evaluation.py \
  --binary C:\path\to\the\frozen\alva.exe
python studies/alva-p2-program-evolution/p2_02_resume_01/validators/validate_resume_freeze.py
```

No provider client exists in this package. Model calls executed: **0**.

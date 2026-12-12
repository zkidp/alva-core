# P2-03 Execution Freeze 01

This package freezes execution preparation for a developmental comparison of
S0 Strong Source-First and S1 Source + External Obligation Ledger.

It contains no provider client and cannot start model execution. The build and
validation scripts construct only configuration, tool contracts, public-history
records, host-only evaluator bindings, schedules, and zero-model request-contract
fixtures. Actual request bytes are sealed only after their authoritative future
state exists.

Run from the research repository root:

```text
python studies/alva-p2-program-evolution/p2_03_execution_freeze_01/build_execution_freeze.py \
  --core C:\path\to\alva-core --binary C:\path\to\frozen\alva.exe
python studies/alva-p2-program-evolution/p2_03_execution_freeze_01/validators/validate_execution_freeze.py
```

Model calls executed: **0**.

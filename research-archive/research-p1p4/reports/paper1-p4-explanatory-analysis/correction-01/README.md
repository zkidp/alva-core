# P4 correction 01

This additive package corrects the Paper 1 explanatory analysis after discovery of a mismatch between the formal `BEHAVIOR` label and its implementation.

Run from the repository root:

```text
python reports/paper1-p4-explanatory-analysis/correction-01/rescore.py
```

Outputs bind and audit the frozen evidence without editing it:

- `VERIFIER-INCIDENT.json` and `VERIFIER-INCIDENT.md`
- `RQ2-SEMANTIC-RESCORE.json`
- `RQ1-SEMANTIC-AUDIT.json`
- `RQ3-RECOVERY-AUDIT.json`
- `VALIDATION.json`

All analyses are post-hoc, zero-model, and descriptive. They do not reopen the formal study or authorize a new experiment.

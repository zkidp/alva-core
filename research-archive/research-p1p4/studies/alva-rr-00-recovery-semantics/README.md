# ALVA-RR-00

Zero-model audit and research-side prototype for intent-aligned recovery outcome semantics.

Run from this directory:

```text
python prototype/run_fixture_suite.py
python -m unittest discover -s prototype/tests -v
python validate_rr00.py
```

`FIXTURE-RESULTS.json` and `VALIDATION.json` are deterministic derived outputs. No command invokes a provider or modifies ALVA Core.

# RR-01 Developmental Gates

## Utility signal

All conditions are required:

- A1 `FINAL_JOINT_INTENT_CORRECT` count exceeds A0;
- paired A0-fail/A1-pass rescues ≥ 4;
- net rescue, defined as rescues minus A0-pass/A1-fail harms, ≥ 3;
- rescues span at least two supported operation families;
- at least one rescue is from class A, no-change plus intent-absent;
- A1 introduces no accepted stale write, partial application, lost concurrent public intent, or invalid integration.

If A1 reduces false-positive `SUCCESS` labels without improving final joint correctness, classification is `MECHANISM_ONLY`, not utility success.

## Harm

If A0-pass/A1-fail ≥ 3, or A1 introduces any new safety violation, classification includes `RR01_DEVELOPMENTAL_HARM_SIGNAL`. Positive rescues remain reported but cannot erase the harm result.

These gates are descriptive developmental decision rules, not confirmatory thresholds, power claims, or significance tests.

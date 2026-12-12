# A0/A1 Isolation Contract

Both arms execute the same authorized operation through the same recovery implementation and run the same internal request-derived witness evaluator. They share initial/base/current state, arguments, stale detection, recovery attempt, resulting source bytes, compiler and public tests, model, prompt, budgets, schedule, tools, action authority, and deterministic perturbation.

The witness evaluation occurs in A0 as well as A1 so computation and validation paths remain aligned. A0 records the full internal result in private host evidence but exposes only the current coarse completion result. A1 exposes the intent-aligned result. Private evidence is never copied into later agent input except through the frozen arm-specific response schema.

The only agent-visible treatment difference is:

- A0: coarse `SUCCESS` plus the three revision identifiers;
- A1: one of the five RR outcomes, `state_changed`, witness status, the same revisions, and a bounded non-directive reason code.

A1 provides no mutation, retry, navigation, repair suggestion, remaining-obligation list, patch, hidden evaluator result, or reference-derived fact. Operation identity may already be present in the original public request; the response does not synthesize a new operation.

Supported utility scope is frozen to `RENAME_ENTITY`, `CHANGE_SIGNATURE`, and `SET_EFFECT`. Invalid or non-machine-checkable intent fails closed and is excluded from the RR-01 utility population.

Any mismatch in resulting source bytes, action availability, check/test execution, internal witness evaluation, or perturbation makes the corresponding pair infrastructure-invalid. It is not a task failure and receives no replacement without a separately authorized additive incident process.

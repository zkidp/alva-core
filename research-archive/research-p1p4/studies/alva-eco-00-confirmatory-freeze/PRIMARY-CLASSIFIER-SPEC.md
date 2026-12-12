# Primary classifier specification

Version: `ECO00_MECHANICAL_REQUEST_CLASSIFIER_V1`.

Inputs are the frozen reference mechanical propagation set, baseline tree, and ordered host action records. Hidden behavioral acceptance is never used.

For every provider request, replay dispatched actions in original order and assign flags:

- `mechanical`: an accepted mutation changes the set of missing required signature/caller propagation relations;
- `semantic`: an accepted text mutation changes the frozen semantic-value fingerprint;
- `verification`: check, public test, or finish;
- `recovery`: a stale/conflict response;
- `discovery`: revision, read, search, or bounded diff.

Deterministic request labels use this precedence:

1. `MIXED_REQUEST` when more than one substantive mechanical/semantic/verification/recovery flag occurs;
2. `MECHANICAL_EDIT_REQUEST`;
3. `SEMANTIC_EDIT_REQUEST`;
4. `RECOVERY_REQUEST`;
5. `VERIFICATION_REQUEST`;
6. `DISCOVERY_REQUEST`.

The primary count predicate is independent of the display label: any request with the mechanical flag counts exactly once, including `MIXED_REQUEST`. Rejected edits, undispatched actions, and accepted edits that do not change the mechanical obligation set do not count.

Historical EFF-01 replay is validation only. The classifier is not tuned to enlarge the observed arm difference. ECO-01 reference propagation sets and classifier bytes must be frozen before the first future provider call.

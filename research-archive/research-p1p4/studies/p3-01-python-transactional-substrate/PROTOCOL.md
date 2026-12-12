# P3-01 protocol design

## Conditions

Python source remains authoritative in both conditions.

`S0_STRONG_CONVENTIONAL_PYTHON_SOURCE_WORKFLOW` provides revision-bound read,
search, exact text edit, bounded diff, ordinary check, black-box test, and
finish. It permits normal iterative edits and checks and uses the same completed
response action-drain policy as S1.

`S1_PYTHON_SOURCE_PLUS_TRANSACTIONAL_CHECKED_CHANGE_SUBSTRATE` has the same
Python source, task, model, budget, public information, acceptance, and safety
boundaries. Its mutation lifecycle adds:

1. an exact base source revision;
2. private staging of exact text patches;
3. multiple staged edits before commit;
4. a bounded unified diff with `TOO_BROAD` rather than silent truncation;
5. an immediate ordinary Python check after each accepted staged edit;
6. preservation of an invalid staged state so another exact patch can repair it;
7. stale-base rejection;
8. atomic publication of an immutable source version through one pointer swap;
9. an unchanged commit-time check before publication.

Check failure does not reject or roll back a staged edit. A successful commit
does not itself establish task correctness; the host-owned task and regression
acceptance remains independent. Concurrent perturbations are host-scheduled and
not described differently across arms.

## Outcomes

Primary outcomes are final task correctness, regression correctness, accepted
stale write, partial application, invalid integration, and recovery success.
Each term receives an independent host-side measurement. In particular,
`partial_application` means a storage/source-set publication failure, not the
XOR of task intentions.

Secondary outcomes are generation requests, model tool calls, provider tokens,
repair turns, ordinary and automatic checks, staged edits, and commit attempts.

## Prohibited mechanisms

No Python AIR, semantic navigation, AST mutation, obligation ledger,
RecoveryContext, task hint, ALVA grammar change, reference patch, gold impact
set, or task-derived tool ranking is available. No model-visible data may be
derived from the hidden acceptance contracts.

## Analysis boundary

The first pilot, if separately authorized, is developmental. Task is the paired
unit: S1 minus S0 is reported per held-out task before any aggregate. No
significance or superiority claim is pre-authorized.

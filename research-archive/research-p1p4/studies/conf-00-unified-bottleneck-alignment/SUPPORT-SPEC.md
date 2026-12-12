# Frozen Arm and Support Specification

## Common substrate

`CTRL`, `CONST_SUPPORT`, and `BEHAV_SUPPORT` receive byte-identical task and
initial source inputs and use the same:

- source language, compiler/runtime, model, provider, reasoning setting, and
  response policy;
- request, token, tool-call, wall-time, and workspace limits;
- source reading/search and ordinary text-edit tools;
- mutation authority and revision semantics;
- automatically executed public check and public behavioral-verifier path;
- termination and end-to-end scoring; and
- hidden acceptance and regression execution after termination.

After every accepted text mutation, the host runs public check. If it passes,
the host runs the public executable behavioral verifier. Every arm receives the
same bounded scalar status (`CHECK_PASS/FAIL`, `PUBLIC_VERIFY_PASS/FAIL`) and
normal infrastructure errors. The treatment payload is an additive, one-time
message emitted only at the first eligible state.

## `CTRL`

Receives no additive support payload. It retains the common scalar status and
ordinary coding workflow.

## `CONST_SUPPORT`

Eligibility: the first post-mutation public compiler/check failure for which a
non-empty diagnostic can be derived from the frozen public check surface.

The one-time bounded payload may contain only:

- current source revision identifier;
- compiler/check identity and exit status;
- normalized public diagnostic code/category;
- public source path and bounded location span;
- bounded diagnostic text already emitted by the public check; and
- a truncation marker and payload hash.

It must not contain a suggested edit, repair sequence, semantic map, dependency
navigation, reference content, gold obligation, behavioral predicate result,
hidden test information, or inferred intent.

## `BEHAV_SUPPORT`

Eligibility: the first post-mutation state that passes public check and fails
the public executable behavioral verifier with a non-empty public failure
record.

The one-time bounded payload may contain only:

- current source revision identifier;
- public verifier identity and exit status;
- failing public predicate/test identifiers;
- bounded public input identifier or public input value;
- bounded observed public output;
- expected public relation or value only when already present in the public
  task/verifier contract; and
- a truncation marker and payload hash.

It must not contain hidden acceptance, hidden-test structure, a reference
output unavailable in the public contract, a suggested repair, a reference
patch, gold obligations, semantic navigation, or construction diagnostics
beyond the common scalar check status.

## Bound and timing

Before calibration, freeze equal maximum encoded bytes for the two treatment
payloads and a deterministic normalization/truncation algorithm. Exactly zero
or one treatment payload may be delivered per run. Delivery occurs immediately
after the qualifying host event and before the next provider request. It does
not create an extra request or extra budget.

The host stores the full permitted public evidence for audit, but the agent sees
only the bounded payload. Generation must be deterministic from the current
source revision and allowed public surface. Stale-revision payloads fail closed.

## Prohibited treatment content and capabilities

All arms prohibit:

- hidden acceptance leakage;
- repair hints or reference patches;
- semantic navigation or semantic mutation;
- explicit or transparent transaction treatment;
- obligation ledger or recovery context;
- automatic mutation; and
- access by a support generator to reference, gold, hidden tests, future states,
  calibration/formal outcomes, or schedule seed.

Zero-model qualification must prove common-path equivalence, current-revision
binding, deterministic payloads, deny-by-default generator inputs, byte caps,
and absence of automatic mutation before calibration is authorized.

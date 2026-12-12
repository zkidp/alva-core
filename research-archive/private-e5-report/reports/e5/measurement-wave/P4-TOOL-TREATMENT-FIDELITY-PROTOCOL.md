# P4 — General Mechanical Protocol for Semantic-Tool Treatment Fidelity

**Record:** `E5_P4_TOOL_TREATMENT_FIDELITY_PROTOCOL_01`

**Label:** POST-CONFIRMATORY / EXPLORATORY. This is a protocol synthesis. It repairs nothing and reruns nothing.

## Purpose

Before any model experiment evaluates a semantic-tool treatment, the tool must be validated mechanically on disposable copies of the task fixtures. The protocol separates five concerns that were confounded in parts of E5:

1. **Reference solvability** — the canonical reference solution exists and passes the verifier; the fixture fails for the intended reason.
2. **Obligation alignment** — the obligation set, the verifier predicates, and both references map one-to-one, with targeted wrong variants failing only their target obligation.
3. **Treatment fidelity** — the executor performs the intended semantic operation (definition + propagation + preservation + convergence).
4. **Realized treatment** — during agent execution, the treatment is actually attempted, accepted, and applied (not merely advertised).
5. **Outcome-granularity alignment** — end-to-end binary scoring and obligation-level scoring are both reported, so a near-zero end-to-end difference cannot hide a treatment effect on a covered obligation or vice versa.

## Bidirectional fidelity rule

For every canonical **valid** invocation:

- the invocation must be **accepted**;
- the intended semantic state transition must occur;
- required propagation must occur (all affected sites updated);
- unrelated state must remain unchanged;
- the resulting workspace/reference/verifier semantics must converge (equal semantic AIR hash or verifier PASS on a disposable copy).

For deliberately **invalid** invocations — wrong target/entity, type-incompatible parameter, impossible or out-of-domain transformation — the executor must **reject or fail closed**. A tool that returns success for every invocation fails the protocol.

## Concrete semantic postcondition assertions

### set_effect

Given `module.function` and `effect=io`:

- `(eff io)` is present on the target function after the operation;
- all other functions retain their previous `(eff ...)` annotations (preservation);
- `alva project check` passes on the disposable workspace;
- AIR semantic hash equals the canonical affordance reference hash;
- for mixed-stratum tasks, constructor/state-entry obligations (OBL-002) are **not** silently satisfied by the tool and must be verified separately (coverage boundary).

Invalid cases: nonexistent module/function → reject; `effect != io` → reject.

### rename_entity

Given `module`, `old_name`, `new_name`:

- the old symbol is absent and the new symbol is present at the definition, export list, and every reference/call site;
- no symbol other than the target pair changes;
- `alva project check` passes;
- AIR semantic hash equals the canonical affordance reference hash.

Invalid cases: absent old symbol → reject; new name colliding with an existing symbol → reject (or fail closed).

### migrate_signature

Given `module`, `function`, `param`, `type=i64`, `arg`:

- the function's parameter list gains `(param <param> (prim i64))` regardless of whether the fixture formats parameters inline or multiline;
- every call site of the function gains the `(int <arg>)` argument;
- other functions and their call sites are unchanged;
- `alva project check` passes;
- AIR semantic hash equals the canonical affordance reference hash.

Invalid cases: wrong function → reject; `type != i64` → reject; parameter already present with different type → reject or fail closed.

## Required mechanical evidence per tool family

- Canonical valid invocation log: 100% accepted with all postconditions satisfied on every formal fixture;
- invalid-invocation log: every invalid case rejected with an explicit error;
- determinism: identical results across 3 disposable-copy repetitions;
- realized-treatment check: in agent transcripts, attempts, acceptances, rejections, and silent text fallbacks are counted separately.

## Relation to E5 findings

- rename_entity satisfies the acceptance postconditions in E5 (180 ok / 0 rejected) and shows the cleanest realized-treatment signal.
- set_effect satisfies acceptance postconditions (81 ok / 0 rejected) but has partial obligation coverage on mixed tasks.
- migrate_signature **fails** the acceptance postcondition (60/60 canonical invocations rejected in C0); it must not be run as a model treatment until this protocol passes.

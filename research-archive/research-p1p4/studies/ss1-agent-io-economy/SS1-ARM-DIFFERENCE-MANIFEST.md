# SS1 Arm Difference Manifest

Implementation baseline: `zkidp/alva-core` commit
`df703000f353addf4f680482fec50829f48c34a9` on
`codex/core-substrate-v1`.

## Invariants

Both arms must use exactly the same operation registry and binary, including:

- `alva-core` commit and binary bytes;
- model name, immutable model snapshot where available, reasoning setting,
  sampling controls, system/task prompt content, context limit, and budget;
- ALVA language, compiler, diagnostics, semantic checker, AIR store, stale
  policy, transaction runtime, and commit path;
- qualified semantic mutation operation set and operation semantics;
- task statement, initial repository bytes, verifier, timeout, step cap, and
  termination rules;
- ability to obtain every semantic atom needed to perform the task;
- execution host class and API accounting source.

The common mutation policy is **the identical qualified semantic operation set
in both arms**. Transactional text input is excluded from the primary contrast
because combining two interface families would introduce path-specific
affordances and weaken isolation. A later engineering bridge may exercise text
input but is excluded from SS1 inference.

## Arm V — verbose/decomposed

The exposed workflow is:

```text
resolve → inspect → applicable_operations → describe_operation
→ mutation → diff → check → commit
```

- schema profile: `verbose-v1`, generated from the same operation registry;
- response profile: complete structured result plus a deterministic expanded
  text rendering;
- no compound `prepare_edit` or `stage_and_check` call;
- bounded values are expanded only to the common maximum visible in Arm C;
- discovery calls provide the same semantic atoms that Arm C composes.

`verbose-v1` is a study adapter, not the historical legacy transport. Its
schemas and responses must be mechanically generated from the current registry
so the control does not inherit obsolete operations or semantics.

## Arm C — compact/compound

The preferred workflow is:

```text
prepare_edit → stage_and_check → commit
```

- schema profile: existing `compact-v1`;
- response profile: short text summary plus complete `structuredContent`;
- bounded semantic context;
- stable tool-surface fingerprint and session-level reuse;
- compound calls delegate to the same operation and transaction runtime.

## Permitted differences

| Dimension | Arm V | Arm C | Treatment relevance |
|---|---|---|---|
| discovery | decomposed calls | `prepare_edit` | interaction composition |
| mutation/check | separate calls | `stage_and_check` | interaction composition |
| schema rendering | expanded | compact-v1 | information volume |
| text rendering | expanded duplicate | short summary | repetition |
| operation/backend | same | same | invariant |
| semantic atoms obtainable | same | same | invariant |

## Leakage and equivalence gates

Before calibration, a zero-model arm comparator must establish that both arms
provide the same semantic atoms and must:

1. execute matched scripted traces against the same binary;
2. normalize transport-only fields and compare semantic atom multisets;
3. verify identical mutations, checks, diagnostics, diffs, and committed AIR;
4. fail if Arm C exposes an entity, candidate, repair target, operation, or
   diagnostic fact unavailable through Arm V;
5. fail if Arm V omits a fact used by Arm C;
6. freeze both tool schemas and their hashes.

Any semantic-atom mismatch is `HOLD_SS1_ARM_INFORMATION_NON_EQUIVALENCE`.

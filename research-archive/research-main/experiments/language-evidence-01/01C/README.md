# LANGUAGE-EVIDENCE-01C — Cross-Language Reference Baseline

> Status: **DRAFT v1（2026-08-20）** · pre-registered before implementation ·
> zero LLM agent trials · frozen compiler + frozen 01B specs unchanged.

## Why

01A + 01B establish, inside Alva, that growing workload complexity did not
require growing language complexity. They do not yet contextualize Alva
against mainstream languages. This workload adds a small, strict
cross-language baseline so the paper can ask:

> **What does Alva gain and give up by deliberately keeping a smaller,
> compiler-owned semantic core?**

not

> "Alva beats Rust/Go/TypeScript/Python".

## Scope

Four languages × three frozen 01B workloads = 12 small programs:

| language | role |
|---|---|
| Rust | strong static types, ADT/generics; Alva's codegen target |
| Go | small-core / engineering-simplicity comparison |
| TypeScript | AI-coding-relevant; structural types + discriminated unions |
| Python | dynamic / high-stdlib negative control |

Only the frozen 01B acceptance set is used (Resolver 11, Policy 12,
Event 11 = 34 cases). The JSON Schema validator is NOT re-implemented in
any reference language (Bowtie already demonstrates mature conformance;
conformance is not the question).

## Methodological discipline

- Same algorithmic obligations per workload (see contracts below);
  idiomatic implementation per language.
- Same frozen acceptance cases, same input/output format, deep structural
  equality, byte-identical determinism.
- No algorithm/subjectivity drift: every implementation must pass the same
  34 cases; differences in style are allowed, differences in semantics are
  not.
- Metrics are pre-registered and mechanically collectable from source.
- LOC/tokens are secondary, never primary.

## Harness contract

Each implementation reads its frozen cases JSON, evaluates every case,
deep-compares against `expected`, and prints:

```text
CASE <id> true
```

one line per case (same format as the Alva run logs), exits non-zero if any
case fails. Determinism = 3 consecutive runs byte-identical.

## Primary metrics

1. correctness (34/34) and determinism (3 runs)
2. semantic construct families used
3. variant representation burden (Resolver result)
4. record-update / state-change burden
5. generic abstraction usage
6. library reliance
7. invalid-state / verification surface

## Secondary metric

- LOC / tokens (reported, not used for verdicts)

## Pre-registered expectation

Alva is expected to NOT win every metric (e.g. Rust/TypeScript likely have a
cleaner resolver variant representation; Python likely shorter; stdlib
surfaces likely richer elsewhere). The value is the trade-off profile, not
the win count.

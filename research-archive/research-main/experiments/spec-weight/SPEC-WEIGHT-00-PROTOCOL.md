# SPEC-WEIGHT-00 — Addressability & Contract-Density GO/NO-GO Protocol

> Status: **FROZEN BEFORE AUDIT** (2026-08-22). Phase 3 of SPEC-WEIGHT.
> Protocol hash and repository commit are recorded in
> `SPEC-WEIGHT-00-FREEZE.json` (created at the same commit).
> **Read-only**: no compiler change is made before a GO decision.
> No GO/HOLD threshold in this file may be relaxed or strengthened after
> audit data is observed.

## Purpose

Answer one question with two mandatory outputs:

```text
1. contract addressability of historical G6a/G6d residuals
2. contract density of the benchmark corpus and failure sites
```

Historical G6 classes refer to the residual failure taxonomy frozen in
CONFIRMATORY-01. This protocol does not reinterpret FORMAL-72,
CONFIRMATORY-01, or LANGUAGE-EVIDENCE-01 results; it consumes them as frozen
inputs.

## Data sources

```text
FORMAL-72 agent runs        -> formal-72/sessions (published packet) +
                               workspaces/base programs on the experiment host
CONFIRMATORY-01 agent runs  -> root analysis JSONs (frozen) + host artifacts
language corpus             -> capability-suite / heldout assets (host)
```

Executability note: the published `formal-72/` packet contains metas,
sessions, and logs; base programs/workspaces needed for exact site-level
contract checks are on the experiment host (`~/replay`). The audit therefore
requires host access or a workspace export.

## 5.1 Addressability audit

For every G6a / G6d residual, answer:

```text
1. failure 发生前是否已经存在 contract？
2. contract 是否与失败位置语义相关？
3. 失败实现是否与 contract 直接冲突？
4. 该冲突的 reasoning requirements 是什么（见下）？
5. 检测冲突所需信息是否全部 compiler-owned？
6. 该冲突是否无需 general theorem proving 即可确定判定？
```

Per-case table:

| case | class | existing pre? | existing post? | existing inv? | pre-existing? | relevant? | reasoning_requirements | compiler_known_only | deterministically_decidable_without_general_theorem_proving |
|---|---|---|---|---|---|---|---|---|---|

### Reasoning-requirement taxonomy (audit-level, frozen)

This replaces any pre-audit notion of "inside a checker fragment". The
fragment for a future restricted discharge system is **not** defined here;
it may only be selected after GO from the reasoning class that recurs across
the required independent tasks.

```text
DIRECT_CONTRADICTION     implementation fact directly contradicts a contract clause
PATH_GUARD_CONTRADICTION branch/guard facts contradict a contract clause
SIMPLE_EQ_ORDER          equality / comparison ordering over simple terms
SYMBOLIC_ARITHMETIC      requires arithmetic (+ - *) over symbolic terms
LOOP_INDUCTION           requires reasoning about a loop invariant
EXTERNAL_SEMANTICS       requires semantics outside the compiler-known fragment
```

Each case additionally records:

```text
compiler_known_only: yes/no
    all needed facts come from the existing contract + program/path facts +
    compiler-known types/constants (no hidden verifier / task spec)
deterministically_decidable_without_general_theorem_proving: yes/no
```

**Hard rule**: contracts added or strengthened after the failing run are
`NOT ADDRESSABLE AS HISTORICAL EVIDENCE` and are excluded from every count.
Only contracts present before the failing run count.

## 5.3 Corpus denominators (frozen before any density computation)

Two non-overlapping analysis roles are frozen before the audit reads any
density number:

```text
HISTORICAL_CORPUS
    = base programs of FORMAL-72 (12 tasks, h01-h12)
    + base programs of CONFIRMATORY-01 (16 tasks, t01-t16)
    used ONLY for historical density and addressability.
    Frozen identities/hashes: spec-weight/workspaces/
    (WORKSPACE-MANIFEST.json, RUN-TO-BASE-MAP.json, SHA256SUMS)

AUTHORING_POOL
    = pre-existing assets, created and frozen BEFORE this audit (2026-08-22),
    that are eligible sources for future independently authored held-out
    tasks. HISTORICAL_CORPUS suites are excluded (they are no longer
    held-out once interpreted).
    Frozen identities: spec-weight/workspaces/AUTHORING-POOL-MANIFEST.json
```

Historical density and authoring-pool density are reported **separately**;
no pooled average may hide a ceiling in either.

### Operational definition of "independent task"

Two tasks are independent **only if** they exercise distinct task
specifications and base programs and are not:

```text
- parameter renamings
- literal substitutions
- duplicated variants
- mutations derived from the same original failing case
```

For Gate 4, the 8 target tasks must additionally span distinct semantic
contexts (e.g., different function/call-graph shapes); renaming variables to
produce 8 near-identical tasks is prohibited as pseudo-replication.

## 5.2 Contract density

Mandatory metrics:

```text
overall_contract_function_density   contracted functions / all functions
pre_density
post_density
inv_density
modified_function_contract_density  contracted functions among functions
                                    modified by the agent
G6a_G6d_site_contract_density       residual G6a/G6d sites with relevant
                                    pre-existing contracts / all G6a/G6d sites
contract_clause_density             number of pre/post clauses / 100 functions
```

The last metric distinguishes "100 functions, 10 with one weak contract" from
"10 functions, each with 5 strong contracts".

## GO gates (all must hold)

### Gate 1 — recurrence

```text
>= 3 independent historical tasks
```

exhibit the same recurring shape:

```text
pre-existing declared specification contradicts implementation
but the current checker does not reject it.
```

Otherwise: **HOLD**.

### Gate 2 — compiler-owned information

All information needed to detect the conflict comes from:

```text
existing contract
+ existing program/path facts
+ compiler-known types/constants
```

No dependence on the hidden verifier or the task spec. Otherwise: **HOLD**.

### Gate 3 — pre-existing specification

Every counted case's contract predates the failure. Otherwise: **HOLD**.

### Gate 4 — density / experimental ceiling

It must be possible to construct a held-out target workload **without
artificially adding contracts to the treatment**:

```text
independently author >= 8 target tasks whose base programs already contain
relevant contracts
```

If natural contract density cannot support 8 tasks: **HOLD** — do not force
treatment-only contract prompting.

## Predeclared HOLD paths

```text
IF SPEC-WEIGHT-00 = HOLD because contract-addressable residuals < threshold:

    conclusion:
    residual semantic failures are not sufficiently addressable by existing
    declared contracts.

IF HOLD because contract density is low:

    conclusion:
    the limiting factor is specification availability, not specification
    checking.

    future research question:
    can agents be induced to produce useful specifications?

    compiler modification:
    NONE.
```

These paths are fixed before the audit; a HOLD cannot be converted into a GO
by relaxing a gate.

## Outputs

```text
SPEC-WEIGHT-00/
  PROTOCOL.md              (this file, frozen)
  ADDRESSABILITY.json      per-case table, machine-readable
  CONTRACT-DENSITY.json    all density metrics
  ADDRESSABILITY-REPORT.md prose report
  FREEZE.json              audit inputs + hashes
  DECISION.md              GO / HOLD, with gate-by-gate reasoning
```

## What a GO permits

Only then may `codex/spec-discharge-v1` start, beginning with
`SPEC-WEIGHT-01-FRAGMENT.md`. The fragment is chosen from the **reasoning
requirement class that recurs across >=3 independent tasks** in the frozen
addressability table — never from designer intuition — then **restricted
contract discharge** with the fixed three-valued semantics:

```text
PROVED   -> current path facts imply obligation
REFUTED  -> current path facts imply contradiction
UNKNOWN  -> checker cannot establish either

UNKNOWN MUST NEVER REJECT THE PROGRAM.
```

Implementation order if the fragment supports it: V1A call-site precondition
contradiction → V1B simple postcondition contradiction/discharge → V1C local
invariant obligations → V2 bounded reasoning.

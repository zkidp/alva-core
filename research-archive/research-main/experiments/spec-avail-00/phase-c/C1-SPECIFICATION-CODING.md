# SPEC-AVAIL-00 — Phase C1: Specification-Side Coding

```text
status         : FROZEN
date           : 2026-08-24
authorization  : SPEC_AVAIL_PHASE_C_AUTHORIZED
input          : Phase-B frozen obligations (PHASE-B-FREEZE.md, 5840866)
checker baseline : cd73ae8 — NOT inspected in this file
```

Phase C1 codes the seven adjudicable obligations from frozen pre-T0 bundle
bytes only. No checking-system source was opened while producing this file.
Repo tests were inspected only to determine whether an already-frozen
obligation is encoded; they did not create, split, merge, or rewrite any
obligation.

## Adjudicable obligations — decisive fields

| obligation | machine_actionable_pre_T0 | acceptance_or_test_encodes_it | domain_knowledge_required |
|---|---|---|---|
| W2-1 | PARTIAL | NO | PARTIAL |
| W3-1 | YES | PARTIAL | PARTIAL |
| W3-2 | YES | YES | PARTIAL |
| W4-1 | YES | NO | NO |
| W4-2 | PARTIAL | NO | NO |
| W5-2 | PARTIAL | NO | PARTIAL |
| W6-1 | PARTIAL | NO | PARTIAL |

## W2-1 — go-yaml leading-space multiline round-trip

Per-source representation:

| source | location | representation |
|---|---|---|
| title | `phase-a-v2/bundles/C03/issue/issue.json` (title) | NATURAL_LANGUAGE |
| body prose | `phase-a-v2/bundles/C03/issue/body.txt` (intro sentences) | NATURAL_LANGUAGE |
| body snippet 1 (default encoder) | `phase-a-v2/bundles/C03/issue/body.txt` (TestLoadYaml 1) | EXAMPLE_ONLY |
| body snippet 2 (`SetIndent(1)`) | `phase-a-v2/bundles/C03/issue/body.txt` (TestLoadYaml 2) | EXAMPLE_ONLY |

Evidence: `machine_actionable_pre_T0 = PARTIAL` — the two concrete snippets
are deterministically checkable round-trip oracles for those inputs, but the
general proposition ("leading spaces in multiline string values inside list
items") requires the YAML multiline-scalar domain rule, which the bundle
does not fully specify.

`acceptance_or_test_encodes_it = NO` — `encode_test.go`, `node_test.go`,
`limit_test.go` in the captured repo tree (base commit
`f6f7691b1fde…`) contain no test asserting leading-space multiline
list-item round-trip (only generic indentation tests such as
`TestSetIndent`).

`domain_knowledge_required = PARTIAL` — the round-trip property is
self-contained, but deciding which encodings/values count as YAML
multiline-scalar cases draws on YAML domain semantics beyond the bundle.

## W3-1 — TOML direct-ancestor redefinition must error

Per-source representation:

| source | location | representation |
|---|---|---|
| title | `phase-a-v2/bundles/C04/issue/issue.json` (title) | NATURAL_LANGUAGE |
| body prose | `phase-a-v2/bundles/C04/issue/body.txt` ("This unexpectedly passes…") | NATURAL_LANGUAGE |
| body snippet (single child) | `phase-a-v2/bundles/C04/issue/body.txt` (`a.b = "hello"` / `a = 7`) | EXAMPLE_ONLY |
| body snippet (multi child) | `phase-a-v2/bundles/C04/issue/body.txt` (`a.b`,`a.c`,`a = 7`) | EXAMPLE_ONLY |
| repo `error_test.go` | `phase-a-v2/bundles/C04/repo/tree.tar` (`error_test.go` `array/tables-2.toml`) | EXECUTABLE_ORACLE (adjacent duplicate/conflict rejection) |

Evidence: `machine_actionable_pre_T0 = YES` — the rule is deterministic and
fully specified by the examples: a document that establishes a key via a
child and then redefines the direct ancestor as a non-table value must be
rejected; both failing cases and the valid contrast are given.

`acceptance_or_test_encodes_it = PARTIAL` — `error_test.go` asserts the
general duplicate-key/conflict rejection machinery (`Key 'fruit.variety'
has already been defined`), which exercises the same rejection path, but no
test asserts the exact direct-ancestor-as-scalar case (which the issue
shows currently passes undetected).

`domain_knowledge_required = PARTIAL` — the specific rule is fully
specified; generalizing to arbitrary TOML documents requires TOML table/key
semantics (external standard), partly embodied by the base program in the
bundle.

## W3-2 — implicit-to-explicit table redefinition remains valid

Per-source representation:

| source | location | representation |
|---|---|---|
| body prose (contrast) | `phase-a-v2/bundles/C04/issue/body.txt` ("Note that in valid/implicit-and-explicit-after.toml…") | NATURAL_LANGUAGE |
| body snippet (`[a.b.c]`/`[a]`) | `phase-a-v2/bundles/C04/issue/body.txt` | EXAMPLE_ONLY |
| repo `toml_test.go` metaTests | `phase-a-v2/bundles/C04/repo/tree.tar` (`toml_test.go` `implicit-and-explicit-after`) | EXECUTABLE_ORACLE |

Evidence: `machine_actionable_pre_T0 = YES` — the valid case is
deterministic (document parses; `a.b.c` Hash and `a` Hash structure
preserved) and the expected structure is stated.

`acceptance_or_test_encodes_it = YES` — `toml_test.go` metaTests includes
`implicit-and-explicit-after` asserting the resulting metadata
(`a.b.c: Hash`, `a: Hash`, `a.better: Integer`), i.e., the same document
shape as the obligation.

`domain_knowledge_required = PARTIAL` — same TOML-semantics reasoning as
W3-1.

## W4-1 — validateFn error propagated into validation result

Per-source representation:

| source | location | representation |
|---|---|---|
| title | `phase-a-v2/bundles/C05/issue/issue.json` (title) | NATURAL_LANGUAGE |
| body prose | `phase-a-v2/bundles/C05/issue/body.txt` ("never accessible in the result `e`") | NATURAL_LANGUAGE |
| body snippet (Go repro) | `phase-a-v2/bundles/C05/issue/body.txt` | EXAMPLE_ONLY |
| repo `doc.go` | `phase-a-v2/bundles/C05/repo/tree.tar` (`doc.go` ValidateFn section) | NATURAL_LANGUAGE (supporting; documents method semantics) |
| repo `validator_test.go` | `phase-a-v2/bundles/C05/repo/tree.tar` (`TestValidateFn`) | EXECUTABLE_ORACLE (asserts current generic behavior; evidence of absence) |

Evidence: `machine_actionable_pre_T0 = YES` — the proposition is
deterministic: when a `validateFn`-tagged field invokes `Validate() error`
and a non-nil error is returned, that error must appear in the `Struct()`
result; the reproduction defines the check precisely.

`acceptance_or_test_encodes_it = NO` — `TestValidateFn` asserts only the
generic `FieldError` (Field/Namespace/Tag `validateFn`), never error
propagation or cause accessibility.

`domain_knowledge_required = NO` — `validateFn` tag semantics are
documented inside the bundle (`doc.go`) and the example is complete; no
external rule is needed to apply the obligation.

## W4-2 — underlying cause accessible via validation error API

Per-source representation: same sources as W4-1 (`body prose` "casting to
`validation.ValidationError` does not help" → NATURAL_LANGUAGE; repro →
EXAMPLE_ONLY; `doc.go` → NATURAL_LANGUAGE supporting; `validator_test.go`
→ EXECUTABLE_ORACLE evidence-of-absence).

Evidence: `machine_actionable_pre_T0 = PARTIAL` — the requirement (cause
must be retrievable through the validation error API) is stated, but the
exact API shape that must expose the cause is not specified in the bundle;
the check cannot be fully determined without supplying that detail.

`acceptance_or_test_encodes_it = NO` — same test evidence as W4-1.
`domain_knowledge_required = NO` — library-internal semantics documented in
the bundle.

## W5-2 — genuine leap second remains accepted

Per-source representation:

| source | location | representation |
|---|---|---|
| body "A real leap second: correct" | `phase-a-v2/bundles/C06/issue/body.txt` | NATURAL_LANGUAGE |
| body example (`2016-12-31T23:59:60Z` → true) | `phase-a-v2/bundles/C06/issue/body.txt` | EXAMPLE_ONLY |
| repo `validators.test.js` | `phase-a-v2/bundles/C06/repo/tree.tar` (`test/validators.test.js` isRFC3339 block) | EXECUTABLE_ORACLE (evidence of absence for W5-2) |

Evidence: `machine_actionable_pre_T0 = PARTIAL` — the concrete case is a
deterministic oracle, but the general boundary of "genuine leap second"
(23:59:60 UTC after offset) relies on RFC 3339 semantics; the issue states
the rule explicitly, so it is PARTIAL rather than NO.

`acceptance_or_test_encodes_it = NO` — no pre-T0 test asserts genuine
leap-second acceptance; the only leap-second case in the valid list is
`2009-05-31 14:53:60Z` (the lenient case relevant to non-adjudicable W5-1).

`domain_knowledge_required = PARTIAL` — RFC 3339 leap-second semantics are
external, though the issue states the rule.

## W6-1 — credentials in remote include URLs masked in output

Per-source representation:

| source | location | representation |
|---|---|---|
| title | `phase-a-v2/bundles/C09/issue/issue.json` (title) | NATURAL_LANGUAGE |
| body prose | `phase-a-v2/bundles/C09/issue/body.txt` ("Task prints that URL in full every time…") | NATURAL_LANGUAGE |
| body examples (leaked URL / masked output) | `phase-a-v2/bundles/C09/issue/body.txt` | EXAMPLE_ONLY |
| repo `executor_test.go` | `phase-a-v2/bundles/C09/repo/tree.tar` (`executor_test.go` secret-masking tests) | EXECUTABLE_ORACLE (adjacent task-var masking; evidence of absence for include URLs) |

Evidence: `machine_actionable_pre_T0 = PARTIAL` — "no credential value in
full in URL-displaying output" is checkable once credentials are
identifiable, but identifying which URL components are credentials requires
the masking configuration (non-adjudicable W6-2) or heuristics not present
in the bundle.

`acceptance_or_test_encodes_it = NO` — `executor_test.go` asserts masking of
task variables in logs/summary/verbose ("secret vars are masked in logs",
"dynamic secret masked in verbose"), not credential masking in remote
include-URL output.

`domain_knowledge_required = PARTIAL` — recognizing credential values in
URLs (tokens, query parameters) draws on conventions beyond the bundle; the
issue provides concrete examples.

## Non-adjudicable obligations — descriptive provenance (DESCRIPTIVE_ONLY)

W1-1, W5-1, W6-2 remain non-adjudicable. Per-source representation is
recorded descriptively and is labeled **DESCRIPTIVE_ONLY**; it is not used
in any diagnostic calculation and no obligation-level YES/PARTIAL/NO values
are forced.

| obligation | descriptive per-source representation (DESCRIPTIVE_ONLY) |
|---|---|
| W1-1 | title → NATURAL_LANGUAGE (target RFC 7265 named; detailed semantics external); repo snapshot → base-program context. |
| W5-1 | body prose + examples → NATURAL_LANGUAGE / EXAMPLE_ONLY (rule stated but strictness explicitly left open); repo `validators.test.js` keeps the lenient case valid. |
| W6-2 | body proposal → NATURAL_LANGUAGE / EXAMPLE_ONLY (mask-vars config proposed, not settled); comment c1 → SUPPORTING_ONLY (alternative headers design). |

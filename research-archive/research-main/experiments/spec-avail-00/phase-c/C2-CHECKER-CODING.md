# SPEC-AVAIL-00 — Phase C2: Checking-System-Side Coding

```text
status          : FROZEN
date            : 2026-08-24
authorization   : SPEC_AVAIL_PHASE_C_AUTHORIZED
checking baseline: cd73ae8 (alva-core, confirmed HEAD cd73ae8c653953289ee758ce24e4821f1b4c5108)
input           : Phase-C1 frozen specification coding (C1-SPECIFICATION-CODING.md, bf6181f)
```

Phase C2 codes the seven adjudicable obligations against the frozen
checking-system baseline `cd73ae8`. No later alva-core commit is used. Only
capability presence is assessed; no error-exclusion efficacy is tested, no
mutation corpus is created, and the checker/compiler is not modified.

## Baseline evidence (cd73ae8)

Concrete evidence cited below:

```text
checker relations  : check.rs — module_name, caps, types, fns, externs,
                     exports, tests, benches; Ty = Unknown | Prim | Named |
                     Vec | Map | Result (static language-level checks only)
builtin catalog    : capability.rs BUILTINS — len, get, append, lookup,
                     contains, any, all, find, remove, keys, split, concat,
                     to-string, parse-int, to-bytes, is-ok, join,
                     strip-prefix, before, ends-with, sort, url-decode,
                     to-hex, ct-eq, unwrap, err-value, slice, set, not,
                     + - * / mod == != < <= > >= and or
                     (OPERATORS mirror the binary ops)
AIR tags           : air.rs Expr lowering — literal, ref, call, bin, not,
                     if, let, block, veclit, len, get, append, as, ...
extern interface   : check_with_external(external_fns, external_types) —
                     declared externs only; nothing in any captured bundle
                     declares these obligations' semantics via it
domain-term scan   : zero hits across all *.rs for
                     yaml|toml|rfc3339|leap|credential|mask|redact|roundtrip|
                     duplicate-key|validatefn|validator.js|gitlab
```

## Adjudicable obligations — decisive fields

| obligation | checking_system_visible_pre_T0 | current_checker_relation_support |
|---|---|---|
| W2-1 | NO | NO |
| W3-1 | NO | NO |
| W3-2 | NO | NO |
| W4-1 | NO | NO |
| W4-2 | NO | NO |
| W5-2 | NO | NO |
| W6-1 | NO | NO |

## Per-obligation evidence

### W2-1 — go-yaml leading-space multiline round-trip

`checking_system_visible_pre_T0 = NO`: the obligation's semantic content
(Go `yaml.Marshal`/`Unmarshal` round-trip behavior for multiline scalars)
is not present in any Alva module or extern declaration in the bundle, and
`cd73ae8` has no ingestion path for the Go/YAML task bundle.

`current_checker_relation_support = NO`: the builtin catalog and AIR tags
contain no YAML marshal/unmarshal, no serialization round-trip, and no
scalar-layout relation; the domain-term scan has zero YAML hits.

### W3-1 — TOML direct-ancestor redefinition must error

`checking_system_visible_pre_T0 = NO`: the TOML document semantics (dotted
keys, table establishment, redefinition) are not present in any Alva module
or extern declaration; no ingestion path exists for the TOML task bundle.

`current_checker_relation_support = NO`: `cd73ae8` has no TOML parser and no
document key/table-conflict relation (check.rs relations are Alva
language-level only; capability.rs has no toml operations).

### W3-2 — TOML implicit-to-explicit redefinition remains valid

Same baseline evidence as W3-1: `checking_system_visible_pre_T0 = NO`,
`current_checker_relation_support = NO` (no TOML table/header relation in
`cd73ae8`).

### W4-1 — validateFn error propagated into validation result

`checking_system_visible_pre_T0 = NO`: the go-playground/validator behavior
and the issue's expectation are not present in any Alva module or extern
declaration; no ingestion path exists for the Go task bundle.

`current_checker_relation_support = NO`: `cd73ae8` has no validation/error-
propagation relation for a Go validation API. The generic `Result`,
`is-ok`, `err-value`, and `unwrap` primitives operate on Alva-internal
values and do not express the frozen obligation about the validator
library's `Struct()` result; per the frozen discipline, relation support is
not inferred from what a future interface could plausibly provide.

### W4-2 — underlying cause accessible via validation error API

Same baseline evidence as W4-1: `checking_system_visible_pre_T0 = NO`,
`current_checker_relation_support = NO` (no relation exposes an underlying
cause through a validation error API in `cd73ae8`).

### W5-2 — genuine leap second remains accepted

`checking_system_visible_pre_T0 = NO`: RFC 3339 / leap-second semantics are
not present in any Alva module or extern declaration; no ingestion path
exists for the validator.js task bundle.

`current_checker_relation_support = NO`: `cd73ae8` has no RFC 3339 /
date-time validation relation (`parse-int` and string primitives do not
express leap-second validity; the domain-term scan has zero rfc3339/leap
hits).

### W6-1 — credentials in remote include URLs masked in output

`checking_system_visible_pre_T0 = NO`: go-task's remote-include URL display
and credential masking semantics are not present in any Alva module or
extern declaration; no ingestion path exists for the task bundle.

`current_checker_relation_support = NO`: `cd73ae8` has no URL-credential or
output-masking relation. `url-decode` is a percent-decoding string utility,
not a credential-masking relation; the domain-term scan has zero
credential/mask/redact hits.

## Non-adjudicable obligations

W1-1, W5-1, W6-2 are non-adjudicable and receive no Phase-C decisive fields.

## Notes

No PARTIAL was assigned on either field: for every obligation, the complete
machine-actionable semantic content is external to the checking system
(visibility NO), and no baseline relation partially expresses any of the
seven domain obligations (relation support NO). The closest primitives
(`is-ok`/`err-value`/`unwrap`/`url-decode`) were examined and rejected
because they operate on Alva-internal values/strings rather than the
external domain semantics named by the obligations.

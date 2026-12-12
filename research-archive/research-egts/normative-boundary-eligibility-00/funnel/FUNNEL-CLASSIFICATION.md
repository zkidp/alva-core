# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification (A/B/C/D)

```text
status  : FUNNEL_CLASSIFICATION_READY_FOR_REVIEW
date    : 2026-08-24
branch  : codex/normative-boundary-eligibility-00
method  : frozen PROTOCOL.md (b97f799; SHA 07839132...) funnel total
          function; VALID_SEMANTIC_OBLIGATION rules byte-pinned to
          replication Phase-B erratum (2b1e800; SHA 820204E2...)
inputs  : phase-a bundles (C01..C24), hash-gated for all 18 selected
```

## Per-workload classes

| W | candidate | source | domain | class |
|---|---|---|---|---|
| W1 | C01 | tidwall/pretty#22 | serialization/parsing | A |
| W2 | C02 | mailru/easyjson#296 | serialization/parsing | B |
| W3 | C04 | xeipuuv/gojsonschema#292 | validation | A |
| W4 | C05 | santhosh-tekuri/jsonschema#261 | validation | B |
| W5 | C07 | caddyserver/certmagic#365 | security/privacy | B |
| W6 | C08 | golang/oauth2#805 | security/privacy | A |
| W7 | C09 | araddon/dateparse#166 | date-time | A |
| W8 | C10 | adhocore/gronx#67 | date-time | B |
| W9 | C11 | Workiva/go-datastructures#235 | data-structure/algorithm | A |
| W10 | C12 | smallnest/queue#3 | data-structure/algorithm | B |
| W11 | C13 | goreleaser/goreleaser#6754 | build/tooling | A |
| W12 | C14 | google/wire#242 | build/tooling | B |
| W13 | C16 | alexflint/go-arg#297 | configuration | B |
| W14 | C17 | kelseyhightower/envconfig#223 | configuration | B |
| W15 | C19 | valyala/fasthttp#2198 | API/error semantics | B |
| W16 | C20 | go-kit/kit#1296 | API/error semantics | B |
| W17 | C22 | uber-go/zap#1468 | other | C |
| W18 | C23 | golang/groupcache#61 | other | B |

```text
18 workloads ; 18 distinct repositories ; 9 domains ; exactly 2/domain
```

## Aggregate descriptive counts (sample-relative)

```text
A = NO_VALID_SEMANTIC_OBLIGATION                 = 6/18
B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED    = 11/18
C = BOUNDARY_BLOCKED_QUALIFYING                  = 1/18
D = UNRESOLVED                                   = 0/18

total: 6 + 11 + 1 + 0 = 18
```

## Per-domain descriptive counts

| domain | A | B | C | D |
|---|---|---|---|---|
| serialization/parsing | 1/2 (W1) | 1/2 (W2) | 0/2 | 0/2 |
| validation | 1/2 (W3) | 1/2 (W4) | 0/2 | 0/2 |
| security/privacy | 1/2 (W6) | 1/2 (W5) | 0/2 | 0/2 |
| date-time | 1/2 (W7) | 1/2 (W8) | 0/2 | 0/2 |
| data-structure/algorithm | 1/2 (W9) | 1/2 (W10) | 0/2 | 0/2 |
| build/tooling | 1/2 (W11) | 1/2 (W12) | 0/2 | 0/2 |
| configuration | 0/2 | 2/2 (W13, W14) | 0/2 | 0/2 |
| API/error semantics | 0/2 | 2/2 (W15, W16) | 0/2 | 0/2 |
| other | 0/2 | 1/2 (W18) | 1/2 (W17) | 0/2 |

## Claim boundary (frozen)

```text
Descriptive counts only:
  A/18, B/18, C/18, D/18
  per-domain 0/2 / 1/2 / 2/2 counts

NO population-prevalence claim.
NO rare/common/dominant adjudication (no in-packet threshold exists).
NO boundary-mechanism (surfacing vs partial-specification) analysis.
NO capability authorization.
Terminal derivation (ELIGIBILITY_CROSS_SECTION_MEASURED) NOT performed —
this record is for protocol-owner review before closure.
```

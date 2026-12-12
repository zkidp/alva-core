# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Search-Universe Manifest

```text
status      : FROZEN (before boundary classification)
freeze_date : 2026-08-24
```

The "complete frozen search universe" for this packet is EXACTLY the
artifact set listed below, per workload. External normative artifacts are
admissible only when explicitly referenced/delegated by a frozen pre-T0
project artifact; none was discovered, so no external capture was required.

## W2 — alecthomas/participle#192 (obligations W2-1, W2-2)

```text
frozen base commit : 4b8df9628d3e6e8a923e8b93d62c0bb3dbce7fb5
snapshot identity  : tree.tar SHA-256
                     623A4D5B1CF0BC4422E9A780E79EA39AAEB948557809034D96D152DEF01E3A76
                     (HELDOUT-01 bundle C02; captured 2026-08-23T16:34:59Z)
```

| artifact path (in snapshot) | category |
|---|---|
| `README.md` | documentation (incl. `## Streaming` section) |
| `TUTORIAL.md` | documentation / design |
| `CHANGES.md` | documentation (changelog) |
| `doc.go` | API documentation (package doc) |
| `lexer/doc.go` | API documentation |
| `parser.go`, `lexer/*.go`, other `*.go` (72 files) | API/type declarations + doc comments (grammar schema semantics) |
| `_examples/**` | design examples (grammar/type usage) |

External normative references discovered: none delegated as normative.
(README links to pkg.go.dev API docs, EBNF "form used by Go", Thrift/GraphQL
examples — illustrative references, not normative delegations for the
partial-parsing boundary.)

External capture status: NONE REQUIRED.

## W3 — go-ozzo/ozzo-validation#174 (obligation W3-1)

```text
frozen base commit : 1edbac283e755c54032be5d9808afb5cf706b9d2
snapshot identity  : tree.tar SHA-256
                     FD30EB0902E00305C1D46D64F427C16EF73E7DA13BBE4BE7384617F467B9675B
                     (HELDOUT-01 bundle C03; captured 2026-08-23T16:35:00Z)
```

| artifact path (in snapshot) | category |
|---|---|
| `README.md` | documentation (incl. `### Types Implementing sql.Valuer`) |
| `UPGRADE.md` | documentation (migration/design) |
| `util.go` | API doc comment + implementation (`Indirect`); type declarations |
| other `*.go` (39 files) | API/type declarations + doc comments |
| `example_test.go` | executable example (witness; NOT normative unless designated) |

External normative references discovered: none delegated as normative.
(README links to govalidator and go-rest-api — illustrative library links.)

External capture status: NONE REQUIRED.

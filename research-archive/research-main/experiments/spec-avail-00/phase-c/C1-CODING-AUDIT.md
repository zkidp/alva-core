# SPEC-AVAIL-00 — Phase C1 Coding Audit

```text
audit date : 2026-08-24
status     : C1_FROZEN (committed before cd73ae8 was opened)
```

## Boundary audit

| check | result |
|---|---|
| coded the seven adjudicable obligations only (W2-1, W3-1, W3-2, W4-1, W4-2, W5-2, W6-1) | PASS |
| non-adjudicable W1-1/W5-1/W6-2 kept separate, DESCRIPTIVE_ONLY, no decisive fields forced | PASS |
| no obligation created/split/merged/rewritten from repo tests | PASS |
| repo tests inspected only to determine encoding of already-frozen obligations | PASS |
| no live GitHub / web / external standards lookup | PASS |
| checking baseline cd73ae8 not inspected in C1 | PASS |
| per-source representation not collapsed | PASS (per-obligation source tables) |
| PARTIAL never rounded | PASS |
| every YES/PARTIAL/NO cites exact frozen artifact/member evidence | PASS |
| no bottleneck class / workload diagnosis / packet outcome computed | PASS |

## Evidence-location index

All evidence citations reference frozen local bytes:

```text
phase-a-v2/bundles/C03,C04,C05,C06,C09/{issue/issue.json, issue/body.txt, issue/comments.json}
phase-a-v2/bundles/C03,C04,C05,C06,C09/repo/tree.tar (extracted for inspection:
  go-yaml encode_test.go/node_test.go/limit_test.go
  BurntSushi/toml error_test.go, toml_test.go (metaTests implicit-and-explicit-after), parse.go
  go-playground/validator doc.go, validator_test.go TestValidateFn, benchmarks_test.go
  validator.js test/validators.test.js (isRFC3339 block)
  go-task executor_test.go (secret-masking tests), include.go, remote-taskfiles.md
```

## Consistency with frozen definitions

`machine_actionable_pre_T0` used the frozen definition (deterministically
consumable as checking predicate/relation/oracle without a human supplying a
missing domain rule). `acceptance_or_test_encodes_it` used the frozen
definition (asserted by a frozen pre-T0 test/acceptance artifact).
`domain_knowledge_required` used the frozen definition (needs semantics
outside the task bundle). No definition was modified.

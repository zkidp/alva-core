# SPEC-AVAIL-00 — Phase B Extraction Audit

```text
audit date : 2026-08-24
status     : EXTRACTION_COMPLETE (denominator freeze follows)
```

## Obligation counts per workload

| workload | candidate | obligations | SOURCE_CONSISTENT | SOURCE_CONFLICT | SOURCE_AMBIGUOUS |
|---|---|---|---|---|---|
| W1 | C01 golang-ical#26 | 1 | 0 | 0 | 1 |
| W2 | C03 go-yaml#1071 | 1 | 1 | 0 | 0 |
| W3 | C04 toml#451 | 2 | 2 | 0 | 0 |
| W4 | C05 validator#1575 | 2 | 2 | 0 | 0 |
| W5 | C06 validatorjs#2863 | 2 | 1 | 0 | 1 |
| W6 | C09 go-task#2972 | 2 | 1 | 0 | 1 |
| **total** | | **10** | **7** | **0** | **3** |

## Boundary-compliance audit

| check | result |
|---|---|
| extraction used only frozen local bundle bytes (W1-W6) | PASS |
| no live GitHub / web / later-commit / replacement artifact used | PASS |
| hash gate passed before any semantic inspection (per-workload) | PASS (6/6) |
| obligations extracted from authoritative task semantics only | PASS (title/body; comments marked supporting or non-normative) |
| no obligation added because compiler could check it | PASS (no checking-system reasoning performed) |
| no obligation added from implementation suggestion | PASS (repo snapshot used only as SUPPORTING_ONLY) |
| atomicity applied (one independently violable proposition = one obligation) | PASS (W4-1/W4-2, W5-1/W5-2, W6-1/W6-2 split; W2 snippets deduped) |
| dedup applied (equivalent propositions = one obligation, multiple sources) | PASS (W2-1 two snippets; W3-1 two reproductions) |
| supporting never overrides authoritative | PASS |
| SOURCE_CONFLICT / SOURCE_AMBIGUOUS preserved, no preferred interpretation | PASS (W1-1, W5-1, W6-2 reported; no silent repair) |
| source-by-source disposition completeness table per workload | PASS (W1-W6 files) |
| no authoritative source omitted | PASS (title, body, every comment, repo snapshot all have dispositions) |
| Phase-B-only fields only; no Phase-C coding | PASS (no actionability/visibility/representation/bottleneck fields recorded) |
| checking baseline cd73ae8 not inspected | PASS |

## Non-selected provenance

C02, C07, C08, C10, C11 remain sealed provenance artifacts; their semantic
contents were not used in Phase B. C02/C08/C10/C11 are non-selected
eligible; C07 is the pre-pool screen-out.

## Workload-level diagnoses

None. Per the extraction lock and Phase-B boundary, no bottleneck class,
workload diagnosis, or packet outcome is computed here. The frozen
denominators are intentionally "boring": six sets of obligations and
provenance with no direction about which gate will dominate.

# SPEC-AVAIL-00 — Phase A Selection Audit

## Counts

```text
candidate source entries       : 12
eligible bounded candidate pool: 10
selected                       : 6
non-selected eligible          : 4
screened out before pool       : 2
selected distinct domains      : 6
```

Selected IDs: `C01, C03, C04, C06, C08, C10`  
Non-selected eligible IDs: `C02, C05, C07, C09`

## Frozen-boundary audit

| check | result | evidence used |
|---|---|---|
| candidate pool is 8–10 eligible tasks | PASS | 10 eligible after bounded title screen |
| exactly 6 selected | PASS | W1–W6 selection table |
| >=3 semantic domains | PASS | 6 title-derived domains |
| pre-T0 provenance available | PASS | issue creation time + repository commit strictly preceding it for every candidate |
| deterministic acceptance material existence checked without contents | PASS | filename-only repository-tree inventory |
| selected bundle preservability | PASS | immutable base-commit pins + captured task identities |
| semantic contents used for selection | **NO** | title/metadata-only procedure |
| specification richness considered | **NO** | no such field exists in manifest |
| checker capability/checkability considered | **NO** | Phase-C fields absent |
| expected bottleneck/diagnostic outcome considered | **NO** | no prediction fields |
| implementation artifact contents inspected | **NO** | repository content not used for selection; only tree/file-name metadata and commit identity |
| detailed acceptance semantics inspected | **NO** | only existence detected |
| obligation extraction begun | **NO** | Phase B not started |
| diagnostic gates evaluated | **NO** | Phase D not started |

## Input provenance

```text
protocol_commit          = b494d24
protocol_freeze_commit   = 372e779a60cab7bdbcc9ad1f208fc1ef34425b28
checking_system_baseline = cd73ae8
build_candidate_pool.py  = 99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3
```

The supplied candidate collector explicitly documents a selection-visible metadata-only boundary and does not consume issue-body semantics for candidate selection. The current Phase-A record additionally overrides its old repository-static domain labels with **title-derived labels**, as requested for this run; no semantic-body evidence is introduced by that relabeling.

## Negative-evidence preservation

The four eligible but non-selected candidates remain in `CANDIDATE-MANIFEST.md` with their title-derived domains and neutral S4 reasons. The two pre-pool screen-outs are also preserved with their screening reasons. No candidate is removed because its specification appears rich/poor or because a checker is expected to pass/fail it.

# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — TREE-INVENTORY-BACKEND-EQUIVALENCE-AUDIT

```text
authorization : DATASET_B_ACQUISITION_BACKEND_EQUIVALENCE_AND_RESUME_FIX_AUTHORIZED
date          : 2026-08-25
gate result   : PASS
records replayed: 31 (S001-S031 completed set)
backend coverage: ['RECURSIVE_TREE']
observable function unchanged:
  F(repo, base_sha) -> sorted blob-path inventory -> ACCEPT_RE ->
  lexicographically first match
repo/base SHA inputs : frozen (unchanged)
ACCEPT_RE bytes      : frozen import (unchanged)
source fate          : unchanged (replay is read-only)
```

## Offline tar-backend check (zero API calls)

| candidate | tar inventory == frozen inventory |
|---|---|
| B001 | True |
| B002 | True |
| B003 | True |
| B004 | True |
| B005 | True |
| B006 | True |
| B007 | True |
| B008 | True |
| B009 | True |
| B011 | True |
| B012 | True |
| B013 | True |
| B014 | True |
| B015 | True |
| B016 | True |
| B017 | True |
| B020 | True |
| B021 | True |
| B022 | True |
| B023 | True |
| B024 | True |
| B025 | True |
| B026 | True |
| B027 | True |
| B028 | True |
| B029 | True |
| B030 | True |
| B031 | True |

## Captured candidates (exact inventory equality)

| candidate | domain | backend | frozen files | new files | inventory equal | first_match equal |
|---|---|---|---:|---:|---|---|
| B001 | API/error semantics | RECURSIVE_TREE | 27 | 27 | True | True |
| B002 | API/error semantics | RECURSIVE_TREE | 26 | 26 | True | True |
| B003 | API/error semantics | RECURSIVE_TREE | 133 | 133 | True | True |
| B004 | API/error semantics | RECURSIVE_TREE | 533 | 533 | True | True |
| B005 | API/error semantics | RECURSIVE_TREE | 465 | 465 | True | True |
| B006 | API/error semantics | RECURSIVE_TREE | 17 | 17 | True | True |
| B007 | API/error semantics | RECURSIVE_TREE | 43 | 43 | True | True |
| B008 | API/error semantics | RECURSIVE_TREE | 152 | 152 | True | True |
| B009 | API/error semantics | RECURSIVE_TREE | 104 | 104 | True | True |
| B011 | API/error semantics | RECURSIVE_TREE | 1295 | 1295 | True | True |
| B012 | API/error semantics | RECURSIVE_TREE | 192 | 192 | True | True |
| B013 | API/error semantics | RECURSIVE_TREE | 401 | 401 | True | True |
| B014 | API/error semantics | RECURSIVE_TREE | 2064 | 2064 | True | True |
| B015 | API/error semantics | RECURSIVE_TREE | 1111 | 1111 | True | True |
| B016 | API/error semantics | RECURSIVE_TREE | 503 | 503 | True | True |
| B017 | API/error semantics | RECURSIVE_TREE | 444 | 444 | True | True |
| B020 | API/error semantics | RECURSIVE_TREE | 213 | 213 | True | True |
| B021 | API/error semantics | RECURSIVE_TREE | 386 | 386 | True | True |
| B022 | API/error semantics | RECURSIVE_TREE | 111 | 111 | True | True |
| B023 | API/error semantics | RECURSIVE_TREE | 6102 | 6102 | True | True |
| B024 | API/error semantics | RECURSIVE_TREE | 11348 | 11348 | True | True |
| B025 | build/tooling | RECURSIVE_TREE | 1356 | 1356 | True | True |
| B026 | build/tooling | RECURSIVE_TREE | 2009 | 2009 | True | True |
| B027 | build/tooling | RECURSIVE_TREE | 5568 | 5568 | True | True |
| B028 | build/tooling | RECURSIVE_TREE | 1009 | 1009 | True | True |
| B029 | build/tooling | RECURSIVE_TREE | 5392 | 5392 | True | True |
| B030 | build/tooling | RECURSIVE_TREE | 3302 | 3302 | True | True |
| B031 | build/tooling | RECURSIVE_TREE | 350 | 350 | True | True |

## Rejected trace entries (acceptance decision preserved)

| source | issue | backend | rejection preserved |
|---|---:|---|---|

## Gate

```text
PASS
```

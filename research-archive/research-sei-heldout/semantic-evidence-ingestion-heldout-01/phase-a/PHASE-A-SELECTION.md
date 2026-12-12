# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase A Selection

> Applies the frozen deterministic selection function (WORKLOAD-SELECTION.md).

## Pool facts

```text
eligible candidates : 9  (no upper bound; all retained)
NO_CANDIDATE sources: 3  (sethvargo/go-password, golang-module/carbon,
                          knadh/koanf — no issue survives the frozen screens)
selected            : exactly 6
```

## Selection application (greedy, frozen source order, feasibility check)

Candidates are scanned in the fixed source-enumeration order; the earliest
candidate whose inclusion does not make the final >=3-domain /
max-2-per-domain constraints impossible is taken, until exactly 6:

| workload | candidate | source | domain | neutral reason |
|---|---|---|---|---|
| W1 | C01 | `tidwall/gjson#394` | serialization/parsing | earliest eligible in source order; inclusion feasible |
| W2 | C02 | `alecthomas/participle#192` | serialization/parsing | 2nd eligible; serialization count = 2 (max) |
| W3 | C03 | `go-ozzo/ozzo-validation#174` | validation | 3rd eligible; validation count = 1 |
| W4 | C04 | `gookit/validate#232` | validation | 4th eligible; validation count = 2 (max) |
| W5 | C05 | `gammazero/deque#46` | data-structure/algorithm | 5th eligible; new domain |
| W6 | C06 | `golangci/golangci-lint#6746` | build/tooling | 6th eligible; new domain; exactly 6 reached |

Selected count: **6**. Distinct domains among selected: **4**
(serialization/parsing, validation, data-structure/algorithm,
build/tooling) — satisfies >=3. Max workloads per domain: 2 — satisfies
max-2-per-domain.

## Non-selected eligible (preserved as negative provenance)

| candidate | source | domain | neutral reason |
|---|---|---|---|
| C07 | `spf13/pflag#62` | configuration | later in source order than the selected six; not needed to reach 6 |
| C08 | `gin-gonic/gin#4296` | API/error semantics | later in source order |
| C09 | `rs/zerolog#199` | other | later in source order |

## NO_CANDIDATE sources

```text
sethvargo/go-password    : no issue survives all frozen screens
golang-module/carbon     : no issue survives all frozen screens
knadh/koanf              : no issue survives all frozen screens
```

## Independence

```text
all nine eligible candidates satisfy the operational Phase-A independence
criterion (exact repo+task identity never used; source repo not in frozen
excluded sets). No semantic duplicate/variant judgment was performed in
Phase A. POST-UNSEAL INDEPENDENCE AUDIT applies after Phase B.
```

## Selection-visible boundary

```text
semantic obligation content used : NO
machine-actionability used       : NO
expected representability used   : NO
adapter / relation_handle used   : NO
desired outcome used             : NO
```

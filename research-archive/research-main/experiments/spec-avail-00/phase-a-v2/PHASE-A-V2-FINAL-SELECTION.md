# SPEC-AVAIL-00 — Phase A v2 Final Selection

> Applies WORKLOAD-SELECTION.md S1–S6 as resolved by
> `PHASE-A-V2-SELECTION-AMENDMENT.md` (PRE_OUTCOME_SELECTION_AMENDMENT).

## Pool (resolved)

```text
eligible pool = 10
  C01 C02 C03 C04 C05 C06 C08 C09 C10 C11
pre-pool screen-out = C07 (scylladb/go-set#18, question-form)
```

## Completeness tiers (title-only, unchanged from CANDIDATE-MANIFEST v2)

```text
HIGH  : C01 C03 C04 C05 C06 C09 C11   (7 candidates, 7 distinct domains)
MEDIUM: C02 C08 C10
```

## Tie-break application (S4-TIEBREAK-01)

The HIGH tier (7) exceeds the remaining slots (6); tied candidates are
ordered by the pre-existing 12-source candidate enumeration order, and the
earliest six are selected:

```text
C01 < C03 < C04 < C05 < C06 < C09 < C11  (source-enumeration order)
=> select C01 C03 C04 C05 C06 C09
```

## Selected six

| workload | candidate | title-derived domain | completeness | whole-bundle SHA-256 |
|---|---|---|---|---|
| W1 | C01 — `arran4/golang-ical#26` | calendar serialization / jCal RFC 7265 | HIGH | `FCA4AC0CB5038066E1999D302410EE5F871AEA262A363D04127363D510E1429C` |
| W2 | C03 — `go-yaml/yaml#1071` | serialization / multiline whitespace | HIGH | `CE0FA523380248FC99659083367B9A4C33D089C40EB4C9204D48A7F5260CF37E` |
| W3 | C04 — `BurntSushi/toml#451` | configuration syntax / duplicate-key validation | HIGH | `125E147DA6EF4619FE6718570CA3D090EF67FD0BD65AAAA756868A5746D395A7` |
| W4 | C05 — `go-playground/validator#1575` | validation / error propagation | HIGH | `2314B8BBBE847438D65990B74FDA541569F6C1969A02E1DCEB742F97CD12478F` |
| W5 | C06 — `validatorjs/validator.js#2863` | datetime validation / RFC3339 | HIGH | `505192B755295B0AC90A0EE82FF192DC3FC9F8BC781CC36E5AC4A29EE508C852` |
| W6 | C09 — `go-task/task#2972` | remote include / credential masking | HIGH | `D7FDC8F1B9DD4047753AC56FB9012DC4D541131F7038AAE56D8644A4B01696A1` |

Selected count: **6**. Distinct title-derived domains among selected: **6**
(>= 3, PASS).

## Non-selected eligible (preserved as negative-selection provenance)

| candidate | title-derived domain | neutral reason |
|---|---|---|
| C02 — `dateutil/dateutil#1472` | build compatibility / Python 3.15 docs build | MEDIUM tier; not in selected six |
| C08 — `google/diff-match-patch#157` | text patching / line-break handling | MEDIUM tier; not in selected six |
| C10 — `cli/go-gh#191` | terminal testing / test utility | MEDIUM tier; not in selected six |
| C11 — `mattn/go-sqlite3#1447` | database statement cache / schema-change consistency | HIGH tier; excluded solely by S4-TIEBREAK-01 source-order tie-break — NOT by content, domain, or expected outcome |

## Pre-pool screen-out (retained)

| candidate | reason |
|---|---|
| C07 — `scylladb/go-set#18` | QUESTION_FORM_SCREEN: grammatical question-form title; `?` not final character; URL suffix does not restore eligibility |

## Criteria NOT used

```text
semantic bundle contents       : NO
specification richness         : NO
checker capability             : NO
expected bottleneck/outcome    : NO
recency / issue age            : NO
bundle hash ordering           : NO
repo popularity                : NO
new domain-family preferences  : NO
```

All captured bundles C01–C11 remain preserved in `bundles/` with their
member and whole-bundle hashes (CAPTURE-MANIFEST.md).

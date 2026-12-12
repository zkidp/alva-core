# TITLE-LICENSE — DESCRIPTIVE ERRATUM RESOLUTION (PROTOCOL-OWNER RULING)

```text
ruling        : TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED
date          : 2026-08-25
scope         : exactly two decision corrections (B176, B183)
type          : descriptive-count correction ONLY
quota impact  : NONE — DATASET-B-QUOTA-HOLD.md terminal unchanged
```

## Ruling

```text
B176 — title: "Request to update child dependency github.com/kr/pretty to a
       maintained version"
       frozen O*: "... reviewed and updated to the latest stable release."
       OLD: TITLE_LICENSES_O
       NEW: TITLE_DOES_NOT_LICENSE_O
       rationale: "a maintained version" does not entail the frozen O*'s
       "latest stable release"; the title alone does not assert the same
       target-state commitment.

B183 — title: "Fix new errorprone warnings across java-json-tools"
       frozen O*: "... pull in errorprone 2.4.0 locally and commit fixes ..."
       OLD: TITLE_LICENSES_O
       NEW: TITLE_DOES_NOT_LICENSE_O
       rationale: "Fix new errorprone warnings" does not license the frozen
       O* component "pull in errorprone 2.4.0 locally"; the title alone does
       not assert the same target-state commitment.
```

Both corrections follow the frozen criterion: the title must assert the SAME
target-state commitment (same subject AND required behavior). A title that
states a looser goal (a maintained version; fixing warnings) does not license
the more specific frozen O*.

## Aggregate effect (descriptive)

```text
OLD: TITLE_LICENSES_O = 17, TITLE_DOES_NOT_LICENSE_O = 49
NEW: TITLE_LICENSES_O = 15, TITLE_DOES_NOT_LICENSE_O = 51

validation domain survivors: 5 -> 7 (B176, B183 now survive the title gate)
all other domains unchanged
```

## Provenance

```text
original decisions  : TITLE-LICENSE-DECISIONS.json
                      EFE328F189C73830B13D90923C19FBA49BF8731FAE95E8A6BAA6931BEB4EB6D7
original records    : TITLE-LICENSE-RECORDS.json
                      0BE9A77BF547A187A9C5A7C1DA2EA513DFF0E48C6812F2AD72F527D4AC06A43F
original manifest   : TITLE-LICENSE-MANIFEST.json
                      2AE362053FB52CC951D2EA31B1C67B30AE9AD308546E6EB6FDD0048693020EC7
original freeze     : TITLE-LICENSE-FREEZE.md
                      F5E86689AE92319E75E925BE261B9C28CD3059E9630BA3352F6D040477600EAB
quota terminal      : DATASET-B-QUOTA-HOLD.md
                      B7AA46FE343B0913A695AAC0F55F44DBA7C3E4BE0E64F5EF4922B36E9CD7C710
```

## Discipline

- Original frozen title-license artifacts are NOT modified.
- Revised artifacts are new files (TITLE-LICENSE-*-REVISED.json / REPORT-REVISED.md).
- No other title decision changes; no span work; no Dataset B construction.

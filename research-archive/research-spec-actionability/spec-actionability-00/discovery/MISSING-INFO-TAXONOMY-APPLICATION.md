# SPEC-ACTIONABILITY-00 — Missing-Info Taxonomy Application

```text
status : FROZEN (discovery)
```

## Per-obligation missing-info classes (multi-label)

| obligation | missing_info_classes |
|---|---|
| W2-1 | MISSING_DOMAIN_BOUNDARY, MISSING_STATE_SPACE |
| W2-2 | MISSING_API_CONTRACT, MISSING_DOMAIN_BOUNDARY, MISSING_STATE_SPACE |
| W3-1 | MISSING_DOMAIN_BOUNDARY |
| W5-1 | MISSING_ORACLE |
| W6-1 | MISSING_TRIGGER |

## Class frequency

```text
MISSING_DOMAIN_BOUNDARY : 3  (W2-1, W2-2, W3-1)
MISSING_STATE_SPACE     : 2  (W2-1, W2-2)
MISSING_API_CONTRACT    : 1  (W2-2)
MISSING_ORACLE          : 1  (W5-1)
MISSING_TRIGGER         : 1  (W6-1)
MISSING_EXPECTED_OUTCOME: 0
MISSING_BINDING         : 0
MISSING_CROSS_ARTIFACT_LINK: 0
OTHER                   : 0
```

## Pattern

```text
The dominant missing class is MISSING_DOMAIN_BOUNDARY (3/5): the frozen
authoritative corpus defines the required behavior at a conceptual level but
does not determine the general semantic boundary for a specific target.
```

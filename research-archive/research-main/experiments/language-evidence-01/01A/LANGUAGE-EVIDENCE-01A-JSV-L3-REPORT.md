# LANGUAGE-EVIDENCE-01A — JSV-L3 Report (frozen)

> Status: COMPLETE · zero agent / zero model token · baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7)

## 1. Run matrix

| status | count |
| --- | --- |
| PASS | 582 |
| FAIL_SEMANTICS | 0 |
| BLOCKED_LANGUAGE | 0 |
| BLOCKED_COMPILER_BUG | 0 |
| HARNESS_ERROR | 0 |

### Per file (composition files + totals)

| file | PASS | FAIL_SEMANTICS | other |
| --- | --- | --- | --- |
| additionalProperties.json | 8 | 0 | 0 |
| allOf.json | 30 | 0 | 0 |
| anyOf.json | 18 | 0 | 0 |
| const.json | 50 | 0 | 0 |
| contains.json | 21 | 0 | 0 |
| enum.json | 51 | 0 | 0 |
| exclusiveMaximum.json | 4 | 0 | 0 |
| exclusiveMinimum.json | 4 | 0 | 0 |
| if-then-else.json | 30 | 0 | 0 |
| items.json | 23 | 0 | 0 |
| maxItems.json | 6 | 0 | 0 |
| maxLength.json | 7 | 0 | 0 |
| maxProperties.json | 10 | 0 | 0 |
| maximum.json | 8 | 0 | 0 |
| minItems.json | 6 | 0 | 0 |
| minLength.json | 7 | 0 | 0 |
| minProperties.json | 10 | 0 | 0 |
| minimum.json | 11 | 0 | 0 |
| multipleOf.json | 11 | 0 | 0 |
| not.json | 38 | 0 | 0 |
| oneOf.json | 27 | 0 | 0 |
| prefixItems.json | 11 | 0 | 0 |
| properties.json | 20 | 0 | 0 |
| ref.json | 2 | 0 | 0 |
| required.json | 18 | 0 | 0 |
| type.json | 80 | 0 | 0 |
| uniqueItems.json | 69 | 0 | 0 |
| vocabulary.json | 2 | 0 | 0 |

## 3. Representation burden (ADT_PRESSURE, normalized)

```text
JSON values instantiated: 4273
irrelevant-field initializations: 16472
irrelevant per Json value: 3.855   (L1 3.808 / L2 3.847)
by kind: {"obj": 1374, "str": 1294, "number": 662, "bool": 333, "arr": 568, "null": 42}
```

## 4. Composition metrics (7 pre-registered)

### 4.1 recursive_validate_calls per keyword

| keyword | valid() calls in kw fn |
| --- | --- |
| allOf | 1 |
| anyOf | 1 |
| oneOf | 1 |
| not | 1 |
| if | 1 |
| then | 1 |
| else | 1 |

### 4.2 valid_unwrap_calls (Result/predicate composition)

- valid wrapper definitions: 1
- valid call sites total: 12
- valid calls inside any/all/fold predicates: 8

### 4.3 manual_exactly_one

- oneOf count folds: 1 (count_valid fold, accumulator i64)

### 4.4 composition_short_circuit

```text
allOf_early_false : YES
anyOf_early_true : YES
not_single_eval : YES
if_condition_evaluated_once : YES
```

### 4.5 intermediate_result_materialization

```text
let bindings        26
helper functions    45
fold accumulators   7
composition helpers 1 (count_valid)
```

### 4.6 control_flow_depth

```text
max nested if   7
max nested fold 3
```

### 4.7 collection/query usage

| primitive | uses |
| --- | --- |
| all (allOf) | 1 |
| any (anyOf) | 1 |
| manual any/all/find/contains | 0 |

## 5. Candidates (L3 status)

```text
contains/any/all/find     NO-GO (existing, direct)
pairwise/zip              WATCH (uniqueItems only; oneOf uses count fold, not zip)
payload enum              STRONG CANDIDATE / HOLD FOR 01B
record update             NOT YET EXERCISED (L5)
generics                  WATCH (no concrete-type duplication)
Result/predicate composition  NEW WATCH (valid() calls: 12)
```

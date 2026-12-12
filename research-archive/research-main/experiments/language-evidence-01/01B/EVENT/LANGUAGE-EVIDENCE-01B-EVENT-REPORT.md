# LANGUAGE-EVIDENCE-01B — R3 Event Evidence

| id | description | result |
| --- | --- | --- |
| E01 | filter + map + group(count,sum) + sort desc | PASS |
| E02 | empty events -> empty output | PASS |
| E03 | empty pipeline -> passthrough verbatim | PASS |
| E04 | duplicates preserved, out-of-order timestamps passthrough | PASS |
| E05 | sum ignores non-numeric and missing values | PASS |
| E06 | min and max with mixed numeric values | PASS |
| E07 | sort desc stable on ties | PASS |
| E08 | filter ne and in | PASS |
| E09 | group first-appearance order | PASS |
| E10 | missing filter field -> event dropped | PASS |
| E11 | single group after map | PASS |

## Summary

- cases: 11/11 PASS, 0 FAIL, 0 missing
- all_pass: True
- compiler: alva-v0.14.1-rfc0008 (f54155f)
- deterministic replay: single replay; group first-appearance order; stable sort; output byte-identical

## Semantic interpretation (authoring-level)

pipeline threads Pipe{rec, payload}: rec is the visible record; payload is the original event payload retained through map; filter/map/group/sort resolve fields top-level then payload (required by E01/E07/E10/E11)

## DOMAIN_ADT observations

- stage dispatch: manual string dispatch on stage: filter/map/group/sort if-chain (variant-like pipeline stage handling without payload enum)
- agg dispatch: manual string dispatch on agg op: count/sum/min/max if-chain; agg JSON itself is variant-shaped (count has no 'field')
- group state: ordered vec scan with json equality (no map<Json,...>); first-appearance order
- sort friction: no custom-comparator sort; explicit stable insertion sort with top-level-then-payload by-key lookup
- field lookup: filter/map/group/sort share top-level-then-payload field resolution (field_lookup + field_present); missing field -> false for conditions
- record-update sites: 9
- payload enum / match used: False

## Freeze hashes

```json
{
  "SPEC.md": "68CCA4E355AF05EB55E3965F5B9FC521736929508FF04782AB15139AADF47DAE",
  "EVENT-CASES.json": "C5922FE19FDB1A3BD9366400E936BC7A89A2774D8B39C9ABEB845B16FF4ECDF9",
  "template.alva": "F7DF7B84B13A6220AB38723FF31BC0C36843DC647391BD558F26DF1CA4852652",
  "main.alva": "5DFA0378417A73D705F87D88C5D1095116F719948B73DB19E7B28A7378DD8897",
  "RUN.log": "88B87D4A71DC002323C0202FFE2DF0040BA4ACB13B8AE4F27455C023ECB1EAEE"
}
```

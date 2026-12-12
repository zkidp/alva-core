# LANGUAGE-EVIDENCE-01B — R1 Resolver Evidence

| id | description | result |
| --- | --- | --- |
| R01 | happy path: two root deps, one transitive | PASS |
| R02 | range constraint picks highest satisfying version, not registry-first | PASS |
| R03 | conflict: two dependents impose disjoint constraints | PASS |
| R04 | missing package | PASS |
| R05 | cycle a -> b -> a | PASS |
| R06 | diamond dependency converges to one version | PASS |
| R07 | exact constraint | PASS |
| R08 | no dependencies -> empty plan | PASS |
| R09 | transitive depth 3 with lexicographic tie in plan order | PASS |
| R10 | numeric component comparison: 1.10 > 1.9 | PASS |
| R11 | no satisfying version for exact constraint | PASS |

## Summary

- cases: 11/11 PASS, 0 FAIL, 0 missing
- all_pass: True
- compiler: alva-v0.14.1-rfc0008 (f54155f)
- deterministic replay: single replay; key iteration explicitly sorted; output byte-identical

## Semantic interpretation (authoring-level)

dependency closure = union of dependencies declared by EVERY satisfying version of a package (SPEC step 1 registry-graph reading; required by R01)

## DOMAIN_ADT observations

- ResolveResult parallel slots: `status, plan, package, constraints, packages, message`
- irrelevant fields per constructor: `{'r_resolved': ['package', 'constraints', 'packages', 'message'], 'r_conflict': ['plan', 'packages', 'message'], 'r_missing': ['plan', 'constraints', 'packages', 'message'], 'r_cycle': ['plan', 'package', 'constraints', 'message'], 'r_error': ['plan', 'package', 'constraints', 'packages']}`
- manual status discrimination sites: result_to_json (if status == resolved/conflict/missing/cycle/else error); r_* constructors each fill status + own payload + empty defaults for the other variant slots (parallel-slot replication)
- record-update sites: 5
- payload enum / match used: False
- user-defined domain ADT: ResolveResult: single record with status discriminator + 5 parallel payload fields (payload-enum replication candidate)

## Freeze hashes

```json
{
  "SPEC.md": "A91027C02F2BC4A21E9477371EFEC4129B025861383DAA6FD6DEECA84FF0A93A",
  "RESOLVER-CASES.json": "8CDCE9C9D31CF32B189A2C01C3A2A0F86AD347BAD88BB3EA91272408E750C4FE",
  "template.alva": "2879210C0E76980006122A900F3976068774C71360BE0FBDE9362C6D59720DE5",
  "main.alva": "C356DB241FA482D5B97693EA48E0FFA7F86371E65841C1D5280580039ABB2BD4",
  "RUN.log": "36FB034E74B7A797DBB9A370B6082801DA9770D0F3E4D8058009BF2DC5880782"
}
```

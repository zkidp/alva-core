# LANGUAGE-EVIDENCE-01B — R2 Policy Evidence

| id | description | result |
| --- | --- | --- |
| P01 | single deny | PASS |
| P02 | single allow | PASS |
| P03 | deny overrides allow regardless of priority | PASS |
| P04 | deny overrides allow also when allow has higher priority | PASS |
| P05 | flag accumulation with allow; order by priority then id | PASS |
| P06 | no matched rules -> default allow | PASS |
| P07 | gt boundary: equal value does not match | PASS |
| P08 | in list | PASS |
| P09 | missing field -> condition false | PASS |
| P10 | non-numeric subject value under gt -> false | PASS |
| P11 | ne and not_in | PASS |
| P12 | all effects flag only -> default applies | PASS |

## Summary

- cases: 12/12 PASS, 0 FAIL, 0 missing
- all_pass: True
- compiler: alva-v0.14.1-rfc0008 (f54155f)
- deterministic replay: single replay; matched rules sorted by priority desc then id asc; output byte-identical

## DOMAIN_ADT observations

- domain result shape: PolicyResult: plain aggregate record (decision, matched, flags, default_applied); no variant-shaped payload -> no parallel-slot replication
- manual status discrimination: none (single decision string field)
- record-update sites: 6
- payload enum / match used: False
- sort friction: no built-in custom-comparator sort; implemented explicit rule_lt comparator + insertion sort (priority desc, id asc)
- numeric coercion guard: numeric ops require explicit kind==number checks; non-numeric subject -> false

## Freeze hashes

```json
{
  "SPEC.md": "9EFADD12DAE20B23350C8AAFB3B6E7EC3AB7A789D062DFB82C4AA6AB5B753856",
  "POLICY-CASES.json": "B3AEA94030BD9181197573AC12B4095B38EF166963193CF1E947DE3EFB5640E3",
  "template.alva": "79C2BF528A51DDBADF94BB273CE25A59054E14CB29844C5A213430ADF4122F78",
  "main.alva": "257A4E4506552F1E45CCABFCB58B26C5F31A1C13B49C2396891F0F24A3837034",
  "RUN.log": "9E8B2D3649EB2910F692AACD1342B2C943A81784CCEC7603FEB815066E76A1E6"
}
```

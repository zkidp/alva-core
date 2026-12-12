# BEHAVIORAL-ABSTRACTION-00 — Phase A Freeze (v2)

> Frozen before any System L implementation. Phase B is NOT authorized to
> begin in the same task; this record only seals Phase A.
> v2 supersedes the original `90ee092` freeze; changes are documented in
> `PHASE-A-ERRATA.md`. No input or expected output changed (42/42 verified).

## Selection (frozen rules only; see PHASE-A-SELECTION.md)

```text
selected : C1 (W1), C2 (W2), C4 (W3), C5 (W4)
rejected : C3 (reconciliation/merge - bounded-scope criterion, S3)
           C6 (dependency/planning - bounded-scope criterion, S3;
               S4 preference already satisfied by C4)
```

## Workload table

| workload | domain | semantic shape | spec SHA-256 | acceptance SHA-256 | acceptance case count |
|---|---|---|---|---|---|
| W1 | maintenance work-order scheduler | ranking / scheduling | 7BA0F432D5405A3FD711A7EEEF8F13765DEFBF42A05FD6092E34D9A634135F2D | FF2EC50F7E6266E96B2D03973BBBD29E03BB9250637DDD79A72CC7AA0097C119 | 10 |
| W2 | invoice line-item normalizer | transformation / normalization | 44EC658CD4D73D27B50D5ACC76D501C3E7724E1C7EDE6A873D9830682791A3EC | AC30CBFCBAB9C20CF3E01B90A2B627DD13FBA87B01C3BDCF0592E11D1D0CC6F8 | 11 |
| W3 | support-ticket router | validation / routing | FA33E300A8C1BAF0550804DDB909A796B1CD538C8ED2544F248CC40DD3C0EB07 | F187E58B2F40513691C66C78698C05AD0748DC55A521FB74E254ADADE70F4367 | 11 |
| W4 | event-log aggregator | aggregation / deduplication | D3BDE2DA8AE7AF28820680BE73FD120509958F0820C73F17D8CDB3380897AA79 | 1C47E388BEF98F0B936E3957FB24ACDD314051FC3BCD4A140931CBCD7BC067A8 | 10 |

## Coverage and constraints

```text
semantic shapes covered : 4 of 6 (>= 3 required)          PASS
distinct domains        : 4/4                             PASS
S4 preference           : validation/routing included (W3) PASS
Paper-2 reuse           : none                            PASS
spec-to-acceptance trace: ACCEPTANCE-AUDIT.md             PASS
contamination audit     : PHASE-A-CONTAMINATION-AUDIT.md  PASS
```

## Provenance

```text
compiler_baseline : cd73ae8 (alva-core v0.14.1-preview.2 line)
original_freeze   : 90ee0928bde55feb04ef61c6f2626b43cba495d9
erratum           : PHASE-A-ERRATA.md
phase_a_v2_commit : 55c39d9944b7914718de7e9b35f9bcbda3606546
freeze_record_commit : recorded in follow-up commit (same branch)
```

# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — TRANSFORMABILITY-PREFILTER FREEZE

```text
status          : DATASET_B_TRANSFORMABILITY_PREFILTER_COMPLETE — FROZEN
                  PREFILTER AUDIT REPAIR APPLIED (additive; verifier hardened) —
                  AWAITING PROTOCOL-OWNER REVIEW
authorization   : DATASET_B_TRANSFORMABILITY_PREFILTER_AUTHORIZED
date            : 2026-08-25
branch          : codex/evidence-gated-task-sufficiency-00
source          : dataset-b/gold/final/ (B-ORIGINAL-FINAL-GOLD, accepted)
```

This freeze was additively repaired on 2026-08-25 after protocol-owner review
(HOLD_TRANSFORMABILITY_NEXT_STAGE_PENDING_PREFILTER_AUDIT_REPAIR):

- O* `content_sha256` definition is now documented as the exact 7-field
  canonical signature actually implemented (see below). No O* hash changed.
- provenance pins (source final-gold authority, execution commit, generator
  tool, independent verifier, artifact committed identities) are recorded.
- an independent verifier re-derives all 186 fates and all 66 O* hashes from
  the committed final gold; it does not reuse the generator's outputs.

It was repaired a second time on 2026-08-25 after protocol-owner review
(HOLD_TITLE_LICENSES_O_PENDING_PREFILTER_VERIFIER_AND_STATUS_REPAIR):

- verifier now locks per-workload `candidate_id` and `domain` against the
  committed final gold, requires EXACT ordered equality of
  `PREFILTER-MANIFEST.candidates` with the candidate records (order is part
  of downstream first-4-per-domain selection provenance), and checks
  top-level manifest fields (`n`, `candidate_count`, `fate_counts`,
  `per_domain_candidates`, `status`, `authorization`, `source`).
- `STATUS.md` stale mid-file snapshot marked HISTORICAL (superseded).
- no O* hash changed; no prefilter data artifact byte changed.

No prefilter DATA artifact byte changed during this repair:
`PREFILTER-RECORDS.json`, `PREFILTER-MANIFEST.json`, and
`PREFILTER-AUDIT.json` are byte-identical to `343cb30`, and all 66 O*
content hashes pinned at `343cb30` are unchanged.
`PREFILTER-REPORT.md` is a documentation artifact; its O* field-list text
was corrected to the canonical 7-field definition below (no semantic data
changed).

## Mechanical rule (no semantic re-extraction)

```text
class != B                              -> NOT_GOLD_B
class == B AND valid_obligation_count != 1 -> MULTIPLE_VALID_OBLIGATIONS
class == B AND valid_obligation_count == 1 -> TRANSFORMABILITY_CANDIDATE
    O* = that exact sole frozen valid obligation
    (obligation content pinned by content_sha256 of the canonical
     O_STAR_SIGNATURE below; no re-extraction)
```

## O* signature definition (canonical, 7 fields)

`content_sha256` in every candidate's `o_star` pin is computed from exactly
these seven fields, in this canonical JSON form:

```text
O_STAR_SIGNATURE =
  obligation_id
  evidence_spans
  proposition
  modality
  validity
  validity_rule_trace
  alternative_solution_note

content_sha256 =
  SHA256(
    UTF-8(
      json.dumps(
        O_STAR_SIGNATURE,
        ensure_ascii=False,
        sort_keys=True
      )
    )
  )
```

Any downstream stage that re-derives `content_sha256` MUST use this exact
signature and serialization. Example: B001 -> O2, `2ddaceae...`.

## Frozen result (recomputed from final gold; not hardcoded)

```text
n = 186
NOT_GOLD_B                  = 116
MULTIPLE_VALID_OBLIGATIONS  = 4
TRANSFORMABILITY_CANDIDATE  = 66

per-domain TRANSFORMABILITY_CANDIDATE:
  serialization/parsing      13
  validation                  9
  build/tooling               8
  date-time                   8
  other                       7
  API/error semantics         6
  security/privacy            6
  data-structure/algorithm    5
  configuration               4
  total                      66
```

## Artifacts (SHA-256)

All artifact identities below are committed-bytes (LF canonical) SHA-256,
as verified from `git show HEAD:...`.

```text
PREFILTER-RECORDS.json   10CCBA46939766AE3A89CD4F68AA479A5EA18C5C8A0685CEBE0A213EC6852CA0
PREFILTER-MANIFEST.json  087558AF4F836DAB6AA26E83BE5A4CD1DB78E8C4D797ACCA9A24F7B3B2BE964B
PREFILTER-AUDIT.json     9D830C785A6DA580AEB0E934DE6CA944FBD2CB1E17827FE49F5B2D57696470BC
PREFILTER-REPORT.md      B613549DAA43A6321E04A76D0AFA7E78821153A3D3F471E650B401CECA3CBEA9

tool     : dataset-b/gold/tools/prefilter_transformability.py
           SHA-256 75CD9D142DB3E1471AE77A76AC2F90A2081108FC16E196E897214EC9F9DAB021
verifier : dataset-b/gold/tools/verify_transformability_prefilter.py
           SHA-256 C6C553A90797F43020782781E61E8A7454B0F2E56BFB5E167E2257B04C6AB031
           result  PASS (independent recomputation, see below)
```

## Provenance pins

```text
source final-gold authority:
  accepted final gold lineage:
    clean replay 6b53a8e9 ->
    provenance repair 27e59b9 ->
    hash portability ACCEPTED 1831c14 ->
    prefilter execution 343cb30
  FINAL-GOLD-MANIFEST committed =
    E8C4EDAB46871CE6778DE594D0FA38157658C2C198EA151945CEB056822CD2BC

prefilter execution commit : 343cb300a45d7f0c3fd20cc08e46a07a00cd14e5
prefilter audit repair     : 1b69505a8ca90a554ba77d81f4175b75b18ccc7b
prefilter follow-up repair : 36382bfba47217c1cd469397a1de9a4c92a8871b
(this freeze record is carried by its own commit; it cannot self-reference
that hash, so the two repair commits above are pinned here instead)

independent verifier checks (all PASS):
  186/186 workload IDs exact, order == final gold manifest
  fates recomputed from committed final gold      : 116 / 4 / 66
  per-domain candidates recomputed                : 13/9/8/8/7/6/6/5/4
  per workload:
    prefilter candidate_id == final gold candidate_id
    prefilter domain       == final gold domain
  every candidate:
    class == B AND valid_obligation_count == 1
    exactly one valid id, exactly one validity=YES obligation
    valid id == YES obligation id
  O_STAR_SIGNATURE recomputed for all 66 candidates;
    content_sha256 == frozen pin for each
  PREFILTER-RECORDS == PREFILTER-MANIFEST.records
  PREFILTER-MANIFEST.candidates == EXACT ordered candidate records
    (workload_id / domain / o_star; reordering fails verification)
  PREFILTER-MANIFEST top-level fields == frozen expected
    (n=186, candidate_count=66, fate_counts=116/4/66,
     per_domain_candidates=13/9/8/8/7/6/6/5/4,
     status/authorization/source)
  source FINAL-GOLD-MANIFEST committed == E8C4EDAB...
  PREFILTER artifact committed hashes == values pinned above
```

Note on `PREFILTER-AUDIT.json`: its two provenance-related fields
(`o_star_exactly_one_yes_obligation`, `no_semantic_reinterpretation`) are the
generator's own assertions and are retained unchanged as the original audit
artifact. The authoritative independent check is the verifier above, which
recomputes every fate and every O* hash from the committed final gold.

## Integrity

```text
- 186 records; fates sum to 186
- every TRANSFORMABILITY_CANDIDATE is class B with valid_obligation_count
  == 1 and exactly one candidate obligation with validity == YES, whose id
  == the sole valid_obligation_ids entry
- O* content_sha256 pins the frozen obligation; no re-extraction,
  reinterpretation, or drift is possible in later span work
- independent verifier PASS (recomputed from committed final gold;
  artifact committed identities match the pins above)
```

## Stage boundary

```text
TITLE_LICENSES_O adjudication : NOT AUTHORIZED
O-SPAN marking/search          : NOT AUTHORIZED
S-SPAN marking/search          : NOT AUTHORIZED
O/S pair enumeration           : NOT AUTHORIZED
A/C variant construction       : NOT AUTHORIZED
naturalness / independent A/C  : NOT AUTHORIZED
first-4-per-domain selection   : NOT AUTHORIZED
MODEL-MANIFEST / PROMPT-REGISTRY / ANALYSIS-PLAN : NOT AUTHORIZED
model runs                     : NOT AUTHORIZED
```

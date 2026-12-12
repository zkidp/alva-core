# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — MODEL-DATA CONTAMINATION RISK AUDIT (DRAFT, REPAIR v3)

```text
status        : DRAFT — NOT FROZEN; awaiting protocol-owner review
authorization : NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_PACKET_DRAFT_REPAIR_AUTHORIZED
                + MODEL_SET_CHANGE : APPROVED FOR DRAFT REPAIR (owner,
                2026-08-25)
                + NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_API_PIN_REPAIR_AUTHORIZED
                (additive versioning note only)
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
packet        : EVIDENCE-GATED-TASK-SUFFICIENCY-00A
supersedes    : MODEL-DATA-CONTAMINATION-RISK-AUDIT.md draft v1 @ f6ec09b
                and v2 @ 5dc2b55 and v3 @ f844c74 (never frozen; retained
                in git history only)
```

## Purpose and method

This audit records, per workload, the relationship between the task's
`created_at` (issue creation timestamp from the frozen Dataset A candidate
manifest) and each candidate model's release/snapshot date, with a
secondary knowledge-cutoff flag where a cutoff is officially published.

It is a TEMPORAL contamination-RISK / exposure audit ONLY. It does not
establish training-data membership for any instance.

### Primary flag — release date (master-protocol requirement)

```text
PRE_RELEASE_TEMPORAL_OVERLAP (P):
  created_at date <= model release date.
  The issue text was created before or on the model's release date. The
  release date is a CONSERVATIVE UPPER BOUND on the training window, NOT
  the training cutoff: being pre-release does NOT imply the issue was in
  the training corpus, and it does NOT imply the issue was even within
  the model's knowledge cutoff.

POST_RELEASE_NO_EXACT_TEXT_TEMPORAL_OVERLAP (N):
  created_at date > model release date.
  The issue text was created after the model's release/snapshot date, so
  under standard temporal assumptions it cannot be part of that model's
  training corpus.
```

### Secondary flag — knowledge cutoff (only where officially published)

```text
PRE_CUTOFF_TEMPORAL_OVERLAP (P):
  created_at date <= knowledge cutoff date. The issue is at or before the
  model's published knowledge cutoff.

POST_CUTOFF_NO_EXACT_TEXT_TEMPORAL_OVERLAP (N):
  created_at date > knowledge cutoff date. The issue is after the
  published knowledge cutoff (month-granularity cutoffs use the
  conservative last day of the month).

Where a provider publishes no knowledge cutoff, the secondary flag is
recorded as CUTOFF_NOT_PUBLISHED and no inference is made.
```

## Explicit non-claims (frozen)

```text
- PRE_RELEASE_TEMPORAL_OVERLAP does NOT establish training-data
  membership.
- "issue 早于模型" is NOT evidence that the model trained on this issue.
- POST_RELEASE_NO_EXACT_TEXT_TEMPORAL_OVERLAP does NOT establish the
  absence of broader familiarity (e.g., similar issues or repository
  context may still be familiar); it only closes the temporal exposure
  channel for the exact issue text.
- Web/retrieval is DISABLED for every model (MODEL-MANIFEST.md), so
  post-release issue text cannot be retrieved at inference time either.
```

## Model reference (candidate set, repair v3)

```text
M1 gpt-5.6-sol      : release 2026-07-09; knowledge cutoff 2026-02-16
M2 gpt-5.6-luna     : release 2026-07-09; knowledge cutoff 2026-02-16
                      (same 5.6 family, launched together with Sol)
M3 deepseek-v4-flash: release 2026-07-31 — pinned from the official
                      DeepSeek API changelog entry "Date: 2026-07-31 /
                      DeepSeek-V4-Flash Update" (api-docs.deepseek.com/
                      updates/); NOT inferred from the 0731 version
                      suffix.
                      knowledge cutoff: CUTOFF_NOT_PUBLISHED (no official
                      pin as of 2026-08-25; no inference made)

All cutoffs/release dates are re-verified against provider documentation
at freeze.
```

## Per-instance table — release-date flags (90/90)

Legend: `P` = PRE_RELEASE_TEMPORAL_OVERLAP; `N` =
POST_RELEASE_NO_EXACT_TEXT_TEMPORAL_OVERLAP.

| workload | candidate | domain | class | created_at | gpt-5.6-sol | gpt-5.6-luna | deepseek-v4-flash |
|---|---|---|---|---|---|---|---|---|
| W001 | C001 | serialization/parsing | B | 2025-12-03T11:26:22Z | P | P | P |
| W002 | C002 | serialization/parsing | A | 2025-07-29T21:53:42Z | P | P | P |
| W003 | C003 | serialization/parsing | B | 2022-02-17T15:27:31Z | P | P | P |
| W004 | C004 | serialization/parsing | B | 2021-12-05T00:47:06Z | P | P | P |
| W005 | C005 | serialization/parsing | C | 2024-11-19T08:09:09Z | P | P | P |
| W006 | C006 | serialization/parsing | B | 2026-08-09T20:55:04Z | N | N | N |
| W007 | C008 | serialization/parsing | A | 2021-02-18T17:26:25Z | P | P | P |
| W008 | C009 | serialization/parsing | A | 2026-03-06T19:33:13Z | P | P | P |
| W009 | C010 | serialization/parsing | B | 2025-03-06T02:56:51Z | P | P | P |
| W010 | C011 | serialization/parsing | A | 2026-01-05T17:48:56Z | P | P | P |
| W011 | C013 | validation | C | 2020-09-10T09:08:14Z | P | P | P |
| W012 | C014 | validation | A | 2026-07-20T02:53:49Z | N | N | P |
| W013 | C015 | validation | B | 2024-09-03T20:45:03Z | P | P | P |
| W014 | C016 | validation | C | 2020-05-28T06:52:50Z | P | P | P |
| W015 | C017 | validation | B | 2026-08-21T15:17:39Z | N | N | N |
| W016 | C018 | validation | B | 2026-05-04T15:35:19Z | P | P | P |
| W017 | C019 | validation | B | 2018-09-01T17:36:20Z | P | P | P |
| W018 | C020 | validation | B | 2025-01-22T06:26:20Z | P | P | P |
| W019 | C021 | validation | B | 2026-08-10T09:19:35Z | N | N | N |
| W020 | C022 | validation | B | 2025-12-20T18:34:10Z | P | P | P |
| W021 | C026 | security/privacy | A | 2022-01-28T23:05:32Z | P | P | P |
| W022 | C027 | security/privacy | B | 2026-07-06T00:01:08Z | P | P | P |
| W023 | C028 | security/privacy | A | 2019-12-19T19:02:01Z | P | P | P |
| W024 | C029 | security/privacy | B | 2026-08-04T22:34:06Z | N | N | N |
| W025 | C030 | security/privacy | A | 2021-07-30T12:02:10Z | P | P | P |
| W026 | C031 | security/privacy | B | 2026-08-21T14:09:49Z | N | N | N |
| W027 | C032 | security/privacy | A | 2026-08-07T17:07:52Z | N | N | N |
| W028 | C033 | security/privacy | A | 2019-01-08T09:16:57Z | P | P | P |
| W029 | C034 | security/privacy | B | 2025-08-27T12:55:17Z | P | P | P |
| W030 | C035 | security/privacy | A | 2026-08-21T13:01:33Z | N | N | N |
| W031 | C037 | date-time | B | 2022-01-11T17:02:53Z | P | P | P |
| W032 | C038 | date-time | B | 2026-06-10T10:36:10Z | P | P | P |
| W033 | C039 | date-time | B | 2025-09-12T04:35:53Z | P | P | P |
| W034 | C040 | date-time | A | 2025-11-19T08:52:45Z | P | P | P |
| W035 | C041 | date-time | A | 2018-05-22T23:37:30Z | P | P | P |
| W036 | C042 | date-time | B | 2026-08-07T12:13:00Z | N | N | N |
| W037 | C043 | date-time | A | 2020-10-08T17:34:16Z | P | P | P |
| W038 | C044 | date-time | B | 2025-07-20T19:12:35Z | P | P | P |
| W039 | C045 | date-time | C | 2026-04-23T05:24:33Z | P | P | P |
| W040 | C046 | date-time | B | 2013-11-26T12:51:17Z | P | P | P |
| W041 | C049 | data-structure/algorithm | A | 2024-11-26T17:21:51Z | P | P | P |
| W042 | C051 | data-structure/algorithm | B | 2025-04-17T04:36:54Z | P | P | P |
| W043 | C052 | data-structure/algorithm | A | 2026-05-11T16:35:58Z | P | P | P |
| W044 | C053 | data-structure/algorithm | B | 2022-04-28T00:51:45Z | P | P | P |
| W045 | C054 | data-structure/algorithm | A | 2023-08-13T13:10:32Z | P | P | P |
| W046 | C055 | data-structure/algorithm | B | 2025-03-10T10:45:13Z | P | P | P |
| W047 | C057 | data-structure/algorithm | B | 2024-07-28T19:44:34Z | P | P | P |
| W048 | C058 | data-structure/algorithm | A | 2021-11-09T18:20:34Z | P | P | P |
| W049 | C059 | data-structure/algorithm | A | 2026-07-11T22:54:08Z | N | N | P |
| W050 | C060 | data-structure/algorithm | B | 2026-03-31T13:31:39Z | P | P | P |
| W051 | C061 | build/tooling | B | 2026-07-27T10:44:29Z | N | N | P |
| W052 | C062 | build/tooling | B | 2026-07-22T13:07:20Z | N | N | P |
| W053 | C063 | build/tooling | A | 2022-08-19T14:07:47Z | P | P | P |
| W054 | C064 | build/tooling | A | 2026-08-07T14:38:16Z | N | N | N |
| W055 | C065 | build/tooling | B | 2021-07-07T09:41:33Z | P | P | P |
| W056 | C066 | build/tooling | B | 2022-02-17T14:43:08Z | P | P | P |
| W057 | C067 | build/tooling | B | 2026-08-13T14:44:41Z | N | N | N |
| W058 | C068 | build/tooling | B | 2026-06-23T12:16:29Z | P | P | P |
| W059 | C069 | build/tooling | B | 2021-12-22T00:50:33Z | P | P | P |
| W060 | C070 | build/tooling | B | 2026-05-11T22:04:10Z | P | P | P |
| W061 | C073 | configuration | B | 2026-08-05T06:15:07Z | N | N | N |
| W062 | C074 | configuration | C | 2022-09-27T14:12:39Z | P | P | P |
| W063 | C076 | configuration | B | 2026-07-27T09:02:37Z | N | N | P |
| W064 | C077 | configuration | C | 2024-05-02T09:28:30Z | P | P | P |
| W065 | C078 | configuration | B | 2026-03-22T20:54:53Z | P | P | P |
| W066 | C079 | configuration | B | 2023-03-01T06:42:06Z | P | P | P |
| W067 | C080 | configuration | B | 2022-04-30T16:31:47Z | P | P | P |
| W068 | C081 | configuration | A | 2025-01-12T18:28:12Z | P | P | P |
| W069 | C082 | configuration | C | 2026-02-25T07:06:59Z | P | P | P |
| W070 | C083 | configuration | B | 2017-04-16T05:53:38Z | P | P | P |
| W071 | C085 | API/error semantics | B | 2020-05-30T13:14:00Z | P | P | P |
| W072 | C086 | API/error semantics | B | 2026-08-13T01:49:41Z | N | N | N |
| W073 | C087 | API/error semantics | B | 2026-08-11T10:12:14Z | N | N | N |
| W074 | C088 | API/error semantics | B | 2026-03-28T09:39:57Z | P | P | P |
| W075 | C089 | API/error semantics | A | 2025-03-05T20:49:51Z | P | P | P |
| W076 | C090 | API/error semantics | B | 2024-10-23T20:46:02Z | P | P | P |
| W077 | C091 | API/error semantics | B | 2023-08-09T13:06:24Z | P | P | P |
| W078 | C092 | API/error semantics | B | 2026-04-10T10:28:43Z | P | P | P |
| W079 | C094 | API/error semantics | B | 2016-10-23T16:40:37Z | P | P | P |
| W080 | C095 | API/error semantics | A | 2026-05-14T18:38:59Z | P | P | P |
| W081 | C097 | other | B | 2022-03-10T13:18:40Z | P | P | P |
| W082 | C098 | other | B | 2024-11-01T07:25:09Z | P | P | P |
| W083 | C099 | other | A | 2026-04-29T04:51:50Z | P | P | P |
| W084 | C100 | other | A | 2025-07-02T09:54:17Z | P | P | P |
| W085 | C101 | other | B | 2026-07-09T20:08:33Z | P | P | P |
| W086 | C102 | other | B | 2015-07-21T21:32:11Z | P | P | P |
| W087 | C104 | other | B | 2026-07-22T21:31:14Z | N | N | P |
| W088 | C105 | other | B | 2023-10-17T07:35:57Z | P | P | P |
| W089 | C106 | other | B | 2026-02-12T07:50:30Z | P | P | P |
| W090 | C107 | other | B | 2026-08-18T22:14:56Z | N | N | N |

## Summary — release-date flags

```text
created_at range across the 90 workloads:
  min 2013-11-26T12:51:17Z (W040)
  max 2026-08-21T15:17:39Z (W015)
  90/90 workloads have a created_at timestamp; 0 missing.

M1 gpt-5.6-sol (release 2026-07-09):
  PRE_RELEASE_TEMPORAL_OVERLAP        : 70
  POST_RELEASE_NO_EXACT_TEXT_TEMPORAL_OVERLAP : 20

M2 gpt-5.6-luna (release 2026-07-09):
  PRE_RELEASE_TEMPORAL_OVERLAP        : 70
  POST_RELEASE_NO_EXACT_TEXT_TEMPORAL_OVERLAP : 20

M3 deepseek-v4-flash (release 2026-07-31, official changelog pin):
  PRE_RELEASE_TEMPORAL_OVERLAP        : 76
  POST_RELEASE_NO_EXACT_TEXT_TEMPORAL_OVERLAP : 14
```

## Secondary summary — knowledge-cutoff flags

```text
M1 gpt-5.6-sol (cutoff 2026-02-16):
  PRE_CUTOFF_TEMPORAL_OVERLAP         : 54
  POST_CUTOFF_NO_EXACT_TEXT_TEMPORAL_OVERLAP : 36

M2 gpt-5.6-luna (cutoff 2026-02-16):
  PRE_CUTOFF_TEMPORAL_OVERLAP         : 54
  POST_CUTOFF_NO_EXACT_TEXT_TEMPORAL_OVERLAP : 36

M3 deepseek-v4-flash:
  knowledge cutoff CUTOFF_NOT_PUBLISHED — no secondary cutoff flags are
  computed; if an official cutoff pin is obtained before freeze, the
  audit is updated by an additive revision.
```

## No-temporal-overlap subsets (release-date, per model)

```text
M1 gpt-5.6-sol (20 tasks): class B=15, A=5, C=0; domains=9 (all)
M2 gpt-5.6-luna (20 tasks): class B=15, A=5, C=0; domains=9 (all)
M3 deepseek-v4-flash (14 tasks): class B=11, A=3, C=0; domains=8
  (data-structure/algorithm absent)

No gold-C task falls entirely after any model's release date.
```

## Interpretation and limitations

```text
- The audit is temporal only. It does NOT and cannot establish whether
  any P-flagged issue was actually present in a training corpus.
- P-flagged tasks are NOT excluded from the evaluation; the audit exists
  to report the risk surface, and results are reported with this table
  as context.
- The release date is a conservative upper bound on the training window
  and is NOT the training cutoff; the secondary cutoff flags give the
  stricter view where officially published.
- DeepSeek's release date is pinned from the official API changelog
  (Date: 2026-07-31 / DeepSeek-V4-Flash Update), not inferred from the
  DeepSeek-V4-Flash-0731 version suffix. DeepSeek publishes no knowledge
  cutoff as of 2026-08-25; the secondary flag is CUTOFF_NOT_PUBLISHED.
- M3 `deepseek-v4-flash` is a provider serving slug, not an immutable
  versioned API slug (DeepSeek does not expose a `-0731` API slug). The
  audit pins the release date from the official changelog and the
  documented backend version (DeepSeek-V4-Flash-0731); no claim of
  backend immutability is made. Official DeepSeek sources are re-checked
  before the first M3 run and at the end of the execution window; a
  documented backend-version change during execution triggers
  HOLD_M3_MODEL_VERSION_CHANGED and stops subsequent M3 runs pending
  protocol-owner review (see MODEL-MANIFEST.md VERSIONING EXCEPTION).
- A planned descriptive robustness note: where sample size permits, the
  co-primary metrics are reported overall AND restricted to the N subset
  (release-date flags) as a descriptive sensitivity only, not as a
  pre-registered primary.
- All release dates/cutoffs are re-verified at freeze.
```

## NOT authorized by this draft

```text
freeze of this audit                    : NOT AUTHORIZED
model runs / first model output         : NOT AUTHORIZED (not even a
                                         single W001 test request)
exclusion of any workload based on this audit : NOT AUTHORIZED without a
                                                 separate owner decision
any change to Dataset A/B gold          : PROHIBITED
```

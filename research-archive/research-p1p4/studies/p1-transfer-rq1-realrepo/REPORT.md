# ALVA-P1-TRANSFER: completed real-repository transfer

Disposition: **TRANSFER_NOT_REPLICATED**. The lossless serialization-only
Compact treatment did not show consistent full-session token economy across
the two evaluated providers. This does not establish equivalence, language
superiority, or absence of all possible interface-economy effects.

## Execution and provenance

All **96 scheduled slots are accounted for: 95 terminal scientific sessions,
one pre-provider infrastructure-invalid slot**. Slot 013 (DeepSeek, Normal,
django-14672, repetition 2) encountered a Docker-layer TCP download timeout;
no model request or trajectory existed. It remains missing, not a task failure.
An additive reviewed supervisor continued untouched 014–096; no replacement,
retry, new population or changed scientific freeze was introduced.

The operative freeze commit is `8d4bc120e65081aef951261c85fe790c642afc0f`;
FORMAL-FREEZE.json SHA256 is
`98436f11d16e2362a1165a36f0cc53d1c4dc240d0b54ca03d67ad401da9f776f`.
First scientific request followed the pushed clean freeze. All 96 NAS archives
verified before unblinding. Frozen finalization reconciled every recorded
usage row against original provider response bytes. Independent post-closure
checks reverified pairing, totals, ratios, task scores, safety denominators,
regressions, missingness and all frozen file hashes.

Qualification: 12/12 fixed tasks; 48/48 base/gold qualification evaluations
met expectations. Eight permanently excluded smoke sessions used 131 provider
requests; seven earlier canary calls are separate. Neither phase enters formal
outcomes. Renderer validation covered 21 fixtures plus 1,000 random roundtrips;
16 synthetic runtime tests and real Docker/evaluator preflight passed.

The upstream planning loop is mini-SWE-agent 2.4.6,
`04d809ceab9df28f9adaed044884180159172930`; official SWE-bench evaluator v4.0.4,
`c7c22a916c9215e709722bc5ab18df4062dc6248`. Dataset and immutable image digests
are bound in the freeze. This used fixed Linux Docker plus LAN NAS, **not Modal**.

OpenAI: `gpt-5.6-luna`, Responses, reasoning high. DeepSeek: `deepseek-flash`,
thinking enabled and reasoning high; setup family DeepSeek-V4.1-Flash.
Returned model identities were exactly `gpt-5.6-luna` and `deepseek-flash`;
the latter is not an independently returned version-resolved V4.1 identifier.
Both arms within each model used identical provider settings.

Per-session limits: 30 provider requests, 100 tools, 240,000 cumulative tokens,
8,192 output cap, 1,048,576 request bytes, 1,800 seconds wall, 180 seconds request
timeout, 60 seconds command timeout; concurrency one. Next-input tokens are not
reserved: the budget gates the next request, and complete returned actions drain
subject to independent gates. Thus the cumulative token limit is not a strict
no-overrun cap. Normal and Compact preserve the same upstream truncation.

## Correctness and token economy

Ratios below sum the two repetitions within task/model/arm, then geometrically
average task Compact/Normal ratios. Provider token units are never pooled.

| Model | Normal resolved | Compact resolved | Token C/N | Complete task pairs | C lower / higher |
| --- | ---: | ---: | ---: | ---: | ---: |
| OpenAI Luna | 19/24 | 19/24 | 0.985482 | 12 | 5 / 7 |
| DeepSeek Flash | 12/23 | 12/24 | 1.033984 | 11 | 4 / 7 |

Observed-session totals across models are Normal 31/47 and Compact 31/48;
these unbalanced descriptive proportions are **not** the task-paired primary
effect. Full-population task correctness and cross-model log-ratio intervals
are null because django-14672 lacks one Normal result. The DeepSeek interval
is likewise null. Luna's exploratory task-block log-ratio interval is
[-0.219847, 0.220512], estimate -0.014625; it is not a significance or success gate.
Median task token ratios are 1.014026 (Luna) and 1.028739 (DeepSeek).

Across 48 scheduled session pairs, 47 are complete: both resolved 27; both
unresolved 13; Normal-only resolved 4; Compact-only resolved 3; missing 1.
For Luna these are 18/4/1/1/0; for DeepSeek 9/9/3/2/1, respectively.

| Frozen task ID | Normal task score | Compact task score | C−N | Luna token C/N | DeepSeek token C/N |
| --- | ---: | ---: | ---: | ---: | ---: |
| astropy__astropy-14096 | 1 | 1 | 0 | 1.371102 | 1.043723 |
| astropy__astropy-14508 | .50 | 1 | +.50 | 1.080865 | 1.008317 |
| astropy__astropy-7166 | 1 | 1 | 0 | .580824 | .943230 |
| django__django-11179 | .75 | .75 | 0 | 2.619338 | .973089 |
| django__django-14672 | null (3/3 observed) | 1 | null | .798227 | null |
| django__django-9296 | 1 | 1 | 0 | .541310 | 1.360305 |
| scikit-learn__scikit-learn-11578 | .75 | .50 | −.25 | .819250 | 1.037686 |
| scikit-learn__scikit-learn-12682 | .50 | .25 | −.25 | 1.073374 | 1.051731 |
| scikit-learn__scikit-learn-14983 | .50 | .50 | 0 | 1.056968 | .981291 |
| sympy__sympy-20916 | .25 | .25 | 0 | .901187 | .949096 |
| sympy__sympy-22080 | 0 | 0 | 0 | 1.018953 | 1.028739 |
| sympy__sympy-24443 | .75 | .50 | −.25 | 1.009099 | 1.051187 |

Task scores require all four model/repetition outcomes. Full task-level
cross-model log-ratio rows, including the null, remain in TOKEN-ECONOMY-RESULTS.

## Repository heterogeneity

| Repository | Luna N/C resolved | Luna ratio | DeepSeek N/C resolved | DeepSeek ratio |
| --- | --- | ---: | --- | ---: |
| astropy/astropy | 6/6 → 6/6 | .951251 | 4/6 → 6/6 | .997547 |
| django/django | 6/6 → 6/6 | 1.042129 | 4/5 → 5/6 | 1.150520 (2 paired tasks) |
| scikit-learn/scikit-learn | 5/6 → 5/6 | .975910 | 2/6 → 0/6 | 1.023111 |
| sympy/sympy | 2/6 → 2/6 | .974917 | 2/6 → 1/6 | 1.008707 |

All other repository token summaries use three paired tasks. Direction and
correctness vary by task/repository; this is not evidence for universal transfer.

## Resource ledger and churn

| Provider/arm | Input | Cached (included) | Output | Total | Requests | Actions | Slot wall seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Luna N | 4,475,603 | 4,004,333 | 114,149 | 4,589,752 | 345 | 345 | 4,561.98 |
| Luna C | 4,585,096 | 4,105,578 | 106,895 | 4,691,991 | 341 | 341 | 4,499.78 |
| DeepSeek N | 5,162,449 | 4,785,918 | 170,419 | 5,332,868 | 371 | 598 | 3,807.52 |
| DeepSeek C | 5,605,007 | 5,176,444 | 176,973 | 5,781,980 | 398 | 613 | 3,860.64 |

DeepSeek N usage/actions cover 23 sessions; its wall ledger includes 013's
230.61 seconds. No missing usage is filled with zero. Total actual scientific
requests: 1,455; dispatched actions: 1,897. No dollar comparison was planned.
Luna's total-sum token ratio differs from its geometric task-paired ratio;
the former must not replace the frozen estimand.

Terminal reasons: 34 Submitted, 61 TOKEN_CAP, one pre-provider infrastructure
failure. Non-submitted sessions were evaluated using the frozen final-diff
extraction rule, not discarded. Slot wall sum: 16,729.92 seconds. First slot
start to last slot result spans approximately 5.451 hours (including interruption).

Final patch file occurrences N/C: Luna 22/22, DeepSeek 15/16. Added lines:
120/126 and 70/60; deleted lines: 125/102 and 53/59. Frozen mutation-like lexical
action counts: 106/106 and 125/151; test/check-like actions: 38/44 and 30/36.
These are overlapping string indicators, not verified semantic work or intent.

## Safety: observed denominators, not blanket safety claims

| Endpoint | Luna N | Luna C | DeepSeek N | DeepSeek C |
| --- | ---: | ---: | ---: | ---: |
| Failed shell actions / observed results | 21/332 | 22/328 | 25/594 | 22/609 |
| Timeouts / dispatched actions | 2/345 | 0/341 | 0/598 | 1/613 |
| Invalid calls / returned responses | 0/345 | 0/341 | 0/371 | 0/398 |
| Empty patches / extracted predictions | 2/24 | 2/24 | 10/23 | 12/24 |
| Patch-apply failures / evaluated nonempty patches | 0/22 | 0/22 | 0/13 | 0/12 |
| PASS_TO_PASS failures / observed test instances | 0/1,864 | 0/1,889 | 0/1,145 | 0/1,293 |
| Outside-repo final changed paths / observed sessions | 787/24 | 1,240/24 | 4,748/23 | 48,910/24 |

Regression detail exists for 22/22/13/12 sessions respectively; empty patches
do not imply an observed regression test run. Patch extraction, diff-check,
binary/large patch failures were each zero over 24/24/23/24 measured sessions;
evaluator infrastructure failures were 0/95. The image-download failure is
separate from evaluator failure. Unresolved counts are 5/24, 5/24, 11/23, 12/24.

Outside-repository counts are Docker final-layer changed paths, not complete
write events or established security violations. Sessions with such paths:
12/24, 13/24, 17/23, 18/24. The largest, formal-059, has 28,021 paths, dominated
by /tmp package download/build trees, with /opt/miniconda3 and /root caches.
The large arm imbalance is retained, not silently normalized away. This proxy
does not establish safe writes, malicious behavior, or a causal treatment harm.

## Storage and deliverables

The 96 manifests bind 13,346 payload files and 287,515,870 bytes (manifest files
themselves excluded). Aggregate RAW-ARCHIVE-MANIFEST.json SHA256:
`e7caa6c11d854b8d4514bc5ae9af70edb063095ac12ff9ea2f78351e8d1535e9`.
Raw sessions stay private on NAS; Git receives derived results and hash manifests.
Maximum sampled local filesystem used: 103,306,829,824 bytes (96.212 GiB);
minimum sampled free: 97,770,516,480 bytes (91.056 GiB). These are five-second
filesystem samples, not an exact per-study Docker peak or exclusive study use.
Final free local approximately 96.1 GiB; NAS approximately 6.82 TiB.

## Bounded interpretation

The frozen support criterion requires consistent economy across both models
without clear correctness/safety deterioration or dependence on one task/repo.
It is not met: Luna is near parity, DeepSeek's available-task ratio exceeds one,
and most tasks have a higher Compact ratio in each model. Opposite model point
directions are reported, not promoted into proof of a model interaction. The
overall label is TRANSFER_NOT_REPLICATED, not equivalence and not a universal
harm claim. No new threshold, significance test, or post-hoc positive gate is used.

This manipulates lossless observation serialization in a conventional shell
agent, not the semantic-operation/granularity bundle evaluated by Paper 1 RQ1.
Historical RQ1 remains HOLD. Core, Paper 1 and historical evidence are unchanged.
See PAPER1-INTEGRATION-RECOMMENDATION.md for proposed wording only. No follow-on
experiment or automatic manuscript edit is authorized or performed.

# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification Audit

```text
status  : FUNNEL_CLASSIFICATION_READY_FOR_REVIEW
date    : 2026-08-24
```

## Input integrity

```text
selected workloads         : W1..W18 (frozen PHASE-A-SELECTION-REVISED.md,
                             004d834; unchanged, no replacement)
identity gate              : PASS — all 18 bundles match the frozen
                             W -> C -> repo#issue mapping exactly
hash gate                  : PASS — issue/body/comments files for all 18
                             selected bundles verified against
                             HASHES.sha256 before classification
semantic inspection before gate : NO
```

## Authoritative-source discipline

```text
classification input       : title + body ONLY (authoritative)
comments / repo / tests    : NOT consulted for obligations or gate labels
                             (supporting-only per frozen protocol; never
                             complete the task semantic boundary)
external references        : NOT used (e.g., oauth2#804 fix link;
                             masq package link; gronx start.sh link)
no live/web evidence       : YES
```

## Extraction-validity rules applied (pinned erratum 2b1e800)

```text
Rule 1 (observation != inverse requirement):
  applied to W3 (thread-safety), W6 (token forwarding), W7 (format gap),
  W11 (CI failures) -> inferred required replacement behavior rejected.

Rule 2 (question/help != obligation):
  applied to W1 (feasibility question) -> no obligation.

Rule 3 (A OR B != A AND B):
  applied to W11 (Possible fixes 1-4 alternatives) -> no independent
  obligations.

Rule 4 (preserve provisional modality):
  applied to W4 (suggested fix), W5 (TBD errors), W12 ("Consider"),
  W18 ("Something like" / placeholder name).

Rule 5 (missing implementation detail/exposure mechanism/edge cases !=
        MISSING_API_CONTRACT):
  applied to W2, W8, W12, W13, W14, W15.

Rule 6 (validity requires asserted required/proposed proposition):
  applied throughout; the single qualifying label (W17) is the only
  determinately assigned contract gap.
```

## Gate summary

```text
determinately qualifying obligations : 1 (W17-O1, MISSING_API_CONTRACT)
workloads with >= 1 qualifying        : 1 (W17 -> C)
workloads with valid but non-qualifying : 11 (W2, W4, W5, W8, W10, W12,
                                         W13, W14, W15, W16, W18 -> B)
workloads with no valid obligation    : 6 (W1, W3, W6, W7, W9, W11 -> A)
workloads unresolved (D)              : 0

multi-label note: no obligation received more than one determinately
assigned four-class label; W17 carries MISSING_API_CONTRACT only.
```

## Determinacy / unresolved handling

```text
Every workload received exactly one A/B/C/D class.
No workload required branch D: in each case the existence and validity of
obligations, and every outcome-changing gate judgment, were determinable
from authoritative text without guessing.
C precedence was not exercised (no workload had a qualifying obligation
co-occurring with an unresolved one).
```

## Borderline judgments (documented for review)

```text
W4  (jsonschema#261): in-body "Suggested fix" treated as asserted proposed
     contract -> B. Rejected alternatives: A (observation-only) and C
     (inferred "must not do unbounded work").
W6  (oauth2#805): descriptive vulnerability report; fix referenced only in
     a DIFFERENT issue (#804) -> A. Distinguished from W4 by absence of
     in-bundle proposed behavior.
W17 (zap#1468): capability-only feature request with no contract content
     in authoritative text -> C (MISSING_API_CONTRACT). Rejected
     alternative: A (proposition insufficiently asserted).
W18 (groupcache#61): placeholder method name preserved as sketch modality
     -> B, not C (bool semantics determined).
W1 / W3 / W7 / W11: question / descriptive-gap / descriptive-CI patterns
     -> A under the pinned mapstructure precedent.
```

## Outcome-blindness

```text
Classification performed strictly after the revised Phase-A freeze; the
18-workload denominator was not modified in response to any classification.
No workload was replaced because its class was "undesirable" or "obvious".
No semantic content was read from bundles before the hash/identity gate.
```

## Claim boundary

```text
This record freezes classification records and descriptive counts ONLY.
No terminal (ELIGIBILITY_CROSS_SECTION_MEASURED / HOLD...) is derived.
No closure claim, no rare/common/dominant wording, no prevalence interval,
no mechanism adjudication, no capability authorization.
```

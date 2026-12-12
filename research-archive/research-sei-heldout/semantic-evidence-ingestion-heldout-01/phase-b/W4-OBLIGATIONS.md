# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B: W4 Obligations

```text
workload   : W4
candidate  : C04 — gookit/validate#232
title      : Question：在使用struct方法验证一个struct A的时候，其中一个成员a是另一个struct B组成的slice，那如何设置a的tag来调用B的validate验证
bundle     : phase-a/bundles/C04 (whole-bundle DC88A3E4E61A727E…)
hash gate  : PASS
```

## Extracted obligations

```text
NONE.
```

The title and body are a usage question ("how should the tag be set to
invoke B's validation?"). No correctness-relevant semantic proposition is
asserted: no bug, no required behavior, no feature obligation. Per the
frozen extraction rules, obligations are not invented from questions.

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a/bundles/C04/issue/issue.json` (title) | NON_NORMATIVE (usage question) |
| body | `phase-a/bundles/C04/issue/body.txt` | NON_NORMATIVE (usage question) |
| comments | `phase-a/bundles/C04/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a/bundles/C04/repo/tree.tar` | SUPPORTING_ONLY |

## Dedup record

No obligations; dedup not applicable. W4 has zero obligations and will be
NON-CODEABLE under the frozen eligibility rules (Phase C1).

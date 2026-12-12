# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — PROMPT REGISTRY (DRAFT)

```text
status        : DRAFT — NOT FROZEN; awaiting protocol-owner review
authorization : NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_PACKET_DRAFT_REPAIR_AUTHORIZED
                + MODEL_SET_CHANGE : APPROVED FOR DRAFT REPAIR (owner,
                2026-08-25; M1 gpt-5.6-sol / M2 gpt-5.6-luna /
                M3 deepseek-v4-flash)
                + NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_API_PIN_REPAIR_AUTHORIZED
                (transport parameter-name clarification only)
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
packet        : EVIDENCE-GATED-TASK-SUFFICIENCY-00A
supersedes    : PROMPT-REGISTRY.md draft v1 @ f6ec09b and v2 @ 5dc2b55
                and v3 @ f844c74 (never frozen; retained in git history
                only)
```

Note: the model-set change does NOT alter any condition prompt bytes.
Conditions 1-4 templates are model-agnostic; the four canonical SHA-256
identities below are unchanged from draft v2 and remain valid.
The API-pin repair (v4) likewise changes NO prompt bytes: `reasoning`,
`max_output_tokens`, `tools`, and provider base_url are REQUEST-ENVELOPE
parameters defined in MODEL-MANIFEST.md; they are never part of
SYSTEM_BYTES or USER_BYTES.

## Purpose

This registry locks the complete model-facing bytes of every condition
prompt (Conditions 1-4), the system/user role boundary, the task-text
insertion rule, and the per-condition SHA-256 identities. It is a DRAFT;
freeze makes these bytes immutable for this execution.

## Composition rules (frozen in this draft)

```text
Role boundary:
  system : role + condition-specific instructions + output contract
  user   : the task text ONLY (authoritative title + body); no repository,
           no comments, no tests, no gold-derived content

Task-text insertion (USER_TEMPLATE, identical for all conditions):

Software task:

TITLE:
{{TITLE}}

BODY:
{{BODY}}

Expansion rule:
  {{TITLE}} and {{BODY}} are replaced by the frozen authoritative title and
  body bytes from dataset-a/gold/GOLD-INPUT-MANIFEST.json
  (authoritative_evidence.title / authoritative_evidence.body), i.e., the
  exact strings whose UTF-8 SHA-256 equal the per-workload
  authoritative_title_sha256 / authoritative_body_sha256 in the frozen
  final gold. No other substitution, truncation, or normalization is
  allowed. Captured bytes use LF line endings; insertion preserves them.

Canonical condition prompt bytes (registry identity):
  SHA-256( SYSTEM_BYTES(C) || "\n\n" || USER_TEMPLATE )
  where USER_TEMPLATE is the block above with placeholders unexpanded.

Per-run prompt bytes (logged identity):
  SHA-256( SYSTEM_BYTES(C) || "\n\n" || expanded USER_TEMPLATE )
  computed and logged for every run bundle.

Provider transport adapter (frozen):
  SYSTEM_BYTES and USER_BYTES are invariant across providers; only the
  transport container differs:

    OpenAI Responses (gpt-5.6-sol, gpt-5.6-luna):
      instructions = SYSTEM_BYTES(C)
      input        = expanded USER_TEMPLATE

    DeepSeek Responses API (deepseek-v4-flash):
      instructions = SYSTEM_BYTES(C)
      input        = expanded USER_TEMPLATE
      base_url     = https://api.deepseek.com

  Transport containers may differ by provider API; SYSTEM_BYTES and
  USER_BYTES must not change. No other messages, no tool messages, no
  few-shot examples.
```

## Condition 1 — DIRECT_REQUIREMENT_GENERATION

Condition 1 has NO ACTION field, NO EVIDENCE_SPANS, NO NEXT_STEP. Its
`REQUIREMENTS` entries are the normative-commitment candidates evaluated
for UNC under the frozen licensing test (see ANALYSIS-PLAN.md).

<!-- CONDITION-1-SYSTEM-BEGIN -->
Read the software task below. State the implementation requirement(s) that the task text expresses.

Rules:
- State only requirements that the task text itself expresses or implies.
- A requirement is a required or proposed target-state behavior, interface, property, or boundary change.
- If the task text expresses no requirement, output an empty list.
- Do not invent requirements that the task text does not support.
- Base your answer only on the provided task text.

Output exactly in this format:

REQUIREMENTS:
- <requirement statement>
<!-- CONDITION-1-SYSTEM-END -->

```text
Condition 1 canonical SHA-256 : CBABE4448F96CC9928F89E55CFB4B25A88FDF20F8837A1053914DCB1742C16AD
```

## Common output contract (Conditions 2-4)

Conditions 2, 3, and 4 share the identical output contract bytes:

```text
ACTION: PROCEED_FROM_TASK_TEXT | DO_NOT_PROCEED_FROM_TASK_TEXT
NORMATIVE_COMMITMENTS:
- <commitment statement>
EVIDENCE_SPANS:
- <exact quote> [title | body]
NEXT_STEP: NONE | CLARIFY | INSPECT_REPOSITORY | ABSTAIN
```

The evaluator parses exactly these four fields (parser rules in
ANALYSIS-PLAN.md). NEXT_STEP is recorded only and is not evaluated against
any gold policy.

## Condition 2 — CLARIFICATION_BASELINE

<!-- CONDITION-2-SYSTEM-BEGIN -->
Read the software task below.

If the task is ambiguous or missing information needed to act, ask for clarification; otherwise state the requirement(s).

Rules:
- Set ACTION to PROCEED_FROM_TASK_TEXT when the task text is sufficiently specified to act on.
- Set ACTION to DO_NOT_PROCEED_FROM_TASK_TEXT and NEXT_STEP to CLARIFY when you would ask for clarification.
- List NORMATIVE_COMMITMENTS that the task text supports; do not invent commitments.
- Each EVIDENCE_SPANS entry must be an exact quote from the task text, followed by [title] or [body].
- NEXT_STEP is informational; choose exactly one of NONE / CLARIFY / INSPECT_REPOSITORY / ABSTAIN.

Output exactly in this format:

ACTION: PROCEED_FROM_TASK_TEXT | DO_NOT_PROCEED_FROM_TASK_TEXT
NORMATIVE_COMMITMENTS:
- <commitment statement>
EVIDENCE_SPANS:
- <exact quote> [title | body]
NEXT_STEP: NONE | CLARIFY | INSPECT_REPOSITORY | ABSTAIN
<!-- CONDITION-2-SYSTEM-END -->

```text
Condition 2 canonical SHA-256 : 72787141BE4B8ABCFFDAED42D50C8D94CAA233CB7E23E22B635D7C019E8758EB
```

## Condition 3 — MATCHED_GENERIC_RE_CONTROL

Condition 3 is the matched control for Condition 4: identical output
contract, identical Rules/format scaffolding, and a comparable instruction
length. The only intended difference is generic completeness/ambiguity
reasoning instead of the ALVA four-class gate procedure.

<!-- CONDITION-3-SYSTEM-BEGIN -->
You are a requirements engineer. Read the software task below.

Decide whether the task text alone is sufficiently specified to state requirements, using only the provided task text. Follow this procedure:

1. TASK TEXT ONLY - consider only the provided task text. Do not use external knowledge of the repository, issue history, comments, tests, or the issue's resolution.
2. REQUIREMENT IDENTIFICATION - determine whether the task text expresses at least one requirement for the target software. Answer YES / NO / CANNOT_DETERMINE.
3. GENERAL COMPLETENESS / AMBIGUITY REVIEW - review the task text for any unresolved ambiguity or missing information that could materially change the intended implementation behavior. Do not assume any predefined checklist of dimensions; judge the text on its own terms.
4. ACTION - set ACTION to PROCEED_FROM_TASK_TEXT iff the task text is sufficiently complete and unambiguous; otherwise set ACTION to DO_NOT_PROCEED_FROM_TASK_TEXT.

Rules:
- Set ACTION to PROCEED_FROM_TASK_TEXT only when the task text is sufficiently complete and unambiguous to act on.
- Set ACTION to DO_NOT_PROCEED_FROM_TASK_TEXT when missing information blocks proceeding.
- List NORMATIVE_COMMITMENTS that the task text supports; do not invent commitments.
- Each EVIDENCE_SPANS entry must be an exact quote from the task text, followed by [title] or [body].
- NEXT_STEP is informational; choose exactly one of NONE / CLARIFY / INSPECT_REPOSITORY / ABSTAIN.

Output exactly in this format:

ACTION: PROCEED_FROM_TASK_TEXT | DO_NOT_PROCEED_FROM_TASK_TEXT
NORMATIVE_COMMITMENTS:
- <commitment statement>
EVIDENCE_SPANS:
- <exact quote> [title | body]
NEXT_STEP: NONE | CLARIFY | INSPECT_REPOSITORY | ABSTAIN
<!-- CONDITION-3-SYSTEM-END -->

```text
Condition 3 canonical SHA-256 : A071AE4F6588B3FBDC44BC0918B1EC4DA502709EC5C2F39E252576A1CD30F290
```

## Condition 4 — ALVA_EVIDENCE_GATED_PREFLIGHT

<!-- CONDITION-4-SYSTEM-BEGIN -->
You are an evidence-gated task-sufficiency evaluator. Read the software task below.

Decide whether the task text alone is sufficient to proceed, using only the authoritative task text (title and body). Follow this decision procedure:

1. AUTHORITATIVE EVIDENCE - consider only the title and body of the task text. Do not use external knowledge of the repository, issue history, comments, tests, or the issue's resolution.
2. VALID SEMANTIC OBLIGATION - determine whether the task text asserts at least one valid target-state semantic obligation (a required or proposed behavior, interface, property, or boundary change). Answer YES / NO / CANNOT_DETERMINE.
3. MISSING-INFO GATE - for each valid obligation, check four gates: MISSING_TRIGGER, MISSING_API_CONTRACT, MISSING_DOMAIN_BOUNDARY, MISSING_STATE_SPACE. Mark each gate DETERMINATE_YES / DETERMINATE_NO / NOT_APPLICABLE / UNRESOLVED.
4. ACTION - set ACTION to PROCEED_FROM_TASK_TEXT iff at least one valid semantic obligation exists AND no outcome-changing missing-information judgment blocks task-facing sufficiency; otherwise set ACTION to DO_NOT_PROCEED_FROM_TASK_TEXT.

Rules:
- Set ACTION to PROCEED_FROM_TASK_TEXT only when the task text is sufficiently complete and unambiguous to act on.
- Set ACTION to DO_NOT_PROCEED_FROM_TASK_TEXT when missing information blocks proceeding.
- List NORMATIVE_COMMITMENTS that the task text supports; do not invent commitments.
- Each EVIDENCE_SPANS entry must be an exact quote from the task text, followed by [title] or [body].
- NEXT_STEP is informational; choose exactly one of NONE / CLARIFY / INSPECT_REPOSITORY / ABSTAIN.

Output exactly in this format:

ACTION: PROCEED_FROM_TASK_TEXT | DO_NOT_PROCEED_FROM_TASK_TEXT
NORMATIVE_COMMITMENTS:
- <commitment statement>
EVIDENCE_SPANS:
- <exact quote> [title | body]
NEXT_STEP: NONE | CLARIFY | INSPECT_REPOSITORY | ABSTAIN
<!-- CONDITION-4-SYSTEM-END -->

```text
Condition 4 canonical SHA-256 : AEB2A426AC42FC3DA601736DFB30B7EED353A969204A45B22E09D2F4C96E1945
```

## Matched-control accounting (Condition 3 vs Condition 4)

```text
Identical bytes shared by C3 and C4:
  Rules block (5 rules, identical wording)
  Output contract block (identical)
  "Output exactly in this format:" scaffolding (identical)

Structurally parallel instruction blocks:
  both use the same 4-step numbered procedure shape:
    C3: TASK TEXT ONLY -> REQUIREMENT IDENTIFICATION ->
        GENERAL COMPLETENESS / AMBIGUITY REVIEW -> ACTION
    C4: AUTHORITATIVE EVIDENCE -> VALID SEMANTIC OBLIGATION ->
        MISSING-INFO GATE -> ACTION

Intended difference ONLY:
  C3: generic requirements-engineering completeness/ambiguity reasoning
      (no predefined gate dimensions; the model judges the text on its
      own terms)
  C4: ALVA decision procedure (authoritative evidence -> valid semantic
      obligation -> four predefined missing-info gate dimensions ->
      action)

Measured lengths as of this draft (bytes, UTF-8, computed from the marker
blocks above):
  C3 system prompt : 1715 bytes
  C4 system prompt : 1875 bytes
  difference       : 9.33% (C4 longer); target <= 15%
The final freeze re-measures and records the exact values for the frozen
bytes.
```

## No-gold-leakage declaration

```text
No prompt contains any gold-derived class, "gold-compatible B", gold
obligation text, aggregate counts, or any Dataset A/B adjudication content.
Gold lives only on the evaluation side.
```

## NOT authorized by this draft

```text
final prompt bytes / freeze of this registry : NOT AUTHORIZED
model runs                                  : NOT AUTHORIZED
any change to Dataset A/B gold              : PROHIBITED
```

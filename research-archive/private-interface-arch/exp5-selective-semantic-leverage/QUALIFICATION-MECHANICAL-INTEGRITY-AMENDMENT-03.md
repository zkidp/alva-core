# QUALIFICATION MECHANICAL INTEGRITY AMENDMENT 03

Status: DRAFT FOR PROTOCOL-OWNER REVIEW

Amendment to: `simulation/qualify_candidate.py`, `simulation/e5_gate_checkers.py`,
`simulation/run_mechanical_i1_i8.py` plus a new immutable corpus identity
binding artifact and regression tests.

## 1. Background (discovery evidence)

C001 mechanical run 01 (local, mechanical-only, no verdict) produced:

```text
I1  PASS
I2  PASS
I3  INVALID RESULT — harness derivation defect (12 phantom identifiers)
I4  DIAGNOSTIC PASS ONLY — frozen SHA binding absent from freeze record
I5  PASS
I6  PASS (3x 076eb105...)
I7  PASS
I8  PASS (both variants BUILD ok -> target predicate FAIL -> rc 1)
```

Both findings are qualification implementation/binding defects, not C001
semantic failures. C001 candidate disposition remains UNDECIDED.

## 2. Defect A — I3 load-bearing identifier derivation

The frozen I3 definition is:

> "Every load-bearing identifier named in the statement must also be present
> in the fixture. Pure structural check; no semantic judgment."

The prior implementation derived identifiers as
`statement_words ∩ obligation_span_words`, which treats obligation-span prose
words (`Do`, `after`, `any`, `behavior`, ...) as identifiers and requires them
verbatim in the fixture. This is wider than the frozen definition and produced
12 phantom missing identifiers on the real C001 package.

### Amendment 03 I3 semantics (unchanged scientific meaning)

```text
1. Load-bearing identifiers are the backtick-delimited code identifiers named
   in the authoritative statement ONLY.
2. Deterministic spelling normalization: camelCase -> snake_case, lowercased
   (Packed -> packed; AwaitingCourier -> awaiting_courier;
   courierRequested -> courier_requested).
3. The fixture is lexical-tokenized and normalized with the SAME rule.
4. Each normalized statement identifier must exist in the normalized fixture
   token set.
5. Forbidden: synonym mapping, semantic alias, candidate-specific whitelist,
   reviewer/operator manual mapping, and obligation-prose words participating
   in identifier derivation.
6. true/false are classified as literals, not identifiers; they are excluded
   from derivation.
```

## 3. Defect B — I4 frozen corpus identity binding

The frozen I4 rule requires the corpus to be a frozen artifact whose raw-bytes
SHA is verified before parsing, using the frozen corpus SHA. The prior
normative path read `governance_freeze["prior_task_corpus_sha256"]`, a field
that does not exist in the frozen governance freeze record.

The corpus file itself has been frozen since `e7a4c0f` (28 tasks) and is
unchanged at the governance freeze commit `60ed2c3`:

```text
path                    exp5-selective-semantic-leverage/E5-PRIOR-TASK-FRESHNESS-CORPUS.json
git blob object ID      2cf9af8f615e9dd2f2f745c104a3839857e635fd
canonical raw SHA-256   f728505458502f2de869713990a8fa5d5d7b124a9a686446b6d9efa8098207fe (LF blob bytes)
historical host CRLF    e32ef6730ecfcd444e5fab0f0019644cad38ce48352ee1db2d081953cc4f3648 (provenance only)
classification          LINE_ENDING_ONLY
```

### Amendment 03 I4 semantics (unchanged scientific meaning)

```text
1. New immutable binding artifact E5-PRIOR-TASK-FRESHNESS-CORPUS-IDENTITY-BINDING-01.json
   carries the canonical identity (path, canonical_commit, git blob object ID,
   canonical raw SHA-256, classification, normative byte rule).
2. The qualifier reads the binding artifact, NOT the absent freeze-record field.
3. Normative I4 input is EXACT_CANONICAL_GIT_BLOB_BYTES: the exact LF git blob
   bytes, rematerialized via `git cat-file blob <blob_id>`.
4. The I4 checker hashes the raw bytes and compares to canonical_raw_sha256
   before parsing; CRLF or any other byte variant FAILS (no auto-normalization).
5. The runner verifies repo identity fail-closed: `canonical_commit:path` and
   `HEAD:path` must both resolve to the bound git blob object ID (no content
   drift since freeze), and the corpus file must exist.
6. Threshold remains 0.80 per-task bigram overlap.
```

## 4. Relationship to Amendment 02

Amendment 02 remains PASS / CLOSED. Its package-loader, I5 binary-safe scan,
I6/I8 WSL workspace handling, I7 self-entry exclusion, and tree-hash algorithm
continue to apply. The incidental record
`additional_mechanical_validation.i3 = PASS` in the Amendment 02 freeze record
is SUPERSEDED AS NON-REPRODUCIBLE INCIDENTAL VALIDATION EVIDENCE by the real
C001 mechanical run 01. The Amendment 02 freeze record bytes are NOT modified.

## 5. Scope

```text
A. I3 explicit structural-token derivation (backtick tokens only)
B. deterministic identifier spelling normalization (camelCase -> snake_case)
C. I4 corpus identity binding artifact + normative canonical bytes
D. qualification harness plumbing for A/B/C (qualify_candidate.py,
   run_mechanical_i1_i8.py, e5_gate_checkers.py)
E. corresponding regression tests
```

Not in scope and unchanged:

```text
G1-G8 definitions/meanings     UNCHANGED
I1-I8 scientific meanings      UNCHANGED
I4 threshold (0.80)            UNCHANGED
I5 leakage rules               UNCHANGED
I6 repeat count (3)            UNCHANGED
I8 wrong-variant count (2)     UNCHANGED
binary identity                UNCHANGED (eeb8d437... / 0.14.1-preview.2)
verifier predicates            UNCHANGED
C001 statement / artifacts     UNCHANGED (no A/B/C edits)
seed / selection / model       NOT AUTHORIZED
```

## 6. Required regression tests

```text
I3
  prose words "after"/"behavior"/"transition" are not identifiers
  Packed -> packed PASS
  AwaitingCourier -> awaiting_courier PASS
  courierRequested -> courier_requested PASS
  a real explicit backtick identifier missing from fixture -> FAIL
  no synonym matching (courierRequested cannot match courier_assigned)
  no candidate-specific mapping (generic normalization only)

I4
  binding artifact missing fields -> FAIL CLOSED
  binding path/blob identity wrong -> FAIL
  exact canonical corpus bytes -> SHA PASS
  CRLF/noncanonical raw bytes -> SHA FAIL
  corpus modified one byte -> FAIL
  threshold still 0.80
  corpus content / 28-task universe unchanged

End-to-end
  full existing suite PASS (no frozen gate semantics weakened)
```

## 7. Post-implementation execution order

```text
Amendment 03 implementation
  -> regression PASS
  -> protocol-owner review + Amendment 03 freeze record
  -> exact canonical corpus rematerialization
  -> fresh I1-I8 full rerun (all eight gates, single clean packet)
  -> 8/8 PASS ? QUALIFICATION AUTHORIZED : handle real failing gate
```

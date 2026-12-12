# QUALIFICATION REVIEWER-C PACKET INTERFACE AMENDMENT 05

Status: DRAFT FOR PROTOCOL-OWNER REVIEW

Amendment to: `simulation/qualify_candidate.py` and
`simulation/test_qualify_candidate.py`.

## 1. Background (discovery evidence)

Normative qualification run 02
(`candidates/C001/NORMATIVE-QUALIFICATION-RUN-C001-FINAL.json`, SHA-256
`26e4b269...`) produced `UNQUALIFIED` at the G1-G8 gate:

```text
reason = "gate set is not exactly G1..G8"
```

The real frozen Reviewer-C packet (`c39f4b5`) uses the frozen schema:

```text
top-level verdict_summary = "ALL_G1_G8_PASS"
top-level gates           = list of 8 items, gate G1..G8, verdict PASS each
```

The prior qualifier hard-coded the older synthetic shape:

```python
records = reviewer_c_gates.get("gate_records", {})
if set(records) != set(GATE_IDS):
    FAIL
```

so the real packet yielded an empty dict and failed. This is a packet-shape
adapter defect, not a Reviewer-C substantive failure. Run 02 disposition:

```text
RUN02 = NON_BINDING_DIAGNOSTIC
qualification_effect = NONE
C001 disposition = UNDECIDED
```

Run 02 reaching G1-G8 also confirms Amendment 04 eliminated the ROLE-A/B
short-circuit.

## 2. Parser semantics

`_verify_reviewer_c_gates()` validates the REAL frozen packet mechanically
(no substantive G1-G8 re-judgment):

```text
reviewer_c_gates["gates"] must be a list

len(gates) == 8

gate IDs exactly {G1,G2,G3,G4,G5,G6,G7,G8}
  no missing, no extra, no duplicate

per item:
  candidate_id == expected candidate
  verdict == "PASS"
  evidence present
  artifact_hashes_used present (dict)

top-level:
  candidate_id == expected candidate
  verdict_summary == "ALL_G1_G8_PASS"
```

`verdict_summary` is a consistency cross-check, not a substitute for
per-gate verdicts:

```text
8 individual PASS + wrong summary  => FAIL
summary PASS + one individual FAIL => FAIL
```

No `gate_records` compatibility shim is added to the packet; no fallback.

## 3. Scope

```text
A. _verify_reviewer_c_gates() adapter for the real frozen Reviewer-C packet
B. normative qualifier plumbing (pass candidate_id)
C. regression tests
```

Unchanged:

```text
REVIEWER-C-GATES.json               UNCHANGED (bytes untouched)
Reviewer-C verdicts/evidence        UNCHANGED
C001 artifacts                      UNCHANGED
A/B/C freezes                       UNCHANGED
G1-G8 scientific meanings           UNCHANGED
I1-I8                               UNCHANGED (mechanical_i1_i8() untouched)
Amendment 02 / 03 / 04              UNCHANGED / CLOSED
seed / selection / model            NOT AUTHORIZED
```

## 4. Required regression tests

```text
real c39f4b5 C001 packet -> PASS
gates not a list          -> FAIL
missing G8                -> FAIL
extra G9                  -> FAIL
duplicate G4              -> FAIL
any verdict = FAIL        -> FAIL
top-level verdict_summary mismatch -> FAIL
top-level candidate_id mismatch     -> FAIL
per-gate candidate_id mismatch      -> FAIL
missing evidence                    -> FAIL
missing artifact_hashes_used        -> FAIL

full existing suite continues PASS
```

## 5. Post-implementation execution order

```text
Amendment 05 implementation
  -> full regression PASS
  -> real c39f4b5 packet parser preflight PASS
  -> protocol-owner review of implementation SHA
  -> single-file Amendment 05 freeze record
  -> protocol-owner review of freeze SHA
  -> fresh normative qualify_candidate.py rerun
  -> program-produced QUALIFIED / UNQUALIFIED
  -> STOP
```

The post-freeze I1-I8 8/8 packet remains FINAL; no additional mechanical-only
round is run (the normative rerun re-executes I1-I8 after the Reviewer-C gate
passes).

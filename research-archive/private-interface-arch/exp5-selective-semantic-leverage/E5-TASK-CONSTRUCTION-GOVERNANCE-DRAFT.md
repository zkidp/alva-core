# E5 Task-Construction Governance (draft for freeze)

> Date: 2026-08-31
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Authority: P0-22-SENSITIVITY-REVIEW-CLOSURE.md §5
> Final design: 120 applicable + 48 neutral = 168 formal tasks; 1008 sessions

## 1. Purpose

This packet freezes **how** the 168 fresh E5 tasks are authored, qualified,
replaced, and admitted, before any candidate content exists. It prevents
outcome-dependent discretion once construction is under way (e.g. changing
admission rules because a later slot is hard to fill).

Formal candidate admission is NOT authorized by this document; it is the
output of the deterministic admission procedure defined here, to be executed
only after this governance is frozen and any independent role attestations are
recorded.

## 2. Final task slots and quotas (frozen by E5-TASK-COUNT-FREEZE-AM01)

```text
applicable (120):
  set_effect               40
  rename_entity            40
  migrate_signature        40

  per family intent quota:
    single-intent          20
    mixed-intent           20

neutral (48):
  low coordination         16
  middle coordination      16
  high coordination        16

total formal tasks         168
arms                       2 (TEXT, HYBRID)
replicates per task-arm    3
formal model sessions      1008
```

Every applicable task is assigned exactly one affordance family
(set_effect / rename_entity / migrate_signature) and exactly one intent class
(single / mixed). Every neutral task is assigned exactly one coordination
level (low / middle / high). A slot is a (kind, family-or-level, intent)
triple; no task may occupy two slots.

## 3. Author A / Author B / Reviewer C roles

### 3.1 Independence

```text
Author A: creates the task statement and the visible/task-facing assets.
Author B: independently creates the hidden verifier and the reference
          solution, without seeing Author A's statement or assets.
Reviewer C: independently audits the frozen pair, without seeing either
          author's solution path, and issues the admission verdict.
```

No single agent or human may hold two of the three roles for the same task.
Authors A and B work from the same frozen task slot specification and the same
frozen domain pool, but must not share drafts before the commit-reveal step.
Reviewer C must not see hidden verifier internals before admission; they
verify external observable behavior only.

### 3.2 Independence attestation

Before any task content is created, each role holder records a signed or
hashed attestation:

```text
role
task-slot range
commit-reveal hash of any pre-registered material
statement that no draft was shared with the other role before reveal
```

Attestations are committed before Author A starts the first task.

## 4. Construction order (behavior first)

1. Freeze the task slot table (this document) and the domain pool.
2. Author A writes the task statement: observable behavior only, no
   implementation path, no affordance-family names where avoidable, no E5
   simulation or sensitivity content.
3. Author B, blind to A's statement, writes the hidden verifier and reference
   solution from the slot spec.
4. Commit-reveal: both authors' artifacts are committed, hashed, and revealed
   simultaneously.
5. Reviewer C audits the revealed pair.
6. Qualification runs only external, deterministic checks.
7. Admission is granted only by the deterministic procedure in §8.

## 5. Domain and content constraints

```text
- tasks are fresh; they must not replicate E4, 00A, 00B, or any prior task
  content by structure
- task difficulty comes from semantic correctness (what must change together,
  boundary behavior), not from API recall
- sensitivity results must not be used as task-specific construction input
- no task may encode the expected experimental outcome
```

## 6. Reserve and replacement rules

Before construction starts, the packet must define:

```text
reserve pool size per slot class (e.g. >= 2 per slot)
replacement trigger: verifier invalid, statement ambiguous after blind
  re-check, or admission gate failure
replacement order: deterministic (pre-locked order, not chosen by difficulty)
replacement provenance: every replacement recorded with the original slot
  and the reason, without deleting the rejected artifact
```

The reserve pool is constructed under the same authoring rules and is hashed
before any primary slot admission.

## 7. Concordance gates G1-G8

Every task must pass all of the following before admission:

```text
G1 statement bytes identical to frozen TASK-STATEMENTS.json entry
G2 slot assignment matches the frozen quota table exactly
G3 hidden verifier validates the reference solution
G4 hidden verifier rejects at least one mutation class (not vacuous)
G5 visible assets consistent with the statement (no contradiction)
G6 no prior-task structural clone (fingerprint check)
G7 no sensitivity/outcome leakage in task bytes
G8 deterministic verifier: same result across repeated runs
```

Each gate record includes the artifact hash and the checker that produced it.

## 8. Deterministic admission procedure

```text
1. Sort slots by pre-locked deterministic order (slot id).
2. For each slot, apply G1-G8 in order; any failure routes to the
   pre-locked replacement rule.
3. A slot is admitted only when all gates pass for a task whose
   slot assignment is exactly that slot.
4. The admitted set is committed with the full gate record and hashes.
5. A slot that cannot be filled after the reserve pool is exhausted is
   recorded as HOLD_SLOT_UNFILLED; it is not silently substituted with a
   task from another slot.
```

No human or agent may waive a gate after seeing results. A gate change
requires a protocol amendment before the affected slot is evaluated again.

## 9. Stop boundaries

```text
governance preparation      : AUTHORIZED (this draft)
formal candidate admission  : NOT YET (requires this packet frozen)
model calls                 : NOT AUTHORIZED
```

## 10. Open items for freeze

```text
- exact role-holder identities / attestation mechanism
- task statement schema and TASK-STATEMENTS.json format
- domain pool manifest
- reserve pool size and pre-locked replacement order
- G1-G8 checker implementations
- commit-reveal tooling (hash + simultaneous reveal)
```

These are defined in the freeze revision of this packet, not during
construction.

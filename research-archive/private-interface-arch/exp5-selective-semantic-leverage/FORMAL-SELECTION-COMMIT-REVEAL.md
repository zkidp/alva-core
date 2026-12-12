# E5 formal-selection commit-reveal procedure

> Date: 2026-08-31
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Normative source: E5-PREREGISTRATION-DRAFT.md Section 7.

## 1. Overview

The E5 formal set is selected deterministically from qualified candidates
within each stratum using a secret seed committed before any candidate content
and revealed after candidate bytes and qualification decisions are frozen.
No author or reviewer may hand-pick the formal set.

## 2. Commitment (before authoring)

An independent protocol owner (not Author A/B/C) generates a 256-bit seed from
an OS cryptographic random source and freezes only the public commitment:

```text
SHA256("E5-FORMAL-SELECTION-SEED-v1\n" + lowercase_seed_hex)
```

The seed remains confidential in independent custody through authoring,
candidate-byte freeze, qualification, and qualification-decision freeze.

## 3. Chronology

```text
freeze IDs + stratum slots + secret-seed commitment
  -> author content into assigned slots
  -> freeze candidate bytes
  -> qualification (G1-G8 + I1-I8)
  -> freeze qualification decisions
  -> reveal and verify seed
  -> deterministic formal selection
```

Hash equality without chronology is insufficient; the custody artifact
timestamps must show commitment preceded authoring and reveal followed
qualification-decision freeze.

## 4. Reveal and selection

The protocol owner reveals the 64-character lowercase seed hex. The commitment
is verified, then qualified candidates within each stratum are ordered by
ascending:

```text
SHA256("E5-FORMAL-SELECTION-v2\n" + lowercase_seed_hex + "\n" + candidate_id)
```

The first `quota(stratum)` qualified candidates form the formal set; the
remaining qualified candidates in the same order form the stratum reserve
sequence. Hash ties are broken by ascending UTF-8 candidate ID.

## 5. Custody artifact schema

```text
seed_commitment
commitment_timestamp
protocol_owner_identity
candidate_bytes_freeze_sha
qualification_freeze_sha
seed_reveal
reveal_timestamp
commitment_verified = true
```

## 6. Quota failure

If any stratum has fewer qualified candidates than its frozen quota:

```text
HOLD_E5_FORMAL_STRATUM_QUOTA_UNSATISFIABLE
```

No borrowing across strata; no silent quota relaxation.

## 7. Replacement

Reserve substitution is permitted only before the first formal model call,
only for a documented post-selection qualification or integrity failure, and
only by taking the next candidate in the affected stratum's frozen reserve
order. After the first formal model call, no replacement is permitted.

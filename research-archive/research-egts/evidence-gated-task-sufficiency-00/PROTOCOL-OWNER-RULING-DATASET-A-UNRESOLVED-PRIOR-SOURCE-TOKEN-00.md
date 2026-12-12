# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Protocol-Owner Ruling

```text
ruling : PROTOCOL_OWNER_RULING_DATASET_A_UNRESOLVED_PRIOR_SOURCE_TOKEN_00
date   : 2026-08-24
scope  : Dataset A prior-source identity classification only
```

## Ruling

```text
A frozen source-universe token that:

  1. failed repository resolution at its historical acquisition point;
  2. produced no candidate workload;
  3. produced no repository/issue byte capture;
  4. has no authoritative GitHub repository ID in frozen evidence;

is classified as:

  UNRESOLVED_PRIOR_SOURCE_TOKEN

and NOT as:

  PRIOR_REPOSITORY_IDENTITY
```

`mileusna/ical` meets these conditions. Its historical execution record is
`repository not found (404) -> NO_CANDIDATE`; it did not establish a workload,
bundle, semantic inspection, or authoritative repository identity.

## Dataset A prior partition

```text
PRIOR_REPOSITORY_IDENTITIES
  = 74 authoritative GitHub repository IDs

UNRESOLVED_PRIOR_SOURCE_TOKENS
  = { mileusna/ical }
```

The authoritative novelty gate is:

```text
unique proposed repository IDs = 108

proposed repository IDs
intersect
PRIOR_REPOSITORY_IDENTITIES
= EMPTY
```

The unresolved token also receives this conservative guard:

```text
normalized proposed_slug != unresolved prior token
normalized canonical_full_name != unresolved prior token
```

This guard prevents explicit token reuse only. It is not repository-identity
evidence and is not used as a name-based substitute for the ID novelty gate.

## Claim boundary

```text
No claim is made about the hypothetical historical GitHub identity, if any,
of mileusna/ical. No identity is inferred from names, search results, or
supporting material.
```

The permitted terminal is:

```text
PASS_BOUNDED_IDENTITY_NOVELTY_WITH_1_UNRESOLVED_PRIOR_SOURCE_TOKEN
```

This ruling does not authorize Dataset A enumeration, semantic reading, gold
adjudication, Dataset B seed acquisition, or model runs.

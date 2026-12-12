# NORMATIVE-BOUNDARY-REPLICATION-00 — W4 Obligation Extraction (Revised)

```text
workload   : W4
candidate  : C04 — pquerna/otp#115
title      : Document the behavior of secret For GenerateCodeCustom
hash gate  : PASS
```

## Extracted obligations (revised)

### W4-O1

```text
statement:
  The base32-encoding requirement of the `secret` parameter of
  GenerateCodeCustom must be made explicit in the documentation.

missing-info labels:
  none qualifying — this is a documentation/surfacing obligation; the
  base32 contract itself is determined.

gate result: DOES NOT QUALIFY
```

### alternative_solution_note

```text
The helper suggestion (auto-converting a secret to base32) is an
ALTERNATIVE remedy to the documentation requirement ("A OR B"), NOT an
independent atomic obligation. It does not enter the obligation
denominator.
```

## Gate

```text
1 valid atomic obligation; 0 qualifying
-> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```

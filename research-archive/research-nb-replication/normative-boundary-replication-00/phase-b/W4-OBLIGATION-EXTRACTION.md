# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase B: W4 Obligation Extraction

```text
workload   : W4
candidate  : C04 — pquerna/otp#115
title      : Document the behavior of secret For GenerateCodeCustom
bundle     : phase-a/bundles/C04
hash gate  : PASS
```

## Authoritative semantics (title + body)

```text
The `secret` type is described only as string without mentioning that it
must be base32-encoded. The base32-encoding requirement must be made
explicit (rather than requiring users to read the code); alternatively a
helper could convert the secret to base32.
```

## Extracted obligations (atomic; frozen authoritative order)

### W4-O1

```text
statement:
  The documentation of the `secret` parameter of GenerateCodeCustom must
  explicitly state that the secret must be base32-encoded.

authoritative source(s): title; body (paragraph 1-2)

missing-info labels:
  none qualifying — this is a documentation-surfacing obligation; the
  base32 contract itself is determined (stated in the issue). No
  determinately missing four-class label.

gate result: DOES NOT QUALIFY
```

### W4-O2

```text
statement:
  A helper should be provided that converts a user-provided secret into
  base32 encoding (so users do not have to perform the encoding manually).

authoritative source(s): body (paragraph 2, parenthetical)

missing-info labels:
  MISSING_API_CONTRACT   (qualifying)
    - the helper's API-level behavior is required, but its operation/
      interface contract (name, signature, input/output, error handling)
      is not determined.

gate result: QUALIFIES
```

## Gate

```text
2 extracted obligations; qualifying = W4-O2;
first qualifying in frozen authoritative order = W4-O2 -> primary = W4-O2
```

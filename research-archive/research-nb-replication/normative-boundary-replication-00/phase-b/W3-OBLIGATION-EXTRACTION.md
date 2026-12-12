# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase B: W3 Obligation Extraction

```text
workload   : W3
candidate  : C03 — hashicorp/go-multierror#146
title      : Use canonical license text
bundle     : phase-a/bundles/C03
hash gate  : PASS
```

## Authoritative semantics (title + body)

```text
The license file in this repo differs from the official MPL-2.0 text, which
confuses our license checker. Could it be updated to the official text? The
official plain text is the one at [Mozilla MPL 2.0 URL].
```

## Extracted obligations (atomic; frozen authoritative order)

### W3-O1

```text
statement:
  The repository's license file must be updated to the official MPL-2.0
  plain text (the canonical text identified by the referenced URL),
  replacing the non-canonical text.

authoritative source(s): title; body
supporting source(s)   : comments c1/c2; repo snapshot

missing-info labels:
  none qualifying — the required outcome (use the official MPL-2.0 text,
  identified by the referenced URL) is determined; no determinately missing
  four-class label (no missing trigger, domain boundary, state space, or
  API contract).

gate result: DOES NOT QUALIFY
```

## Gate

```text
1 extracted obligation; 0 qualifying
-> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```

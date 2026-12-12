# TITLE-LICENSE STAGE — SEMANTIC REVIEW ERRATUM

```text
status        : ADDITIVE REVIEW ITEM — does NOT modify frozen title-license
                records (TITLE-LICENSE-RECORDS.json etc.)
date          : 2026-08-25
authorization : protocol-owner semantic review (TITLE_LICENSE_SEMANTIC_AGGREGATE
                NOT YET FULLY ACCEPTED)
```

## Purpose

`verify_title_license.py` PASS is a structural/provenance verification: it
re-derives inputs, coverage, decision-token validity, record merge, counts,
and hashes. It does NOT re-adjudicate whether each title actually licenses the
frozen O*. This erratum records protocol-owner semantic review items against
the descriptive aggregate. It cannot change the Dataset B quota terminal
(see DATASET-B-QUOTA-HOLD.md), because that terminal rests on the
configuration upper bound built from B059 and B062 only.

## Flagged decisions

```text
B183 — title: "Fix new errorprone warnings across java-json-tools"
       frozen O*: "The repository should pull in errorprone 2.4.0 locally
       and commit fixes so the new errorprone is clean."
       current decision: TITLE_LICENSES_O
       review concern: the title does not license the "errorprone 2.4.0"
       component of the frozen O*; under the frozen criterion (same
       target-state commitment, same subject AND required behavior) the
       title alone may not fully license the same O*.

B176 — title: "Request to update child dependency github.com/kr/pretty to a
       maintained version"
       frozen O*: "The github.com/kr/pretty dependency should be reviewed and
       updated to the latest stable release."
       current decision: TITLE_LICENSES_O
       review concern: same boundary class — title vs O* specificity
       ("maintained version" vs "latest stable release").
```

## Consequences

- The descriptive aggregate may be revised (e.g., 17/49 -> 16/50) after
  protocol-owner adjudication of this erratum. No revision is made here.
- The quota terminal is unaffected: configuration's decision-independent
  upper bound of <= 2 survivors (B059 and B062 excluded) holds regardless of
  how B183/B176 or any other borderline decision is resolved.

## Discipline

- Frozen title-license artifacts are NOT modified by this erratum.
- Any corrected decisions require a separate protocol-owner-authorized
  descriptive-count revision.
- O-SPAN / S-SPAN / A-C / naturalness / first-4-per-domain remain
  NOT AUTHORIZED.

# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W12

```text
workload  : W12
candidate : C14
source    : google/wire#242
domain    : build/tooling
bundle    : phase-a/bundles/C14
hash gate : PASS (issue/body/comments verified before classification)
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED
```

## Authoritative semantics (title + body)

```text
title : Consider a mechanism to permit automatically binding a type to
        interfaces it implements
body  : Feature request. For interfaces and implementations that are
        unambiguous ("there is only one concrete type from the provider
        list that matches the interface being resolved"), wire.Bind should
        not be needed; wire.Bind can still resolve ambiguous cases. Go
        resolves interfaces by method signatures. Example provided. "If
        there is agreement on the feature I can dig into the code..."
```

## Candidate atomic obligations

### W12-O1

```text
statement:
  wire should automatically bind a concrete type to an interface it
  implements when exactly one concrete type from the provider list matches
  the resolved interface (unambiguous match), without requiring wire.Bind;
  wire.Bind remains available for ambiguous cases.

validity:
  VALID (proposed).
  Concrete proposed semantic proposition asserted in the "Describe the
  solution you'd like" section. Rule 4: provisional modality ("Consider",
  "If there is agreement") preserved — this is a proposal, not a hard
  requirement; Rule 6 accepts proposed propositions.
```

## Gate trace (W12-O1)

```text
MISSING_TRIGGER         : NOT DETERMINATE — trigger specified (unambiguous
                          match: exactly one concrete provider type
                          matching the resolved interface).
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE — domain specified (interfaces /
                          implementations in the wire.Build provider list;
                          Go method-signature matching).
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : NOT DETERMINATE — proposed behavior specified
                          (auto-bind; Bind for ambiguity); exact
                          pointer/value receiver method-set rules are
                          implementation detail (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate; none qualifies -> B
```

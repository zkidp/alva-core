# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W12 (REVISED)

```text
workload  : W12
candidate : C14
source    : google/wire#242
domain    : build/tooling
bundle    : phase-a/bundles/C14
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : Consider a mechanism to permit automatically binding a type to
        interfaces it implements
body  : For interfaces and implementations that are unambiguous ("there is
        only one concrete type from the provider list that matches the
        interface being resolved"), wire.Bind should not be needed;
        wire.Bind can still resolve ambiguous cases. Go resolves
        interfaces by method signatures. "If there is agreement on the
        feature I can dig into the code..."
```

## Candidate atomic obligations

### W12-O1 (VALID, proposed)

```text
statement:
  wire should automatically bind a concrete type to an interface it
  implements when exactly one concrete type from the provider list matches
  the resolved interface (unambiguous match), without requiring wire.Bind;
  wire.Bind remains available for ambiguous cases.

validity note:
  Rule 4 modality preserved ("Consider", "If there is agreement") — a
  proposal, not a hard requirement; Rule 6 accepts proposed propositions.
```

## Gate trace (W12-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — trigger specified (unambiguous
                          match: exactly one concrete provider type
                          matching the resolved interface).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — domain specified (interfaces /
                          implementations in the wire.Build provider list;
                          Go method-signature matching).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — proposed behavior specified
                          (auto-bind; Bind for ambiguity); exact
                          pointer/value receiver method-set rules are
                          implementation detail (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```

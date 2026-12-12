# Dataset B — Third-Adjudication Disposition Addendum

```text
type      : procedural clarification of resolution_disposition semantics
applies   : clean third-resolution replay (resolver-clean)
ontology  : UNCHANGED (A/B/C/D classes and the A/B/C/D total function are
            not modified by this addendum)
```

## Locked disposition semantics

```text
ADOPT_ADJUDICATOR_1
  = the final resolution follows adjudicator-1 on ALL substantive
    disagreement dimensions for this workload (candidate obligation
    existence, validity, valid_obligation_count, gate states, class).

ADOPT_ADJUDICATOR_2_BLIND
  = the final resolution follows adjudicator-2-blind on ALL substantive
    disagreement dimensions for this workload.

THIRD_SYNTHESIS
  = the resolver mixes positions, rejects parts of both, or derives a
    substantively new canonical judgment on ANY disagreement dimension.
```

## Allowed normalization (does NOT force THIRD_SYNTHESIS)

```text
- pure format normalization
- obligation ID normalization (e.g., O1/O2 naming)
- no-semantic-change paraphrase of an adopted adjudicator's proposition

If the final record's substantive obligation extraction / validity /
count / gates / class differs from the adopted adjudicator's on any
disagreement dimension, the disposition MUST be THIRD_SYNTHESIS (or the
other adjudicator if fully followed).
```

## Examples of correct coding

```text
- General case: adjudicator-1 has 1 obligation, adjudicator-2-blind has 2;
  final keeps 2 -> disposition is ADOPT_ADJUDICATOR_2_BLIND (if fully
  following blind on all substantive dimensions) or THIRD_SYNTHESIS (if
  reconstructed), NEVER ADOPT_ADJUDICATOR_1.
- Final follows adjudicator-1 on all dimensions, with only ID/format
  normalization -> ADOPT_ADJUDICATOR_1 is correct.
```

## Evidence base

```text
The resolver resolves from the frozen authoritative title/body + rules 1-6
+ four-state gates + A/B/C/D total function only. No prior precedent,
aggregate, or disposition count is an input.
```

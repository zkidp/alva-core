# BEHAVIORAL-ABSTRACTION-00 — Phase A Erratum (pre-implementation)

```text
discovered_by     = independent frozen-source review
discovered_before = any workload implementation

W2 issue = acceptance assumed input-relative output ordering that SPEC had
           not explicitly frozen; fixed by adding R11 to W2/SPEC.md
           (records preserve relative input order within canonical/rejected).
W1 issue = two incorrect traceability references to the empty-input rule R7
           (W1-07, W1-10); corrected to the rules actually exercised.

expected outputs changed     = NO (42/42 unchanged, verified against 90ee092)
workload identities changed  = NO
selection changed            = NO
protocol/gates changed       = NO
compiler changed             = NO
behavioral evidence observed = NO
```

## Effect on hashes

Only three artifact hashes changed (W1 acceptance rule annotations, W2 SPEC
R11, W2 acceptance rule annotations). Inputs, expected outputs, and case
counts are unchanged. The superseding freeze is `PHASE-A-FREEZE.md` (v2),
which references the original `90ee092` freeze and this erratum.

# V2 Reviewer Amendment 01

Status: `PROSPECTIVE_NARROW_REVISION_AUTHORIZED`
Review disposition: `V2 DESIGN REVIEWER GATE = HOLD / NARROW REVISION REQUIRED`

This amendment is prospective and occurs before task generation, pilot,
formal execution, or any SS1/SS2/SS3 V2 model outcome.

## Authorized changes

1. Replace researcher-chosen secret seeds with a prospectively frozen public
   entropy event and a deterministic per-study SHA-256 derivation.
2. Require disjoint construction and oracle implementation paths, prohibit
   reference-tree/expected-source comparison by the behavioral oracle, and add
   zero-model oracle mutation qualification.
3. Add an exact operative protocol resolver and define SS3-V2 replicate
   aggregation directly as session → interleaving mean → task mean.
4. Clarify that SS1-V2 estimates the compact interface bundle, not the isolated
   effect of serialization format.

## Explicitly unchanged

- SS1/SS2/SS3 research questions, SESOIs and arm definitions;
- planned formal and pilot sample sizes;
- candidate capacities and deterministic membership order;
- common-binary strategy and its current HOLD;
- additive preservation of all historical evidence;
- zero authorization for generator implementation, task generation, model
  calls, pilot or formal execution.

The original review-bound design manifest remains historical evidence. A new
R2 manifest must bind all amended bytes; it does not overwrite the original.

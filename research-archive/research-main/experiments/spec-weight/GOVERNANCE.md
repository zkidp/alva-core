# SPEC-WEIGHT Governance

> Status: **FROZEN** (2026-08-22). Scope: the SPEC-WEIGHT research line.
> These rules may not be relaxed by anyone, including the agent, without a
> new evidence packet.

## Core principle

> **Phase 1 does not modify the compiler. First prove that the existing
> specification layer carries enough load-bearing, decidable, repeatable
> information. Only a SPEC-WEIGHT-00 GO permits implementing static contract
> discharge.**

## Frozen rules

```text
1. Historical failures generate hypotheses only.
2. No capability is implemented before SPEC-WEIGHT-00 GO.
3. Existing mechanisms must be checked before opening a feature candidate.
4. newtype is CLOSED:
   named single-field records already provide nominal distinction.
5. payload variants remain NO-GO under LANGUAGE-EVIDENCE-01.
6. No G6 failure may be repaired by adding a contract after observing it.
7. Only contracts present before the failing run count as evidence.
8. UNKNOWN is a valid checker outcome.
9. Static discharge must never reject UNKNOWN.
10. Historical migration claims are descriptive, not causal.
11. "failure conservation" terminology is prohibited.
12. No agent/control-plane endpoint changes are part of this study.
```

## Pre-gate expressibility check

Every candidate capability, before entering an evidence gate, must first be
checked against **existing language mechanisms**:

```text
can the language already express this?
  yes -> EXISTING_MECHANISM; the friction is a modeling/use problem
         until independent evidence says otherwise
  no  -> then and only then does an evidence gate apply
```

`newtype` is the first instance of this rule (see
`EXISTING-MECHANISMS.md`).

## Scope boundary

- In scope (after GO): restricted contract discharge as a compiler semantic
  feedback layer only; new diagnostics
  (`E_CONTRACT_PRE_REFUTED` / `E_CONTRACT_POST_REFUTED` /
  `E_CONTRACT_INV_REFUTED`) surfaced through the existing
  `check_transaction` path.
- Explicitly out of scope in this line: new AEP tools, newtype, payload
  variants, runtime enforcement changes as a treatment, any change to the
  frozen FORMAL-72 / CONFIRMATORY-01 / LANGUAGE-EVIDENCE-01 results.
- Runtime enforcement (if ever hardened) must be identical across both arms
  of any future experiment; it can never be a treatment difference.

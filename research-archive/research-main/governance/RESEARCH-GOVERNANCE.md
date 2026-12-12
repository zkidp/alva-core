# Research Governance — Evidence-Bound Development Rule

> Status: **FROZEN**（adopted at CONFIRMATORY-01 closure, 2026-08-19/20）.
> Scope: governs **semantic capability work** on Alva. Capability-neutral
> hardening is not governed by this rule (see §3).

## 1. Core rule

> **No semantic capability work without a new evidence packet.**

Before adding any of the following, the author must answer: *"which new
independent held-out failures support it?"* If the answer cannot name the
evidence packet, the work is not written.

In-scope (requires an evidence packet):

```text
wiring API
change-impact API
verification guard
new construction primitive
A1 / change-completeness intervention
any new RFC-0009-class capability
```

## 2. Reopen gate (pre-locked, unchanged from CONFIRMATORY-01)

An intervention may only be reopened when **all** of the following hold for a
new, independent evidence source:

```text
≥3 independent tasks
+ same recurring failure shape
+ decisive missing information is compiler-known
+ measurable repeated cost/error
+ current RFC-0005..0008 + Layer A stack cannot expose it
```

Sources of new evidence: a new held-out suite, real maintenance tasks, a
different model, a different harness, or larger repositories — observed
naturally, not manufactured to "prove" a hypothesis.

## 3. What remains allowed without a new evidence packet

Capability-neutral hardening only:

```text
registry → agent docs auto-generation
CI / reproducibility
telemetry
extractor schema / null handling
runner fail-closed behavior
artifact provenance
test / harness hygiene
public research package polishing
```

These do not tune semantic behavior to this outcome and therefore cannot
contaminate the next semantic hypothesis.

## Addendum 2026-08-22 — case study vs population coding

> Amended by the SPEC-WEIGHT-00 close (blind recoding of all 136 runs).

```text
Case studies generate mechanism hypotheses only.
Population coding tests distributional claims.
```

No distributional claim about the residual failure profile may be drawn
from a small set of interpretable case studies; it must be tested on the
full run population with blinded coding before it is reported.

## 4. Method checklist (lessons carried forward)

```text
repeated runs must be retained (single runs are too unstable)
task-level paired unit; never treat sessions as n
practical threshold must account for baseline ceiling
sensitivity must explicitly simulate tie rate
hidden verifier requires a contract-observability audit
mechanism improvement is not efficacy
post-hoc residuals must be split by ownership:
  compiler-known / spec-known / runtime-known / hidden-only
"no new intervention" is a legitimate and important result
```

## 5. Current locked state (CONFIRMATORY-01 closure)

```text
RFC-0005..0008 + Layer A   IMPLEMENTED · mechanism supported ·
                          AVCR uplift NOT supported · efficiency supported (descriptive)
RFC-0009                  NO-GO
A1 / change completeness  PROMISING BUT NOT DOMINANT · DEFERRED
semantic integration      REAL RESIDUAL CLUSTER · HETEROGENEOUS OWNERSHIP ·
                          NO SINGLE COMPILER GAP
agent-side verification   I4-Q NOT SUPPORTED · I4-S PLAUSIBLE · NOT PROMOTED
control-plane stack       FROZEN
```

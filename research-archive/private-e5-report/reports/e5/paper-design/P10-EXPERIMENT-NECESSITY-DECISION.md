# P10 — Experiment-Necessity Decision

**Record:** `E5_P10_EXPERIMENT_NECESSITY_DECISION_01`.

**Decision: A. PAPER 1 IS SUPPORTABLE WITHOUT A NEW EXPERIMENT.**

## Basis

1. **The paper's primary contribution is methodological and bounded.** Paper 1 proposes an executable operationalization of treatment fidelity for agent semantic-tool experiments and demonstrates it on the completed E5 program (three families → three treatment states). That claim is supported by existing evidence: mechanical canonical-valid/‑invalid executor probes (C0), realized-treatment censuses from frozen transcripts, obligation-level rescoring under a frozen protocol (P2/P3), and the confirmatory record (result index SHA `8d65809d…`).
2. **Every hostile-review criticism resolves with wording, not data.** The twelve major risks in `P10-MAJOR-RISKS.md` were audited: each is answered by an existing bounded claim or a specified wording downgrade in `P10-CLAIM-REVISION-MEMO.md`. No criticism identified a missing evidentiary claim that the current evidence cannot support in bounded form.
3. **The one candidate experiment would not support Paper 1's claims even if run.** The only design that could separate the migrate causal alternatives is a repaired-migrate interaction study. P7's matched-pair power analysis concluded that study is underpowered at plausible interaction magnitudes (δ = 0.10) and expensive at feasible power (≈1,152 formal sessions at δ = 0.20), giving decision B (underpowered / too expensive); the study remains NOT AUTHORIZED. Paper 1 makes no causal claim about a functioning migrate treatment, so no missing claim depends on that experiment.
4. **The bounded positive claim is already ceiling-scoped.** The rename efficiency result is explicitly a correctness-ceiling, recorded-interaction-burden, ALVA-scoped descriptive finding. A non-ceiling replication would be needed only if the paper were repositioned as a general efficiency paper — a different paper, not Paper 1 as framed.

## Boundary conditions (when the decision would change to B)

The decision is conditional on the V1 revisions specified in `P10-CLAIM-REVISION-MEMO.md`:

- If Paper 1 claims the framework is validated beyond ALVA (generality), a second-program application becomes necessary → B (targeted replication on a second model/program).
- If Paper 1 claims a general HYBRID interaction-burden advantage outside ceiling rename tasks, a non-ceiling replication becomes necessary → B.
- If Paper 1 claims a causal migrate affordance effect, a repaired-migrate study becomes necessary → B (and P7 shows it is currently not justified).

None of these claims is made in V0 or permitted by the claim hierarchy (`PAPER-CLAIM-HIERARCHY.md`, P6), so the decision stands at A.

## Compliance statement

- No new experiment was designed or executed in this wave (zero model calls; no repaired migrate; no schedule).
- No CLOSED/FROZEN E5 artifact was modified; all P8–P10 outputs are additive under `reports/e5/paper-design/`.
- Confirmatory verdicts remain H1 = FAIL, BREADTH = FAIL, neutral safety PASS, E6 NOT AUTHORIZED; the P7 decision (B) is preserved as a design-stage decision about a different (not-authorized) study.

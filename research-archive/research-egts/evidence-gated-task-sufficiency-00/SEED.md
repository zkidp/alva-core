# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Seed

```text
status : PACKET_DRAFT (zero-code LLM-evaluation protocol draft)
date   : 2026-08-24
branch : codex/evidence-gated-task-sufficiency-00
```

## One-line direction

> Can an LLM determine whether the available software-task evidence is
> sufficient to justify proceeding from the task text alone without
> inventing unsupported normative semantics?

## Evidence basis (informational; literature window)

```text
- requirement-generation work scores intrinsic text quality
  (Unambiguity / Verifiability / Singularity), NOT whether the requirement
  is supported by project evidence or correct/complete;
- SpecBench-style agents audit RFC omission/ambiguity/inconsistency but the
  best agent remains ~44.4% accuracy;
- SWE-bench audits find large shares of underspecified or misaligned tasks
  (early audit ~38.3% underspecified; 2026 Pro audit ~30% broken);
- ClarifyGPT / ClarifyCodeBench show clarification helps code generation,
  and coding strength does not imply clarification strength;
- ClarifyBench has agents decide whether to clarify across explicit /
  ambiguous / infeasible requests;
- Verus-SpecGym shows verifier-accepted formal specs can still mismatch
  user intent; SWE-AGI constructs large software from authoritative specs.
- SWE-RPG-style work splits coding-agent pipelines into requirement
  clarification / planning / coding and benchmarks implicit-requirement
  recovery from issue + repository context (24.5%-46.0% of agent failures
  attributed to implicit-requirement recovery in that setup).

=> ALVA's distinct layer is NOT "recover more implicit requirements"; it
is "which normative commitments are actually licensed by the task-facing
authoritative text". This packet operationalizes that layer as an LLM
evaluation task. It does not adjudicate repository-grounded implementation
sufficiency.
```

## Methodological inheritance

```text
A/B/C/D funnel total function : NORMATIVE-BOUNDARY-ELIGIBILITY-00
                                (CLOSED, 5ba120c;
                                ELIGIBILITY_CROSS_SECTION_MEASURED)
four-state gate labels         : DETERMINATE_YES / DETERMINATE_NO /
                                 NOT_APPLICABLE / UNRESOLVED
extraction validity rules      : replication Phase-B erratum (2b1e800)
taxonomy + multi-label basis   : SPEC-ACTIONABILITY-00
```

The eligibility packet's `6/11/1/0` (18 workloads) is a frozen
sample-relative observation and serves as the methodological pilot for this
line; it is NOT a population rate over software tasks.

Revision note: 66cc520 -> current draft applies
HOLD_..._PENDING_DATASET_STAGE_GATE_AND_UNC_SCOPE_LOCK:
two-level dataset stage gates added (master freeze authorizes only
dataset-protocol drafting; DATASET-A/B-PROTOCOL freeze before any
construction; HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE pre-locked);
UNC scope locked to target-state normative commitments (factual
hallucinations excluded); contamination audit renamed to
contamination-RISK / exposure audit.
PRIOR HOLD (scope/action/challenge lock) items remain in force:
evidence-boundary narrowed; RQ4/action comparison/metrics revised;
Dataset B changed to paired evidence-ablation challenge (40 seeds x 3
variants); pre-run manifest staging added; enumeration and model runs
remain NOT AUTHORIZED.

## Non-claims

```text
no population prevalence claim from any dataset
challenge-set class proportions are NEVER a prevalence estimate
no capability / implementation / system authorization
"Unsupported Normative Commitment" is a provisional internal name pending
literature review
```

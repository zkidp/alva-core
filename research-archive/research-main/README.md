# Alva Research — Experiment Archive and R&D Timeline

> **Repository visibility: PRIVATE during anonymous review.** This repository
> stages evidence and reproducibility material intended for later public
> release. It holds no manuscript sources, author/provenance ledgers,
> credentials, private raw sessions, or reviewer notes — those live in
> [`zkidp/alva-research-private`](https://github.com/zkidp/alva-research-private).
> Public implementation material belongs in
> [`zkidp/alva-core`](https://github.com/zkidp/alva-core). This repository was
> public before 2026-08-21; changing visibility did not erase that history.
> Evidence supporting a double-anonymous submission must be
> anonymization-audited before publication.

## Role of this repository

**Experiments and the R&D timeline.** Every experiment lands here while it
runs and stays here after it freezes, tagged at its freeze point. Papers,
submission packages, and frozen paper artifacts live in
`alva-research-private`; compiler and toolchain live in `alva-core`.

```text
experiments/     one directory per experiment, frozen at completion
governance/      research and language-evolution governance, version timeline
control-plane/   cross-experiment stack freeze (which binaries, which docs)
incidents/       execution incidents and rerun policy
analysis/        deterministic zero-token analysis scripts shared across experiments
```

## Experiments

| Directory | What it is | Status |
|---|---|---|
| `experiments/formal-72/` | 72 runs: 12 held-out tasks × 2 arms (OFF/ON) × 3 replicates, on a real project codebase. Predecessor of CONFIRMATORY-01; archived from `alva-core`. | frozen |
| `experiments/confirmatory-01/` | 64 runs: preregistered held-out evaluation of the frozen compiler-owned control-plane stack (RFC-0005 baseline → RFC-0006 / RFC-0007 / Layer A / RFC-0008 treatment). | frozen — `CONFIRMATORY-01-FINAL` |
| `experiments/language-evidence-01/` | 01A / 01B / 01C: staged JSON Schema deep workload, three cross-domain workloads, four cross-language reference implementations. Zero LLM agent in the loop. Evidence base for the language-evolution paper. | frozen |
| `experiments/spec-weight/` | SPEC-WEIGHT-00: contract/specification weight investigation. | frozen — `spec-weight-00-final` |
| `experiments/behavioral-abstraction-00/` | BEHAVIORAL-ABSTRACTION-00: held-out replication check for reusable behavioral-parameterization pressure. | frozen — `behavioral-abstraction-00-final` |
| `experiments/spec-avail-00/` | SPEC-AVAIL-00: specification-availability diagnostic packet (workload selection, obligation extraction, checker-side coding). | frozen — `spec-avail-00-final` |
| `experiments/semantic-integration/` | Post-confirmatory decomposition evidence note: I1–I4 integration mechanisms, PASS/FAIL landmarks, argument provenance, compiler actionability. | frozen — `SEMANTIC-INTEGRATION-EVIDENCE-v1` |

## CONFIRMATORY-01 headline result

> **Primary efficacy was not supported** (AVCR 0.625 → 0.6875, Δ=+0.0625,
> exact sign-flip p=0.3125, far below the preregistered Δ_min=0.5).
>
> **Interaction cost and search/churn were substantially reduced**
> (tokens −28%, mean wall −30%, median wall −62%, UNKNOWN_TOOL −73%,
> create\* guessing −88%, first-commit −35%, first-mutation unchanged),
> while behavioral coverage was approximately preserved
> (scenario coverage 0.861 → 0.867).

Full interpretation:
[`experiments/confirmatory-01/CONFIRMATORY-01-FINAL-INTERPRETATION.md`](./experiments/confirmatory-01/CONFIRMATORY-01-FINAL-INTERPRETATION.md)

Descriptive secondary note on reliability: replicate (task×arm) AVCR
consistency was **CONTROL 12/16 = 75.0% vs TREATMENT 10/16 = 62.5%**
(pooled 22/32 = 68.8%) — treatment was faster but not more stable; this is
descriptive and carries no significance claim.

### CONFIRMATORY-01 files

```text
CONFIRMATORY-01-FINAL-INTERPRETATION.md   formal closing document (10 sections + verdict)
CONFIRMATORY-01-PROTOCOL.md               preregistered protocol, estimator, Δ_min, analysis rules
CONFIRMATORY-01-SCHEDULE.json             frozen 64-run schedule (seed 20260818, SHA C415FEDD…)
CONFIRMATORY-01-PRIMARY-ANALYSIS.json     task-level AVCR paired analysis (Δ, sign-flip, interval)
CONFIRMATORY-01-SECONDARY-ANALYSIS.json   coverage / replicate reliability / wall / tokens
CONFIRMATORY-01-MECHANISM.json            per-run deterministic mechanism features (64 runs)
CONFIRMATORY-01-MECHANISM-AGGREGATE.json  arm aggregates, failure taxonomy, G6/G7 separation
CONFIRMATORY-01-EVIDENCE-FREEZE.json      raw-evidence hashes (RUNLOG, schedule, 192 files)
CONFIRMATORY-01-ARM-PURITY-AUDIT.md       CONTROL vs TREATMENT binary/doc parity audit
CONFIRMATORY-01-REHEARSAL.md              64/64 no-model rehearsal report
CONFIRMATORY-01-TASK-CARDS.md             retired-suite review cards (shape / obligation /
                                          modules / hidden-obligation categories / scenario
                                          count / contract-observability / asset hashes)
```

## Scope note

- The **held-out task corpus** (fixtures, verifiers, `TASK.md` specs,
  base/reference solutions) is **intentionally not published** to keep
  authoring tooling and future evaluation design independent.
- Publication of the CONFIRMATORY-01 interpretation means that suite should
  be treated as **no longer held-out** for future evaluations; any new
  confirmatory run must use a fresh suite.
- All analysis is deterministic and was produced with **zero additional
  model tokens** from the frozen raw evidence (session / meta / verify logs).

## Reproducibility

> **Derived analyses are reproducible from the published derived-data
> artifacts.** Execution provenance is cryptographically pinned (raw-evidence
> hash manifest in `experiments/confirmatory-01/CONFIRMATORY-01-EVIDENCE-FREEZE.json`:
> RUNLOG SHA
> `755532831F35198CF9976F8BA3E263A9A94A302801786BAA7B2ECFCEA044ACFF`,
> schedule SHA `C415FEDDFED32FF93D30ABE4D32E263C6659B2C545ED0DDA07779EBE42CA33D7`),
> but the **raw execution logs, held-out corpus, and execution harness are
> not currently public**; therefore **full end-to-end reproduction is not
> claimed**. The `analysis/` scripts reproduce the derived JSON artifacts
> when pointed at the frozen raw evidence.

Treatment/control source is pinned in
`control-plane/CONTROL-PLANE-STACK-FREEZE.json` (alva-core `f54155f` /
`97c88fd`) and published as immutable tags in `zkidp/alva-core`:

```text
97c88fd  →  confirmatory-01-control-v0.9
f54155f  →  confirmatory-01-treatment-v0.14.1
```

## Research line status

```text
CONFIRMATORY-01 — CLOSED
Primary efficacy: NOT SUPPORTED (Δ_min unreachable at the observed baseline)
Secondary efficiency: substantially improved
Residual bottleneck migrated to semantic integration correctness

SPEC-WEIGHT-00 — CLOSED / HOLD
Historical migration hypothesis: NOT_SUPPORTED
Compiler modification: NONE
Result: specification availability precedes specification checking.
Final snapshot: 0920ebc / spec-weight-00-final

BEHAVIORAL-ABSTRACTION-00 — CLOSED / HOLD
Replicated reusable behavioral-parameterization pressure: NOT SUPPORTED
Compiler modification: NONE
RFC-0009: NOT OPENED
Final snapshot: c2ba246 / behavioral-abstraction-00-final

SPEC-AVAIL-00 — CLOSED / MIXED
Packet outcome: MIXED — no single bottleneck replicated to >=4/6 workloads
Codeable workloads: 5/6; W1 non-codeable (zero adjudicable obligations)
Obligations: 3 INGESTION_BLOCKED, 4 PARTIAL_UNRESOLVED (denominator only)
Compiler modification: NONE
Error-exclusion efficacy: DEFERRED
Final snapshot: 72d7934 / spec-avail-00-final
```

## Tags

Each experiment is tagged at its freeze point. `git tag -n1` lists them.
Repository-structure milestones use a dated tag
(e.g. `experiments-reorg-20260823`).

## Related repositories

- **Implementation** — [`zkidp/alva-core`](https://github.com/zkidp/alva-core)
  (public): compiler, AIR/AEP, MCP, integrations, examples, tests, releases.
- **Papers and submissions** —
  [`zkidp/alva-research-private`](https://github.com/zkidp/alva-research-private)
  (private): manuscripts, submission packages, frozen paper artifacts,
  provenance ledger.

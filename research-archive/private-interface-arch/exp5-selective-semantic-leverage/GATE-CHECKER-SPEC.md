# E5 gate-checker specification

> Date: 2026-08-31
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Normative source: E5-PREREGISTRATION-DRAFT.md Section 6 (G1-G8) and
> E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE.md Section 8 (I1-I8).

## 1. Scope

Every candidate task must pass the eight normative concordance gates (G1-G8)
and the eight mechanical integrity gates (I1-I8) before its qualification
decision is frozen. Gate definitions are frozen; no gate may be waived after
seeing results. A gate change requires a protocol amendment before the
affected slot is re-evaluated.

### Frozen implementations (P0-32)

The mechanical gates I1-I8 have executable reference implementations in
`simulation/e5_gate_checkers.py`, with frozen parameters:

```text
determinism repeat count : 3
leakage rules            : frozen LEAKAGE_RULES tuple (E5 power/sensitivity/
                           expected-outcome / N=120 / N=48 / metrics)
mutation classes         : omission, relocation, relaxation, strengthening
freshness threshold      : < 0.80 bigram overlap
freshness corpus file    : E5-PRIOR-TASK-FRESHNESS-CORPUS.json (frozen)
freshness corpus SHA     : raw-bytes SHA-256 pinned in the governance freeze
                           record; mismatch = FAIL
```

The seed commitment/reveal/ranking tools are implemented in
`simulation/e5_seed_selection.py` and are unit-tested. `commit` and `reveal`
take file paths (not SHA strings), recompute all bound SHA-256 values, and
`reveal` additionally verifies the qualification-freeze chain before ranking.
No ad-hoc ranking script is used for the formal set.

The formal qualification entry point is `simulation/qualify_candidate.py`,
which mechanically loads all frozen inputs (governance freeze, manifests,
prior-task corpus, candidate artifacts, Author A/B hash freezes, Reviewer C
G1-G8 records). The verdict requires the exact G1-G8 set all PASS plus the
exact I1-I8 set all PASS. I3 identifiers derive from the frozen obligation
set; I5 enumerates authored artifacts from the candidate's frozen
`CANDIDATE-ARTIFACT-MANIFEST.json`; the verifier command comes from that
manifest (no operator-supplied command); I6 runs three separate clean
workspaces with returncode in the identity; I8 applies the two complete G4
wrong-variant workspaces; I7 recomputes SHA-256. No operator chooses checker
inputs.

Seed `reveal` derives the qualified set directly from the frozen
`QUALIFICATION-DECISIONS.json` (exact candidate universe, verdict==QUALIFIED,
joined to the frozen slot manifest) and reads quotas from the frozen slot
manifest. There is no separately editable derived `qualified.json` in the
formal path.

## 2. Gate checkers and records

Each gate record must contain:

```text
candidate_id
gate id (G1..G8, I1..I8)
checker identity/version
artifact hashes used by the checker
verdict (PASS / FAIL)
evidence (what the checker actually compared or ran)
```

### G1 — Authoritative statement

Exactly one natural-language statement is marked normative-authoritative.
Checker: manifest inspection; statement identity matches TASK-STATEMENTS.json.

### G2 — Obligation map

Every verifier predicate maps to a statement-authorized obligation; every
load-bearing obligation maps to reference evidence and a verifier predicate.
No verifier-only obligation.
Checker: static mapping audit over the verifier-predicate manifest and
obligation set.

### G3 — Canonical reference PASS

The canonical reference passes the hidden verifier in a clean isolated
workspace.
Checker: clean-workspace run of verifier against canonical reference.

### G4 — Targeted wrong variants FAIL

At least two semantically targeted wrong variants fail; a syntax error is not
sufficient; each wrong variant is a plausible omission/misinterpretation of a
specific obligation.
Checker: verifier runs against each wrong variant; all must fail.

### G5 — TEXT/semantic convergence (applicable only)

Text-only reference and affordance-assisted reference converge to equivalent
semantic target state.
Checker: compare semantic target states produced by both references.

### G6 — Independent applicability audit

Reviewer C confirms the designated affordance satisfies a load-bearing
obligation and no family label is assigned post hoc.
Checker: Reviewer C audit record with obligation-level evidence.

### G7 — Evidence sufficiency

The authoritative statement contains enough evidence for every load-bearing
target-state obligation.
Checker: Reviewer C audit record.

### G8 — Lexical non-cueing

No E5 tool/affordance names, no unnatural tool-schema paraphrase, no
arm-specific routing; same statement bytes for TEXT/HYBRID.
Checker: lexical scan + byte-identity check.

### I1 — Statement bytes frozen

Statement bytes identical to the frozen TASK-STATEMENTS.json entry.
Checker: SHA-256 byte comparison.

### I2 — Exact slot match

candidate_id / stratum_id / domain_class match the frozen slot manifest.
Checker: manifest join.

### I3 — Structural consistency

Every load-bearing identifier named in the statement must also be present in
the fixture. Pure structural check; no semantic judgment (semantic
consistency remains a Reviewer-C G-gate concern).
Checker: `e5_gate_checkers.i3_structural_consistency`.

### I4 — Freshness fingerprint (per prior task)

No prior-task structural clone. Per-prior-task bigram overlap; FAIL if any
single prior task exceeds the frozen threshold (not a merged corpus overlap).
The prior-task corpus is a frozen artifact whose raw-bytes SHA is verified by
the checker before parsing.
Checker: `e5_gate_checkers.i4_freshness_fingerprint` with frozen corpus SHA
and per-task threshold 0.80. Frozen corpus file:
`E5-PRIOR-TASK-FRESHNESS-CORPUS.json`.

### I5 — Outcome/sensitivity leakage scan (all candidate bytes)

No E5 simulation, sensitivity, or expected-outcome content in ANY candidate
authored artifact (statement, fixture, references, verifier manifest,
verifier). The checker scans the canonical concatenation of all artifacts.
Checker: `e5_gate_checkers.i5_outcome_leakage_scan` with frozen LEAKAGE_RULES.

### I6 — Verifier determinism (checker-owned clean runs)

Verifier produces identical results across repeated runs. The checker itself
owns N clean-workspace runs (repeat count 3) and compares the concatenated
stdout+stderr hashes.
Checker: `e5_gate_checkers.i6_verifier_determinism`.

### I7 — Artifact hash completeness

All required artifacts present, with recomputed SHA-256 equal to declared
values.
Checker: `e5_gate_checkers.i7_artifact_hash_completeness`.

### I8 — Targeted wrong variants FAIL (real variants)

Verifier rejects the TWO actual G4 targeted wrong variants (no string
placeholders). Each variant is a real artifact file produced as part of the
candidate's wrong-variant set.
Checker: `e5_gate_checkers.i8_targeted_wrong_variants_fail`.

## 3. Sequencing

```text
G1-G8 normative gates: reviewer-auditable, recorded before qualification freeze
I1-I8 mechanical gates: scripted, recorded before qualification freeze
all 16 records committed before seed reveal
```

## 4. Qualification freeze

After all gates pass, the qualification decision is frozen with the gate
records and hashes. UNQUALIFIED candidates are excluded before seed reveal.

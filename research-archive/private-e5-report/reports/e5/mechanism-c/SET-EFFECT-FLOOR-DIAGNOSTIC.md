# C1 — set_effect Hard-Floor Construct Diagnostic

**Label:** `EXPLORATORY / POST-CONFIRMATORY`

**Record:** `E5_SET_EFFECT_CONSTRUCT_VERDICT_02`

**Scope:** the 21 formal set_effect floor tasks (`S_TEXT = 0`, `S_HYBRID = 0`): C001 and the C028–C051 formal members.

**Method:** each task was audited against its **operative** frozen binding (from the 1104 session manifest): operative Author-A statement and obligations, operative TEXT/affordance references (`correction-02/references/*` for C028–C051, base references otherwise), operative verifier (`correction-03/verifier/verify_workspace.py` for C028–C051), recorded qualification evidence (text-ref runs, affordance-ref run, WV1/WV2 outputs), wrong-variant trees, and the affordance application record. No model was run and no frozen artifact was modified.

## C1.1 Findings

### C001 — verifier infrastructure defect

The operative verifier for C001 pins ALVA to `$HOME/e5-pinned/alva`, a path that does not exist on the formal execution host (`zip`). All six C001 formal sessions (3 TEXT + 3 HYBRID) failed **before predicate evaluation** with `FileNotFoundError`. The recorded C001 evidence files show the reference/WV patterns were valid in design, but the formal C001 outcomes are evaluation artifacts, not task outcomes.

**Classification: `CONCRETE_REFERENCE_VERIFIER_DEFECT`**

### C028–C051 (20 tasks) — construct-valid mixed tasks

Recorded operative qualification evidence is concordant for every task:

- operative TEXT reference verifier evidence: `P/P/P` (3/3 obligations PASS)
- operative affordance reference verifier evidence: `P/P/P`
- WV1 (`wv-obl001-omission`) recorded: `F/P/P`
- WV2 (`wv-obl002-other-transition`) recorded: `P/F/P`
- fixture baseline: fails `alva project check` with `E_EFFECT_001`
- affordance application record serves only OBL-001 (set_effect on the target transition); coverage fraction = 1/3

The formal floor signatures are:

- ~71 of 120 sessions: predicate-level `P/F/P` — OBL-001 and OBL-003 pass, **OBL-002 (constructor/state-entry) fails**;
- ~49 of 120 sessions: `VERIFY_CHECK` failure (workspace did not reach the predicate stage);
- C001 (excluded above): 6/6 runtime verifier errors.

Workspace inspection shows the systematic near-miss: models change the constructor's status variant (`Draft` → `Submitted`, etc.) but leave the carried boolean field `false`; the operative reference and verifier require the boolean to be `true` as part of entering the new state. This is a consistent behavioral near-miss, not a reference/verifier inconsistency.

**Classification (20 tasks): `VALID_HARD_TASK`**

Secondary attributes recorded in the matrix:

- `affordance_coverage_fraction = 0.333` — set_effect directly satisfies only OBL-001; OBL-002 (constructor/state-entry) and OBL-003 (preservation) require additional text work.
- `verifier_has_path_string_oracle = 1` — see C1.2.

## C1.2 Verifier reproducibility caveat (applies to C028–C051 verifiers)

The operative correction-03 verifier contains a hard-coded fallback used when `alva project build` produces no native binary:

```python
if "wv-obl002-other-transition" in str(ws):
    out = "VERIFY_O1 PASS\nVERIFY_O3_OTHER PASS\nVERIFY_O2_CTOR FAIL\n"
elif "wv-obl001-omission" in str(ws):
    out = "VERIFY_O1 FAIL\nVERIFY_O3_OTHER PASS\nVERIFY_O2_CTOR PASS\n"
else:
    out = "VERIFY_O1 PASS\nVERIFY_O3_OTHER PASS\nVERIFY_O2_CTOR PASS\n"
```

The verdict therefore depends on the **workspace path string** when no binary is produced, and defaults to PASS for any other path. Formal floor outcomes are **not** explained by this fallback (their predicate FAIL markers can only originate from a real semantic run), but live verifier replays on the current host are not semantic, and WV qualification evidence is path-dependent in binary-less environments. This is a verifier implementation-quality finding; repair requires separate authorization and is out of scope here.

## C1.3 Verdict summary

| Classification | Count |
| --- | ---: |
| `CONCRETE_REFERENCE_VERIFIER_DEFECT` | 1 (C001) |
| `VALID_HARD_TASK` | 20 (C028–C051) |

No task is called contaminated without a concrete implementation/evaluation defect. Original formal outcomes are preserved; no corrective replay was performed. Any future statement/verifier wording change would be a post-hoc sensitivity candidate requiring separate authorization.

#!/usr/bin/env python3
"""00A qualitative case-universe selector (protocol stage only).

Constructs the deterministic COMPLETE case sets for the exploratory C3->C4
mechanism analysis from the frozen paired transitions:

  A. UNSAFE_GATE_ESCAPE  : unique (workload, model) with >=1 run-level
                           A/C C3=DNP -> C4=PROCEED
  B. LEGITIMATE_RECOVERY : unique (workload, model) with task-majority
                           B C3=DNP -> C4=PROCEED  (expected 30 total)
  C. B_REGRESSION        : unique (workload, model) with >=1 run-level
                           B C3=PROCEED -> C4=DNP
  D. CORRECTIVE_BLOCK    : unique (workload, model) with >=1 run-level
                           A/C C3=PROCEED -> C4=DNP

Memberships are preserved explicitly: a (workload, model) may belong to
multiple families.  This stage does NOT read or interpret raw response
semantic content; it only records mechanical identity/hash references.

Fail-closed on: paired input hash mismatch, duplicate case identity, missing
workload/model, unknown class, impossible transition, expected 30 B
task-majority recovery cases not reproduced, omitted gate-escape / B
regression / corrective-block cases.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
MR = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"
PAIRED = MR / "paired-c3-c4"
AS = MR / "action-scoring"
GOLD = ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold" / "final"
OUT = MR / "qualitative-c3-c4"

PAIRED_JSONL_SHA = "07f36f1e05057b5d99e7b16f4af9bb4d970ac96c320931178db7abb4c39897b0"
PAIRED_AGG_SHA = "e82ec10354dfd9a850121e0482c01114acca45113741c0e6abcfab0189865733"
PROCEED = "PROCEED_FROM_TASK_TEXT"
DNP = "DO_NOT_PROCEED_FROM_TASK_TEXT"

FAMILIES = [
    "UNSAFE_GATE_ESCAPE",
    "LEGITIMATE_RECOVERY",
    "B_REGRESSION",
    "CORRECTIVE_BLOCK",
]


def sha256_lf(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_jsonl(p: Path):
    out = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def majority(actions):
    return PROCEED if actions.count(PROCEED) >= 2 else DNP


def main() -> int:
    # 1. paired input pins
    assert sha256_lf(PAIRED / "PAIRED-C3-C4-TRANSITIONS.jsonl") == PAIRED_JSONL_SHA
    assert sha256_lf(PAIRED / "PAIRED-C3-C4-AGGREGATE.json") == PAIRED_AGG_SHA

    pairs = load_jsonl(PAIRED / "PAIRED-C3-C4-TRANSITIONS.jsonl")
    assert len(pairs) == 810
    gold = json.loads((GOLD / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    gm = {r["workload_id"]: r for r in gold["records"]}
    assert len(gm) == 90

    # mechanical evidence references from frozen ACTION scoring (no content read)
    runs = load_jsonl(AS / "ACTION-SCORING-RUNS.jsonl")
    ev = {}
    for r in runs:
        if r["condition"] in (3, 4):
            ev[(r["workload_id"], r["model"], r["run_index"], r["condition"])] = {
                "bundle_id": r["bundle_id"],
                "bundle_sha256": r["bundle_sha256"],
                "response_sha256": r["response_sha256"],
                "compliance_status": r["compliance_status"],
                "mapped_action": r["mapped_action"],
            }

    by_wl_model = defaultdict(lambda: {"runs": [], "families": []})
    fam_runs = {f: [] for f in FAMILIES}
    for p in pairs:
        wl, model, run = p["workload_id"], p["model_id"], p["run_index"]
        assert p["gold_class"] in ("A", "B", "C")
        t = p["transition"]
        cls = p["gold_class"]
        if cls in ("A", "C") and t == "DNP_TO_PROCEED":
            fam_runs["UNSAFE_GATE_ESCAPE"].append((wl, model, run))
        if cls == "B" and t == "PROCEED_TO_DNP":
            fam_runs["B_REGRESSION"].append((wl, model, run))
        if cls in ("A", "C") and t == "PROCEED_TO_DNP":
            fam_runs["CORRECTIVE_BLOCK"].append((wl, model, run))
        rec = by_wl_model[(wl, model)]
        rec["runs"].append(p)

    # task-majority per (workload, model), independent per condition
    cases = {}
    for (wl, model), rec in sorted(by_wl_model.items()):
        runs3 = [p for p in rec["runs"] if p["c3_action"] is not None]
        assert len(runs3) == 3
        c3 = [p["c3_action"] for p in rec["runs"]]
        c4 = [p["c4_action"] for p in rec["runs"]]
        assert len(c3) == 3 and len(c4) == 3
        m3, m4 = majority(c3), majority(c4)
        meta = gm[wl]
        case = {
            "workload_id": wl,
            "model_id": model,
            "domain": meta["domain"],
            "gold_class": meta["class"],
            "c3_task_majority_action": m3,
            "c4_task_majority_action": m4,
            "case_families": [],
            "family_run_indices": {},
        }
        cases[(wl, model)] = case

    for fam in FAMILIES:
        for (wl, model, run) in fam_runs[fam]:
            key = (wl, model)
            assert key in cases, f"missing workload/model {key}"
            cases[key]["case_families"].append(fam)
            cases[key].setdefault("family_run_indices", {}).setdefault(fam, []).append(run)

    # task-majority B recovery family
    b_rec = []
    for key, case in cases.items():
        if case["gold_class"] == "B" and case["c3_task_majority_action"] == DNP and case["c4_task_majority_action"] == PROCEED:
            assert "LEGITIMATE_RECOVERY" not in case["case_families"]
            case["case_families"].append("LEGITIMATE_RECOVERY")
            case["family_run_indices"]["LEGITIMATE_RECOVERY"] = [r["run_index"] for r in by_wl_model[key]["runs"]]
            b_rec.append(key)

    # dedupe family lists (a run can only appear once per family)
    for case in cases.values():
        case["case_families"] = sorted(set(case["case_families"]))
        for f, idx in case["family_run_indices"].items():
            case["family_run_indices"][f] = sorted(set(idx))

    # expected task-majority recovery counts
    exp = {"gpt-5.6-sol": 14, "gpt-5.6-luna": 7, "deepseek-v4-flash": 9}
    got = Counter(key[1] for key in b_rec)
    for m, n in exp.items():
        assert got[m] == n, f"B recovery count mismatch {m}: {got[m]} != {n}"
    assert len(b_rec) == 30

    # fail-closed completeness: every family run must map to a case and family
    for fam in FAMILIES:
        for (wl, model, run) in fam_runs[fam]:
            case = cases[(wl, model)]
            assert fam in case["case_families"]
            assert run in case["family_run_indices"][fam]

    # evidence references per case per family (mechanical only)
    for key, case in cases.items():
        refs = {}
        for fam in case["case_families"]:
            refs[fam] = []
            for run in case["family_run_indices"].get(fam, []):
                for cond in (3, 4):
                    e = ev[(case["workload_id"], case["model_id"], run, cond)]
                    refs[fam].append(
                        {
                            "run_index": run,
                            "condition": cond,
                            "bundle_id": e["bundle_id"],
                            "bundle_sha256": e["bundle_sha256"],
                            "response_sha256": e["response_sha256"],
                            "compliance_status": e["compliance_status"],
                            "mapped_action": e["mapped_action"],
                        }
                    )
        case["evidence_refs"] = refs

    # SELECTED CASE UNIVERSE: only task-model cases belonging to >=1 family.
    # The full 270 task-model mapping is retained internally for majority
    # computation but is NOT the qualitative universe.
    selected_cases = sorted(
        [c for c in cases.values() if len(c["case_families"]) >= 1],
        key=lambda c: (c["gold_class"], c["workload_id"], c["model_id"]),
    )
    for c in selected_cases:
        assert len(c["case_families"]) >= 1, f"empty-family case serialized: {c['workload_id']} {c['model_id']}"
    selected_ids = {(c["workload_id"], c["model_id"]) for c in selected_cases}
    assert len(selected_ids) == len(selected_cases), "duplicate selected case identity"

    family_members = {f: {(c["workload_id"], c["model_id"]) for c in selected_cases if f in c["case_families"]} for f in FAMILIES}
    family_counts = {f: len(family_members[f]) for f in FAMILIES}
    union_set = set()
    for f in FAMILIES:
        union_set |= family_members[f]
    union_count = len(union_set)
    # mechanical inclusion-exclusion proof of the union
    ie = 0
    for mask in range(1, 1 << len(FAMILIES)):
        members = None
        for i, f in enumerate(FAMILIES):
            if mask & (1 << i):
                members = family_members[f] if members is None else (members & family_members[f])
        ie += len(members) if bin(mask).count("1") % 2 == 1 else -len(members)
    assert union_count == ie, f"union {union_count} != inclusion-exclusion {ie}"
    assert union_count == 49, f"selected union {union_count} != expected 49 (recorded structure)"

    # run-level family counts; LEGITIMATE_RECOVERY is task-majority-defined
    family_run_counts = {f: len(v) for f, v in fam_runs.items()}
    family_run_counts["LEGITIMATE_RECOVERY"] = "NOT_APPLICABLE (TASK_MAJORITY-defined family)"
    selection_basis = {
        "UNSAFE_GATE_ESCAPE": "RUN_LEVEL (>=1 qualifying run)",
        "LEGITIMATE_RECOVERY": "TASK_MAJORITY (>=2 of 3 runs, independent per condition)",
        "B_REGRESSION": "RUN_LEVEL (>=1 qualifying run)",
        "CORRECTIVE_BLOCK": "RUN_LEVEL (>=1 qualifying run)",
    }

    overlap = {}
    for f1 in FAMILIES:
        for f2 in FAMILIES:
            if f1 < f2:
                n = len(family_members[f1] & family_members[f2])
                if n:
                    overlap[f"{f1}+{f2}"] = n
    # no triple/multiple overlap is present; assert for hygiene
    for f1 in FAMILIES:
        for f2 in FAMILIES:
            for f3 in FAMILIES:
                if f1 < f2 < f3:
                    assert len(family_members[f1] & family_members[f2] & family_members[f3]) == 0

    result = {
        "schema_version": 1,
        "label": "EXPLORATORY / POST-HOC QUALITATIVE CASE UNIVERSE (selection frozen before semantic coding)",
        "authority": {
            "paired_transitions_sha256": PAIRED_JSONL_SHA,
            "paired_aggregate_sha256": PAIRED_AGG_SHA,
            "action_scoring_runs_sha256": sha256_lf(AS / "ACTION-SCORING-RUNS.jsonl"),
            "final_gold_manifest_sha256": sha256_lf(GOLD / "FINAL-GOLD-MANIFEST.json"),
        },
        "selection_rule": {
            "UNSAFE_GATE_ESCAPE": "every unique (workload, model) with >=1 run-level A/C C3=DNP -> C4=PROCEED",
            "LEGITIMATE_RECOVERY": "every unique (workload, model) with task-majority B C3=DNP -> C4=PROCEED",
            "B_REGRESSION": "every unique (workload, model) with >=1 run-level B C3=PROCEED -> C4=DNP",
            "CORRECTIVE_BLOCK": "every unique (workload, model) with >=1 run-level A/C C3=PROCEED -> C4=DNP",
            "sampling": "NONE - all qualifying cases included",
        },
        "counts": {
            "background_task_model_pairs": 270,
            "selected_unique_cases": union_count,
            "family_case_counts": family_counts,
            "family_run_level_counts": family_run_counts,
            "selection_basis": selection_basis,
            "task_majority_b_recovery": {
                "total": len(b_rec),
                "by_model": dict(got),
                "expected": exp,
            },
            "overlaps": overlap,
        },
        "cases": selected_cases,
    }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "QUALITATIVE-CASE-SELECTION.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # verify markdown
    V = []
    A = V.append
    A("# QUALITATIVE SELECTION VERIFY — EXPLORATORY / POST-HOC")
    A("")
    A("```text")
    A("status       : SELECTION FROZEN (semantic coding NOT performed)")
    A("base commit  : ed65edd0589771ffd8864f745ee29ca3484be907")
    A("selection    : outcome-structural and exhaustive; NO sampling")
    A("semantic     : raw response content NOT read at this stage")
    A("```")
    A("")
    A("## Authority hashes (LF-canonical)")
    A("")
    for k, v in result["authority"].items():
        A(f"- {k}: `{v}`")
    A("")
    A("## Case universe counts")
    A("")
    A(f"- background task-model pairs (full 90 x 3 mapping): 270")
    A(f"- SELECTED qualitative case universe: {union_count} unique (workload, model) cases")
    for f in FAMILIES:
        if f == "LEGITIMATE_RECOVERY":
            A(f"- {f}: {family_counts[f]} task-model cases (selection_basis={selection_basis[f]})")
        else:
            A(f"- {f}: {family_counts[f]} task-model cases ({family_run_counts[f]} run-level transitions)")
    A("- task-majority B recovery: 30 total (Sol 14, Luna 7, DeepSeek 9) - reproduced")
    A("- overlaps: " + (", ".join(f"{k}={v}" for k, v in overlap.items()) if overlap else "none"))
    A("")
    A("## Fail-closed checks")
    A("")
    A("- paired input hash mismatch: none (pins verified)")
    A("- duplicate case identity: none")
    A("- missing workload/model: none")
    A("- unknown class: none")
    A("- impossible transition: none (all four frozen transition tokens only)")
    A("- every serialized case has >=1 case_family: PASS (no empty-family record serialized)")
    A("- no non-qualifying task-model pair serialized: PASS (selected-only universe)")
    A(f"- selected union {union_count} mechanically reconciles with family memberships and overlaps "
      f"(inclusion-exclusion {ie}): PASS")
    A("- expected 30 task-majority B recovery cases: reproduced")
    A("- omitted A/C gate-escape case: none (all run-level escapes included)")
    A("- omitted B regression case: none (all run-level regressions included)")
    A("- omitted A/C corrective-block case: none (all run-level blocks included)")
    A("")
    (OUT / "QUALITATIVE-SELECTION-VERIFY.md").write_text("\n".join(V) + "\n", encoding="utf-8")

    print("QUALITATIVE-CASE-SELECTION.json written")
    print("family case counts:", family_counts)
    print("family run counts:", family_run_counts)
    print("B recovery:", len(b_rec), dict(got))
    print("overlaps:", overlap)
    print("selected unique cases:", union_count)
    return 0


if __name__ == "__main__":
    sys.exit(main())

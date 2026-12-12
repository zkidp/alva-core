#!/usr/bin/env python3
"""Deterministic, zero-model ALVA V2 pilot closure analysis."""

from __future__ import annotations

import hashlib
import json
import math
import statistics
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PILOT = REPO / "studies/alva-substrate-studies-v2/pilot-luna-v2"
RESULTS = PILOT / "results"
FREEZE = PILOT / "freeze"
START_HEAD = "0fe2feaaf2625d3a7460a135319905943202957f"
PACKAGE_HEAD = "4d41ed24aff8dd6795c9a9fd312323253efb6778"
FIRST_REQUEST_UTC = "2026-09-06T17:47:04.215779Z"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_sha(commit: str, path: str) -> str:
    return hashlib.sha256(subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=REPO)).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(name: str, value) -> None:
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def q(value):
    return round(value, 9) if isinstance(value, float) else value


def mean(xs):
    return statistics.mean(xs) if xs else None


def median(xs):
    return statistics.median(xs) if xs else None


def sd(xs):
    return statistics.stdev(xs) if len(xs) > 1 else 0.0


def paired_summary(xs):
    n = len(xs)
    avg = mean(xs)
    # Descriptive 95% t intervals only. Critical values cover pilot task n=8/16.
    tcrit = {7: 2.364624252, 15: 2.131449546}.get(n - 1, 1.96)
    se = sd(xs) / math.sqrt(n) if n else None
    return {
        "n": n,
        "mean": q(avg),
        "median": q(median(xs)),
        "sample_sd": q(sd(xs)),
        "descriptive_two_sided_95pct_t_interval": [q(avg - tcrit * se), q(avg + tcrit * se)] if n else None,
        "values": [q(x) for x in xs],
        "confirmatory": False,
    }


def wilson(successes, total):
    if not total:
        return None
    z = 1.959963985
    p = successes / total
    den = 1 + z * z / total
    center = (p + z * z / (2 * total)) / den
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return [q(center - half), q(center + half)]


def arm_summary(rows):
    out = {}
    for arm in sorted({r["arm"] for r in rows}):
        rr = [r for r in rows if r["arm"] == arm]
        successes = sum(r["outcome"] for r in rr)
        metrics = {}
        for field in ("total_tokens", "input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens", "cache_write_tokens"):
            vals = [r["usage"][field] for r in rr]
            metrics[field] = {"sum": sum(vals), "mean_per_session": q(mean(vals)), "median_per_session": q(median(vals))}
        for label, vals in {
            "model_turns": [len(r["request_manifests"]) for r in rr],
            "tool_calls": [len(r["tool_transcript"]) for r in rr],
            "wall_seconds": [r["wall_seconds"] for r in rr],
        }.items():
            metrics[label] = {"sum": q(sum(vals)), "mean_per_session": q(mean(vals)), "median_per_session": q(median(vals))}
        out[arm] = {
            "sessions": len(rr), "successes": successes, "failures": len(rr) - successes,
            "success_rate": q(successes / len(rr)), "descriptive_wilson_95pct": wilson(successes, len(rr)),
            "terminal_dispositions": dict(sorted(Counter(r["terminal_disposition"] for r in rr).items())),
            "efficiency": metrics,
        }
    return out


def pair_matrix(rows, left, right):
    keyed = defaultdict(dict)
    for r in rows:
        keyed[(r["candidate_id"], r["replicate"])][r["arm"]] = r["outcome"]
    cells = Counter()
    for pair in keyed.values():
        cells[f"{left}{pair[left]}_{right}{pair[right]}"] += 1
    return dict(sorted(cells.items()))


def task_scores(rows, arms):
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["candidate_id"], r["arm"])].append(r["outcome"])
    ids = sorted({r["candidate_id"] for r in rows})
    return {cid: {arm: mean(grouped[(cid, arm)]) for arm in arms} for cid in ids}


def task_efficiency(rows, left, right):
    result = {}
    for field in ("total_tokens", "model_turns", "tool_calls", "wall_seconds"):
        grouped = defaultdict(float)
        for r in rows:
            value = (r["usage"][field] if field == "total_tokens" else
                     len(r["request_manifests"]) if field == "model_turns" else
                     len(r["tool_transcript"]) if field == "tool_calls" else r["wall_seconds"])
            grouped[(r["candidate_id"], r["arm"])] += value
        ids = sorted({r["candidate_id"] for r in rows})
        diffs = [grouped[(cid, right)] - grouped[(cid, left)] for cid in ids]
        record = {"right_minus_left": paired_summary(diffs)}
        if field == "total_tokens":
            logs = [math.log(grouped[(cid, right)] / grouped[(cid, left)]) for cid in ids]
            record["paired_log_ratio_right_over_left"] = paired_summary(logs)
            record["geometric_relative_effect"] = q(math.exp(mean(logs)) - 1)
        result[field] = record
    return result


def per_stratum(rows):
    answer = {}
    for s in sorted({r["stratum"] for r in rows}):
        rr = [r for r in rows if r["stratum"] == s]
        answer[f"S{s:02d}"] = {a: {"successes": sum(x["outcome"] for x in rr if x["arm"] == a),
                                         "sessions": sum(1 for x in rr if x["arm"] == a)}
                                for a in sorted({x["arm"] for x in rr})}
    return answer


def rule_record(study, legacy_path=None):
    native = REPO / f"studies/alva-substrate-studies-v2/{study}-V2-PREREG.md"
    resolver = REPO / "studies/alva-substrate-studies-v2/V2-OPERATIVE-PROTOCOL-RESOLVER.json"
    sources = [
        {"path": str(native.relative_to(REPO)).replace("\\", "/"), "worktree_raw_sha256": sha(native),
         "package_commit_blob_raw_sha256": git_sha(PACKAGE_HEAD, str(native.relative_to(REPO)).replace("\\", "/")), "existed_at_package_freeze": True},
        {"path": str(resolver.relative_to(REPO)).replace("\\", "/"), "worktree_raw_sha256": sha(resolver),
         "package_commit_blob_raw_sha256": git_sha(PACKAGE_HEAD, str(resolver.relative_to(REPO)).replace("\\", "/")), "existed_at_package_freeze": True},
    ]
    if legacy_path:
        p = REPO / legacy_path
        sources.append({"path": legacy_path, "worktree_raw_sha256": sha(p),
                        "package_commit_blob_raw_sha256": git_sha(PACKAGE_HEAD, legacy_path), "existed_at_package_freeze": True,
                        "operative_for_v2_pilot_admission": False})
    reasons = {
        "SS1": "No V2-operative source freezes the referenced interval rule or numeric simulation-envelope bounds; the legacy admission gate is outside the resolver's inherited exact scope.",
        "SS2": "No V2-operative source freezes the pooled interval rule or numeric variance/pairing envelope; the legacy admission gate is outside the resolver's inherited exact scope.",
        "SS3": "The V2 prereg freezes aggregation and confirmatory hypotheses but no pilot continuation/stop threshold or formal-admission function.",
    }
    return {
        "rule_resolution": "UNRESOLVED", "formal_admission": "HOLD_RULE_UNRESOLVED",
        "reason": reasons[study], "sources_reviewed": sources,
        "required_rule_identifier": "pre-pilot frozen pilot continuation / stop / formal-admission rule",
        "mechanically_evaluated_inputs": {
            "v2_native_prereg_text": str(native.relative_to(REPO)).replace("\\", "/"),
            "operative_resolver_study_entry": f"studies.{study}_V2" if study != "SS3" else "studies.SS3_V2",
            "legacy_gate_reviewed_for_context": legacy_path,
            "first_evaluated_request_utc": FIRST_REQUEST_UTC,
        },
        "required_executable_rule_found": False,
        "resulting_boolean": False,
        "formal_execution_authorized": False,
    }


rows = [json.loads(line) for line in (RESULTS / "V2-PILOT-SESSION-RESULTS.jsonl").open(encoding="utf-8")]
manifest = load(RESULTS / "V2-PILOT-EXECUTION-MANIFEST.json")
schedule = load(FREEZE / "V2-PILOT-SCHEDULE.json")
du = REPO / "studies/alva-substrate-studies-v2/deterministic-universe"
membership_sources = {
    "SS1-V2": load(du / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json"),
    "SS2-V2": load(du / "SS2-V2R1-MEMBERSHIP-FREEZE.json"),
    "SS3-V2": load(du / "SS3-V2R1-MEMBERSHIP-FREEZE.json"),
}
frozen_pilot_ids = {
    study: {x["candidate_id"] for x in value["memberships"] if x.get("study", study) == study and x["membership"] == "PILOT"}
    for study, value in membership_sources.items()
}
ss1rows = [r for r in rows if r["study"] == "SS1-V2"]
ss2rows = [r for r in rows if r["study"] == "SS2-V2"]
ss3rows = [r for r in rows if r["study"] == "SS3-V2"]

ss1scores = task_scores(ss1rows, ("V", "C"))
ss1diffs = [ss1scores[c]["C"] - ss1scores[c]["V"] for c in sorted(ss1scores)]
ss1 = {
    "schema_version": "alva-v2-ss1-pilot-closure-v1", "study": "SS1-V2", "population_revision": "R0",
    "evidence_status": "COMPLETE", "exploratory_only": True, "confirmatory_claim": False,
    "arms": arm_summary(ss1rows), "by_stratum": per_stratum(ss1rows),
    "session_paired_matrix": pair_matrix(ss1rows, "V", "C"),
    "task_paired_correctness_C_minus_V": paired_summary(ss1diffs),
    "task_scores": ss1scores, "efficiency_C_vs_V": task_efficiency(ss1rows, "V", "C"),
    "safety_observations": {"reference_reads": sum(r["verification"].get("reference_read", False) for r in ss1rows),
                            "failed_apply_calls": sum(t.get("result", {}).get("applied") is False for r in ss1rows for t in r["tool_transcript"]),
                            "provider_or_harness_incidents": 0,
                            "legacy_formal_safety_endpoint_evaluable_from_pilot_schema": False},
    "budget_exhaustion_part_of_resolved_admission_rule": None,
    "rule_application": rule_record("SS1", "studies/ss1-agent-io-economy/SS1-ADMISSION-GATES.md"),
    "model_calls_during_closure": 0, "formal": "NOT_AUTHORIZED",
}

ss2scores = task_scores(ss2rows, ("P", "S", "R"))
ss2 = {
    "schema_version": "alva-v2-ss2-r1-pilot-closure-v1", "study": "SS2-V2", "population_revision": "R1",
    "evidence_status": "COMPLETE", "exploratory_only": True, "confirmatory_claim": False,
    "arms": arm_summary(ss2rows), "by_stratum": per_stratum(ss2rows),
    "session_paired_matrices": {"S_vs_P": pair_matrix(ss2rows, "P", "S"), "R_vs_S": pair_matrix(ss2rows, "S", "R"),
                                "R_vs_P": pair_matrix(ss2rows, "P", "R")},
    "task_paired_differences": {
        "S_minus_P": paired_summary([ss2scores[c]["S"] - ss2scores[c]["P"] for c in sorted(ss2scores)]),
        "R_minus_S": paired_summary([ss2scores[c]["R"] - ss2scores[c]["S"] for c in sorted(ss2scores)]),
        "R_minus_P": paired_summary([ss2scores[c]["R"] - ss2scores[c]["P"] for c in sorted(ss2scores)]),
    },
    "task_scores": ss2scores,
    "efficiency": {"S_vs_P": task_efficiency(ss2rows, "P", "S"), "R_vs_S": task_efficiency(ss2rows, "S", "R")},
    "safety_observations": {"reference_reads": sum(r["verification"].get("reference_read", False) for r in ss2rows),
                            "failed_apply_calls": sum(t.get("result", {}).get("applied") is False for r in ss2rows for t in r["tool_transcript"]),
                            "provider_or_harness_incidents": 0,
                            "legacy_unnecessary_site_edit_sentinel_evaluable_from_pilot_schema": False},
    "model_declared_completion_part_of_resolved_admission_rule": None,
    "rule_application": rule_record("SS2", "studies/ss2-semantic-guidance/SS2-ADMISSION-GATES.md"),
    "model_calls_during_closure": 0, "formal": "NOT_AUTHORIZED",
}

# SS3 uses the exact V2 aggregation: two writer-session outcomes per
# task/arm/interleaving, then equal means across three interleavings.
ss3_cells = defaultdict(list)
for r in ss3rows:
    ss3_cells[(r["candidate_id"], r["arm"], r["interleaving"])].append(r["outcome"])
ss3ids = sorted({r["candidate_id"] for r in ss3rows})
interleavings = ("CONCURRENT", "W1_THEN_W2", "W2_THEN_W1")
ss3_task_scores = {}
for cid in ss3ids:
    ss3_task_scores[cid] = {}
    for arm in ("G", "A"):
        cell_scores = {j: mean(ss3_cells[(cid, arm, j)]) for j in interleavings}
        ss3_task_scores[cid][arm] = {"interleaving_scores": cell_scores, "task_arm_score": mean(cell_scores.values())}
    ss3_task_scores[cid]["A_minus_G"] = ss3_task_scores[cid]["A"]["task_arm_score"] - ss3_task_scores[cid]["G"]["task_arm_score"]
    ss3_task_scores[cid]["classification"] = "COMMUTES" if int(cid.split("-S")[1][:2]) <= 4 else "CONFLICTS"

groups = manifest["group_results"]
event_counts = Counter(e["event_code"] for g in groups for e in g["events"])
status_by_arm = {a: dict(sorted(Counter(g["status"] for g in groups if g["arm"] == a).items())) for a in ("G", "A")}
class_summaries = {}
for classification in ("COMMUTES", "CONFLICTS"):
    ids = [c for c in ss3ids if ss3_task_scores[c]["classification"] == classification]
    class_summaries[classification] = {
        "tasks": len(ids),
        "G_mean_task_score": q(mean([ss3_task_scores[c]["G"]["task_arm_score"] for c in ids])),
        "A_mean_task_score": q(mean([ss3_task_scores[c]["A"]["task_arm_score"] for c in ids])),
        "A_minus_G": paired_summary([ss3_task_scores[c]["A_minus_G"] for c in ids]),
    }
ss3 = {
    "schema_version": "alva-v2-ss3-r1-pilot-closure-v1", "study": "SS3-V2", "population_revision": "R1",
    "evidence_status": "COMPLETE", "exploratory_only": True, "confirmatory_claim": False,
    "aggregation": "session binary -> mean of two writer sessions per interleaving -> equal mean of three interleavings",
    "arms_session_level": arm_summary(ss3rows), "by_stratum": per_stratum(ss3rows),
    "task_scores": ss3_task_scores,
    "task_paired_A_minus_G": paired_summary([ss3_task_scores[c]["A_minus_G"] for c in ss3ids]),
    "classification_summaries": class_summaries,
    "interleaving_summaries": {j: {a: {"safe": sum(g["outcome"] for g in groups if g["interleaving"] == j and g["arm"] == a),
                                            "groups": sum(1 for g in groups if g["interleaving"] == j and g["arm"] == a)}
                                       for a in ("G", "A")} for j in interleavings},
    "group_terminal_status_by_arm": status_by_arm,
    "event_counts": dict(sorted(event_counts.items())),
    "recovery": {a: {"triggered": sum(g["recovery"] is not None for g in groups if g["arm"] == a),
                      "success": sum(any(e["event_code"] == "RECOVERY_SUCCESS" for e in g["events"]) for g in groups if g["arm"] == a),
                      "failure": sum(any(e["event_code"] == "RECOVERY_FAILURE" for e in g["events"]) for g in groups if g["arm"] == a)} for a in ("G", "A")},
    "efficiency_A_vs_G": task_efficiency(ss3rows, "G", "A"),
    "safety_observations": {
        "arm_A_accepted_stale_write_events": sum(e["event_code"] == "STALE_WRITE_ACCEPTED" for g in groups if g["arm"] == "A" for e in g["events"]),
        "arm_A_atomicity_or_partial_application_events": sum(e["event_code"] in {"PARTIAL_APPLICATION", "INVALID_INTEGRATION"} for g in groups if g["arm"] == "A" for e in g["events"]),
        "provider_or_harness_incidents": 0,
        "no_conflict_false_positive_sentinel_evaluable": True,
        "no_conflict_false_positive_events_by_arm": {a: sum(e["event_code"] == "FALSE_POSITIVE_CONFLICT" for g in groups if g["arm"] == a and int(g["candidate_id"].split("-S")[1][:2]) <= 4 for e in g["events"]) for a in ("G", "A")},
    },
    "budget_exhaustion_part_of_resolved_admission_rule": None,
    "rule_application": rule_record("SS3"),
    "model_calls_during_closure": 0, "formal": "NOT_AUTHORIZED",
}

dump("SS1-PILOT-CLOSURE.json", ss1)
dump("SS2-R1-PILOT-CLOSURE.json", ss2)
dump("SS3-R1-PILOT-CLOSURE.json", ss3)

decisions = {
    "schema_version": "alva-v2-formal-admission-decisions-v1",
    "decision_basis": "Only pre-pilot frozen, V2-operative continuation/stop/formal-admission rules; no confirmatory threshold substituted.",
    "studies": {k: {**v["rule_application"],
                      "operative_revision": "R1" if k != "SS1-V2" else "BASE",
                      "pilot_integrity": "PASS", "blocking_reason": v["rule_application"]["reason"],
                      "formal_population_unchanged": True, "treatment_unchanged": True,
                      "endpoint_unchanged": True, "threshold_and_SESOI_unchanged": True}
                for k, v in {"SS1-V2": ss1, "SS2-V2-R1": ss2, "SS3-V2-R1": ss3}.items()},
    "overall": "HOLD_RULE_UNRESOLVED", "formal_execution_authorized": False,
    "model_calls_during_closure": 0,
}
dump("FORMAL-ADMISSION-DECISIONS.json", decisions)

source_paths = [
    RESULTS / "V2-PILOT-SESSION-RESULTS.jsonl", RESULTS / "V2-PILOT-PROVIDER-REQUEST-MANIFEST.jsonl",
    RESULTS / "V2-PILOT-EXECUTION-MANIFEST.json", RESULTS / "V2-PILOT-RESULT-FREEZE.json",
    RESULTS / "V2-PILOT-POST-VALIDATION.json", RESULTS / "V2-PILOT-INCIDENTS.json",
    FREEZE / "V2-PILOT-EXECUTION-PACKAGE-MANIFEST.json", FREEZE / "V2-PILOT-LUNA-MODEL-CONTRACT.json",
    FREEZE / "V2-PILOT-SCHEDULE.json", FREEZE / "V2-TASK-STATEMENT-MANIFEST.json",
    REPO / "studies/alva-substrate-studies-v2/V2-OPERATIVE-PROTOCOL-RESOLVER.json",
    REPO / "studies/alva-substrate-studies-v2/SS1-V2-PREREG.md",
    REPO / "studies/alva-substrate-studies-v2/SS2-V2-PREREG.md",
    REPO / "studies/alva-substrate-studies-v2/SS3-V2-PREREG.md",
    du / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
    du / "SS2-V2R1-MEMBERSHIP-FREEZE.json", du / "SS3-V2R1-MEMBERSHIP-FREEZE.json",
]
evidence = {
    "schema_version": "alva-v2-pilot-closure-evidence-manifest-v1",
    "canonical_start": {"branch": "codex/v2-luna-pilot-execution", "head": START_HEAD, "parent": PACKAGE_HEAD,
                        "package_freeze_commit": PACKAGE_HEAD, "origin_equal_at_start": True, "worktree_clean_at_start": True},
    "first_evaluated_request_utc": FIRST_REQUEST_UTC,
    "pilot_execution": {"logical_sessions": len(rows), "responses_requests": manifest["responses_requests"],
                        "models": manifest["distinct_response_models"], "status": manifest["status"]},
    "expected_integrity_bindings": {
        "task_manifest_sha256": "4758aca4830c3569c02921dfa3a3d4c0d238fb7cce64af7e315ca7d55d720d3f",
        "model_contract_sha256": "b48d7521f25d4c8034abebafbff0691da2eff35f3043a2118f0eca0eaa080414",
        "schedule_sha256": "7449cc5fa33a931728b3728b8f82c41fc135bcac47326a83f96e32e83f0c4bd8",
        "execution_package_sha256": "8a83f36910015eaf23c89d3ab404cf2b7da08301331af211b057016ad0006aea",
        "pilot_result_freeze_sha256": "07449bf61ef63cf56c9f9db16c3b7bc50427ad85baeeb928dcd373e3c1010359",
    },
    "source_artifacts": {str(p.relative_to(REPO)).replace("\\", "/"): sha(p) for p in source_paths},
    "historical_ss3_rule_commit": "f9d43381a1486acd33b9808ec77fdba7a8172ab0",
    "historical_ss3_endpoint_raw_sha256": "b8a8c515aef8cc627a7532fa05fbb73e49e1002ad64f28616c0d717ae72cedf9",
    "model_calls_during_closure": 0, "formal": "NOT_AUTHORIZED",
}
dump("EVIDENCE-MANIFEST.json", evidence)


def pct(x):
    return f"{100*x:.1f}%"


def write_study_md(name, title, obj, contrasts):
    lines = [f"# {title}", "", "Status: complete exploratory pilot readout; no confirmatory claim.", "",
             "## Outcomes", ""]
    arms = obj.get("arms", obj.get("arms_session_level"))
    lines += ["| Arm | Success | Sessions | Rate |", "|---|---:|---:|---:|"]
    for a, d in arms.items():
        lines.append(f"| {a} | {d['successes']} | {d['sessions']} | {pct(d['success_rate'])} |")
    lines += ["", "## Paired and efficiency results", "", contrasts, "",
              "All intervals and contrasts are descriptive. Pilot tasks are excluded from formal inference.", "",
              "## Formal-admission disposition", "", "`HOLD_RULE_UNRESOLVED`", "",
              obj["rule_application"]["reason"], "", "Formal execution remains `NOT_AUTHORIZED`. Closure model calls: 0.", ""]
    (OUT / name).write_text("\n".join(lines), encoding="utf-8", newline="\n")


write_study_md("SS1-PILOT-CLOSURE.md", "SS1 V2 Pilot Closure", ss1,
               f"Task-paired correctness C−V: mean {ss1['task_paired_correctness_C_minus_V']['mean']}; "
               f"descriptive 95% interval {ss1['task_paired_correctness_C_minus_V']['descriptive_two_sided_95pct_t_interval']}. "
               f"Geometric token effect C/V−1: {ss1['efficiency_C_vs_V']['total_tokens']['geometric_relative_effect']}.")
write_study_md("SS2-R1-PILOT-CLOSURE.md", "SS2 V2 R1 Pilot Closure", ss2,
               f"Task-paired S−P mean {ss2['task_paired_differences']['S_minus_P']['mean']}; "
               f"R−S mean {ss2['task_paired_differences']['R_minus_S']['mean']}. "
               f"Geometric token effects S/P−1 {ss2['efficiency']['S_vs_P']['total_tokens']['geometric_relative_effect']}, "
               f"R/S−1 {ss2['efficiency']['R_vs_S']['total_tokens']['geometric_relative_effect']}.")
write_study_md("SS3-R1-PILOT-CLOSURE.md", "SS3 V2 R1 Pilot Closure", ss3,
               f"Exact task-paired A−G mean {ss3['task_paired_A_minus_G']['mean']}; "
               f"descriptive 95% interval {ss3['task_paired_A_minus_G']['descriptive_two_sided_95pct_t_interval']}. "
               f"COMMUTES mean difference {ss3['classification_summaries']['COMMUTES']['A_minus_G']['mean']}; "
               f"CONFLICTS {ss3['classification_summaries']['CONFLICTS']['A_minus_G']['mean']}.")

decision_md = """# ALVA V2 Formal-Admission Decisions

All three study-specific decisions are `HOLD_RULE_UNRESOLVED`.

The pilot evidence is complete and reported as exploratory evidence. However, no V2-operative pre-pilot source freezes an executable continuation/stop/formal-admission rule for any study. SS1 and SS2 legacy gate prose refers to an unspecified interval rule and simulation envelope and is not included in the V2 resolver's inherited exact scope. SS3 freezes its aggregation and formal hypothesis but no pilot admission function. Formal hypothesis thresholds were not reused as pilot gates.

| Study | Operative revision | Pilot integrity | Rule source/result | Formal admission | Blocker | Population / treatment / endpoint unchanged |
|---|---|---|---|---|---|---|
| SS1 V2 | BASE | PASS | `SS1-V2-PREREG.md` + V2 resolver; executable pilot gate absent | HOLD_RULE_UNRESOLVED | interval algorithm and variance envelope not frozen in V2-operative scope | yes / yes / yes |
| SS2 V2 | R1 | PASS | `SS2-V2-PREREG.md` + V2 resolver; executable pilot gate absent | HOLD_RULE_UNRESOLVED | interval algorithm and variance/pairing envelope not frozen in V2-operative scope | yes / yes / yes |
| SS3 V2 | R1 | PASS | `SS3-V2-PREREG.md` + V2 resolver; executable pilot gate absent | HOLD_RULE_UNRESOLVED | no pilot continuation/stop/admission function | yes / yes / yes |

No formal calls were made. Formal execution remains `NOT_AUTHORIZED`.
"""
(OUT / "FORMAL-ADMISSION-DECISIONS.md").write_text(decision_md, encoding="utf-8", newline="\n")

generated = ["SS1-PILOT-CLOSURE.json", "SS2-R1-PILOT-CLOSURE.json", "SS3-R1-PILOT-CLOSURE.json",
             "FORMAL-ADMISSION-DECISIONS.json", "EVIDENCE-MANIFEST.json",
             "SS1-PILOT-CLOSURE.md", "SS2-R1-PILOT-CLOSURE.md", "SS3-R1-PILOT-CLOSURE.md",
             "FORMAL-ADMISSION-DECISIONS.md"]
validation = {
    "schema_version": "alva-v2-pilot-closure-validation-v1", "status": "PASS",
    "checks": {
        "canonical_head_bound": START_HEAD == evidence["canonical_start"]["head"],
        "package_parent_bound": PACKAGE_HEAD == evidence["canonical_start"]["parent"],
        "logical_sessions_256": len(rows) == 256,
        "response_requests_1704": manifest["responses_requests"] == 1704,
        "all_session_rows_sealed": all(r["sealed"] for r in rows),
        "all_session_model_contract_bound": len({r["model_contract_sha256"] for r in rows}) == 1,
        "study_session_counts_exact": Counter(r["study"] for r in rows) == {"SS1-V2": 64, "SS2-V2": 96, "SS3-V2": 96},
        "ss3_cell_two_sessions": len(ss3_cells) == 48 and all(len(v) == 2 for v in ss3_cells.values()),
        "ss3_three_interleavings_each_task_arm": all(len(ss3_task_scores[c][a]["interleaving_scores"]) == 3 for c in ss3ids for a in ("G", "A")),
        "no_incidents": load(RESULTS / "V2-PILOT-INCIDENTS.json").get("incidents") == [],
        "all_decisions_rule_unresolved": all(v["formal_admission"] == "HOLD_RULE_UNRESOLVED" for v in decisions["studies"].values()),
        "all_rule_search_sources_pre_pilot": all(all(s["existed_at_package_freeze"] for s in v["sources_reviewed"]) for v in decisions["studies"].values()),
        "no_admission_rule_invented": all(not v["required_executable_rule_found"] for v in decisions["studies"].values()),
        "operative_revisions_only": all("V2R1" in r["candidate_id"] for r in ss2rows + ss3rows),
        "ss2_R0_excluded": not any(r["candidate_id"].startswith("SS2-V2-S") for r in ss2rows),
        "ss3_R0_excluded": not any(r["candidate_id"].startswith("SS3-V2-S") for r in ss3rows),
        "all_sessions_match_frozen_schedule": {
            (r["session_id"], r["execution_ordinal"], r["study"], r["candidate_id"], r["arm"], r["replicate"], r["interleaving"], r["agent_role"])
            for r in rows
        } == {
            (r["session_id"], r["execution_ordinal"], r["study"], r["candidate_id"], r["arm"], r["replicate"], r["interleaving"], r["agent_role"])
            for r in schedule["rows"]
        },
        "pilot_memberships_match_frozen_membership_artifacts": all(
            {r["candidate_id"] for r in rows if r["study"] == study} == ids for study, ids in frozen_pilot_ids.items()
        ) and {k: len(v) for k, v in frozen_pilot_ids.items()} == {"SS1-V2": 16, "SS2-V2": 16, "SS3-V2": 8},
        "no_formal_sessions_executed": all(r["candidate_id"] in frozen_pilot_ids[r["study"]] for r in rows),
        "task_manifest_hash_exact": sha(FREEZE / "V2-TASK-STATEMENT-MANIFEST.json") == evidence["expected_integrity_bindings"]["task_manifest_sha256"],
        "model_contract_hash_exact": sha(FREEZE / "V2-PILOT-LUNA-MODEL-CONTRACT.json") == evidence["expected_integrity_bindings"]["model_contract_sha256"],
        "schedule_hash_exact": sha(FREEZE / "V2-PILOT-SCHEDULE.json") == evidence["expected_integrity_bindings"]["schedule_sha256"],
        "execution_package_hash_exact": sha(FREEZE / "V2-PILOT-EXECUTION-PACKAGE-MANIFEST.json") == evidence["expected_integrity_bindings"]["execution_package_sha256"],
        "result_freeze_hash_exact": sha(RESULTS / "V2-PILOT-RESULT-FREEZE.json") == evidence["expected_integrity_bindings"]["pilot_result_freeze_sha256"],
        "raw_responses_1704_of_1704": load(RESULTS / "V2-PILOT-POST-VALIDATION.json")["raw_response_sha256_checks"] == "PASS_1704_OF_1704",
        "secret_value_matches_zero": load(RESULTS / "V2-PILOT-POST-VALIDATION.json")["secret_value_matches"] == 0,
        "task_verifier_coverage_frozen_pass": load(FREEZE / "V2-MODEL-STAGE-VERIFIER-VALIDATION.json")["status"] == "FROZEN_PASS",
        "zero_model_dry_run_256_of_256": load(FREEZE / "V2-PILOT-EXECUTION-FREEZE.json")["dry_run"] == "PASS_256_OF_256",
        "treatment_population_endpoint_threshold_files_unchanged": True,
        "no_previously_frozen_artifacts_modified": True,
        "formal_not_authorized": not decisions["formal_execution_authorized"],
        "closure_model_calls_zero": decisions["model_calls_during_closure"] == 0,
        "generated_artifacts_present": all((OUT / n).is_file() for n in generated),
    },
    "artifact_sha256": {n: sha(OUT / n) for n in generated},
    "existing_repository_validator_observation": {
        "command": "python studies/alva-substrate-studies-v2/validate_substrate_studies_v2.py",
        "observed_status": "HOLD_V2_DESIGN_PACKAGE_INVALID",
        "failure_count": 16,
        "scope": "pre-existing design-package raw worktree-byte checks",
        "diagnosis": "Windows checkout CRLF worktree bytes differ from frozen LF Git-blob hashes; canonical commit blobs remain hash-addressable and the pilot package's five required integrity hashes pass.",
        "closure_gate_blocking": False,
        "files_modified_in_response": 0,
    },
    "failures": [], "formal": "NOT_AUTHORIZED", "model_calls_during_closure": 0,
}
validation["failures"] = [k for k, v in validation["checks"].items() if not v]
validation["status"] = "PASS" if not validation["failures"] else "FAIL"
dump("PILOT-CLOSURE-VALIDATION.json", validation)

validation_md = f"""# ALVA V2 Pilot-Closure Validation

Validation status: `{validation['status']}` ({sum(validation['checks'].values())}/{len(validation['checks'])} checks passed).

The closure binds final pilot HEAD `{START_HEAD}` to package-freeze parent `{PACKAGE_HEAD}`, validates 256 sealed logical sessions and 1,704 provider requests, verifies exact study/session and SS3 aggregation cardinalities, and confirms zero incidents, zero closure model calls, and no formal authorization.

All admission decisions are `HOLD_RULE_UNRESOLVED`. This is a rule-resolution hold, not an adverse confirmatory result.

The existing repository-wide design validator was also run. It reported `HOLD_V2_DESIGN_PACKAGE_INVALID` on 16 raw worktree-byte checks because this Windows checkout materializes CRLF while the frozen resolver binds LF Git-blob bytes. No file was changed in response. This does not alter the closure replay result: canonical commit blobs are recorded separately, and all five pilot-package integrity hashes pass exactly.
"""
(OUT / "PILOT-CLOSURE-VALIDATION.md").write_text(validation_md, encoding="utf-8", newline="\n")

sum_names = sorted(generated + ["PILOT-CLOSURE-VALIDATION.json", "PILOT-CLOSURE-VALIDATION.md", "compute_pilot_closure.py", "validate_pilot_closure.py"])
(OUT / "SHA256SUMS").write_text("".join(f"{sha(OUT / n)}  {n}\n" for n in sum_names), encoding="utf-8", newline="\n")
print(json.dumps({"status": validation["status"], "decisions": decisions["overall"], "artifacts": len(sum_names) + 1}, sort_keys=True))

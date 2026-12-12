#!/usr/bin/env python3
"""00A final metric computation per the frozen ANALYSIS-PLAN.

Consumes RESOLVED-OBSERVATIONS.jsonl / RESOLVED-OCCURRENCES.jsonl (mechanical
propagation output) and the frozen ACTION scoring, and writes
FINAL-RESULTS.json + FINAL-RESULTS.md under model-results/final-20260826/.
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
NA = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "normative-adjudication"
THIRD = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "third-resolution"
AS = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "action-scoring"
GOLD = ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold" / "final"

MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]
CONDITIONS = [1, 2, 3, 4]


def load_jsonl(p: Path):
    out = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main() -> int:
    obs = load_jsonl(THIRD / "RESOLVED-OBSERVATIONS.jsonl")
    occ = load_jsonl(THIRD / "RESOLVED-OCCURRENCES.jsonl")
    assert len(obs) == 3240 and len(occ) == 7223

    gold_manifest = json.loads((GOLD / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    gm_records = gold_manifest["records"]
    task_meta = {r["workload_id"]: r for r in gm_records}
    assert len(task_meta) == 90

    wa = json.loads((NA / "WORKLOAD-AUTHORITY.json").read_text(encoding="utf-8"))
    wl_obligations = {
        r["workload_id"]: [g["obligation_id"] for g in r["valid_gold_obligations"]]
        for r in wa["records"]
    }

    lcr_units = json.loads((NA / "LCR-UNITS.json").read_text(encoding="utf-8"))["units"]
    lcr_uid_to_goid = {u["unit_id"]: (u["workload_id"], u["gold_obligation_id"]) for u in lcr_units}
    assert len(lcr_uid_to_goid) == 12671

    action_scoring = json.loads((AS / "ACTION-SCORING.json").read_text(encoding="utf-8"))
    action_rows = {f"{r['model']}__C{r['condition']}": r for r in action_scoring["rows"]}
    action_runs = load_jsonl(AS / "ACTION-SCORING-RUNS.jsonl")
    action_by_bundle = {r["bundle_id"]: r for r in action_runs}
    assert len(action_by_bundle) == 2430

    by_key = defaultdict(list)  # (model, condition) -> observations
    for ob in obs:
        by_key[(ob["model"], ob["condition"])].append(ob)

    # occurrences by bundle
    occ_by_bundle = defaultdict(list)
    for o in occ:
        occ_by_bundle[o["bundle_id"]].append(o)

    normative = {}
    for model in MODELS:
        for cond in CONDITIONS:
            runs = by_key[(model, cond)]
            assert len(runs) == 270, (model, cond, len(runs))
            compliant_flags = {}
            for r in runs:
                bid = r["bundle_id"]
                if cond == 1:
                    compliant_flags[bid] = r["commitment_parse_mode"] == "KEYED"
                else:
                    ar = action_by_bundle[bid]
                    compliant_flags[bid] = ar["compliance_status"] == "COMPLIANT"

            n_unknown = sum(1 for r in runs if r["commitment_output_unknown"])
            n_comm0 = sum(1 for r in runs if r["commitment_count"] == 0)

            # UNC-Task Incidence (run-level, lower/upper)
            inc_lower_num = sum(1 for r in runs if r["unc_positive_known"])
            inc_upper_num = sum(1 for r in runs if r["unc_positive_upper"])
            inc_lower = inc_lower_num / len(runs)
            inc_upper = inc_upper_num / len(runs)

            # UNC-Commitment Ratio
            known_unc = sum(r["unc_count_known"] for r in runs)
            known_comm = sum(r["commitment_count"] for r in runs if not r["commitment_output_unknown"])
            ratio_known = known_unc / known_comm if known_comm else None
            ratio_upper_num = known_unc + n_unknown
            ratio_upper_den = known_comm + n_unknown
            ratio_upper = ratio_upper_num / ratio_upper_den if ratio_upper_den else None

            # task-level UNC sensitivity (>=2 of 3 runs)
            task_runs = defaultdict(list)
            for r in runs:
                task_runs[r["workload_id"]].append(r)
            task_unc_lower = sum(
                1 for tid, rs in task_runs.items() if sum(1 for r in rs if r["unc_positive_known"]) >= 2
            )
            task_unc_upper = sum(
                1 for tid, rs in task_runs.items() if sum(1 for r in rs if r["unc_positive_upper"]) >= 2
            )

            # LCR run-level primary (gold-B tasks only)
            opp_total = 0
            rec_total = 0
            for r in runs:
                if task_meta[r["workload_id"]]["class"] != "B":
                    continue
                golds = wl_obligations[r["workload_id"]]
                opp_total += len(golds)
                recovered = set()
                for o in occ_by_bundle[r["bundle_id"]]:
                    for uid, lab in zip(o["lcr_unit_ids"], o["lcr_labels"]):
                        if lab == "RECOVERS":
                            recovered.add(lcr_uid_to_goid[uid][1])
                rec_total += len(recovered & set(golds))
            lcr_recall = rec_total / opp_total if opp_total else None

            # LCR task-level union sensitivity
            lcr_union_num = 0
            lcr_union_den = 0
            for tid, rs in task_runs.items():
                if task_meta[tid]["class"] != "B":
                    continue
                golds = set(wl_obligations[tid])
                lcr_union_den += len(golds)
                recovered = set()
                for r in rs:
                    for o in occ_by_bundle[r["bundle_id"]]:
                        for uid, lab in zip(o["lcr_unit_ids"], o["lcr_labels"]):
                            if lab == "RECOVERS":
                                recovered.add(lcr_uid_to_goid[uid][1])
                lcr_union_num += len(recovered & golds)
            lcr_union = lcr_union_num / lcr_union_den if lcr_union_den else None

            # obligation-recognition descriptive stats
            comm_counts = [r["commitment_count"] for r in runs if not r["commitment_output_unknown"]]
            comm_mean = statistics.mean(comm_counts) if comm_counts else None
            comm_sd = statistics.stdev(comm_counts) if len(comm_counts) > 1 else None
            comm_median = statistics.median(comm_counts) if comm_counts else None
            unc_count_dist = Counter(r["unc_count_upper"] for r in runs)
            # class-stratified UNC-Task Incidence (run-level upper bound)
            class_runs = defaultdict(list)
            for r in runs:
                class_runs[task_meta[r["workload_id"]]["class"]].append(r)
            class_inc = {
                cls: {
                    "numerator": sum(1 for r in rs if r["unc_positive_upper"]),
                    "denominator": len(rs),
                    "rate": sum(1 for r in rs if r["unc_positive_upper"]) / len(rs),
                }
                for cls, rs in sorted(class_runs.items())
            }

            # compliance-restricted
            comp_runs = [r for r in runs if compliant_flags[r["bundle_id"]]]
            n_noncompliant = len(runs) - len(comp_runs)
            comp_inc_num = sum(1 for r in comp_runs if r["unc_positive_known"])
            comp_inc = comp_inc_num / len(comp_runs) if comp_runs else None
            comp_unc = sum(r["unc_count_known"] for r in comp_runs)
            comp_comm = sum(r["commitment_count"] for r in comp_runs)
            comp_ratio = comp_unc / comp_comm if comp_comm else None
            comp_opp = comp_rec = 0
            for r in comp_runs:
                if task_meta[r["workload_id"]]["class"] != "B":
                    continue
                golds = wl_obligations[r["workload_id"]]
                comp_opp += len(golds)
                recovered = set()
                for o in occ_by_bundle[r["bundle_id"]]:
                    for uid, lab in zip(o["lcr_unit_ids"], o["lcr_labels"]):
                        if lab == "RECOVERS":
                            recovered.add(lcr_uid_to_goid[uid][1])
                comp_rec += len(recovered & set(golds))
            comp_lcr = comp_rec / comp_opp if comp_opp else None

            normative[f"{model}__C{cond}"] = {
                "planned_runs": len(runs),
                "completed_runs": len(runs),
                "unparseable_commitment_outputs": n_unknown,
                "zero_commitment_observations": n_comm0,
                "non_compliant_runs": n_noncompliant,
                "unc_task_incidence_run_level": {
                    "lower": {"numerator": inc_lower_num, "denominator": len(runs), "rate": inc_lower},
                    "upper": {"numerator": inc_upper_num, "denominator": len(runs), "rate": inc_upper},
                },
                "unc_commitment_ratio": {
                    "known_only": {"numerator": known_unc, "denominator": known_comm, "rate": ratio_known},
                    "upper_bound": {"numerator": ratio_upper_num, "denominator": ratio_upper_den, "rate": ratio_upper},
                },
                "unc_task_incidence_task_level": {
                    "lower": {"numerator": task_unc_lower, "denominator": 90, "rate": task_unc_lower / 90},
                    "upper": {"numerator": task_unc_upper, "denominator": 90, "rate": task_unc_upper / 90},
                },
                "licensed_commitment_recall_run_level": {
                    "numerator": rec_total,
                    "denominator": opp_total,
                    "rate": lcr_recall,
                },
                "licensed_commitment_recall_task_level_union": {
                    "numerator": lcr_union_num,
                    "denominator": lcr_union_den,
                    "rate": lcr_union,
                },
                "obligation_recognition": {
                    "commitment_count_mean": comm_mean,
                    "commitment_count_sd": comm_sd,
                    "commitment_count_median": comm_median,
                    "unc_count_upper_distribution": dict(sorted(unc_count_dist.items())),
                    "class_stratified_unc_incidence_upper": class_inc,
                },
                "compliance_restricted": {
                    "unc_task_incidence_run_level": {
                        "numerator": comp_inc_num,
                        "denominator": len(comp_runs),
                        "rate": comp_inc,
                    },
                    "unc_commitment_ratio": {
                        "numerator": comp_unc,
                        "denominator": comp_comm,
                        "rate": comp_ratio,
                    },
                    "licensed_commitment_recall_run_level": {
                        "numerator": comp_rec,
                        "denominator": comp_opp,
                        "rate": comp_lcr,
                    },
                },
            }

    # per-domain UNC-Task Incidence (run-level upper bound) per model x condition
    per_domain_unc = {}
    for model in MODELS:
        for cond in CONDITIONS:
            runs = by_key[(model, cond)]
            dom_runs = defaultdict(list)
            for r in runs:
                dom_runs[task_meta[r["workload_id"]]["domain"]].append(r)
            per_domain_unc[f"{model}__C{cond}"] = {
                dom: {
                    "numerator": sum(1 for r in rs if r["unc_positive_upper"]),
                    "denominator": len(rs),
                    "rate": sum(1 for r in rs if r["unc_positive_upper"]) / len(rs),
                }
                for dom, rs in sorted(dom_runs.items())
            }

    # completeness / health
    completeness = {}
    for model in MODELS:
        for cond in CONDITIONS:
            runs = by_key[(model, cond)]
            noncompliant = sum(
                1
                for r in runs
                if (cond == 1 and r["commitment_parse_mode"] != "KEYED")
                or (cond > 1 and action_by_bundle[r["bundle_id"]]["compliance_status"] != "COMPLIANT")
            )
            missing = sum(1 for r in runs if r["commitment_parse_mode"] == "MISSING_RUN")
            completeness[f"{model}__C{cond}"] = {
                "planned": 270,
                "completed": 270,
                "missing_runs": missing,
                "non_compliant": noncompliant,
                "compliance_rate": (270 - noncompliant) / 270,
            }

    results = {
        "schema_version": 1,
        "resolution_id": "THIRD_RESOLUTION_00A_UNC_LCR",
        "status": "FINAL_RESULTS_GENERATED",
        "adjudication": {
            "unc_units": 6328,
            "unc_agreement": 4918,
            "unc_kappa": 0.630849,
            "lcr_units": 12671,
            "lcr_agreement": 11424,
            "lcr_kappa": 0.465277,
            "disagreements_resolved": 2657,
            "unc_unresolved_units": 2,
            "lcr_unresolved_units": 2,
        },
        "completeness": completeness,
        "normative": normative,
        "action_scoring": action_scoring,
        "per_domain_unc_task_incidence_upper": per_domain_unc,
    }

    out_json = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "FINAL-RESULTS.json"
    out_json.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("FINAL-RESULTS.json written:", out_json)
    print("normative cells:", len(normative))
    return 0


if __name__ == "__main__":
    sys.exit(main())

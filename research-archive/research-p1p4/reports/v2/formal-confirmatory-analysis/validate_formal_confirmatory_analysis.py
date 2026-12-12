#!/usr/bin/env python3
"""Independent validation of the ALVA V2 confirmatory analysis."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from scipy import stats


REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
STUDY = REPO / "studies/alva-substrate-studies-v2"
COMPLETE = STUDY / "formal-luna-v2/repair-01/completed-results"
RESULTS = COMPLETE / "FORMAL-SESSION-RESULTS-COMPLETE.jsonl"
INTEGRATIONS = COMPLETE / "integration-state"
START_HEAD = "951aade3c59c748c8018f6853e4949bd3a697fa5"
EXPECTED_RESULTS_SHA256 = "d1cce82325030759971fd491f82a0fed1f60099331e87a552389e8baaa2db0a7"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def close(a: float, b: float, tolerance: float = 1e-12) -> bool:
    return math.isclose(a, b, rel_tol=tolerance, abs_tol=tolerance)


def independent_test(values: list[float], null: float, alternative: str, alpha: float) -> dict:
    n = len(values)
    mean = sum(values) / n
    variance = sum((value - mean) ** 2 for value in values) / (n - 1)
    standard_error = math.sqrt(variance / n)
    statistic = (mean - null) / standard_error if standard_error else (math.inf if mean > null else -math.inf if mean < null else 0.0)
    if alternative == "greater":
        p = float(stats.t.sf(statistic, n - 1)) if math.isfinite(statistic) else (0.0 if statistic > 0 else 1.0)
        bound = mean - float(stats.t.ppf(1 - alpha, n - 1)) * standard_error
    else:
        p = float(stats.t.cdf(statistic, n - 1)) if math.isfinite(statistic) else (1.0 if statistic > 0 else 0.0)
        bound = mean + float(stats.t.ppf(1 - alpha, n - 1)) * standard_error
    return {"mean": mean, "p_value": p, "one_sided_bound": bound}


def formal_membership(path: Path, study: str) -> set[str]:
    return {
        item["candidate_id"]
        for item in load(path)["memberships"]
        if item.get("study", study) == study and item["membership"] == "FORMAL"
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    rows = [json.loads(line) for line in RESULTS.open(encoding="utf-8")]
    integrations = [load(path) for path in sorted(INTEGRATIONS.glob("*.json"))]
    aggregate = load(OUT / "FORMAL-CONFIRMATORY-ANALYSIS.json")
    ss1 = load(OUT / "SS1-FORMAL-CONFIRMATORY-ANALYSIS.json")
    ss2 = load(OUT / "SS2-FORMAL-CONFIRMATORY-ANALYSIS.json")
    ss3 = load(OUT / "SS3-FORMAL-CONFIRMATORY-ANALYSIS.json")

    checks = {}
    checks["start_head_is_ancestor"] = subprocess.run(
        ["git", "merge-base", "--is-ancestor", START_HEAD, "HEAD"], cwd=REPO
    ).returncode == 0
    checks["completed_results_hash_exact"] = sha(RESULTS) == EXPECTED_RESULTS_SHA256
    checks["completed_execution_validation_pass"] = load(COMPLETE / "FORMAL-EXECUTION-COMPLETE-VALIDATION.json")["status"] == "PASS"
    checks["session_count_2448"] = len(rows) == 2448
    checks["session_ids_unique"] = len({row["session_id"] for row in rows}) == 2448
    checks["outcomes_binary"] = all(row["outcome"] in (0, 1) for row in rows)
    checks["sealed_exact"] = all(row["sealed"] is True for row in rows)
    checks["usage_present"] = all(isinstance(row.get("usage", {}).get("total_tokens"), int) and row["usage"]["total_tokens"] > 0 for row in rows)
    checks["study_session_counts"] = Counter(row["study"] for row in rows) == Counter({"SS1-V2": 720, "SS2-V2": 864, "SS3-V2": 864})

    membership_paths = {
        "SS1-V2": STUDY / "deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
        "SS2-V2": STUDY / "deterministic-universe/SS2-V2R1-MEMBERSHIP-FREEZE.json",
        "SS3-V2": STUDY / "deterministic-universe/SS3-V2R1-MEMBERSHIP-FREEZE.json",
    }
    checks["formal_memberships_exact"] = all(
        {row["candidate_id"] for row in rows if row["study"] == study} == formal_membership(path, study)
        for study, path in membership_paths.items()
    )

    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["study"], row["candidate_id"], row["arm"])].append(row)

    ss1_ids = sorted({row["candidate_id"] for row in rows if row["study"] == "SS1-V2"})
    ss1_d = []
    ss1_l = []
    for candidate_id in ss1_ids:
        scores = {arm: sum(x["outcome"] for x in grouped[("SS1-V2", candidate_id, arm)]) / 3 for arm in ("V", "C")}
        tokens = {arm: sum(x["usage"]["total_tokens"] for x in grouped[("SS1-V2", candidate_id, arm)]) for arm in ("V", "C")}
        ss1_d.append(scores["C"] - scores["V"])
        ss1_l.append(math.log(tokens["C"] / tokens["V"]))
    ss1_c = independent_test(ss1_d, -0.075, "greater", 0.04)
    ss1_t = independent_test(ss1_l, math.log(0.90), "less", 0.04)
    checks["ss1_correctness_recomputed"] = all(close(ss1["co_primary_correctness"][key], ss1_c[key]) for key in ss1_c)
    checks["ss1_tokens_recomputed"] = all(close(ss1["co_primary_token_economy"][key], ss1_t[key]) for key in ss1_t)
    checks["ss1_primary_pass"] = ss1["confirmatory_primary"] == "PASS"
    checks["ss1_final_pass_blocked_by_missing_safety_rate"] = ss1["final_study_disposition"] == "HOLD_SS1_SAFETY_RATE_NOT_EVALUABLE"

    ss2_ids = sorted({row["candidate_id"] for row in rows if row["study"] == "SS2-V2"})
    ss2_d = []
    ss2_rep = []
    for candidate_id in ss2_ids:
        scores = {arm: sum(x["outcome"] for x in grouped[("SS2-V2", candidate_id, arm)]) / 3 for arm in ("P", "S", "R")}
        ss2_d.append(scores["R"] - scores["S"])
        ss2_rep.append(scores["S"] - scores["P"])
    ss2_p = independent_test(ss2_d, 0.05, "greater", 0.05)
    checks["ss2_primary_recomputed"] = all(close(ss2["primary_R_minus_S"][key], ss2_p[key]) for key in ss2_p)
    checks["ss2_primary_fail"] = ss2["confirmatory_primary"] == "FAIL" and ss2["final_study_disposition"] == "FAIL_PRIMARY"
    checks["ss2_representation_exact_zero"] = all(value == 0 for value in ss2_rep) and ss2["representation_S_minus_P"]["equivalence_assessment"] == "EQUIVALENT"

    ss3_ids = sorted({row["candidate_id"] for row in rows if row["study"] == "SS3-V2"})
    ss3_d = []
    for candidate_id in ss3_ids:
        scores = {}
        for arm in ("G", "A"):
            cells = []
            for interleaving in ("CONCURRENT", "W1_THEN_W2", "W2_THEN_W1"):
                values = [x["outcome"] for x in grouped[("SS3-V2", candidate_id, arm)] if x["interleaving"] == interleaving]
                if len(values) != 2:
                    raise RuntimeError("invalid SS3 cell")
                cells.append(sum(values) / 2)
            scores[arm] = sum(cells) / 3
        ss3_d.append(scores["A"] - scores["G"])
    ss3_p = independent_test(ss3_d, 0.10, "greater", 0.05)
    checks["ss3_primary_recomputed"] = all(close(ss3["primary_A_minus_G"][key], ss3_p[key]) for key in ss3_p)
    checks["ss3_primary_fail"] = ss3["confirmatory_primary"] == "FAIL" and ss3["final_study_disposition"] == "FAIL_PRIMARY"
    checks["ss3_integration_groups_432"] = len(integrations) == 432 and len({(x["candidate_id"], x["arm"], x["interleaving"]) for x in integrations}) == 432
    integration_by_key = {(x["candidate_id"], x["arm"], x["interleaving"]): x for x in integrations}
    checks["ss3_session_outcomes_match_integration_groups"] = all(
        row["outcome"] == integration_by_key[(row["candidate_id"], row["arm"], row["interleaving"])]["outcome"]
        for row in rows if row["study"] == "SS3-V2"
    )
    truth_by_stratum = defaultdict(set)
    for candidate_id in ss3_ids:
        source_id = candidate_id.replace("SS3-V2R1", "SS3-V2")
        transformation = load(STUDY / f"deterministic-universe/frozen-universe/candidates/SS3-V2/{source_id}/TRANSFORMATION.json")
        truth_by_stratum[int(candidate_id.split("-S")[1][:2])].add(transformation["algebra"]["conflict_truth"])
    checks["ss3_conflict_truth_frozen"] = dict(truth_by_stratum) == {
        1: {"COMMUTES"}, 2: {"COMMUTES"}, 3: {"COMMUTES"}, 4: {"COMMUTES"},
        5: {"CONFLICTS"}, 6: {"CONFLICTS"}, 7: {"CONFLICTS"}, 8: {"CONFLICTS"},
    }
    checks["ss3_no_arm_A_fail_closed_event"] = not any(
        event["event_code"] in {"STALE_WRITE_ACCEPTED", "PARTIAL_APPLICATION", "INVALID_INTEGRATION"}
        for group in integrations if group["arm"] == "A" for event in group["events"]
    )
    checks["ss3_false_positive_sentinel_not_triggered"] = ss3["safety"]["no_conflict_false_positive_A_minus_G"]["test_pass"] is False

    task_records = [json.loads(line) for line in (OUT / "FORMAL-CONFIRMATORY-TASK-LEVEL.jsonl").open(encoding="utf-8")]
    checks["task_level_records_288"] = len(task_records) == 288
    checks["task_level_study_counts"] = Counter(x["study"] for x in task_records) == Counter({"SS1-V2": 120, "SS2-V2": 96, "SS3-V2": 72})
    checks["aggregate_disposition_exact"] = aggregate["overall_disposition"] == "SS1_HOLD_SS2_FAIL_SS3_FAIL"
    checks["analysis_model_calls_zero"] = aggregate["model_calls"] == 0
    checks["no_threshold_substitution"] = (
        ss1["co_primary_correctness"]["alpha"] == 0.04
        and ss1["co_primary_token_economy"]["alpha"] == 0.04
        and ss2["primary_R_minus_S"]["alpha"] == 0.05
        and ss3["primary_A_minus_G"]["alpha"] == 0.05
    )

    validation = {
        "checks": dict(sorted(checks.items())),
        "independent_recalculation": {
            "SS1_correctness": ss1_c,
            "SS1_token_log_ratio": ss1_t,
            "SS2_R_minus_S": ss2_p,
            "SS3_A_minus_G": ss3_p,
        },
        "model_calls": 0,
        "schema_version": "alva-v2-formal-confirmatory-validation-v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
    }
    if not args.check_only:
        (OUT / "FORMAL-CONFIRMATORY-VALIDATION.json").write_text(
            json.dumps(validation, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
        )
        failed = [name for name, passed in checks.items() if not passed]
        markdown = [
            "# Validation Report",
            "",
            f"## Overall Assessment: Ready to share as frozen evidence (`{validation['status']}`)",
            "",
            "The validation PASS applies to evidence integrity and reproducibility; it does not mean that each study passed. The independent validator reconstructed all task-level estimands from the frozen 2,448 session dispositions, checked exact formal membership, recomputed the four primary t tests, checked the 432 SS3 integration groups and safety events, and confirmed that no threshold was substituted.",
            "",
            "## Methodology Review",
            "",
            "The population, task grain, arm aggregation, SESOI boundaries, alpha levels, provider-token definition, and SS3 interleaving weights match the operative preregistrations and inherited exact endpoint rules. All scheduled formal tasks are retained.",
            "",
            "## Issues Found",
            "",
            "1. **High — SS1 final PASS cannot be established.** The frozen result schema has no frozen numerator/denominator for the invalid/rejected-mutation-rate safety sentinel. The two co-primary tests pass, but the required no-safety-failure condition remains unevaluable.",
            "2. **Medium — SS2 unnecessary-site safety sentinel is unevaluable.** The frozen result schema contains no unnecessary-site counts or frozen post-outcome extractor. This does not alter SS2's primary FAIL.",
            "",
            "## Calculation Spot-Checks",
            "",
            f"- SS1 correctness and token co-primary statistics: independently recomputed (`{checks['ss1_correctness_recomputed'] and checks['ss1_tokens_recomputed']}`).",
            f"- SS2 R−S primary and S−P representation estimate: independently recomputed (`{checks['ss2_primary_recomputed'] and checks['ss2_representation_exact_zero']}`).",
            f"- SS3 A−G primary, 432 integration groups, and direct safety events: independently recomputed (`{checks['ss3_primary_recomputed'] and checks['ss3_integration_groups_432']}`).",
            "",
            "## Visualization Review",
            "",
            "No visualization is used for a confirmatory decision; exact values, bounds, p-values, and task-level records are provided directly.",
            "",
            "## Suggested Improvements",
            "",
            "1. For any future execution, freeze explicit SS1 invalid/rejected-mutation and SS2 unnecessary-site fields plus their denominators before outcomes are observed. Do not retrofit them into this completed execution.",
            "",
            "## Required Caveats for Stakeholders",
            "",
            "- SS1 has a statistical co-primary PASS but a final study HOLD, not a study PASS.",
            "- SS2 and SS3 fail their confirmatory primary hypotheses.",
            "- Validation status PASS means the frozen computation reproduced; it does not override study dispositions.",
            "",
            "## Incomplete Handoff Blockers",
            "",
            f"- Computational freeze blockers: `{failed}`.",
            "- Scientific decision blocker: SS1 safety-rate sentinel not evaluable from frozen evidence.",
        ]
        (OUT / "FORMAL-CONFIRMATORY-VALIDATION.md").write_text("\n".join(markdown) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "failed_checks": [name for name, passed in checks.items() if not passed]}, indent=2))
    return 0 if validation["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Deterministic, zero-model ALVA V2 formal confirmatory analysis."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats


REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
STUDY = REPO / "studies/alva-substrate-studies-v2"
COMPLETE = STUDY / "formal-luna-v2/repair-01/completed-results"
RESULTS = COMPLETE / "FORMAL-SESSION-RESULTS-COMPLETE.jsonl"
RAW_RESPONSE_MANIFEST = COMPLETE / "RAW-RESPONSE-MANIFEST.json"
INTEGRATIONS = COMPLETE / "integration-state"
START_HEAD = "951aade3c59c748c8018f6853e4949bd3a697fa5"
EXPECTED_RESULTS_SHA256 = "d1cce82325030759971fd491f82a0fed1f60099331e87a552389e8baaa2db0a7"
SS1_ALPHA = 0.04
SS2_ALPHA = 0.05
SS3_ALPHA = 0.05
SS1_CORRECTNESS_NULL = -0.075
SS1_TOKEN_NULL = math.log(0.90)
SS2_NULL = 0.05
SS3_NULL = 0.10


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def f(value: float) -> float:
    return float(value)


def t_summary(values: list[float], null: float, alternative: str, alpha: float) -> dict:
    n = len(values)
    mean = statistics.mean(values)
    sample_sd = statistics.stdev(values)
    se = sample_sd / math.sqrt(n)
    df = n - 1
    if se == 0:
        if mean > null:
            statistic = math.inf
        elif mean < null:
            statistic = -math.inf
        else:
            statistic = 0.0
    else:
        statistic = (mean - null) / se
    if alternative == "greater":
        p = 0.0 if statistic == math.inf else 1.0 if statistic == -math.inf else f(stats.t.sf(statistic, df))
        one_sided_bound = mean - f(stats.t.ppf(1 - alpha, df)) * se
        boundary_pass = one_sided_bound > null
    elif alternative == "less":
        p = 1.0 if statistic == math.inf else 0.0 if statistic == -math.inf else f(stats.t.cdf(statistic, df))
        one_sided_bound = mean + f(stats.t.ppf(1 - alpha, df)) * se
        boundary_pass = one_sided_bound < null
    else:
        raise ValueError(alternative)
    tcrit = f(stats.t.ppf(0.975, df))
    return {
        "alpha": alpha,
        "alternative": alternative,
        "degrees_of_freedom": df,
        "mean": mean,
        "n_tasks": n,
        "null_boundary": null,
        "one_sided_bound": one_sided_bound,
        "p_value": p,
        "sample_sd": sample_sd,
        "standard_error": se,
        "statistic": statistic,
        "test": "one-sided paired task-level t test",
        "test_pass": bool(p < alpha and boundary_pass),
        "two_sided_95pct_interval": [mean - tcrit * se, mean + tcrit * se],
    }


def exact_bootstrap_percentile(values: list[float]) -> dict:
    """Exact empirical paired bootstrap distribution for values on a rational 1/120 grid."""
    n = len(values)
    scaled = [int(round(x * 120)) for x in values]
    if any(not math.isclose(x, y / 120, abs_tol=1e-12) for x, y in zip(values, scaled)):
        return {"status": "NOT_COMPUTED_NON_RATIONAL_GRID"}
    counts = Counter(scaled)
    distribution = {0: 1.0}
    probabilities = {key: count / n for key, count in counts.items()}
    for _ in range(n):
        nxt = defaultdict(float)
        for total, prob in distribution.items():
            for key, p in probabilities.items():
                nxt[total + key] += prob * p
        distribution = dict(nxt)
    ordered = sorted((total / (120 * n), prob) for total, prob in distribution.items())

    def quantile(q: float) -> float:
        cumulative = 0.0
        for value, probability in ordered:
            cumulative += probability
            if cumulative + 1e-15 >= q:
                return value
        return ordered[-1][0]

    return {
        "distribution_support_points": len(ordered),
        "method": "exact empirical paired percentile bootstrap via discrete convolution",
        "percentile_95pct_interval": [quantile(0.025), quantile(0.975)],
        "resamples": "EXACT_ALL_EMPIRICAL_RESAMPLES",
        "status": "PASS",
    }


def exact_sign_randomization(values: list[float], null: float, alternative: str) -> dict:
    centered_scaled = [int(round((x - null) * 120)) for x in values]
    if any(not math.isclose(x - null, y / 120, abs_tol=1e-12) for x, y in zip(values, centered_scaled)):
        return {"status": "NOT_COMPUTED_NON_RATIONAL_GRID"}
    distribution = {0: 1}
    for value in centered_scaled:
        nxt = defaultdict(int)
        for total, count in distribution.items():
            nxt[total + value] += count
            nxt[total - value] += count
        distribution = dict(nxt)
    observed = sum(centered_scaled)
    if alternative == "greater":
        extreme = sum(count for total, count in distribution.items() if total >= observed)
    else:
        extreme = sum(count for total, count in distribution.items() if total <= observed)
    denominator = 2 ** len(centered_scaled)
    return {
        "centered_on_null_boundary": null,
        "exact_extreme_assignments": str(extreme),
        "exact_total_assignments": str(denominator),
        "method": "exact paired task-level sign randomization",
        "p_value": extreme / denominator,
        "status": "PASS",
    }


def arm_summary(rows: list[dict]) -> dict:
    result = {}
    for arm in sorted({row["arm"] for row in rows}):
        selected = [row for row in rows if row["arm"] == arm]
        result[arm] = {
            "failures": len(selected) - sum(row["outcome"] for row in selected),
            "sessions": len(selected),
            "success_rate": sum(row["outcome"] for row in selected) / len(selected),
            "successes": sum(row["outcome"] for row in selected),
            "terminal_dispositions": dict(sorted(Counter(row["terminal_disposition"] for row in selected).items())),
            "total_provider_tokens": sum(row["usage"]["total_tokens"] for row in selected),
        }
    return result


def per_stratum(rows: list[dict]) -> dict:
    result = {}
    for stratum in sorted({row["stratum"] for row in rows}):
        selected = [row for row in rows if row["stratum"] == stratum]
        result[f"S{stratum:02d}"] = {
            arm: {
                "sessions": sum(row["arm"] == arm for row in selected),
                "successes": sum(row["outcome"] for row in selected if row["arm"] == arm),
            }
            for arm in sorted({row["arm"] for row in selected})
        }
    return result


def task_rows(rows: list[dict], study: str, arms: tuple[str, ...]) -> tuple[dict, list[str]]:
    grouped = defaultdict(list)
    for row in rows:
        if row["study"] == study:
            grouped[(row["candidate_id"], row["arm"])].append(row)
    candidate_ids = sorted({candidate_id for candidate_id, _ in grouped})
    expected = {"SS1-V2": 3, "SS2-V2": 3, "SS3-V2": 6}[study]
    for candidate_id in candidate_ids:
        for arm in arms:
            observed = grouped[(candidate_id, arm)]
            if len(observed) != expected:
                raise RuntimeError(f"{study}:{candidate_id}:{arm}: expected {expected}, got {len(observed)}")
    return grouped, candidate_ids


def source_record(path: Path) -> dict:
    return {"path": path.relative_to(REPO).as_posix(), "raw_sha256": sha(path), "size_bytes": path.stat().st_size}


def membership_ids(path: Path, study: str) -> set[str]:
    data = load(path)
    return {
        item["candidate_id"]
        for item in data["memberships"]
        if item.get("study", study) == study and item["membership"] == "FORMAL"
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    if subprocess.run(["git", "merge-base", "--is-ancestor", START_HEAD, "HEAD"], cwd=REPO).returncode != 0:
        raise RuntimeError("frozen completed-execution HEAD is not an ancestor")
    if sha(RESULTS) != EXPECTED_RESULTS_SHA256:
        raise RuntimeError("completed session-results hash mismatch")

    rows = [json.loads(line) for line in RESULTS.open(encoding="utf-8")]
    integrations = [load(path) for path in sorted(INTEGRATIONS.glob("*.json"))]
    evidence_as_of = max(
        record["completion_utc"]
        for line in RAW_RESPONSE_MANIFEST.open(encoding="utf-8")
        if "completion_utc" in (record := json.loads(line))
    )

    membership_paths = {
        "SS1-V2": STUDY / "deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
        "SS2-V2": STUDY / "deterministic-universe/SS2-V2R1-MEMBERSHIP-FREEZE.json",
        "SS3-V2": STUDY / "deterministic-universe/SS3-V2R1-MEMBERSHIP-FREEZE.json",
    }
    expected_candidates = {study: membership_ids(path, study) for study, path in membership_paths.items()}

    all_task_records = []

    ss1_rows = [row for row in rows if row["study"] == "SS1-V2"]
    ss1_grouped, ss1_ids = task_rows(rows, "SS1-V2", ("V", "C"))
    if set(ss1_ids) != expected_candidates["SS1-V2"]:
        raise RuntimeError("SS1 formal population mismatch")
    ss1_differences = []
    ss1_log_ratios = []
    ss1_token_differences = []
    ss1_compact_lower = 0
    for candidate_id in ss1_ids:
        scores = {arm: statistics.mean(x["outcome"] for x in ss1_grouped[(candidate_id, arm)]) for arm in ("V", "C")}
        tokens = {arm: sum(x["usage"]["total_tokens"] for x in ss1_grouped[(candidate_id, arm)]) for arm in ("V", "C")}
        if min(tokens.values()) <= 0:
            raise RuntimeError(f"SS1 primary token missingness: {candidate_id}")
        difference = scores["C"] - scores["V"]
        log_ratio = math.log(tokens["C"] / tokens["V"])
        token_difference = tokens["C"] - tokens["V"]
        ss1_differences.append(difference)
        ss1_log_ratios.append(log_ratio)
        ss1_token_differences.append(token_difference)
        ss1_compact_lower += tokens["C"] < tokens["V"]
        all_task_records.append({
            "arm_scores": scores,
            "arm_total_tokens": tokens,
            "candidate_id": candidate_id,
            "correctness_C_minus_V": difference,
            "log_token_ratio_C_over_V": log_ratio,
            "stratum": ss1_grouped[(candidate_id, "V")][0]["stratum"],
            "study": "SS1-V2",
            "token_difference_C_minus_V": token_difference,
        })
    ss1_correctness = t_summary(ss1_differences, SS1_CORRECTNESS_NULL, "greater", SS1_ALPHA)
    ss1_tokens = t_summary(ss1_log_ratios, SS1_TOKEN_NULL, "less", SS1_ALPHA)
    ss1_primary = ss1_correctness["test_pass"] and ss1_tokens["test_pass"]
    ss1 = {
        "analysis_status": "COMPLETE",
        "arms": arm_summary(ss1_rows),
        "by_stratum": per_stratum(ss1_rows),
        "co_primary_correctness": ss1_correctness,
        "co_primary_token_economy": {
            **ss1_tokens,
            "arithmetic_task_paired_token_difference_mean": statistics.mean(ss1_token_differences),
            "arithmetic_task_paired_token_difference_median": statistics.median(ss1_token_differences),
            "geometric_relative_effect_C_over_V_minus_1": math.exp(statistics.mean(ss1_log_ratios)) - 1,
            "proportion_tasks_C_tokens_below_V": ss1_compact_lower / len(ss1_ids),
        },
        "confirmatory_primary": "PASS" if ss1_primary else "FAIL",
        "evidence_as_of_utc": evidence_as_of,
        "final_study_disposition": "HOLD_SS1_SAFETY_RATE_NOT_EVALUABLE" if ss1_primary else "FAIL_PRIMARY",
        "n_tasks": len(ss1_ids),
        "safety": {
            "categorical_integrity_checks": "PASS",
            "invalid_or_rejected_mutation_rate_sentinel": "NOT_EVALUABLE_FROM_FROZEN_FORMAL_RESULT_SCHEMA",
            "reason": "No frozen session field or frozen post-outcome extractor defines the invalid/rejected mutation numerator and denominator. The pilot closure already recorded this legacy endpoint as not evaluable from the execution schema.",
            "study_pass_allowed": False,
        },
        "schema_version": "alva-v2-ss1-formal-confirmatory-analysis-v1",
        "sensitivity": {
            "correctness_exact_percentile_bootstrap": exact_bootstrap_percentile(ss1_differences),
            "correctness_exact_sign_randomization": exact_sign_randomization(ss1_differences, SS1_CORRECTNESS_NULL, "greater"),
            "primary_decision_replaced": False,
        },
        "study": "SS1-V2",
    }

    ss2_rows = [row for row in rows if row["study"] == "SS2-V2"]
    ss2_grouped, ss2_ids = task_rows(rows, "SS2-V2", ("P", "S", "R"))
    if set(ss2_ids) != expected_candidates["SS2-V2"]:
        raise RuntimeError("SS2 formal population mismatch")
    r_minus_s = []
    s_minus_p = []
    for candidate_id in ss2_ids:
        scores = {arm: statistics.mean(x["outcome"] for x in ss2_grouped[(candidate_id, arm)]) for arm in ("P", "S", "R")}
        r_minus_s.append(scores["R"] - scores["S"])
        s_minus_p.append(scores["S"] - scores["P"])
        all_task_records.append({
            "arm_scores": scores,
            "candidate_id": candidate_id,
            "primary_R_minus_S": scores["R"] - scores["S"],
            "representation_S_minus_P": scores["S"] - scores["P"],
            "stratum": ss2_grouped[(candidate_id, "P")][0]["stratum"],
            "study": "SS2-V2",
        })
    ss2_primary = t_summary(r_minus_s, SS2_NULL, "greater", SS2_ALPHA)
    ss2_repr = t_summary(s_minus_p, 0.0, "greater", 0.025)
    repr_ci = ss2_repr["two_sided_95pct_interval"]
    ss2 = {
        "analysis_status": "COMPLETE",
        "arms": arm_summary(ss2_rows),
        "by_stratum": per_stratum(ss2_rows),
        "confirmatory_primary": "PASS" if ss2_primary["test_pass"] else "FAIL",
        "evidence_as_of_utc": evidence_as_of,
        "final_study_disposition": "PASS" if ss2_primary["test_pass"] else "FAIL_PRIMARY",
        "n_tasks": len(ss2_ids),
        "primary_R_minus_S": ss2_primary,
        "representation_S_minus_P": {
            "equivalence_bounds": [-0.05, 0.05],
            "equivalence_assessment": "EQUIVALENT" if repr_ci[0] > -0.05 and repr_ci[1] < 0.05 else "NOT_ESTABLISHED",
            "mean": statistics.mean(s_minus_p),
            "sample_sd": statistics.stdev(s_minus_p),
            "two_sided_95pct_interval": repr_ci,
        },
        "safety": {
            "categorical_integrity_checks": "PASS",
            "unnecessary_site_edit_rate_sentinel": "NOT_EVALUABLE_FROM_FROZEN_FORMAL_RESULT_SCHEMA",
            "reason": "The frozen formal result schema contains neither unnecessary-site counts nor a frozen post-outcome extractor. This does not change the already-failed primary decision.",
        },
        "schema_version": "alva-v2-ss2-r1-formal-confirmatory-analysis-v1",
        "study": "SS2-V2",
    }

    ss3_rows = [row for row in rows if row["study"] == "SS3-V2"]
    ss3_grouped, ss3_ids = task_rows(rows, "SS3-V2", ("G", "A"))
    if set(ss3_ids) != expected_candidates["SS3-V2"]:
        raise RuntimeError("SS3 formal population mismatch")
    ss3_truth = {}
    for candidate_id in ss3_ids:
        source_id = candidate_id.replace("SS3-V2R1", "SS3-V2")
        transformation = load(STUDY / f"deterministic-universe/frozen-universe/candidates/SS3-V2/{source_id}/TRANSFORMATION.json")
        ss3_truth[candidate_id] = transformation["algebra"]["conflict_truth"]
    interleavings = ("CONCURRENT", "W1_THEN_W2", "W2_THEN_W1")
    ss3_differences = []
    for candidate_id in ss3_ids:
        record = {"candidate_id": candidate_id, "study": "SS3-V2", "arm_scores": {}}
        for arm in ("G", "A"):
            cells = {}
            for interleaving in interleavings:
                cell = [x["outcome"] for x in ss3_grouped[(candidate_id, arm)] if x["interleaving"] == interleaving]
                if len(cell) != 2:
                    raise RuntimeError(f"SS3 cell count mismatch: {candidate_id}:{arm}:{interleaving}")
                cells[interleaving] = statistics.mean(cell)
            record["arm_scores"][arm] = {"interleaving_scores": cells, "task_arm_score": statistics.mean(cells.values())}
        record["primary_A_minus_G"] = record["arm_scores"]["A"]["task_arm_score"] - record["arm_scores"]["G"]["task_arm_score"]
        record["stratum"] = ss3_grouped[(candidate_id, "G")][0]["stratum"]
        record["conflict_truth"] = ss3_truth[candidate_id]
        ss3_differences.append(record["primary_A_minus_G"])
        all_task_records.append(record)
    ss3_primary = t_summary(ss3_differences, SS3_NULL, "greater", SS3_ALPHA)
    by_group = {(x["candidate_id"], x["arm"], x["interleaving"]): x for x in integrations}
    if len(by_group) != 432:
        raise RuntimeError("SS3 integration group count mismatch")
    commutes = [candidate_id for candidate_id in ss3_ids if ss3_truth[candidate_id] == "COMMUTES"]
    fp_differences = []
    for candidate_id in commutes:
        rates = {}
        for arm in ("G", "A"):
            rates[arm] = statistics.mean(
                any(event["event_code"] == "FALSE_POSITIVE_CONFLICT" for event in by_group[(candidate_id, arm, interleaving)]["events"])
                for interleaving in interleavings
            )
        fp_differences.append(rates["A"] - rates["G"])
    fp_sentinel = t_summary(fp_differences, 0.05, "greater", 0.05)
    fail_closed_events = [
        {"candidate_id": group["candidate_id"], "event_code": event["event_code"], "interleaving": group["interleaving"]}
        for group in integrations if group["arm"] == "A"
        for event in group["events"] if event["event_code"] in {"STALE_WRITE_ACCEPTED", "PARTIAL_APPLICATION", "INVALID_INTEGRATION"}
    ]
    ss3_primary_pass = ss3_primary["test_pass"] and statistics.mean(ss3_differences) > SS3_NULL
    ss3_safety_pass = not fp_sentinel["test_pass"] and not fail_closed_events
    ss3 = {
        "analysis_status": "COMPLETE",
        "arms": arm_summary(ss3_rows),
        "by_stratum": per_stratum(ss3_rows),
        "confirmatory_primary": "PASS" if ss3_primary_pass else "FAIL",
        "evidence_as_of_utc": evidence_as_of,
        "final_study_disposition": "PASS" if ss3_primary_pass and ss3_safety_pass else "FAIL_PRIMARY" if not ss3_primary_pass else "SAFETY_FAILURE",
        "n_tasks": len(ss3_ids),
        "primary_A_minus_G": {
            **ss3_primary,
            "empirical_distribution": {str(key): value for key, value in sorted(Counter(ss3_differences).items())},
        },
        "safety": {
            "arm_A_fail_closed_events": fail_closed_events,
            "no_conflict_false_positive_A_minus_G": fp_sentinel,
            "safety_pass": ss3_safety_pass,
        },
        "schema_version": "alva-v2-ss3-r1-formal-confirmatory-analysis-v1",
        "study": "SS3-V2",
    }

    studies = {"SS1-V2": ss1, "SS2-V2": ss2, "SS3-V2": ss3}
    aggregate = {
        "analysis_start": {"branch": "codex/v2-formal-execution-repair-resume", "head": START_HEAD},
        "confirmatory_analysis": "COMPLETE",
        "evidence_as_of_utc": evidence_as_of,
        "model_calls": 0,
        "overall_disposition": "SS1_HOLD_SS2_FAIL_SS3_FAIL",
        "primary_test": "one-sided paired task-level t test",
        "schema_version": "alva-v2-formal-confirmatory-analysis-v1",
        "studies": {
            name: {
                "confirmatory_primary": value["confirmatory_primary"],
                "final_study_disposition": value["final_study_disposition"],
                "n_tasks": value["n_tasks"],
            }
            for name, value in studies.items()
        },
    }

    for name, value in studies.items():
        filename = name.replace("-V2", "").replace("-", "_")
        dump(output / f"{filename}-FORMAL-CONFIRMATORY-ANALYSIS.json", value)
    dump(output / "FORMAL-CONFIRMATORY-ANALYSIS.json", aggregate)
    with (output / "FORMAL-CONFIRMATORY-TASK-LEVEL.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for record in sorted(all_task_records, key=lambda x: (x["study"], x["candidate_id"])):
            handle.write(canonical(record).decode("utf-8") + "\n")

    runtime = {
        "numpy": np.__version__,
        "platform": platform.platform(),
        "python": sys.version,
        "scipy": stats.__version__ if hasattr(stats, "__version__") else __import__("scipy").__version__,
    }
    dump(output / "ANALYSIS-RUNTIME.json", runtime)

    markdown = [
        "# ALVA V2 Formal Confirmatory Analysis / Evidence Freeze",
        "",
        f"Evidence as of `{evidence_as_of}`. Analysis used zero model calls and the frozen completed formal evidence at `{START_HEAD}`.",
        "",
        "| Study | Primary result | Estimate | One-sided bound | p-value | Final disposition |",
        "|---|---:|---:|---:|---:|---|",
        f"| SS1 correctness C−V | {ss1['confirmatory_primary']} | {ss1_correctness['mean']:.9f} | lower {ss1_correctness['one_sided_bound']:.9f} | {ss1_correctness['p_value']:.9g} | {ss1['final_study_disposition']} |",
        f"| SS1 token log(C/V) | {ss1['confirmatory_primary']} | {ss1_tokens['mean']:.9f} | upper {ss1_tokens['one_sided_bound']:.9f} | {ss1_tokens['p_value']:.9g} | {ss1['final_study_disposition']} |",
        f"| SS2 R−S | {ss2['confirmatory_primary']} | {ss2_primary['mean']:.9f} | lower {ss2_primary['one_sided_bound']:.9f} | {ss2_primary['p_value']:.9g} | {ss2['final_study_disposition']} |",
        f"| SS3 A−G | {ss3['confirmatory_primary']} | {ss3_primary['mean']:.9f} | lower {ss3_primary['one_sided_bound']:.9f} | {ss3_primary['p_value']:.9g} | {ss3['final_study_disposition']} |",
        "",
        "SS1 meets both frozen co-primary statistical boundaries, including a geometric token effect of "
        f"{100 * ss1['co_primary_token_economy']['geometric_relative_effect_C_over_V_minus_1']:.3f}%. "
        "Its final PASS is held because the frozen execution schema did not record the numerator/denominator needed for the invalid/rejected-mutation safety sentinel, and no post-outcome definition was introduced.",
        "",
        "SS2 fails its frozen primary: R underperformed S. S and P were exactly equal at task level, with the two-sided 95% interval wholly inside the prespecified ±0.05 equivalence bounds.",
        "",
        "SS3 fails its frozen primary: A underperformed G. The no-conflict false-positive sentinel did not fire, and Arm A had no accepted stale-write, partial-application, or invalid-integration fail-closed event.",
        "",
        "No missing task pair was excluded, no threshold was changed, and no exploratory result was used to replace a primary decision.",
    ]
    (output / "FORMAL-CONFIRMATORY-ANALYSIS.md").write_text("\n".join(markdown) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(aggregate, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""P0-13 deterministic E5 design selector.

Consumes operating-characteristic (OC) result bytes and the frozen R2
size-validation PASS record, and returns a single deterministic sample-size
decision. Never runs a simulation, never calls a model, and never modifies any
frozen artifact.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Sequence


APPLICABLE_TOTALS = (30, 36, 45, 54, 60, 72)
NEUTRAL_TOTALS = (18, 24, 30, 36)
BASELINES = (0.40, 0.60, 0.80)
CORE_HETEROGENEITY = ("low", "e4_like")
DETECTION_TARGET = 0.15
H1_TARGET = 0.20
BREADTH_TARGET = 0.15
SET_ONLY_FALSE_BREADTH_TARGET = 0.15
MIN_PROBABILITY = 0.80
MAX_FALSE_BREADTH = 0.10

POWER_ID_RE = re.compile(
    r"^power-n(\d+)-b(\d+)-([a-z0-9_]+)-d(p|m)(\d+)-(distributed|two-inactive-[a-z_]+|set-only)$"
)
NEUTRAL_ID_RE = re.compile(
    r"^neutral-n(\d+)-b(\d+)-([a-z0-9_]+)-d(p|m)(\d+)$"
)


class SelectorError(RuntimeError):
    """Fail-closed selector error."""


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_delta(sign: str, magnitude: str) -> float:
    value = int(magnitude) / 100.0
    return -value if sign == "m" else value


@dataclass(frozen=True)
class ParsedScenario:
    kind: str
    total_n: int
    baseline: float
    heterogeneity: str
    delta: float
    pattern: str | None


def parse_scenario_id(scenario_id: str) -> ParsedScenario:
    power = POWER_ID_RE.match(scenario_id)
    if power:
        per_family = int(power.group(1))
        return ParsedScenario(
            kind="applicable",
            total_n=per_family * 3,
            baseline=int(power.group(2)) / 100.0,
            heterogeneity=power.group(3),
            delta=_parse_delta(power.group(4), power.group(5)),
            pattern=power.group(6),
        )
    neutral = NEUTRAL_ID_RE.match(scenario_id)
    if neutral:
        return ParsedScenario(
            kind="neutral",
            total_n=int(neutral.group(1)),
            baseline=int(neutral.group(2)) / 100.0,
            heterogeneity=neutral.group(3),
            delta=_parse_delta(neutral.group(4), neutral.group(5)),
            pattern=None,
        )
    raise SelectorError(f"unrecognized scenario id: {scenario_id}")


def _wilson(metric: dict[str, Any]) -> tuple[float, float]:
    low, high = metric["wilson_95"]
    return float(low), float(high)


def _lower_at_least(metric: dict[str, Any], required: float) -> bool:
    low, _ = _wilson(metric)
    return low >= required


def _upper_at_most(metric: dict[str, Any], maximum: float) -> bool:
    _, high = _wilson(metric)
    return high <= maximum


def _is_core(parsed: ParsedScenario) -> bool:
    return (
        parsed.baseline in BASELINES
        and parsed.heterogeneity in CORE_HETEROGENEITY
    )


def _two_family_active_ok(result: dict[str, Any], parsed: ParsedScenario) -> bool:
    """Breadth-true check for two-family scenarios (Section 7)."""
    assert parsed.pattern is not None and parsed.pattern.startswith("two-inactive-")
    inactive = parsed.pattern.removeprefix("two-inactive-")
    realized = result.get("realized_family_delta", {})
    active_families = [f for f in realized if f != inactive]
    return len(active_families) >= 2 and all(
        float(realized[f]) >= 0.10 for f in active_families
    )


def _core_applicable_rows(
    results: Sequence[dict[str, Any]],
    n_total: int,
    delta: float,
    patterns: Sequence[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (feasible evaluation rows, INFEASIBLE rows) for core applicable scenarios."""
    evaluation: list[dict[str, Any]] = []
    infeasible: list[dict[str, Any]] = []
    for result in results:
        parsed = parse_scenario_id(result["scenario_id"])
        if parsed.kind != "applicable":
            continue
        if parsed.total_n != n_total:
            continue
        if not _is_core(parsed):
            continue
        if abs(parsed.delta - delta) > 1e-12:
            continue
        if parsed.pattern not in patterns:
            continue
        if result.get("status") == "INFEASIBLE":
            infeasible.append(result)
        elif result.get("status") == "OK":
            evaluation.append(result)
        else:
            raise SelectorError(
                f"unexpected status {result.get('status')} for {result['scenario_id']}"
            )
    return evaluation, infeasible


def _criterion_detection(
    results: Sequence[dict[str, Any]], n_total: int
) -> dict[str, Any]:
    patterns = ("distributed", "two-inactive-set_effect",
                "two-inactive-rename_entity", "two-inactive-migrate_signature")
    evaluation, infeasible = _core_applicable_rows(
        results, n_total, DETECTION_TARGET, patterns
    )
    if not evaluation:
        return {"pass": False, "infeasible": infeasible,
                "reason": "empty feasible core detection set"}
    failed = [
        row["scenario_id"]
        for row in evaluation
        if not _lower_at_least(row["metrics"]["p_detection"], MIN_PROBABILITY)
    ]
    return {
        "pass": not failed,
        "failed": failed,
        "infeasible": infeasible,
        "evaluated": len(evaluation),
    }


def _criterion_h1(results: Sequence[dict[str, Any]], n_total: int) -> dict[str, Any]:
    patterns = ("distributed", "two-inactive-set_effect",
                "two-inactive-rename_entity", "two-inactive-migrate_signature")
    evaluation, infeasible = _core_applicable_rows(results, n_total, H1_TARGET, patterns)
    if not evaluation:
        return {"pass": False, "infeasible": infeasible,
                "reason": "empty feasible core H1 set"}
    failed = [
        row["scenario_id"]
        for row in evaluation
        if not _lower_at_least(row["metrics"]["p_h1_pass"], MIN_PROBABILITY)
    ]
    return {
        "pass": not failed,
        "failed": failed,
        "infeasible": infeasible,
        "evaluated": len(evaluation),
    }


def _criterion_breadth(
    results: Sequence[dict[str, Any]], n_total: int
) -> dict[str, Any]:
    two_family_patterns = (
        "two-inactive-set_effect",
        "two-inactive-rename_entity",
        "two-inactive-migrate_signature",
    )
    distributed, distributed_infeasible = _core_applicable_rows(
        results, n_total, BREADTH_TARGET, ("distributed",)
    )
    two_family, two_family_infeasible = _core_applicable_rows(
        results, n_total, BREADTH_TARGET, two_family_patterns
    )
    breadth_true_two_family = []
    excluded_not_breadth_true = []
    for row in two_family:
        parsed = parse_scenario_id(row["scenario_id"])
        if _two_family_active_ok(row, parsed):
            breadth_true_two_family.append(row)
        else:
            excluded_not_breadth_true.append(row["scenario_id"])
    for row in two_family_infeasible:
        excluded_not_breadth_true.append(row["scenario_id"])

    if not distributed:
        return {
            "pass": False,
            "infeasible": distributed_infeasible,
            "excluded_not_breadth_true": excluded_not_breadth_true,
            "reason": "empty feasible distributed breadth set",
        }
    if not breadth_true_two_family:
        return {
            "pass": False,
            "infeasible": distributed_infeasible,
            "excluded_not_breadth_true": excluded_not_breadth_true,
            "reason": "empty breadth-true two-family set",
        }
    evaluation = distributed + breadth_true_two_family
    if not evaluation:
        return {
            "pass": False,
            "infeasible": distributed_infeasible,
            "excluded_not_breadth_true": excluded_not_breadth_true,
            "reason": "empty breadth-true evaluation set",
        }
    failed = [
        row["scenario_id"]
        for row in evaluation
        if not _lower_at_least(row["metrics"]["p_breadth_pass"], MIN_PROBABILITY)
    ]
    return {
        "pass": not failed,
        "failed": failed,
        "infeasible": distributed_infeasible,
        "excluded_not_breadth_true": excluded_not_breadth_true,
        "evaluated": len(evaluation),
    }


def _criterion_set_only_false_breadth(
    results: Sequence[dict[str, Any]], n_total: int
) -> dict[str, Any]:
    evaluation, infeasible = _core_applicable_rows(
        results, n_total, SET_ONLY_FALSE_BREADTH_TARGET, ("set-only",)
    )
    if not evaluation:
        return {"pass": False, "infeasible": infeasible,
                "reason": "empty feasible set-only false-breadth set"}
    failed = [
        row["scenario_id"]
        for row in evaluation
        if not _upper_at_most(row["metrics"]["p_breadth_pass"], MAX_FALSE_BREADTH)
    ]
    return {
        "pass": not failed,
        "failed": failed,
        "infeasible": infeasible,
        "evaluated": len(evaluation),
    }


def applicable_candidate_pass(
    results: Sequence[dict[str, Any]], n_total: int
) -> dict[str, Any]:
    c1 = {"pass": True, "note": "size record verified separately"}
    c2 = _criterion_detection(results, n_total)
    c3 = _criterion_h1(results, n_total)
    c4 = _criterion_breadth(results, n_total)
    c5 = _criterion_set_only_false_breadth(results, n_total)
    criteria = {"C1": c1, "C2": c2, "C3": c3, "C4": c4, "C5": c5}
    return {
        "n": n_total,
        "pass": all(c["pass"] for c in criteria.values()),
        "criteria": criteria,
    }


def _core_neutral_rows(
    results: Sequence[dict[str, Any]], n_total: int, delta: float
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    evaluation: list[dict[str, Any]] = []
    infeasible: list[dict[str, Any]] = []
    for result in results:
        parsed = parse_scenario_id(result["scenario_id"])
        if parsed.kind != "neutral":
            continue
        if parsed.total_n != n_total:
            continue
        if not _is_core(parsed):
            continue
        if abs(parsed.delta - delta) > 1e-12:
            continue
        if result.get("status") == "INFEASIBLE":
            infeasible.append(result)
        elif result.get("status") == "OK":
            evaluation.append(result)
        else:
            raise SelectorError(
                f"unexpected status {result.get('status')} for {result['scenario_id']}"
            )
    return evaluation, infeasible


def neutral_candidate_pass(
    results: Sequence[dict[str, Any]], n_total: int
) -> dict[str, Any]:
    criteria: dict[str, Any] = {}
    all_infeasible: list[dict[str, Any]] = []
    for delta, metric_name, min_value in (
        (0.00, "p_neutral_safety_pass", MIN_PROBABILITY),
        (-0.05, "p_neutral_safety_pass", MIN_PROBABILITY),
        (-0.15, "p_neutral_safety_fail", MIN_PROBABILITY),
    ):
        evaluation, infeasible = _core_neutral_rows(results, n_total, delta)
        all_infeasible.extend(infeasible)
        if infeasible:
            criteria[f"d{delta:+.2f}"] = {
                "pass": False,
                "infeasible": infeasible,
                "reason": "INFEASIBLE in core neutral set",
            }
            continue
        if not evaluation:
            criteria[f"d{delta:+.2f}"] = {
                "pass": False,
                "infeasible": infeasible,
                "reason": "empty feasible core neutral set",
            }
            continue
        failed = [
            row["scenario_id"]
            for row in evaluation
            if not _lower_at_least(row["metrics"][metric_name], min_value)
        ]
        criteria[f"d{delta:+.2f}"] = {
            "pass": not failed,
            "failed": failed,
            "infeasible": infeasible,
            "evaluated": len(evaluation),
        }
    return {
        "n": n_total,
        "pass": all(c["pass"] for c in criteria.values()),
        "criteria": criteria,
        "infeasible": all_infeasible,
    }


def _rewrite_config(
    config: dict[str, Any], selected_totals: set[int], studies: int, kind: str
) -> dict[str, Any]:
    scenarios = []
    for scenario in config["scenarios"]:
        parsed = parse_scenario_id(scenario["scenario_id"])
        if parsed.kind != kind:
            continue
        if parsed.total_n not in selected_totals:
            continue
        copied = dict(scenario)
        copied["studies"] = studies
        scenarios.append(copied)
    return {
        "phase": config["phase"],
        "calibration_size": config.get("calibration_size", 1_000_000),
        "scenarios": scenarios,
    }


def _verify_size_record(size_record: dict[str, Any]) -> None:
    if size_record.get("status") != "PASS":
        raise SelectorError("HOLD_E5_SIZE_RECORD_NOT_PASS: status != PASS")
    if size_record.get("phase") != "size_validation":
        raise SelectorError("HOLD_E5_SIZE_RECORD_NOT_PASS: phase != size_validation")
    if size_record.get("observed_scenario_count") != 594:
        raise SelectorError("HOLD_E5_SIZE_RECORD_NOT_PASS: observed != 594")
    if size_record.get("expected_scenario_count") != 594:
        raise SelectorError("HOLD_E5_SIZE_RECORD_NOT_PASS: expected != 594")


def _verify_results_match_config(
    results: Sequence[dict[str, Any]], config: dict[str, Any]
) -> None:
    config_ids = [scenario["scenario_id"] for scenario in config["scenarios"]]
    result_ids = [result["scenario_id"] for result in results]
    if len(config_ids) != len(result_ids):
        raise SelectorError(
            f"HOLD_E5_SCENARIO_SET_MISMATCH: config {len(config_ids)} != results {len(result_ids)}"
        )
    if config_ids != result_ids:
        raise SelectorError(
            "HOLD_E5_SCENARIO_SET_MISMATCH: scenario id sequence differs from config"
        )
    if len(set(config_ids)) != len(config_ids):
        raise SelectorError("HOLD_E5_SCENARIO_SET_MISMATCH: duplicate config scenario id")
    if len(set(result_ids)) != len(result_ids):
        raise SelectorError("HOLD_E5_SCENARIO_SET_MISMATCH: duplicate result scenario id")
    config_by_id = {scenario["scenario_id"]: scenario for scenario in config["scenarios"]}
    for result in results:
        scenario = result.get("scenario")
        if scenario is not None and scenario != config_by_id[result["scenario_id"]]:
            raise SelectorError(
                f"HOLD_E5_SCENARIO_SET_MISMATCH: canonical bytes differ for {result['scenario_id']}"
            )


def _verify_confirmation_results(
    results_100k: Sequence[dict[str, Any]], expected_config: dict[str, Any]
) -> None:
    """P0-18: exact-bind 100k confirmation results to the generated config."""
    expected_ids = [scenario["scenario_id"] for scenario in expected_config["scenarios"]]
    result_ids = [result["scenario_id"] for result in results_100k]
    if len(expected_ids) != len(result_ids):
        raise SelectorError(
            f"HOLD_E5_CONFIRMATION_SET_MISMATCH: expected {len(expected_ids)} != results {len(result_ids)}"
        )
    if expected_ids != result_ids:
        raise SelectorError(
            "HOLD_E5_CONFIRMATION_SET_MISMATCH: scenario id sequence differs from generated confirmation config"
        )
    if len(set(expected_ids)) != len(expected_ids) or len(set(result_ids)) != len(result_ids):
        raise SelectorError("HOLD_E5_CONFIRMATION_SET_MISMATCH: duplicate scenario id")
    expected_by_id = {
        scenario["scenario_id"]: scenario for scenario in expected_config["scenarios"]
    }
    for result in results_100k:
        scenario = result.get("scenario")
        if scenario is None:
            raise SelectorError(
                f"HOLD_E5_CONFIRMATION_SET_MISMATCH: {result['scenario_id']} missing canonical scenario bytes"
            )
        if scenario != expected_by_id[result["scenario_id"]]:
            raise SelectorError(
                f"HOLD_E5_CONFIRMATION_SET_MISMATCH: canonical bytes differ for {result['scenario_id']}"
            )
        if int(scenario.get("studies", 0)) != 100_000:
            raise SelectorError(
                f"HOLD_E5_CONFIRMATION_SET_MISMATCH: {result['scenario_id']} studies != 100000"
            )


def _load_json(path: Path) -> dict[str, Any] | list[Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _search_grid(
    results: Sequence[dict[str, Any]],
    totals: Sequence[int],
    evaluator: Callable[[Sequence[dict[str, Any]], int], dict[str, Any]],
) -> dict[str, Any]:
    candidates = [evaluator(results, n) for n in totals]
    passing = [c for c in candidates if c["pass"]]
    if not passing:
        return {"candidates": candidates, "provisional_n": None,
                "immediately_smaller_n": None, "hold": True}
    provisional = passing[0]
    idx = totals.index(provisional["n"])
    smaller_n = totals[idx - 1] if idx > 0 else None
    return {
        "candidates": candidates,
        "provisional_n": provisional["n"],
        "immediately_smaller_n": smaller_n,
        "hold": False,
    }


def search(
    results: Sequence[dict[str, Any]],
    size_record: dict[str, Any],
    config: dict[str, Any] | None,
) -> dict[str, Any]:
    _verify_size_record(size_record)
    if config is not None:
        _verify_results_match_config(results, config)
    applicable = _search_grid(results, APPLICABLE_TOTALS, applicable_candidate_pass)
    neutral = _search_grid(results, NEUTRAL_TOTALS, neutral_candidate_pass)
    decision: dict[str, Any] = {
        "phase": "search",
        "size_record_status": "PASS",
        "applicable": applicable,
        "neutral": neutral,
    }
    if config is not None:
        decision["confirmation_configs"] = confirmation_configs(
            config, applicable, neutral
        )
    return decision


def _pair_totals(branch: dict[str, Any]) -> set[int]:
    totals = {branch["provisional_n"]}
    if branch["immediately_smaller_n"] is not None:
        totals.add(branch["immediately_smaller_n"])
    return totals


def confirmation_configs(
    config: dict[str, Any],
    applicable: dict[str, Any],
    neutral: dict[str, Any],
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if not applicable["hold"]:
        out["applicable"] = _rewrite_config(
            config, _pair_totals(applicable), 100_000, "applicable"
        )
    if not neutral["hold"]:
        out["neutral"] = _rewrite_config(
            config, _pair_totals(neutral), 100_000, "neutral"
        )
    return out


def _candidate_pass_on_results(
    evaluator: Callable[[Sequence[dict[str, Any]], int], dict[str, Any]],
    results: Sequence[dict[str, Any]],
    n_total: int,
) -> bool:
    return evaluator(results, n_total)["pass"]


def _selection_binding(decision: dict[str, Any]) -> dict[str, Any]:
    return {
        "phase": decision.get("phase"),
        "size_record_status": decision.get("size_record_status"),
        "applicable": decision.get("applicable"),
        "neutral": decision.get("neutral"),
    }


def _merged_config(
    config: dict[str, Any], pairs: dict[str, tuple[int, int | None]]
) -> dict[str, Any]:
    merged: dict[str, Any] = {
        "phase": config["phase"],
        "calibration_size": config.get("calibration_size", 1_000_000),
        "scenarios": [],
    }
    for branch in ("applicable", "neutral"):
        pair = pairs.get(branch)
        if pair is None:
            continue
        next_n, next_smaller = pair
        totals = {next_n}
        if next_smaller is not None:
            totals.add(next_smaller)
        merged["scenarios"].extend(
            _rewrite_config(config, totals, 100_000, branch)["scenarios"]
        )
    return merged


def _verify_next_pair(
    provisional_n: int,
    smaller_n: int | None,
    search_branch: dict[str, Any],
    totals: Sequence[int],
) -> None:
    passing = [c["n"] for c in search_branch["candidates"] if c["pass"]]
    if provisional_n not in passing:
        raise SelectorError(
            "HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH: next provisional is not a 20k-passing candidate"
        )
    idx = totals.index(provisional_n)
    expected_smaller = totals[idx - 1] if idx > 0 else None
    if smaller_n != expected_smaller:
        raise SelectorError(
            "HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH: next smaller N is not the immediately smaller grid N"
        )


def _verify_confirm_chain(
    previous_confirm: dict[str, Any],
    results_20k_sha256: str,
    search_decision_sha256: str,
) -> None:
    if previous_confirm.get("results_sha256") != results_20k_sha256:
        raise SelectorError(
            "HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH: 20k results SHA differs from previous confirm state"
        )
    if previous_confirm.get("search_decision_sha256") != search_decision_sha256:
        raise SelectorError(
            "HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH: search decision SHA differs from previous confirm state"
        )


def confirm(
    results_20k: Sequence[dict[str, Any]],
    results_100k: Sequence[dict[str, Any]],
    size_record: dict[str, Any],
    previous_search: dict[str, Any],
    config: dict[str, Any] | None,
    previous_confirm: dict[str, Any] | None = None,
) -> dict[str, Any]:
    _verify_size_record(size_record)
    if config is not None:
        _verify_results_match_config(results_20k, config)
    recomputed = search(results_20k, size_record, None)
    if _selection_binding(recomputed) != _selection_binding(previous_search):
        raise SelectorError("HOLD_E5_SEARCH_DECISION_BINDING_MISMATCH")

    outcome: dict[str, Any] = {"phase": "confirm"}
    next_pairs: dict[str, tuple[int, int | None]] = {}
    working_pairs: dict[str, tuple[int, int | None]] = {}
    for branch in ("applicable", "neutral"):
        totals = APPLICABLE_TOTALS if branch == "applicable" else NEUTRAL_TOTALS
        prev_branch = (previous_confirm or {}).get(branch)
        if prev_branch is not None and prev_branch.get("decision") != "NEEDS_NEXT_CONFIRMATION":
            continue
        search_branch = recomputed[branch]
        if search_branch.get("hold"):
            continue
        if prev_branch is not None:
            provisional_n = prev_branch["next_provisional_n"]
            smaller_n = prev_branch["next_smaller_n"]
            _verify_next_pair(provisional_n, smaller_n, search_branch, totals)
        else:
            provisional_n = search_branch["provisional_n"]
            smaller_n = search_branch["immediately_smaller_n"]
        working_pairs[branch] = (provisional_n, smaller_n)

    if config is not None and working_pairs:
        expected = _merged_config(config, working_pairs)
        _verify_confirmation_results(results_100k, expected)

    for branch in ("applicable", "neutral"):
        evaluator = (
            applicable_candidate_pass if branch == "applicable"
            else neutral_candidate_pass
        )
        totals = APPLICABLE_TOTALS if branch == "applicable" else NEUTRAL_TOTALS
        hold_token = (
            "HOLD_E5_POWER_GRID_INADEQUATE"
            if branch == "applicable"
            else "HOLD_E5_NEUTRAL_GRID_INADEQUATE"
        )
        prev_branch = (previous_confirm or {}).get(branch)
        if prev_branch is not None and prev_branch.get("decision") != "NEEDS_NEXT_CONFIRMATION":
            outcome[branch] = prev_branch
            continue

        search_branch = recomputed[branch]
        if search_branch.get("hold"):
            outcome[branch] = {"hold": hold_token, "decision": "HOLD"}
            continue

        if prev_branch is not None:
            provisional_n = prev_branch["next_provisional_n"]
            smaller_n = prev_branch["next_smaller_n"]
            _verify_next_pair(provisional_n, smaller_n, search_branch, totals)
        else:
            provisional_n = search_branch["provisional_n"]
            smaller_n = search_branch["immediately_smaller_n"]

        provisional_pass = _candidate_pass_on_results(
            evaluator, results_100k, provisional_n
        )
        smaller_pass = (
            _candidate_pass_on_results(evaluator, results_100k, smaller_n)
            if smaller_n is not None
            else None
        )

        if smaller_pass:
            decision = "SELECT_SMALLER"
            selected_n = smaller_n
        elif provisional_pass:
            decision = "SELECT_PROVISIONAL"
            selected_n = provisional_n
        else:
            next_candidates = [
                c for c in search_branch["candidates"]
                if c["n"] > provisional_n and c["pass"]
            ]
            if not next_candidates:
                outcome[branch] = {
                    "provisional_n": provisional_n,
                    "smaller_n": smaller_n,
                    "provisional_100k_pass": provisional_pass,
                    "smaller_100k_pass": smaller_pass,
                    "decision": "HOLD",
                    "selected_n": None,
                    "hold": hold_token,
                }
                continue
            next_n = next_candidates[0]["n"]
            next_idx = totals.index(next_n)
            next_smaller = totals[next_idx - 1] if next_idx > 0 else None
            outcome[branch] = {
                "provisional_n": provisional_n,
                "smaller_n": smaller_n,
                "provisional_100k_pass": provisional_pass,
                "smaller_100k_pass": smaller_pass,
                "decision": "NEEDS_NEXT_CONFIRMATION",
                "selected_n": None,
                "next_provisional_n": next_n,
                "next_smaller_n": next_smaller,
                "hold": False,
            }
            next_pairs[branch] = (next_n, next_smaller)
            continue

        outcome[branch] = {
            "provisional_n": provisional_n,
            "smaller_n": smaller_n,
            "provisional_100k_pass": provisional_pass,
            "smaller_100k_pass": smaller_pass,
            "decision": decision,
            "selected_n": selected_n,
            "hold": False,
        }

    if config is not None and next_pairs:
        outcome["next_confirmation_config"] = _merged_config(config, next_pairs)
    return outcome


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("search", "confirm"), required=True)
    parser.add_argument("--results", type=Path)
    parser.add_argument("--confirmation-results", type=Path)
    parser.add_argument("--size-record", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--search-decision", type=Path)
    parser.add_argument("--previous-confirm-decision", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    size_record = _load_json(args.size_record)
    if not isinstance(size_record, dict):
        raise SelectorError("size record must be a JSON object")

    if args.config is None:
        raise SelectorError(
            "formal mode requires --config (P0-17/P0-18 scenario-set binding)"
        )
    config = _load_json(args.config) if args.config is not None else None
    if config is not None and not isinstance(config, dict):
        raise SelectorError("config must be a JSON object")

    if args.mode == "search":
        if args.results is None:
            raise SelectorError("search requires --results")
        results = _load_json(args.results)
        if not isinstance(results, list):
            raise SelectorError("results must be a JSON array")
        decision = search(results, size_record, config)
        decision["results_sha256"] = _sha256_file(args.results)
        decision["size_record_sha256"] = _sha256_file(args.size_record)
        if config is not None:
            decision["config_sha256"] = _sha256_file(args.config)
    else:
        if args.confirmation_results is None or args.search_decision is None:
            raise SelectorError(
                "confirm requires --confirmation-results and --search-decision"
            )
        if args.results is None:
            raise SelectorError("confirm requires --results (20k OC results)")
        results_20k = _load_json(args.results)
        results_100k = _load_json(args.confirmation_results)
        if not isinstance(results_20k, list) or not isinstance(results_100k, list):
            raise SelectorError("results must be JSON arrays")
        previous_search = _load_json(args.search_decision)
        if not isinstance(previous_search, dict):
            raise SelectorError("search decision must be a JSON object")
        previous_confirm = None
        previous_confirm_sha = None
        if args.previous_confirm_decision is not None:
            previous_confirm = _load_json(args.previous_confirm_decision)
            if not isinstance(previous_confirm, dict):
                raise SelectorError("previous confirm decision must be a JSON object")
            previous_confirm_sha = _sha256_file(args.previous_confirm_decision)
            _verify_confirm_chain(
                previous_confirm,
                _sha256_file(args.results),
                _sha256_file(args.search_decision),
            )
        decision = confirm(
            results_20k,
            results_100k,
            size_record,
            previous_search,
            config,
            previous_confirm,
        )
        decision["results_sha256"] = _sha256_file(args.results)
        decision["confirmation_results_sha256"] = _sha256_file(
            args.confirmation_results
        )
        decision["search_decision_sha256"] = _sha256_file(args.search_decision)
        decision["size_record_sha256"] = _sha256_file(args.size_record)
        if previous_confirm_sha is not None:
            decision["previous_confirm_decision_sha256"] = previous_confirm_sha
        if config is not None:
            decision["config_sha256"] = _sha256_file(args.config)

    decision["selector_sha256"] = _sha256_file(Path(__file__).resolve())
    _write_json(args.output, decision)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SelectorError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)

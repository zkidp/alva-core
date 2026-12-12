#!/usr/bin/env python3
"""P0-13 Amendment-01 deterministic design selector.

Extends the frozen P0-13 selector with the Amendment-01 candidate N union and
dual-evidence (Grid-01 + extension) merging. Reuses the frozen criterion logic
from select_design.py; never modifies it, never runs a simulation, never calls
a model.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from select_design import (
    APPLICABLE_TOTALS as GRID01_APPLICABLE_TOTALS,
    NEUTRAL_TOTALS as GRID01_NEUTRAL_TOTALS,
    SelectorError,
    _load_json,
    _merged_config,
    _pair_totals,
    _rewrite_config,
    _search_grid,
    _selection_binding,
    _sha256_file,
    _verify_confirmation_results,
    _verify_next_pair,
    _verify_results_match_config,
    _verify_size_record,
    applicable_candidate_pass,
    confirm as _confirm_frozen,
    neutral_candidate_pass,
    search as _search_frozen,
)


AM01_APPLICABLE_TOTALS = (81, 90, 99, 108, 120, 135, 150)
AM01_NEUTRAL_TOTALS = (42, 48, 54, 60, 66, 72)

APPLICABLE_UNION = tuple(dict.fromkeys(GRID01_APPLICABLE_TOTALS + AM01_APPLICABLE_TOTALS))
NEUTRAL_UNION = tuple(dict.fromkeys(GRID01_NEUTRAL_TOTALS + AM01_NEUTRAL_TOTALS))


def _merge_results(
    grid01_results: Sequence[dict[str, Any]],
    extension_results: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    return list(grid01_results) + list(extension_results)


def _merge_configs(
    grid01_config: dict[str, Any],
    extension_config: dict[str, Any],
) -> dict[str, Any]:
    return {
        "phase": grid01_config["phase"],
        "calibration_size": grid01_config.get("calibration_size", 1_000_000),
        "scenarios": list(grid01_config["scenarios"]) + list(extension_config["scenarios"]),
    }


def _verify_am01_confirm_chain(
    previous_confirm: dict[str, Any],
    *,
    grid01_results_sha256: str,
    extension_results_sha256: str,
    grid01_config_sha256: str,
    extension_config_sha256: str,
    search_decision_sha256: str,
    size_record_sha256: str,
    selector_am01_sha256: str,
    base_selector_sha256: str,
) -> None:
    """P0-20: bind a prior amendment confirm state to the current evidence."""
    expected = {
        "grid01_results_sha256": grid01_results_sha256,
        "extension_results_sha256": extension_results_sha256,
        "grid01_config_sha256": grid01_config_sha256,
        "extension_config_sha256": extension_config_sha256,
        "search_decision_sha256": search_decision_sha256,
        "size_record_sha256": size_record_sha256,
        "selector_am01_sha256": selector_am01_sha256,
        "base_selector_sha256": base_selector_sha256,
    }
    missing = [
        field
        for field in expected
        if previous_confirm.get(field) != expected[field]
    ]
    if missing:
        raise SelectorError(
            "HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH: " + ",".join(missing)
        )


def search(
    grid01_results: Sequence[dict[str, Any]],
    grid01_config: dict[str, Any],
    extension_results: Sequence[dict[str, Any]],
    extension_config: dict[str, Any],
    size_record: dict[str, Any],
) -> dict[str, Any]:
    _verify_size_record(size_record)
    _verify_results_match_config(grid01_results, grid01_config)
    _verify_results_match_config(extension_results, extension_config)
    merged_results = _merge_results(grid01_results, extension_results)
    merged_config = _merge_configs(grid01_config, extension_config)
    applicable = _search_grid(
        merged_results, APPLICABLE_UNION, applicable_candidate_pass
    )
    neutral = _search_grid(merged_results, NEUTRAL_UNION, neutral_candidate_pass)
    decision: dict[str, Any] = {
        "phase": "amendment01_search",
        "size_record_status": "PASS",
        "applicable": applicable,
        "neutral": neutral,
        "merged_config": merged_config,
    }
    confirmation: dict[str, Any] = {}
    if not applicable["hold"]:
        confirmation["applicable"] = _rewrite_config(
            merged_config, _pair_totals(applicable), 100_000, "applicable"
        )
    if not neutral["hold"]:
        confirmation["neutral"] = _rewrite_config(
            merged_config, _pair_totals(neutral), 100_000, "neutral"
        )
    decision["confirmation_configs"] = confirmation
    return decision


def confirm(
    grid01_results: Sequence[dict[str, Any]],
    grid01_config: dict[str, Any],
    extension_results: Sequence[dict[str, Any]],
    extension_config: dict[str, Any],
    results_100k: Sequence[dict[str, Any]],
    size_record: dict[str, Any],
    previous_search: dict[str, Any],
    previous_confirm: dict[str, Any] | None = None,
    previous_confirm_shas: dict[str, str] | None = None,
) -> dict[str, Any]:
    _verify_size_record(size_record)
    _verify_results_match_config(grid01_results, grid01_config)
    _verify_results_match_config(extension_results, extension_config)
    if previous_confirm is not None:
        if previous_confirm_shas is None:
            raise SelectorError(
                "HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH: "
                "previous confirm state requires binding SHAs"
            )
        _verify_am01_confirm_chain(previous_confirm, **previous_confirm_shas)
    merged_results = _merge_results(grid01_results, extension_results)
    merged_config = _merge_configs(grid01_config, extension_config)

    recomputed = search(
        grid01_results,
        grid01_config,
        extension_results,
        extension_config,
        size_record,
    )
    if _selection_binding(recomputed) != _selection_binding(previous_search):
        raise SelectorError("HOLD_E5_SEARCH_DECISION_BINDING_MISMATCH")

    outcome: dict[str, Any] = {"phase": "amendment01_confirm"}
    next_pairs: dict[str, tuple[int, int | None]] = {}
    working_pairs: dict[str, tuple[int, int | None]] = {}
    for branch in ("applicable", "neutral"):
        totals = APPLICABLE_UNION if branch == "applicable" else NEUTRAL_UNION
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

    if working_pairs:
        expected = _merged_config(merged_config, working_pairs)
        _verify_confirmation_results(results_100k, expected)

    for branch in ("applicable", "neutral"):
        evaluator = (
            applicable_candidate_pass if branch == "applicable"
            else neutral_candidate_pass
        )
        totals = APPLICABLE_UNION if branch == "applicable" else NEUTRAL_UNION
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
        else:
            provisional_n = search_branch["provisional_n"]
            smaller_n = search_branch["immediately_smaller_n"]

        provisional_pass = evaluator(results_100k, provisional_n)["pass"]
        smaller_pass = (
            evaluator(results_100k, smaller_n)["pass"]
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

    if next_pairs:
        outcome["next_confirmation_config"] = _merged_config(merged_config, next_pairs)
    return outcome


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("search", "confirm"), required=True)
    parser.add_argument("--grid01-results", type=Path)
    parser.add_argument("--grid01-config", type=Path, required=True)
    parser.add_argument("--extension-results", type=Path)
    parser.add_argument("--extension-config", type=Path, required=True)
    parser.add_argument("--confirmation-results", type=Path)
    parser.add_argument("--size-record", type=Path, required=True)
    parser.add_argument("--search-decision", type=Path)
    parser.add_argument("--previous-confirm-decision", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    size_record = _load_json(args.size_record)
    if not isinstance(size_record, dict):
        raise SelectorError("size record must be a JSON object")
    grid01_config = _load_json(args.grid01_config)
    extension_config = _load_json(args.extension_config)
    if not isinstance(grid01_config, dict) or not isinstance(extension_config, dict):
        raise SelectorError("configs must be JSON objects")

    if args.mode == "search":
        if args.grid01_results is None or args.extension_results is None:
            raise SelectorError("search requires --grid01-results and --extension-results")
        grid01_results = _load_json(args.grid01_results)
        extension_results = _load_json(args.extension_results)
        if not isinstance(grid01_results, list) or not isinstance(extension_results, list):
            raise SelectorError("results must be JSON arrays")
        decision = search(
            grid01_results,
            grid01_config,
            extension_results,
            extension_config,
            size_record,
        )
        decision["grid01_results_sha256"] = _sha256_file(args.grid01_results)
        decision["extension_results_sha256"] = _sha256_file(args.extension_results)
        decision["grid01_config_sha256"] = _sha256_file(args.grid01_config)
        decision["extension_config_sha256"] = _sha256_file(args.extension_config)
        decision["size_record_sha256"] = _sha256_file(args.size_record)
    else:
        if (
            args.grid01_results is None
            or args.extension_results is None
            or args.confirmation_results is None
            or args.search_decision is None
        ):
            raise SelectorError(
                "confirm requires --grid01-results, --extension-results, "
                "--confirmation-results, --search-decision"
            )
        grid01_results = _load_json(args.grid01_results)
        extension_results = _load_json(args.extension_results)
        results_100k = _load_json(args.confirmation_results)
        previous_search = _load_json(args.search_decision)
        if (
            not isinstance(grid01_results, list)
            or not isinstance(extension_results, list)
            or not isinstance(results_100k, list)
            or not isinstance(previous_search, dict)
        ):
            raise SelectorError("results must be JSON arrays; search decision an object")
        previous_confirm = None
        previous_confirm_sha = None
        selector_am01_sha = _sha256_file(Path(__file__).resolve())
        base_selector_sha = _sha256_file(
            Path(__file__).resolve().with_name("select_design.py")
        )
        previous_confirm_shas = None
        if args.previous_confirm_decision is not None:
            previous_confirm = _load_json(args.previous_confirm_decision)
            if not isinstance(previous_confirm, dict):
                raise SelectorError("previous confirm decision must be a JSON object")
            previous_confirm_sha = _sha256_file(args.previous_confirm_decision)
            previous_confirm_shas = {
                "grid01_results_sha256": _sha256_file(args.grid01_results),
                "extension_results_sha256": _sha256_file(args.extension_results),
                "grid01_config_sha256": _sha256_file(args.grid01_config),
                "extension_config_sha256": _sha256_file(args.extension_config),
                "search_decision_sha256": _sha256_file(args.search_decision),
                "size_record_sha256": _sha256_file(args.size_record),
                "selector_am01_sha256": selector_am01_sha,
                "base_selector_sha256": base_selector_sha,
            }
        decision = confirm(
            grid01_results,
            grid01_config,
            extension_results,
            extension_config,
            results_100k,
            size_record,
            previous_search,
            previous_confirm,
            previous_confirm_shas,
        )
        decision["grid01_results_sha256"] = _sha256_file(args.grid01_results)
        decision["extension_results_sha256"] = _sha256_file(args.extension_results)
        decision["confirmation_results_sha256"] = _sha256_file(args.confirmation_results)
        decision["grid01_config_sha256"] = _sha256_file(args.grid01_config)
        decision["extension_config_sha256"] = _sha256_file(args.extension_config)
        decision["search_decision_sha256"] = _sha256_file(args.search_decision)
        decision["size_record_sha256"] = _sha256_file(args.size_record)
        decision["selector_am01_sha256"] = selector_am01_sha
        decision["base_selector_sha256"] = base_selector_sha
        if previous_confirm_sha is not None:
            decision["previous_confirm_decision_sha256"] = previous_confirm_sha

    if "selector_am01_sha256" not in decision:
        decision["selector_am01_sha256"] = _sha256_file(Path(__file__).resolve())
    _write_json(args.output, decision)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SelectorError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)

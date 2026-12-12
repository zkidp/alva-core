#!/usr/bin/env python3
"""E3 primary-endpoint classifier (frozen draft v1, 2026-08-26).

Primary = sum of churn-category calls in the window
  [first successful MUTATION call] .. [first check_transaction PASS].

Usage:
  churn_classifier.py <trajectory.json>   score a trajectory
  churn_classifier.py --registry          print the frozen tool classes
  churn_classifier.py --self-test         run synthetic checks

Trajectory JSON schema:
  {
    "calls": [
      {"tool": "inspect_function", "ok": true},
      {"tool": "migrate_signature", "ok": true, "output_revision": "..."},
      {"tool": "check_transaction", "ok": false},
      {"tool": "check_transaction", "ok": true}
    ],
    "final_reachable_revisions": ["..."]   # optional; for superseded check
  }

Exit codes: 0 = scored / self-test passed; 1 = invalid input; 2 = usage.
"""

import json
import sys

FROZEN_CLASSES = {
    "inspect_body": "DISCOVERY",
    "inspect_change_impact": "DISCOVERY",
    "inspect_entity": "DISCOVERY",
    "inspect_function": "DISCOVERY",
    "inspect_module": "DISCOVERY",
    "inspect_project": "DISCOVERY",
    "inspect_schema_gaps": "DISCOVERY",
    "inspect_test": "DISCOVERY",
    "describe_capability": "DISCOVERY",
    "describe_construction": "DISCOVERY",
    "describe_operation": "DISCOVERY",
    "list_candidates": "DISCOVERY",
    "list_capabilities": "DISCOVERY",
    "resolve_entity": "DISCOVERY",
    "applicable_operations": "DISCOVERY",
    "add_call_arg": "MUTATION",
    "add_cap": "MUTATION",
    "add_field": "MUTATION",
    "add_function": "MUTATION",
    "add_param": "MUTATION",
    "add_record_field": "MUTATION",
    "append_step": "MUTATION",
    "change_field": "MUTATION",
    "construct_expression": "MUTATION",
    "create_binary": "MUTATION",
    "create_binding": "MUTATION",
    "create_block": "MUTATION",
    "create_call": "MUTATION",
    "create_if": "MUTATION",
    "create_literal": "MUTATION",
    "create_query": "MUTATION",
    "create_reference": "MUTATION",
    "rename_entity": "MUTATION",
    "replace_expression": "MUTATION",
    "set_effect": "MUTATION",
    "update_record_fields": "MUTATION",
    "migrate_signature": "MUTATION",
    "begin_transaction": "TRANSACTION",
    "check_transaction": "TRANSACTION",
    "commit_transaction": "TRANSACTION",
    "abort_transaction": "TRANSACTION",
    "preview_semantic_diff": "TRANSACTION",
}


def classify(traj: dict) -> dict:
    calls = traj.get("calls")
    if not isinstance(calls, list) or not calls:
        raise ValueError("trajectory must contain a non-empty 'calls' list")
    final_reachable = set(traj.get("final_reachable_revisions") or [])

    # window
    start = next(
        (i for i, c in enumerate(calls)
         if FROZEN_CLASSES.get(c.get("tool")) == "MUTATION" and c.get("ok")),
        None,
    )
    end = None
    if start is not None:
        end = next(
            (i for i in range(start, len(calls))
             if calls[i].get("tool") == "check_transaction" and calls[i].get("ok")),
            None,
        )
    if start is None or end is None:
        return {"window_reached": False, "reason": "no first-mutation..check-PASS window"}

    in_window = calls[start:end + 1]
    churn = []
    for c in in_window:
        tool, ok = c.get("tool", ""), bool(c.get("ok"))
        cls = FROZEN_CLASSES.get(tool, "UNKNOWN")
        if cls == "DISCOVERY":
            churn.append((tool, "DISCOVERY"))
            continue
        if not ok:
            if tool == "check_transaction":
                churn.append((tool, "CHECK_FAIL"))
            else:
                churn.append((tool, "FAILED"))
            continue
        if tool == "abort_transaction":
            churn.append((tool, "ABORT"))
            continue
        if cls == "MUTATION" and final_reachable:
            rev = c.get("output_revision")
            if rev and rev not in final_reachable:
                churn.append((tool, "SUPERSEDED"))
                continue

    breakdown = {}
    for _, cat in churn:
        breakdown[cat] = breakdown.get(cat, 0) + 1
    return {
        "window_reached": True,
        "window": [start, end],
        "primary": len(churn),
        "breakdown": breakdown,
        "churn_calls": churn,
    }


def self_test() -> int:
    # 1. clean run: 1 mutation + 1 check pass -> no churn.
    clean = classify({
        "calls": [
            {"tool": "inspect_function", "ok": True},
            {"tool": "migrate_signature", "ok": True,
             "output_revision": "r1"},
            {"tool": "check_transaction", "ok": True},
            {"tool": "commit_transaction", "ok": True},
        ],
        "final_reachable_revisions": ["r1"],
    })
    assert clean["window_reached"] and clean["primary"] == 0, clean
    # 2. churny run: failed mutation, discovery, check fail, superseded.
    churny = classify({
        "calls": [
            {"tool": "inspect_function", "ok": True},
            {"tool": "add_param", "ok": True, "output_revision": "r1"},
            {"tool": "inspect_function", "ok": True},
            {"tool": "replace_expression", "ok": False},
            {"tool": "check_transaction", "ok": False},
            {"tool": "abort_transaction", "ok": True},
            {"tool": "migrate_signature", "ok": True,
             "output_revision": "r2"},
            {"tool": "check_transaction", "ok": True},
        ],
        "final_reachable_revisions": ["r2"],
    })
    assert churny["window_reached"], churny
    assert churny["primary"] == 5, churny  # discovery, failed, checkfail, abort, superseded r1
    # 3. no window -> reported, not scored.
    no_win = classify({
        "calls": [
            {"tool": "inspect_function", "ok": True},
            {"tool": "migrate_signature", "ok": True},
        ],
        "final_reachable_revisions": [],
    })
    assert not no_win["window_reached"], no_win
    print("churn classifier self-test: PASS")
    return 0


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--registry":
        for tool in sorted(FROZEN_CLASSES):
            print(f"{tool}: {FROZEN_CLASSES[tool]}")
        return 0
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        return self_test()
    if len(sys.argv) != 2:
        print("USAGE: churn_classifier.py <trajectory.json> | --registry | "
              "--self-test", file=sys.stderr)
        return 2
    with open(sys.argv[1], encoding="utf-8") as fh:
        traj = json.load(fh)
    try:
        result = classify(traj)
    except ValueError as e:
        print(f"INVALID: {e}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

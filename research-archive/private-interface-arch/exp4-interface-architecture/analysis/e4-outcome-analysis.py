"""E4 outcome analysis, layers 1-4 (frozen-raw based; task is the unit)."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

RAW = Path(r"%USERPROFILE%\Documents\日常\tmp\e4-raw\run-01")
META = Path(
    r"%USERPROFILE%\Documents\日常\alva-research-private-e4-luna"
    r"\exp4-interface-architecture\tasks\authoring")
OUT = Path(r"%USERPROFILE%\Documents\日常\tmp\e4-analysis-out")
ARMS = ("TEXT", "TEXT_VERIFY", "HYBRID", "FULL_ALVA")
MUTATION_AFFORDANCES = frozenset(
    {"migrate_signature", "rename_entity", "set_effect"})
DISCOVERY_AFFORDANCES = frozenset(
    {"applicable_operations", "describe_operation"})
TEXT_MUTATIONS = frozenset({"write_file", "apply_patch"})


def load_cells():
    cells = []
    for path in sorted((RAW / "cells").glob("*.json")):
        cells.append(json.loads(path.read_text(encoding="utf-8")))
    return cells


def task_meta(task):
    metadata = json.loads(
        (META / task / "metadata.json").read_text(encoding="utf-8"))
    return {
        "affordance": metadata["affordance"],
        "affordance_class": (
            "APPLICABLE"
            if str(metadata["affordance"]).startswith("APPLICABLE")
            else "NEUTRAL"),
        "level": metadata["coordination"]["level"],
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cells = load_cells()
    meta = {task: task_meta(task) for task in sorted(
        {rec["task"] for rec in cells})}
    tasks = sorted(meta)

    # ---------------- Layer 1: correctness ----------------
    matrix = {}
    for task in tasks:
        matrix[task] = {}
        for arm in ARMS:
            recs = [r for r in cells if r["task"] == task and r["arm"] == arm]
            matrix[task][arm] = sum(1 for r in recs if r["verifier"].get("ok"))
    arm_total = {arm: sum(matrix[t][arm] for t in tasks) for arm in ARMS}

    def grouped(predicate):
        result = {}
        for arm in ARMS:
            result[arm] = {
                "tasks": sorted(t for t in tasks if predicate(t)),
                "pass": sum(matrix[t][arm] for t in tasks if predicate(t)),
                "total": 2 * sum(1 for t in tasks if predicate(t)),
            }
        return result

    applicable = grouped(lambda t: meta[t]["affordance_class"] == "APPLICABLE")
    neutral = grouped(lambda t: meta[t]["affordance_class"] == "NEUTRAL")
    levels = {
        level: grouped(lambda t, lv=level: meta[t]["level"] == lv)
        for level in ("low", "mid", "high")
    }

    pairs = {}
    for a_index, arm_a in enumerate(ARMS):
        for arm_b in ARMS[a_index + 1:]:
            deltas = {t: matrix[t][arm_b] - matrix[t][arm_a] for t in tasks}
            pairs[f"{arm_a}->{arm_b}"] = {
                "net_delta": sum(deltas.values()),
                "per_task_delta": deltas,
                "tasks_improved": sorted(
                    t for t, d in deltas.items() if d > 0),
                "tasks_worsened": sorted(
                    t for t, d in deltas.items() if d < 0),
                "tasks_unchanged": sorted(
                    t for t, d in deltas.items() if d == 0),
            }

    correctness = {
        "analysis_unit": "task (2 reps per task-arm cell; 12 task-cells per arm)",
        "matrix": matrix,
        "arm_total_pass": arm_total,
        "applicable": applicable,
        "neutral": neutral,
        "coordination_levels": levels,
        "paired_arm_contrasts": pairs,
    }
    (OUT / "E4-ANALYSIS-01-CORRECTNESS.json").write_text(
        json.dumps(correctness, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # ---------------- Layer 2: termination ----------------
    term = defaultdict(lambda: defaultdict(int))
    term_by_task = defaultdict(lambda: defaultdict(int))
    for rec in cells:
        term[rec["arm"]][rec["termination"]] += 1
        term_by_task[rec["task"]][rec["termination"]] += 1
    model_final = [r for r in cells if r["termination"] == "MODEL_FINAL"]
    capped = [r for r in cells if r["termination"] == "MAX_TOOL_STEPS"]
    termination = {
        "by_arm": {arm: dict(term[arm]) for arm in ARMS},
        "by_task": {t: dict(term_by_task[t]) for t in tasks},
        "model_final": {
            "n": len(model_final),
            "verifier_pass": sum(1 for r in model_final if r["verifier"].get("ok")),
            "verifier_fail": sum(1 for r in model_final if not r["verifier"].get("ok")),
        },
        "max_tool_steps": {
            "n": len(capped),
            "by_arm": {arm: sum(1 for r in capped if r["arm"] == arm) for arm in ARMS},
            "all_verifier_pass": sum(1 for r in capped if r["verifier"].get("ok")),
            "cells": sorted(r["cell_id"] for r in capped),
        },
    }
    (OUT / "E4-ANALYSIS-02-TERMINATION.json").write_text(
        json.dumps(termination, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # ---------------- Layer 3: cost ----------------
    def cost_stats(recs):
        n = len(recs)
        if n == 0:
            return None
        prompt = sum((r.get("metrics") or {}).get("total_prompt_tokens", 0)
                     for r in recs)
        cached = sum((r.get("metrics") or {}).get("cached_prompt_tokens", 0)
                     for r in recs)
        cache_write = sum((r.get("metrics") or {}).get("cache_write_tokens", 0)
                          for r in recs)
        completion = sum((r.get("metrics") or {}).get("completion_tokens", 0)
                         for r in recs)
        reasoning = sum((r.get("metrics") or {}).get("reasoning_tokens", 0)
                        for r in recs)
        turns = sum((r.get("metrics") or {}).get("api_turns", 0) for r in recs)
        wall = sum((r.get("metrics") or {}).get("wall_seconds", 0) for r in recs)
        static = sum((r.get("metrics") or {})
                     .get("static_tool_schema_tokens_est", 0) for r in recs)
        dynamic = sum((r.get("metrics") or {})
                      .get("dynamic_conversation_tokens", 0) for r in recs)
        return {
            "n": n,
            "prompt_total": prompt,
            "cached": cached,
            "cache_write": cache_write,
            "uncached_rest": max(0, prompt - cached - cache_write),
            "completion_total": completion,
            "reasoning_total": reasoning,
            "api_turns": turns,
            "wall_s": round(wall, 1),
            "mean_prompt_per_cell": round(prompt / n, 1),
            "mean_completion_per_cell": round(completion / n, 1),
            "static_schema_tokens": static,
            "dynamic_conversation_tokens": dynamic,
        }

    cost = {}
    for arm in ARMS:
        arm_recs = [r for r in cells if r["arm"] == arm]
        passed = [r for r in arm_recs if r["verifier"].get("ok")]
        failed = [r for r in arm_recs if not r["verifier"].get("ok")]
        cost[arm] = {
            "all": cost_stats(arm_recs),
            "pass_only": cost_stats(passed),
            "fail_only": cost_stats(failed),
        }
    cost["_schema_tax"] = {}
    for arm in ARMS:
        sample = next(r for r in cells if r["arm"] == arm)
        cost["_schema_tax"][arm] = {
            "static_schema_bytes": sample["metrics"]["static_tool_schema_bytes"],
            "static_schema_tokens_est": sample["metrics"]["static_tool_schema_tokens_est"],
        }
    (OUT / "E4-ANALYSIS-03-COST.json").write_text(
        json.dumps(cost, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # ---------------- Layer 4: HYBRID adoption ----------------
    hybrid = [r for r in cells if r["arm"] == "HYBRID"]
    adoption = {}
    for task in tasks:
        recs = [r for r in hybrid if r["task"] == task]
        cell_rows = []
        for rec in recs:
            trajectory = rec["trajectory"]
            mut_calls = [c for c in trajectory
                         if c["tool"] in MUTATION_AFFORDANCES]
            disc_calls = [c for c in trajectory
                          if c["tool"] in DISCOVERY_AFFORDANCES]
            text_mut = [c for c in trajectory if c["tool"] in TEXT_MUTATIONS]
            successful = [c for c in mut_calls if c["result"].get("ok")]
            first_mut = min((c["ordinal"] for c in mut_calls), default=None)
            first_text = min((c["ordinal"] for c in text_mut), default=None)
            cell_rows.append({
                "cell_id": rec["cell_id"],
                "rep": rec["rep"],
                "affordance_discovery_calls": len(disc_calls),
                "affordance_mutation_attempts": len(mut_calls),
                "affordance_mutation_success": len(successful),
                "affordance_ops_attempted": sorted(
                    {c["tool"] for c in mut_calls}),
                "affordance_ops_successful": sorted(
                    {c["tool"] for c in successful}),
                "first_affordance_before_first_text_edit": (
                    first_mut is not None
                    and (first_text is None or first_mut < first_text)),
                "verifier_ok": bool(rec["verifier"].get("ok")),
            })
        adoption[task] = {
            "affordance_class": meta[task]["affordance_class"],
            "affordance_declared": meta[task]["affordance"],
            "cells": cell_rows,
            "any_mutation_attempt_cells": sum(
                1 for row in cell_rows if row["affordance_mutation_attempts"] > 0),
            "any_mutation_success_cells": sum(
                1 for row in cell_rows if row["affordance_mutation_success"] > 0),
            "pass": sum(1 for row in cell_rows if row["verifier_ok"]),
        }

    attempted_cells = [row for t in tasks for row in adoption[t]["cells"]
                       if row["affordance_mutation_attempts"] > 0]
    succeeded_cells = [row for t in tasks for row in adoption[t]["cells"]
                       if row["affordance_mutation_success"] > 0]
    no_attempt_cells = [row for t in tasks for row in adoption[t]["cells"]
                        if row["affordance_mutation_attempts"] == 0]
    adoption_summary = {
        "hybrid_cells": len(hybrid),
        "cells_with_any_mutation_attempt": len(attempted_cells),
        "cells_with_any_mutation_success": len(succeeded_cells),
        "verifier_pass_rate_with_successful_adoption": (
            round(sum(1 for row in succeeded_cells if row["verifier_ok"])
                  / len(succeeded_cells), 4) if succeeded_cells else None),
        "verifier_pass_rate_without_any_mutation_attempt": (
            round(sum(1 for row in no_attempt_cells if row["verifier_ok"])
                  / len(no_attempt_cells), 4) if no_attempt_cells else None),
        "neutral_unexpected_mutation_adoption_cells": sum(
            1 for t in tasks if meta[t]["affordance_class"] == "NEUTRAL"
            for row in adoption[t]["cells"]
            if row["affordance_mutation_attempts"] > 0),
        "per_task": adoption,
    }
    (OUT / "E4-ANALYSIS-04-ADOPTION.json").write_text(
        json.dumps(adoption_summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")

    print(json.dumps({
        "arm_total_pass": arm_total,
        "applicable": {k: v["pass"] for k, v in applicable.items()},
        "neutral": {k: v["pass"] for k, v in neutral.items()},
        "levels": {k: {a: v[a]["pass"] for a in ARMS} for k, v in levels.items()},
        "max_tool_steps_by_arm": termination["max_tool_steps"]["by_arm"],
        "hybrid_adoption": {
            "attempt": len(attempted_cells),
            "success": len(succeeded_cells),
        },
    }, indent=2))


if __name__ == "__main__":
    main()

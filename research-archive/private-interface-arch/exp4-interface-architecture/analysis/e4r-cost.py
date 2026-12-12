"""E4R conditional cost analysis (same frozen metric derivations as E4)."""
import json
from pathlib import Path

RAW = Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-raw\run-01")
OUT = Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-analysis-out")
ARMS = ("TEXT", "TEXT_VERIFY", "HYBRID", "FULL_ALVA")

cells = []
for path in sorted((RAW / "cells").glob("*.json")):
    cells.append(json.loads(path.read_text(encoding="utf-8")))


def cost_stats(recs):
    n = len(recs)
    if n == 0:
        return None
    prompt = sum((r.get("metrics") or {}).get("total_prompt_tokens", 0) for r in recs)
    cached = sum((r.get("metrics") or {}).get("cached_prompt_tokens", 0) for r in recs)
    cache_write = sum((r.get("metrics") or {}).get("cache_write_tokens", 0) for r in recs)
    completion = sum((r.get("metrics") or {}).get("completion_tokens", 0) for r in recs)
    reasoning = sum((r.get("metrics") or {}).get("reasoning_tokens", 0) for r in recs)
    turns = sum((r.get("metrics") or {}).get("api_turns", 0) for r in recs)
    wall = sum((r.get("metrics") or {}).get("wall_seconds", 0) for r in recs)
    static = sum((r.get("metrics") or {}).get("static_tool_schema_tokens_est", 0) for r in recs)
    dynamic = sum((r.get("metrics") or {}).get("dynamic_conversation_tokens", 0) for r in recs)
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


result = {}
for arm in ARMS:
    arm_recs = [c for c in cells if c["arm"] == arm]
    passed = [c for c in arm_recs if c["verifier"].get("ok")]
    failed = [c for c in arm_recs if not c["verifier"].get("ok")]
    result[arm] = {
        "all": cost_stats(arm_recs),
        "pass_only": cost_stats(passed),
        "fail_only": cost_stats(failed),
    }
result["_schema_tax"] = {}
for arm in ARMS:
    sample = next(c for c in cells if c["arm"] == arm)
    result["_schema_tax"][arm] = {
        "static_schema_bytes": sample["metrics"]["static_tool_schema_bytes"],
        "static_schema_tokens_est": sample["metrics"]["static_tool_schema_tokens_est"],
    }
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "E4R-CONDITIONAL-COST.json").write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
for arm in ARMS:
    print(arm, json.dumps(result[arm], sort_keys=True))

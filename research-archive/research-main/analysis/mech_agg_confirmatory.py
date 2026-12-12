#!/usr/bin/env python3
"""Layer-2 aggregate + Layer-3 failure classification for CONFIRMATORY-01."""
import json, statistics, collections

D = json.load(open("/home/ubuntu/replay/confirmatory/MECHANISM-CONFIRMATORY-01.json"))
OUT = "/home/ubuntu/replay/confirmatory/MECHANISM-AGGREGATE-CONFIRMATORY-01.json"

BINARY_PROBES = {"strings", "objdump", "xxd", "dd if=", "grep -a", "readelf", "hexdump"}
GENCODE_PROBES = {".rs", "target/debug/"}

def rows(arm=None):
    return [v for v in D.values() if arm is None or v["meta"]["arm"] == arm]

def mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else None

def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None

def metric(f, arm):
    vals = [f(v) for v in rows(arm)]
    obs = [x for x in vals if x is not None]
    return {"mean": mean(vals), "median": med(vals),
            "n_observed": len(obs), "n_missing": len(vals) - len(obs),
            "n_total": len(vals)}

def tc(v, name):
    return v["tool_calls"].get(name, 0)

def err(v, name):
    return v["errors"].get(name, 0)

def probe_split(v):
    b = sum(1 for k in v["probe_kinds"] if k in BINARY_PROBES)
    g = sum(1 for k in v["probe_kinds"] if k in GENCODE_PROBES)
    return b, g

METRICS = {
    "ops": lambda v: v["ops"],
    "unknown_tool": lambda v: err(v, "E_AEP_UNKNOWN_TOOL"),
    "entity_not_found": lambda v: err(v, "E_AEP_ENTITY_NOT_FOUND"),
    "ambiguous_entity": lambda v: err(v, "E_AEP_AMBIGUOUS_ENTITY"),
    "create_guessing": lambda v: v["constructability_unknown_create"],
    "binary_probe": lambda v: probe_split(v)[0],
    "gencode_inspect": lambda v: probe_split(v)[1],
    "probe_total": lambda v: v["probe_count"],
    "aborts": lambda v: v["aborts"],
    "checks": lambda v: v["checks"],
    "commits": lambda v: v["commits"],
    "aep_response_bytes": lambda v: v["aep_response_bytes"],
    "construction_calls": lambda v: v["construction_calls"],
    "construction_success": lambda v: v["construction_success"],
    "construction_fail": lambda v: v["construction_fail"],
    "construction_success_rate": lambda v: v["construction_success_rate"],
    "recovery_conversion": lambda v: v["recovery_conversion"],
    "operand_opportunities": lambda v: v["operand_grounding_opportunities"],
    "operand_fail_total": lambda v: sum(v["operand_grounding_failures"].values()),
    "operand_stale": lambda v: v["operand_grounding_failures"].get("E_AEP_OPERAND_STALE", 0),
    "operand_not_found": lambda v: v["operand_grounding_failures"].get("E_AEP_OPERAND_NOT_FOUND", 0),
    "semantic_handle_offered": lambda v: v["semantic_handle_offered"],
    "semantic_handle_used": lambda v: v["semantic_handle_used"],
    "repeated_operand_retry": lambda v: v["repeated_operand_retry"],
    "describe_capability": lambda v: tc(v, "describe_capability"),
    "list_capabilities": lambda v: tc(v, "list_capabilities"),
    "describe_construction": lambda v: tc(v, "describe_construction"),
    "construct_expression": lambda v: tc(v, "construct_expression"),
    "resolve_entity": lambda v: tc(v, "resolve_entity"),
    "applicable_operations": lambda v: tc(v, "applicable_operations"),
    "describe_operation": lambda v: tc(v, "describe_operation"),
    "inspect_total": lambda v: sum(vv for k, vv in v["tool_calls"].items() if k.startswith("inspect")),
    "first_mutation_idx": lambda v: v["first_mutation_op_index"],
    "first_successful_mutation_idx": lambda v: v["first_successful_mutation_op_index"],
    "first_commit_idx": lambda v: v["first_commit_op_index"],
    # missing usage must stay None (observed-only mean), never zero-filled
    "input_tokens": lambda v: v["tokens"].get("input_tokens"),
    "output_tokens": lambda v: v["tokens"].get("output_tokens"),
    "wall_s": lambda v: v["meta"]["wall_clock_s"],
}

agg = {}
for name, f in METRICS.items():
    agg[name] = {"CONTROL": metric(f, "CONTROL"), "TREATMENT": metric(f, "TREATMENT")}

def ratio(name):
    c = agg[name]["CONTROL"]["mean"] or 0
    t = agg[name]["TREATMENT"]["mean"] or 0
    return (t / c) if c else None

summary = {}
for name in METRICS:
    r = ratio(name)
    summary[name] = {"C_mean": agg[name]["CONTROL"]["mean"],
                     "T_mean": agg[name]["TREATMENT"]["mean"],
                     "T_over_C": round(r, 3) if r is not None else None,
                     "n_observed": {"CONTROL": agg[name]["CONTROL"]["n_observed"],
                                    "TREATMENT": agg[name]["TREATMENT"]["n_observed"]}}

# ---- Layer 3: hidden-FAIL classification (G1..G10) ----
def classify(v):
    m = v["meta"]
    if m["timeout"]:
        return "G9_timeout"
    if not m["build_ok"]:
        return "G8_verify_build_debug"
    if v["construction_fail"] > 0 and any(x > 0 for x in v["construction_errors"].values()):
        return "G3_constructability"
    if err(v, "E_AEP_UNKNOWN_TOOL") > 0:
        return "G2_operation_grounding"
    if err(v, "E_AEP_ENTITY_NOT_FOUND") > 0:
        return "G1_entity_grounding"
    if sum(v["operand_grounding_failures"].values()) > 0 or v["repeated_operand_retry"] > 0:
        return "G4_operand_revision"
    if (tc(v, "describe_capability") + tc(v, "list_capabilities") > 0
            or probe_split(v)[0] > 0):
        return "G5_capability_discovery"
    if v["commits"] > 0:
        return "G6G7_post_mutation"
    return "G10_other"

fails = [v for v in D.values() if v["meta"]["hidden_verifier"] is False]
fail_class = collections.Counter()
fail_by_arm = {a: collections.Counter() for a in ("CONTROL", "TREATMENT")}
for v in fails:
    c = classify(v)
    fail_class[c] += 1
    fail_by_arm[v["meta"]["arm"]][c] += 1

# ---- targeted task feature rows ----
targets = ["t03", "t04", "t07", "t08", "t12", "t16"]
target_rows = {}
for t in targets:
    rows_t = []
    for v in D.values():
        if v["meta"]["task"] != t:
            continue
        m = v["meta"]
        rows_t.append({
            "run_id": m["run_id"], "arm": m["arm"], "rep": m["rep"],
            "hidden": m["hidden_verifier"], "build": m["build_ok"], "avcr": m["avcr"],
            "wall_s": round(m["wall_clock_s"], 1) if m["wall_clock_s"] else None,
            "timeout": m["timeout"], "ops": v["ops"], "commits": v["commits"],
            "aborts": v["aborts"], "checks": v["checks"],
            "unknown_tool": err(v, "E_AEP_UNKNOWN_TOOL"),
            "enf": err(v, "E_AEP_ENTITY_NOT_FOUND"),
            "create_guess": v["constructability_unknown_create"],
            "probe_total": v["probe_count"],
            "binary_probe": probe_split(v)[0], "gencode": probe_split(v)[1],
            "constr_calls": v["construction_calls"], "constr_succ": v["construction_success"],
            "constr_fail": v["construction_fail"],
            "constr_succ_rate": v["construction_success_rate"],
            "recovery": v["recovery_conversion"],
            "operand_fail": sum(v["operand_grounding_failures"].values()),
            "handles_used": v["semantic_handle_used"],
            "cap_calls": tc(v, "describe_capability") + tc(v, "list_capabilities"),
            "first_mut": v["first_mutation_op_index"],
            "first_succ_mut": v["first_successful_mutation_op_index"],
            "first_commit": v["first_commit_op_index"],
            "input_tokens": v["tokens"].get("input_tokens"),
            "output_tokens": v["tokens"].get("output_tokens"),
        })
    target_rows[t] = rows_t

res = {"aggregate": agg, "summary_ratios": summary,
       "hidden_fail_count": len(fails),
       "hidden_fail_by_class": dict(fail_class),
       "hidden_fail_by_arm": {k: dict(v) for k, v in fail_by_arm.items()},
       "hidden_fail_runs": [v["meta"]["run_id"] for v in fails],
       "targeted_tasks": target_rows,
       "control_fail_runs": [v["meta"]["run_id"] for v in fails if v["meta"]["arm"] == "CONTROL"],
       "treatment_fail_runs": [v["meta"]["run_id"] for v in fails if v["meta"]["arm"] == "TREATMENT"],
       }
json.dump(res, open(OUT, "w"), indent=1)

print("== Layer-2 ratios (T/C mean per run) ==")
for name in ("unknown_tool", "entity_not_found", "create_guessing", "binary_probe",
             "gencode_inspect", "probe_total", "ops", "aborts", "checks", "commits",
             "construction_calls", "construction_fail", "operand_fail_total",
             "operand_stale", "repeated_operand_retry", "describe_capability",
             "list_capabilities", "describe_construction", "construct_expression",
             "inspect_total", "first_mutation_idx", "first_successful_mutation_idx",
             "first_commit_idx", "input_tokens", "output_tokens", "wall_s"):
    s = summary[name]
    print("%-28s C=%-10s T=%-10s T/C=%s" % (name, round(s["C_mean"], 3) if s["C_mean"] is not None else None,
          round(s["T_mean"], 3) if s["T_mean"] is not None else None, s["T_over_C"]))
print()
print("== Layer-3 hidden FAIL ==")
print("total hidden-FAIL runs:", len(fails))
print("by class:", dict(fail_class))
print("CONTROL:", dict(fail_by_arm["CONTROL"]))
print("TREATMENT:", dict(fail_by_arm["TREATMENT"]))
print("saved:", OUT)

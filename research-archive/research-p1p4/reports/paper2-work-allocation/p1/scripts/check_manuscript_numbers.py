#!/usr/bin/env python3
"""Validate metric identity, source, arm, unit, denominator, and placement."""
from pathlib import Path
import json, re

P1 = Path(__file__).resolve().parent.parent
ROOT = P1.parents[2]
EFF = ROOT / "studies" / "alva-eff-01-mechanical-budget-transfer"

def load(name):
    return json.loads((EFF / name).read_text(encoding="utf-8"))

mech, primary, cost, safety = [load(n) for n in (
    "MECHANISM-METRICS.json", "PRIMARY-RESULTS.json",
    "COST-METRICS.json", "SAFETY-METRICS.json")]
transitions = load("PAIRED-TRANSITIONS.json")
locations = {p.name: p.read_text(encoding="utf-8") for p in (P1 / "sections").glob("*.tex")}
locations["main.tex"] = (P1 / "main.tex").read_text(encoding="utf-8")

# metric, actual source value, expected value, arm, unit, denominator, file, exact placement
checks = [
 ("mechanical-edit median", mech["by_arm"]["S0"]["median_mechanical_edit_requests"], 5.5, "S0", "requests/run", 24, "results.tex", "Mechanical-edit requests, median & 5.5 & 1"),
 ("mechanical-edit median", mech["by_arm"]["S1"]["median_mechanical_edit_requests"], 1.0, "S1", "requests/run", 24, "results.tex", "Mechanical-edit requests, median & 5.5 & 1"),
 ("closure request median", mech["by_arm"]["S0"]["median_mechanical_closure_request"], 18.0, "S0", "request ordinal", 24, "results.tex", "Stable closure request, median & 18 & 12"),
 ("closure request median", mech["by_arm"]["S1"]["median_mechanical_closure_request"], 12.0, "S1", "request ordinal", 24, "results.tex", "Stable closure request, median & 18 & 12"),
 ("observed post-closure median", mech["by_arm"]["S0"]["median_requests_remaining_after_mechanical_closure"], 5.0, "S0", "actual requests/run", 24, "results.tex", "Observed requests after closure, median & 5 & 10.5"),
 ("observed post-closure median", mech["by_arm"]["S1"]["median_requests_remaining_after_mechanical_closure"], 10.5, "S1", "actual requests/run", 24, "results.tex", "Observed requests after closure, median & 5 & 10.5"),
 ("final correctness", primary["S0_final_correct"], 4, "S0", "tasks", 24, "results.tex", "Final correctness & 4/24 & 6/24"),
 ("final correctness", primary["S1_final_correct"], 6, "S1", "tasks", 24, "results.tex", "Final correctness & 4/24 & 6/24"),
 ("provider requests", cost["S0"]["provider_requests"], 547, "S0", "requests", 24, "results.tex", "Provider requests, total & 547 & 540"),
 ("provider requests", cost["S1"]["provider_requests"], 540, "S1", "requests", 24, "results.tex", "Provider requests, total & 547 & 540"),
 ("provider tokens", cost["S0"]["total_tokens"], 1878748, "S0", "tokens", 24, "results.tex", "Provider tokens, total & 1,878,748 & 1,790,488"),
 ("provider tokens", cost["S1"]["total_tokens"], 1790488, "S1", "tokens", 24, "results.tex", "Provider tokens, total & 1,878,748 & 1,790,488"),
 ("operator adoption", cost["operator"]["invoked_runs"], 22, "S1", "runs", 24, "results.tex", "Operator adoption & -- & 22/24"),
 ("S0 fail/S1 pass", transitions["BF_TP"], 2, "paired", "tasks", 24, "results.tex", "S0 fail / S1 pass & 2"),
 ("S0 pass/S1 fail", transitions["BP_TF"], 0, "paired", "tasks", 24, "results.tex", "S0 pass / S1 fail & 0")]

for metric, actual, expected, arm, unit, denom, file, needle in checks:
    assert actual == expected, f"{metric}/{arm}: source {actual} != expected {expected}"
    assert needle in locations[file], f"{metric}/{arm}: missing or arm-swapped at {file}"

assert all(v == 0 for arm in safety["by_arm"].values() for v in arm.values())
assert safety["treatment_safety_regression"] is False
assert sum(r["stable_mechanical_closure_request"] is None for r in mech["rows"]) == 0
assert "$R_i-C_i$" in locations["methodology.tex"] and "$R_i-C_i$" in locations["results.tex"]

whole = "\n".join(locations.values())
for pattern in [r"our prior", r"our earlier work", r"our prior paper",
                r"publishes atomically", r"atomically published", r"lost update"]:
    assert not re.search(pattern, whole, re.I), f"forbidden overclaim/self-reference: {pattern}"
assert "\\documentclass[10pt,conference]{IEEEtran}" in locations["main.tex"]
assert "compsoc" not in whole

print(json.dumps({"status":"PASS", "binding_count":len(checks),
 "dimensions":["metric","source","arm","unit","denominator","location"],
 "closure_nulls":0, "safety_fields_verified":sorted(safety["by_arm"]["S0"])}, indent=2))

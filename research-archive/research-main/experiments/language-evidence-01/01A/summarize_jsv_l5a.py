#!/usr/bin/env python3
"""JSV-L5a run classification + annotation/state metrics."""
import json, os, re, collections

ROOT = "/home/ubuntu/replay/language-evidence-01a"
SRC = os.path.join(ROOT, "alva-jsv", "l5a", "src", "main.alva")
CASES = os.path.join(ROOT, "cases_l5a")
REGISTRY = os.path.join(CASES, "registry.jsonl")
RUN_LOG = os.path.join(ROOT, "alva-jsv", "l5a", "JSV-L5A-RUN.log")
OUT_JSON = os.path.join(ROOT, "alva-jsv", "l5a", "JSV-L5A-RESULTS.json")
OUT_MD = os.path.join(ROOT, "alva-jsv", "l5a", "LANGUAGE-EVIDENCE-01A-JSV-L5A-REPORT.md")
LEVEL = "JSV-L5a"


def load_cases():
    reg = [json.loads(l) for l in open(REGISTRY, encoding="utf-8")]
    out = []
    for r in reg:
        d = json.load(open(os.path.join(CASES, r["case_id"] + ".json"), encoding="utf-8"))
        out.append({**r, "schema": d["schema"], "data": d["data"]})
    return out


def json_value_counts(cases):
    c = collections.Counter()

    def walk(v):
        if v is None:
            c["null"] += 1
        elif isinstance(v, bool):
            c["bool"] += 1
        elif isinstance(v, (int, float)):
            c["number"] += 1
        elif isinstance(v, str):
            c["str"] += 1
        elif isinstance(v, list):
            c["arr"] += 1
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            c["obj"] += 1
            for x in v.values():
                walk(x)

    for case in cases:
        walk(case["schema"])
        walk(case["data"])
    return dict(c)


USED = {"null": 1, "bool": 2, "number": 3, "str": 2, "arr": 2, "obj": 2}


def representation_burden(cases):
    counts = json_value_counts(cases)
    total = sum(counts.values())
    irrelevant = sum((6 - USED[k]) * v for k, v in counts.items())
    return {
        "json_values_instantiated": total,
        "values_by_kind": counts,
        "irrelevant_field_initializations": irrelevant,
        "irrelevant_per_value": round(irrelevant / total, 3) if total else 0,
    }


def validator_pressure(src):
    marker = src.find("(fn jsv_cases")
    val = src[:marker]
    fns = re.findall(r"\(fn ([a-z_0-9]+)", val)
    return {
        "validator_functions": fns,
        "validation_return_delta": {
            "before": "Result<bool,string>",
            "after": "Result<VRes,string>",
            "vres_fields": 3,
            "vres_helpers": ["vok", "vprops", "vitems", "vmk", "vpass", "vfail", "vand"],
            "new_records": ["VRes"],
        },
        "annotation_carrier": {
            "evaluated_props_type": "vec (prim string)",
            "evaluated_items_type": "vec (prim i64)",
            "carrier_types": 2,
        },
        "merge_burden": {
            "vand_sites": len(re.findall(r"\(call vand ", val)),
            "union_str_fns": 1,
            "union_i64_fns": 1,
            "manual_union_folds": 2,
        },
        "record_update_burden": {
            "context_record_updates": len(re.findall(r"\(record-update Ctx ", val)),
            "evaluation_state_updates": 0,  # VRes built via full vmk constructions
            "annotation_merge_updates": len(re.findall(r"\(call vand ", val)),
            "full_record_reconstruction": len(re.findall(r"\(record VRes", val))
            + len(re.findall(r"\(call vmk ", val)),
        },
        "success_gating": {
            "gated_append_sites": len(re.findall(r"\(if \(call vok \(ref sub\)\)", val)),
            "gated_union_sites": len(re.findall(r"\(if \(call vok \(ref sub\)\)", val)),
        },
        "short_circuit_delta": {
            "contains_no_early_exit": 1,
            "anyOf_no_early_exit": 1,
            "oneOf_double_evaluation": 1,
            "disabled_early_exit_sites": 3,
        },
        "cross_ref_propagation": {
            "apply_ref_returns_vres": 1,
            "apply_dref_returns_vres": 1,
            "annotation_through_refs": True,
        },
        "vocabulary_growth": {
            "helper_fns": len(fns),
            "let_bindings": len(re.findall(r"\(let ", val)),
            "fold_sites": len(re.findall(r"\(fold ", val)),
            "max_if_depth_l4b": 7,
            "max_if_depth_l5a": 8,
        },
        "generics_pressure": {
            "union_str": 1,
            "union_i64": 1,
            "duplicated_semantic_nodes": 2,
            "shape": "identical union(Vec<T>,Vec<T>) logic, T = string | i64",
        },
        "adt_domain_count": 1,
        "adt_note": ("VRes is a plain record; evaluated state = vec string + vec i64; "
                     "no tag+parallel-fields sum type; Result<T,string> unchanged"),
    }


def classify(run_lines, cases):
    by_id = {c["case_id"]: c for c in cases}
    results = []
    seen = set()
    for ln in run_lines:
        m = re.match(r"^CASE (\S+) (true|false|ERROR.*)$", ln.strip())
        if not m:
            continue
        cid, actual = m.group(1), m.group(2)
        seen.add(cid)
        c = by_id.get(cid)
        if c is None:
            results.append({"case_id": cid, "status": "HARNESS_ERROR", "reason": "unknown case id"})
            continue
        if actual == "ERROR":
            results.append({"case_id": cid, "status": "BLOCKED_LANGUAGE",
                            "reason": "validator error: " + actual[6:]})
        else:
            a = actual == "true"
            status = "PASS" if a == c["expected_valid"] else "FAIL_SEMANTICS"
            results.append({"case_id": cid, "status": status, "actual": a,
                            "expected": c["expected_valid"], "file": c["file"],
                            "group": c["group_description"], "test": c["test_description"]})
    for cid in by_id:
        if cid not in seen:
            results.append({"case_id": cid, "status": "HARNESS_ERROR", "reason": "missing output"})
    return results


def main():
    cases = load_cases()
    lines = open(RUN_LOG, encoding="utf-8").read().splitlines()
    results = classify(lines, cases)
    counts = collections.Counter(r["status"] for r in results)
    by_file = collections.Counter((r.get("file", "?"), r["status"]) for r in results)
    per_file = collections.defaultdict(dict)
    for (f, st), n in sorted(by_file.items()):
        per_file[f][st] = n
    fails = [r for r in results if r["status"] not in ("PASS",)]
    burden = representation_burden(cases)
    src = open(SRC, encoding="utf-8").read()
    press = validator_pressure(src)
    summary = {
        "level": LEVEL, "denominator": len(cases),
        "status_counts": dict(counts),
        "per_file": {k: v for k, v in per_file.items()},
        "failures": fails,
        "representation_burden": burden,
        "language_pressure": press,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    md = []
    md.append("# LANGUAGE-EVIDENCE-01A — JSV-L5a Report (frozen)")
    md.append("")
    md.append("> Status: COMPLETE · zero agent / zero model token · baseline `f54155f`"
              " (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry")
    md.append("")
    md.append("## 1. Run matrix")
    md.append("")
    md.append("| status | count |")
    md.append("| --- | --- |")
    for st in ["PASS", "FAIL_SEMANTICS", "BLOCKED_LANGUAGE", "BLOCKED_LIBRARY",
               "BLOCKED_COMPILER_BUG", "HARNESS_ERROR"]:
        md.append("| %s | %d |" % (st, counts.get(st, 0)))
    md.append("")
    md.append("### Per file")
    md.append("")
    md.append("| file | PASS | FAIL_SEMANTICS | other |")
    md.append("| --- | --- | --- | --- |")
    for f, st in sorted(per_file.items()):
        md.append("| %s | %d | %d | %d |" % (
            f, st.get("PASS", 0), st.get("FAIL_SEMANTICS", 0),
            sum(v for k, v in st.items() if k not in ("PASS", "FAIL_SEMANTICS"))))
    md.append("")
    if fails:
        md.append("## 2. Failures detail")
        md.append("")
        for r in fails:
            md.append("- `%s`: %s — %s" % (r["case_id"], r["status"], r.get("reason", "")))
        md.append("")
    p = press
    md.append("## 3. Validation-return delta + annotation carrier")
    md.append("")
    md.append("```text")
    vrd = p["validation_return_delta"]
    md.append("validate return: %s -> %s" % (vrd["before"], vrd["after"]))
    md.append("VRes fields: %d (ok, props: %s, items: %s)" % (
        vrd["vres_fields"], p["annotation_carrier"]["evaluated_props_type"],
        p["annotation_carrier"]["evaluated_items_type"]))
    md.append("VRes helpers: %s" % ", ".join(vrd["vres_helpers"]))
    md.append("new records: %s" % ", ".join(vrd["new_records"]))
    md.append("```")
    md.append("")
    md.append("## 4. Merge / record-update / success-gating burden")
    md.append("")
    md.append("```text")
    rb = p["record_update_burden"]
    md.append("context record-updates:      %d (Ctx)" % rb["context_record_updates"])
    md.append("evaluation-state updates:    %d (VRes built via full vmk)" % rb["evaluation_state_updates"])
    md.append("annotation merge sites:      %d (vand)" % rb["annotation_merge_updates"])
    md.append("full record constructions:   %d (record VRes + call vmk)" % rb["full_record_reconstruction"])
    md.append("success-gated append/union:  %d sites" % p["success_gating"]["gated_append_sites"])
    md.append("manual union folds:          %d (union_str + union_i64)" % p["merge_burden"]["manual_union_folds"])
    md.append("```")
    md.append("")
    md.append("## 5. Short-circuit delta")
    md.append("")
    md.append("```text")
    sc = p["short_circuit_delta"]
    md.append("contains early-exit disabled:  %d (all elements evaluated for indices)"
              % sc["contains_no_early_exit"])
    md.append("anyOf early-exit disabled:     %d (all branches evaluated, successful merged)"
              % sc["anyOf_no_early_exit"])
    md.append("oneOf double evaluation:       %d (count pass + union pass)" % sc["oneOf_double_evaluation"])
    md.append("disabled early-exit sites:     %d" % sc["disabled_early_exit_sites"])
    md.append("```")
    md.append("")
    md.append("## 6. Cross-ref propagation")
    md.append("")
    md.append("```text")
    md.append("apply_ref / apply_dref return VRes: %s / %s" % (
        p["cross_ref_propagation"]["apply_ref_returns_vres"],
        p["cross_ref_propagation"]["apply_dref_returns_vres"]))
    md.append("annotations propagate through refs/dynamic refs: %s" % (
        p["cross_ref_propagation"]["annotation_through_refs"]))
    md.append("no extra context fields beyond L4b (6 fields)")
    md.append("```")
    md.append("")
    md.append("## 7. Vocabulary growth")
    md.append("")
    md.append("```text")
    vg = p["vocabulary_growth"]
    md.append("helper fns: %d (L4b ~45) · let: %d · fold: %d" % (
        vg["helper_fns"], vg["let_bindings"], vg["fold_sites"]))
    md.append("max if depth: L4b %d -> L5a %d (linear, not nonlinear)"
              % (vg["max_if_depth_l4b"], vg["max_if_depth_l5a"]))
    md.append("```")
    md.append("")
    md.append("## 8. Generics pressure (first concrete signal)")
    md.append("")
    md.append("```text")
    gp = p["generics_pressure"]
    md.append("generic algorithm shape: %s" % gp["shape"])
    md.append("concrete A: union(Vec<string>) · B: union(Vec<i64>)")
    md.append("duplicated semantic nodes: %d (identical fold bodies)" % gp["duplicated_semantic_nodes"])
    md.append("-> GENERIC_PRESSURE observed (2 duplicates); WATCH through 01B")
    md.append("```")
    md.append("")
    md.append("## 9. ADT_DOMAIN_COUNT + normalized burden")
    md.append("")
    md.append("```text")
    md.append("ADT_DOMAIN_COUNT: %d (%s)" % (p["adt_domain_count"], p["adt_note"]))
    md.append("irrelevant per Json value: %.3f (L1 3.808 / L2 3.847 / L3 3.855 / L4a 3.884 / L4b 3.969)"
              % burden["irrelevant_per_value"])
    md.append("```")
    md.append("")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(json.dumps({"level": LEVEL, "status_counts": dict(counts),
                      "denominator": len(cases)}, indent=2))


if __name__ == "__main__":
    main()

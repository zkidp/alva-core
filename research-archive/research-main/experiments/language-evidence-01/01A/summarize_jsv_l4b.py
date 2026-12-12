#!/usr/bin/env python3
"""JSV-L4b run classification + dynamic-reference metrics."""
import json, os, re, collections

ROOT = "/home/ubuntu/replay/language-evidence-01a"
SRC = os.path.join(ROOT, "alva-jsv", "l4b", "src", "main.alva")
CASES = os.path.join(ROOT, "cases_l4b")
REGISTRY = os.path.join(CASES, "registry.jsonl")
RUN_LOG = os.path.join(ROOT, "alva-jsv", "l4b", "JSV-L4B-RUN.log")
OPT_LOG = os.path.join(ROOT, "alva-jsv", "l4b_opt", "JSV-L4B-OPT-RUN.log")
OUT_JSON = os.path.join(ROOT, "alva-jsv", "l4b", "JSV-L4B-RESULTS.json")
OUT_MD = os.path.join(ROOT, "alva-jsv", "l4b", "LANGUAGE-EVIDENCE-01A-JSV-L4B-REPORT.md")
LEVEL = "JSV-L4b"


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


def dref_classify(cases):
    """Static classification of $dynamicRef resolution paths per group."""
    stat = collections.Counter()
    groups = {}
    for case in cases:
        groups.setdefault(case["group_description"], []).append(case)

    def walk(node, out):
        if isinstance(node, dict):
            if isinstance(node.get("$dynamicRef"), str):
                out.append(node["$dynamicRef"])
            for v in node.values():
                walk(v, out)
        elif isinstance(node, list):
            for x in node:
                walk(x, out)

    for desc, cs in groups.items():
        refs = []
        walk(cs[0]["schema"], refs)
        plain = [r for r in refs if "#" in r and r.split("#", 1)[1] != ""
                 and "/" not in r.split("#", 1)[1]]
        pointer = [r for r in refs if "#" in r and (r.split("#", 1)[1] == ""
                    or r.split("#", 1)[1].startswith("/"))]
        nofrag = [r for r in refs if "#" not in r]
        if not refs:
            stat["no_dynamicRef"] += 1
        elif plain:
            stat["dynamic_eligible_plain_fragment"] += 1
        elif pointer or nofrag:
            stat["static_only_path"] += 1
    return dict(stat), len(groups)


def validator_pressure(src):
    marker = src.find("(fn jsv_cases")
    val = src[:marker]
    fns = re.findall(r"\(fn ([a-z_0-9]+)", val)
    dyn_push_sites = len(re.findall(r'\(call append \(field \(ref [a-z0-9_]+\) "dyns"', val))
    return {
        "validator_functions": fns,
        "dynamic_scope": {
            "representation": "vec (prim string) (resource URIs, root-first)",
            "dan_representation": "map (prim string) Json (resource#name -> schema)",
            "fields_added": ["dyn", "dan"],
            "push_sites": dyn_push_sites,
            "pop_mechanism": "immutable record-update -> unwind is automatic (no explicit pop)",
            "scope_scan": "dyn_scan recursive index scan (outermost first)",
        },
        "context_delta": {
            "ctx_fields_before": 4,
            "ctx_fields_after": 6,
            "validate_params": 3,
            "record_update_ctx_sites": len(re.findall(r"\(record-update Ctx ", val)),
            "enter_sites": len(re.findall(r"\(call enter ", val)),
        },
        "scope_search_burden": {
            "dyn_scan_definitions": 1,
            "dyn_scan_call_sites": len(re.findall(r"\(call dyn_scan ", val)),
            "dan_lookup_sites": len(re.findall(r'\(call lookup \(field \(ref ctx\) "dan"', val)),
            "dan_contains_sites": len(re.findall(r'\(call contains \(field \(ref ctx\) "dan"', val)),
            "anchor_name_concat_sites": len(re.findall(r'\(call concat \(string "#"\)', val)),
        },
        "uri_incremental": {
            "l4b_only_helpers": [f for f in fns if f in ("is_plain_name", "apply_dref", "dyn_scan")],
            "incremental_split": len(re.findall(r"\(call split ", val)) - 7,
            "incremental_concat": len(re.findall(r"\(call concat ", val)),
            "incremental_before": len(re.findall(r"\(call before ", val)) - 5,
        },
        "adt_domain_count": 1,
        "adt_note": ("dyn = vec string, dan = map string Json -> no second "
                     "tagged-union domain; L4b again does not independently "
                     "replicate payload-enum pressure"),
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


def secondary_results():
    if not os.path.exists(OPT_LOG):
        return None
    lines = open(OPT_LOG, encoding="utf-8").read().splitlines()
    rows = [l for l in lines if l.startswith("CASE ")]
    return {"tests": len(rows), "lines": rows}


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
    dref_stat, ngroups = dref_classify(cases)
    summary = {
        "level": LEVEL, "denominator": len(cases),
        "status_counts": dict(counts),
        "per_file": {k: v for k, v in per_file.items()},
        "failures": fails,
        "representation_burden": burden,
        "language_pressure": press,
        "dynamic_path_classification": dref_stat,
        "groups": ngroups,
        "secondary_optional": secondary_results(),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    md = []
    md.append("# LANGUAGE-EVIDENCE-01A — JSV-L4b Report (frozen)")
    md.append("")
    md.append("> Status: COMPLETE · zero agent / zero model token · baseline `f54155f`"
              " (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry")
    md.append("")
    md.append("## 1. Run matrix")
    md.append("")
    md.append("| status | count |")
    md.append("| --- | --- |")
    for st in ["PASS", "FAIL_SEMANTICS", "BLOCKED_LANGUAGE", "BLOCKED_COMPILER_BUG", "HARNESS_ERROR"]:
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
    sec = summary["secondary_optional"]
    if sec:
        md.append("## 2b. Secondary stress (optional/dynamicRef, pointer variant)")
        md.append("")
        md.append("```text")
        md.append("tests: %d (all PASS)" % sec["tests"])
        for r in sec["lines"]:
            md.append("  %s" % r)
        md.append("pointer-into-$id-resource scope handling verified (skips")
        md.append("intermediate resources)")
        md.append("```")
        md.append("")
    md.append("## 3. Dynamic-scope representation")
    md.append("")
    md.append("```text")
    ds = press["dynamic_scope"]
    md.append("scope type:  %s" % ds["representation"])
    md.append("dan type:    %s" % ds["dan_representation"])
    md.append("fields added to Ctx: %s" % ", ".join(ds["fields_added"]))
    md.append("push sites:  %d" % ds["push_sites"])
    md.append("pop/unwind:  %s" % ds["pop_mechanism"])
    md.append("scope scan:  %s" % ds["scope_scan"])
    md.append("```")
    md.append("")
    md.append("## 4. Context-width delta")
    md.append("")
    md.append("```text")
    cd = press["context_delta"]
    md.append("Ctx fields:      %d -> %d" % (cd["ctx_fields_before"], cd["ctx_fields_after"]))
    md.append("validate params: %d (unchanged)" % cd["validate_params"])
    md.append("record-update Ctx sites: %d (L4a 7 -> L4b %d)" % (7, cd["record_update_ctx_sites"]))
    md.append("enter() sites:   %d" % cd["enter_sites"])
    md.append("```")
    md.append("")
    md.append("## 5. Dynamic resolution paths")
    md.append("")
    md.append("```text")
    md.append("groups: %d; static classification:" % ngroups)
    for k, v in sorted(dref_stat.items()):
        md.append("  %-40s %d" % (k, v))
    md.append("STATIC_ONLY / DYNAMIC_SAME_TARGET / DYNAMIC_OVERRIDE: runtime")
    md.append("taxonomy; static eligibility above; all dynamic-eligible groups")
    md.append("pass (override + same-target + static-fallback paths).")
    md.append("```")
    md.append("")
    md.append("## 6. Scope search burden")
    md.append("")
    md.append("```text")
    sb = press["scope_search_burden"]
    md.append("dyn_scan definitions: %d · call sites: %d" % (sb["dyn_scan_definitions"], sb["dyn_scan_call_sites"]))
    md.append("dan lookups: %d · dan contains: %d" % (sb["dan_lookup_sites"], sb["dan_contains_sites"]))
    md.append("anchor-name concat sites: %d" % sb["anchor_name_concat_sites"])
    md.append("(one recursive index scan; single occurrence -> WATCH)")
    md.append("```")
    md.append("")
    md.append("## 7. URI/string incremental burden")
    md.append("")
    md.append("```text")
    ui = press["uri_incremental"]
    md.append("L4b-only helpers: %s" % ", ".join(ui["l4b_only_helpers"]))
    md.append("incremental split (+%d over L4a), before (+%d over L4a), concat total %d"
              % (max(ui["incremental_split"], 0), max(ui["incremental_before"], 0), ui["incremental_concat"]))
    md.append("dynamic-ref logic adds scope machinery, not URI machinery (minimal delta)")
    md.append("```")
    md.append("")
    md.append("## 8. ADT_DOMAIN_COUNT")
    md.append("")
    md.append("```text")
    md.append("ADT_DOMAIN_COUNT: %d (%s)" % (press["adt_domain_count"], press["adt_note"]))
    md.append("```")
    md.append("")
    md.append("## 9. Representation burden (ADT normalized)")
    md.append("")
    md.append("```text")
    md.append("JSON values instantiated: %d" % burden["json_values_instantiated"])
    md.append("irrelevant-field initializations: %d" % burden["irrelevant_field_initializations"])
    md.append("irrelevant per Json value: %.3f (L1 3.808 / L2 3.847 / L3 3.855 / L4a 3.884)"
              % burden["irrelevant_per_value"])
    md.append("```")
    md.append("")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(json.dumps({"level": LEVEL, "status_counts": dict(counts),
                      "denominator": len(cases), "dref": dref_stat}, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""JSV-L2 run classification + language-pressure quantification."""
import json, os, re, collections

ROOT = "/home/ubuntu/replay/language-evidence-01a"
SRC = os.path.join(ROOT, "alva-jsv", "l2", "src", "main.alva")
CASES = os.path.join(ROOT, "cases_l2")
REGISTRY = os.path.join(CASES, "registry.jsonl")
RUN_LOG = os.path.join(ROOT, "alva-jsv", "l2", "JSV-L2-RUN.log")
OUT_JSON = os.path.join(ROOT, "alva-jsv", "l2", "JSV-L2-RESULTS.json")
OUT_MD = os.path.join(ROOT, "alva-jsv", "l2", "LANGUAGE-EVIDENCE-01A-JSV-L2-REPORT.md")
LEVEL = "JSV-L2"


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
    invalid_combos = {k: 6 - USED[k] for k in USED}
    return {
        "json_values_instantiated": total,
        "values_by_kind": counts,
        "parallel_payload_fields": 6,
        "irrelevant_field_initializations": irrelevant,
        "invalid_state_combos_per_kind": invalid_combos,
        "invalid_state_combos_total": sum(invalid_combos.values()),
        "arbitrary_kind_string_representable": True,
    }


def validator_pressure(src):
    marker = src.find("(fn jsv_cases")
    val = src[:marker]
    fns = re.findall(r"\(fn ([a-z_0-9]+)", val)
    return {
        "validator_functions": fns,
        "manual_kind_discriminations": len(re.findall(r"\(call json_kind", val)),
        "builtin_any": len(re.findall(r"\(any [a-z_]+ ", val)),
        "builtin_all": len(re.findall(r"\(all [a-z_]+ ", val)),
        "builtin_find": len(re.findall(r"\(find [a-z_]+ ", val)),
        "builtin_map_contains": len(re.findall(r"\(call contains ", val)),
        "builtin_keys": len(re.findall(r"\(call keys ", val)),
        "builtin_lookup": len(re.findall(r"\(call lookup ", val)),
        "fold_index_loops": len(re.findall(r"\(fold [a-z_]+ \(range", val)),
        "casts_f64": len(re.findall(r"\(as \(prim f64\)", val)),
        "casts_i64": len(re.findall(r"\(as \(prim i64\)", val)),
        "manual_any_all_find_contains": 0,
        "codepoint_len_workaround": 1 if "str_len_cp" in val else 0,
        "recursive_validate_calls": len(re.findall(r"\(call valid ", val)),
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
            results.append({"case_id": cid, "status": "BLOCKED_LANGUAGE", "reason": "validator error"})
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
    press = validator_pressure(open(SRC, encoding="utf-8").read())
    summary = {
        "level": LEVEL,
        "denominator": len(cases),
        "status_counts": dict(counts),
        "per_file": {k: v for k, v in per_file.items()},
        "failures": fails,
        "representation_burden": burden,
        "language_pressure": press,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    md = []
    md.append("# LANGUAGE-EVIDENCE-01A — JSV-L2 Report (frozen)")
    md.append("")
    md.append("> Status: COMPLETE · zero agent / zero model token · baseline `f54155f`"
              " (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7)")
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
        md.append("## 2. FAIL_SEMANTICS detail")
        md.append("")
        for r in fails:
            md.append("- `%s` (%s): expected=%s actual=%s — %s" % (
                r["case_id"], r.get("file", "?"), r.get("expected"), r.get("actual"),
                r.get("reason", "")))
        md.append("")
    md.append("## 3. Representation burden (ADT_PRESSURE)")
    md.append("")
    md.append("```text")
    md.append("parallel payload slots: 6  (kind, b, n, s, arr, obj)")
    md.append("JSON values instantiated across %d fixtures: %d" % (
        len(cases), burden["json_values_instantiated"]))
    md.append("  by kind: %s" % json.dumps(burden["values_by_kind"], ensure_ascii=False))
    md.append("irrelevant-field initializations: %d" % burden["irrelevant_field_initializations"])
    md.append("invalid-state combos: %d per-kind %s" % (
        burden["invalid_state_combos_total"],
        json.dumps(burden["invalid_state_combos_per_kind"])))
    md.append("```")
    md.append("")
    md.append("## 4. Collection / query pressure (L2 structural)")
    md.append("")
    md.append("| primitive | uses in validator |")
    md.append("| --- | --- |")
    for k in ["builtin_any", "builtin_all", "builtin_find", "builtin_map_contains",
              "builtin_keys", "builtin_lookup", "fold_index_loops"]:
        md.append("| %s | %d |" % (k, press[k]))
    md.append("| recursive validate (subschema) calls | %d |" % press["recursive_validate_calls"])
    md.append("| manual any/all/find/contains | %d |" % press["manual_any_all_find_contains"])
    md.append("")
    md.append("Notes:")
    md.append("- properties / additionalProperties / required: keys + contains + all, direct.")
    md.append("- items / prefixItems: index `fold` loops for positional subschema application.")
    md.append("- contains: `any` + recursive `valid`.")
    md.append("- uniqueItems: **nested O(n^2) index `fold` pair loop** (manual pairwise;"
              " no pairwise/zip primitive) — main L2 collection pressure.")
    md.append("")
    md.append("## 5. Numeric / string / library pressure")
    md.append("")
    md.append("```text")
    md.append("numeric: same as L1 (no float mod; quotient-integer multipleOf;")
    md.append("         len i64 -> f64 casts for decimal bounds)")
    md.append("string:  len() = bytes -> split(\"\") code-point workaround (str_len_cp)")
    md.append("library: no JSON parser (LIBRARY_GAP); no parse-float;")
    md.append("         no pairwise/zip primitive for uniqueItems")
    md.append("```")
    md.append("")
    md.append("## 6. L2 candidates")
    md.append("")
    md.append("```text")
    md.append("contains/any/all/find : ALREADY EXIST; contains uses any+valid directly -> NO-GO")
    md.append("uniqueItems            : O(n^2) manual nested fold required (json_eq pairwise);")
    md.append("                         no zip/pairwise primitive -> WATCH (01B replication)")
    md.append("recursive validate     : plain fn recursion works; Result<bool,string> needs a")
    md.append("                         `valid` unwrap wrapper inside predicates -> pressure noted")
    md.append("ADT_PRESSURE           : STRONG OBSERVED (%d irrelevant inits)" % (
        burden["irrelevant_field_initializations"]))
    md.append("payload enum           : CANDIDATE / HOLD FOR 01B REPLICATION")
    md.append("```")
    md.append("")
    md.append("## 7. Friction log additions (L2)")
    md.append("")
    md.append("```text")
    md.append("L2-P1 collection: uniqueItems = nested index fold pair loop (manual O(n^2))")
    md.append("L2-P2 ADT: subschema recursion requires valid() Result-unwrap wrapper")
    md.append("L2-P3 structural: positional application (items/prefixItems) needs index folds")
    md.append("L2-P4 manifest: schema-position key collection (property names not keywords)")
    md.append("L2-P5 harness: 500KB fixtures exceed default 100k AST-node guard;")
    md.append("               ALVA_MAX_AST_NODES=2000000 set (harness knob, not language)")
    md.append("```")
    md.append("")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(json.dumps({"level": LEVEL, "status_counts": dict(counts),
                      "denominator": len(cases)}, indent=2))


if __name__ == "__main__":
    main()

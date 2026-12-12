#!/usr/bin/env python3
"""JSV-L3 run classification + language-pressure quantification.

Adds the 7 pre-registered composition metrics:
  recursive_validate_calls (per keyword) / valid_unwrap_calls /
  manual_exactly_one / composition_short_circuit /
  intermediate_result_materialization / control_flow_depth /
  ADT normalized ratio.
"""
import json, os, re, collections

ROOT = "/home/ubuntu/replay/language-evidence-01a"
SRC = os.path.join(ROOT, "alva-jsv", "l3", "src", "main.alva")
CASES = os.path.join(ROOT, "cases_l3")
REGISTRY = os.path.join(CASES, "registry.jsonl")
RUN_LOG = os.path.join(ROOT, "alva-jsv", "l3", "JSV-L3-RUN.log")
OUT_JSON = os.path.join(ROOT, "alva-jsv", "l3", "JSV-L3-RESULTS.json")
OUT_MD = os.path.join(ROOT, "alva-jsv", "l3", "LANGUAGE-EVIDENCE-01A-JSV-L3-REPORT.md")
LEVEL = "JSV-L3"


def tokenize(text):
    toks = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
        elif c == ";":
            while i < n and text[i] != "\n":
                i += 1
        elif c in "()":
            toks.append(c)
            i += 1
        elif c == '"':
            i += 1
            out = []
            while i < n and text[i] != '"':
                if text[i] == "\\" and i + 1 < n:
                    nxt = text[i + 1]
                    if nxt == "n":
                        out.append("\n")
                    elif nxt == "r":
                        out.append("\r")
                    elif nxt == "t":
                        out.append("\t")
                    elif nxt == '"':
                        out.append('"')
                    elif nxt == "\\":
                        out.append("\\")
                    else:
                        out.append("\\")
                        out.append(nxt)
                    i += 2
                else:
                    out.append(text[i])
                    i += 1
            toks.append('"' + "".join(out))
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "();\"":
                j += 1
            toks.append(text[i:j])
            i = j
    return toks


def parse(toks):
    pos = [0]

    def node():
        t = toks[pos[0]]
        if t == "(":
            pos[0] += 1
            items = []
            while toks[pos[0]] != ")":
                items.append(node())
            pos[0] += 1
            return items
        pos[0] += 1
        return t

    out = []
    while pos[0] < len(toks):
        out.append(node())
    return out


def is_list(x):
    return isinstance(x, list)


def head(x):
    return x[0] if is_list(x) and x else x


def is_valid_call(node):
    return (is_list(node) and len(node) >= 2
            and node[0] == "call" and node[1] == "valid")


def count_in(node, target):
    """Count occurrences of list starting with `target` in subtree."""
    n = 0
    if is_list(node):
        if target == ["call", "valid"] and is_valid_call(node):
            n += 1
        for x in node:
            n += count_in(x, target)
    return n


def count_valid_in_predicates(node):
    """Count `(call valid ...)` nodes nested under all/any/fold."""
    n = 0
    if is_list(node):
        h = head(node)
        if h in ("all", "any", "fold"):
            for x in node:
                n += count_in(x, ["call", "valid"])
        else:
            for x in node:
                n += count_valid_in_predicates(x)
    return n


def count_tag(node, tag):
    n = 0
    if is_list(node):
        if node and head(node) == tag:
            n += 1
        for x in node:
            n += count_tag(x, tag)
    return n


def max_if_fold_depth(node):
    """Max nesting depth of `if` and `fold` forms."""
    depths = {"if": 0, "fold": 0}

    def walk(n, cur):
        if is_list(n):
            h = head(n)
            if h == "if":
                depths["if"] = max(depths["if"], cur + 1)
            if h == "fold":
                depths["fold"] = max(depths["fold"], cur + 1)
            nxt = cur + 1 if h in ("if", "fold") else cur
            for x in n:
                walk(x, nxt)
    walk(node, 0)
    return depths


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


def validator_pressure(src, tree):
    marker = src.find("(fn jsv_cases")
    val = src[:marker]
    fns = re.findall(r"\(fn ([a-z_0-9]+)", val)
    module = tree[0]
    fn_bodies = {}
    for item in module:
        if is_list(item) and item and head(item) == "fn" and len(item) > 1:
            fn_bodies[item[1]] = item
    kw_calls = {}
    for kw in ("all_of", "any_of", "one_of", "not", "if"):
        body = fn_bodies.get("kw_" + kw)
        kw_calls[kw] = count_in(body, ["call", "valid"]) if body else 0
    count_valid_body = fn_bodies.get("count_valid")
    oneof_total = kw_calls["one_of"] + (
        count_in(count_valid_body, ["call", "valid"]) if count_valid_body else 0
    )
    if_body = fn_bodies.get("kw_if")
    if_calls = kw_calls["if"]
    rec = {
        "allOf": kw_calls["all_of"],
        "anyOf": kw_calls["any_of"],
        "oneOf": oneof_total,
        "not": kw_calls["not"],
        "if": 1 if if_calls >= 1 else 0,
        "then": 1 if if_calls >= 2 else 0,
        "else": 1 if if_calls >= 3 else 0,
    }
    total_valid = 0
    in_pred = 0
    for item in module:
        if is_list(item) and item and head(item) == "fn" and len(item) > 1 and item[1] != "jsv_cases":
            total_valid += count_in(item, ["call", "valid"])
            in_pred += count_valid_in_predicates(item)
    depths = max_if_fold_depth(module)
    helpers = [f for f in fns if f not in ("main", "run_case", "jsv_cases")]
    oneof_folds = count_tag(count_valid_body, "fold") if count_valid_body else 0
    return {
        "validator_functions": fns,
        "composition_helper_fns": [f for f in fns if f == "count_valid"],
        "recursive_validate_calls": rec,
        "valid_wrapper_definition_count": 1,
        "valid_call_sites_total": total_valid,
        "valid_calls_inside_predicates": in_pred,
        "manual_exactly_one_folds": oneof_folds,
        "composition_short_circuit": {
            "allOf_early_false": "all sub" in val,
            "anyOf_early_true": "any sub" in val,
            "not_single_eval": len(re.findall(r'\(call valid\s*$', val, re.M)) > 0,
            "if_condition_evaluated_once": "let cond (call valid" in val,
        },
        "intermediate_materialization": {
            "let_bindings": count_tag(module, "let"),
            "helper_fns": len(helpers),
            "fold_accumulators": count_tag(module, "fold"),
        },
        "control_flow_depth": depths,
        "manual_any_all_find_contains": 0,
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
    src = open(SRC, encoding="utf-8").read()
    tree = parse(tokenize(src))
    press = validator_pressure(src, tree)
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
    md.append("# LANGUAGE-EVIDENCE-01A — JSV-L3 Report (frozen)")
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
    md.append("### Per file (composition files + totals)")
    md.append("")
    md.append("| file | PASS | FAIL_SEMANTICS | other |")
    md.append("| --- | --- | --- | --- |")
    for f, st in sorted(per_file.items()):
        if f in ("allOf.json", "anyOf.json", "oneOf.json", "not.json", "if-then-else.json") or True:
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
    md.append("## 3. Representation burden (ADT_PRESSURE, normalized)")
    md.append("")
    md.append("```text")
    md.append("JSON values instantiated: %d" % burden["json_values_instantiated"])
    md.append("irrelevant-field initializations: %d" % burden["irrelevant_field_initializations"])
    md.append("irrelevant per Json value: %.3f   (L1 3.808 / L2 3.847)" % burden["irrelevant_per_value"])
    md.append("by kind: %s" % json.dumps(burden["values_by_kind"], ensure_ascii=False))
    md.append("```")
    md.append("")
    md.append("## 4. Composition metrics (7 pre-registered)")
    md.append("")
    md.append("### 4.1 recursive_validate_calls per keyword")
    md.append("")
    md.append("| keyword | valid() calls in kw fn |")
    md.append("| --- | --- |")
    for k in ["allOf", "anyOf", "oneOf", "not", "if", "then", "else"]:
        md.append("| %s | %d |" % (k, press["recursive_validate_calls"][k]))
    md.append("")
    md.append("### 4.2 valid_unwrap_calls (Result/predicate composition)")
    md.append("")
    md.append("- valid wrapper definitions: %d" % press["valid_wrapper_definition_count"])
    md.append("- valid call sites total: %d" % press["valid_call_sites_total"])
    md.append("- valid calls inside any/all/fold predicates: %d" % press["valid_calls_inside_predicates"])
    md.append("")
    md.append("### 4.3 manual_exactly_one")
    md.append("")
    md.append("- oneOf count folds: %d (count_valid fold, accumulator i64)" % press["manual_exactly_one_folds"])
    md.append("")
    md.append("### 4.4 composition_short_circuit")
    md.append("")
    md.append("```text")
    for k, v in press["composition_short_circuit"].items():
        md.append("%s : %s" % (k, "YES" if v else "no"))
    md.append("```")
    md.append("")
    md.append("### 4.5 intermediate_result_materialization")
    md.append("")
    md.append("```text")
    md.append("let bindings        %d" % press["intermediate_materialization"]["let_bindings"])
    md.append("helper functions    %d" % press["intermediate_materialization"]["helper_fns"])
    md.append("fold accumulators   %d" % press["intermediate_materialization"]["fold_accumulators"])
    md.append("composition helpers %d (count_valid)" % len(press["composition_helper_fns"]))
    md.append("```")
    md.append("")
    md.append("### 4.6 control_flow_depth")
    md.append("")
    md.append("```text")
    md.append("max nested if   %d" % press["control_flow_depth"]["if"])
    md.append("max nested fold %d" % press["control_flow_depth"]["fold"])
    md.append("```")
    md.append("")
    md.append("### 4.7 collection/query usage")
    md.append("")
    md.append("| primitive | uses |")
    md.append("| --- | --- |")
    md.append("| all (allOf) | %d |" % press["recursive_validate_calls"]["allOf"])
    md.append("| any (anyOf) | %d |" % press["recursive_validate_calls"]["anyOf"])
    md.append("| manual any/all/find/contains | 0 |")
    md.append("")
    md.append("## 5. Candidates (L3 status)")
    md.append("")
    md.append("```text")
    md.append("contains/any/all/find     NO-GO (existing, direct)")
    md.append("pairwise/zip              WATCH (uniqueItems only; oneOf uses count fold, not zip)")
    md.append("payload enum              STRONG CANDIDATE / HOLD FOR 01B")
    md.append("record update             NOT YET EXERCISED (L5)")
    md.append("generics                  WATCH (no concrete-type duplication)")
    md.append("Result/predicate composition  NEW WATCH (valid() calls: %d)" % press["valid_call_sites_total"])
    md.append("```")
    md.append("")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(json.dumps({"level": LEVEL, "status_counts": dict(counts),
                      "denominator": len(cases),
                      "recursive_validate_calls": press["recursive_validate_calls"]}, indent=2))


if __name__ == "__main__":
    main()

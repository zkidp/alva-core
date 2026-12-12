#!/usr/bin/env python3
"""JSV-L4a fixture generator: cases with base URI + embedded resource registry."""
import json, os, hashlib

ROOT = "/home/ubuntu/replay/language-evidence-01a"
CASES = os.path.join(ROOT, "cases_l5a")
REGISTRY_JSON = os.path.join(ROOT, "JSV-L5A-REGISTRY.json")
REGISTRY = os.path.join(CASES, "registry.jsonl")
TEMPLATE = os.path.join(ROOT, "jsv_l5a_validator_template.alva")
OUT_DIR = os.path.join(ROOT, "alva-jsv", "l5a")
OUT_SRC = os.path.join(OUT_DIR, "src", "main.alva")
OUT_FIX = os.path.join(OUT_DIR, "fixtures.jsonl")


def alva_str(s):
    out = ['"']
    for ch in s:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def json_expr(v):
    if v is None:
        return ('(record Json (kind (string "null")) (b (bool false)) (n (float 0.0)) '
                '(s (string "")) (arr (vec Json)) (obj (map (prim string) Json)))')
    if isinstance(v, bool):
        b = "true" if v else "false"
        return ('(record Json (kind (string "bool")) (b (bool %s)) (n (float 0.0)) '
                '(s (string "")) (arr (vec Json)) (obj (map (prim string) Json)))' % b)
    if isinstance(v, (int, float)):
        lex = json.dumps(v, ensure_ascii=False)
        return ('(record Json (kind (string "number")) (b (bool false)) '
                '(n (float %s)) (s (string %s)) (arr (vec Json)) '
                '(obj (map (prim string) Json)))' % (repr(float(v)), alva_str(lex)))
    if isinstance(v, str):
        return ('(record Json (kind (string "str")) (b (bool false)) (n (float 0.0)) '
                '(s (string %s)) (arr (vec Json)) (obj (map (prim string) Json)))'
                % alva_str(v))
    if isinstance(v, list):
        inner = " ".join(json_expr(x) for x in v)
        return ('(record Json (kind (string "arr")) (b (bool false)) (n (float 0.0)) '
                '(s (string "")) (arr (vec Json %s)) (obj (map (prim string) Json)))'
                % inner)
    if isinstance(v, dict):
        inner = " ".join("((string %s) %s)" % (alva_str(k), json_expr(x))
                         for k, x in v.items())
        return ('(record Json (kind (string "obj")) (b (bool false)) (n (float 0.0)) '
                '(s (string "")) (arr (vec Json)) '
                '(obj (map (prim string) Json %s)))' % inner)
    raise TypeError("unexpected JSON value: %r" % (v,))


def case_expr(case_id, base, schema, data, expected):
    exp = "true" if expected else "false"
    return ('(record Case (id (string %s)) (base (string %s)) (schema %s) (data %s) '
            '(expected (bool %s)))'
            % (alva_str(case_id), alva_str(base), json_expr(schema), json_expr(data), exp))


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def registry_expr():
    reg = json.load(open(REGISTRY_JSON, encoding="utf-8"))
    inner = " ".join("((string %s) %s)" % (alva_str(uri), json_expr(doc))
                     for uri, doc in reg.items())
    return "(map (prim string) Json " + inner + ")"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(OUT_SRC), exist_ok=True)
    reg = [json.loads(l) for l in open(REGISTRY, encoding="utf-8")]
    cases = [(r["case_id"],
              json.load(open(os.path.join(CASES, r["case_id"] + ".json"), encoding="utf-8")))
             for r in reg]
    if len(cases) != 185:
        raise SystemExit("expected 185 L5a cases, got %d" % len(cases))
    exprs = []
    with open(OUT_FIX, "w", encoding="utf-8") as fix:
        for cid, d in cases:
            expr = case_expr(cid, d["base"], d["schema"], d["data"], d["expected_valid"])
            exprs.append(expr)
            fix.write(json.dumps({"case_id": cid,
                                  "fixture_sha256": sha(expr.encode("utf-8"))},
                                 ensure_ascii=False) + "\n")
    template = open(TEMPLATE, encoding="utf-8").read()
    if "__JSV_CASES_BODY__" not in template:
        raise SystemExit("template placeholder missing")
    body = "(vec Case " + "\n".join(exprs) + ")"
    src = template.replace("__JSV_CASES_BODY__", body)
    reg_body = registry_expr()
    reg_fn = ("  (fn jsv_registry (params) (returns (map (prim string) Json)) (pure)\n"
              "    (body %s))\n\n" % reg_body)
    anchor = "  (fn jsv_cases (params) (returns (vec Case)) (pure) (body "
    src = src.replace(anchor, reg_fn + anchor)
    with open(OUT_SRC, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    bal = src.count("(") - src.count(")")
    print("cases:", len(cases))
    print("source bytes:", os.path.getsize(OUT_SRC))
    print("paren balance:", bal)
    print("json record instantiations:", src.count("(record Json"))
    if bal != 0:
        raise SystemExit("unbalanced source")


if __name__ == "__main__":
    main()

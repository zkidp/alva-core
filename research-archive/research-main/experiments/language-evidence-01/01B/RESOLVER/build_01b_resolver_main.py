#!/usr/bin/env python3
"""Embed RESOLVER-CASES.json into the 01B resolver template -> main.alva."""
import json, os, hashlib

ROOT = "/home/ubuntu/replay/language-evidence-01b"
CASES = os.path.join(ROOT, "RESOLVER-CASES.json")
TEMPLATE = os.path.join(ROOT, "jsv_01b_resolver_template.alva")
OUT_DIR = os.path.join(ROOT, "alva-jsv", "resolver")
OUT_SRC = os.path.join(OUT_DIR, "src", "main.alva")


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


def case_expr(cid, inp, expected):
    return ("(record Case (id (string %s)) (input %s) (expected %s))"
            % (alva_str(cid), json_expr(inp), json_expr(expected)))


def main():
    os.makedirs(os.path.dirname(OUT_SRC), exist_ok=True)
    cases = json.load(open(CASES, encoding="utf-8"))
    if len(cases) != 11:
        raise SystemExit("expected 11 resolver cases, got %d" % len(cases))
    exprs = [case_expr(c["id"], c["input"], c["expected"]) for c in cases]
    template = open(TEMPLATE, encoding="utf-8").read()
    if "__JSV_CASES_BODY__" not in template:
        raise SystemExit("template placeholder missing")
    body = "(vec Case " + "\n".join(exprs) + ")"
    src = template.replace("__JSV_CASES_BODY__", body)
    bal = src.count("(") - src.count(")")
    print("cases:", len(cases))
    print("paren balance:", bal)
    if bal != 0:
        raise SystemExit("unbalanced source")
    with open(OUT_SRC, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    with open(os.path.join(OUT_DIR, "resolver_fixtures.jsonl"), "w",
              encoding="utf-8") as fix:
        for c, e in zip(cases, exprs):
            fix.write(json.dumps({"case_id": c["id"],
                                  "fixture_sha256": hashlib.sha256(e.encode("utf-8")).hexdigest().upper()},
                                 ensure_ascii=False) + "\n")
    print("wrote", OUT_SRC)


if __name__ == "__main__":
    main()

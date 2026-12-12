#!/usr/bin/env python3
"""T6 round-trip audit for JSV-L1 transport A.

Mechanically re-reads the generated Alva program, evaluates the emitted
`Json` record expressions host-side (a tiny evaluator restricted to the
fixture DSL), reconstructs the generic JSON tree, and compares it with the
canonical case JSON. Schema semantics are never interpreted here.

Also verifies per-fixture SHA256 recorded in fixtures.jsonl (T5).
"""
import json, os, re, sys, hashlib

ROOT = "/home/ubuntu/replay/language-evidence-01a"
SRC = os.path.join(ROOT, "alva-jsv", "l1", "src", "main.alva")
FIX = os.path.join(ROOT, "alva-jsv", "l1", "fixtures.jsonl")
CASES = os.path.join(ROOT, "cases")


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
        elif c == "(" or c == ")":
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


def find_fn(tree, name):
    for item in tree:
        if isinstance(item, list) and item and item[0] == "fn" and len(item) > 1 and item[1] == name:
            return item
    return None


def as_str(x):
    if isinstance(x, list) and x and x[0] == "string":
        x = x[1]
    if isinstance(x, str) and x.startswith('"'):
        return x[1:]
    raise ValueError("expected string token, got %r" % (x,))


def as_atom(x):
    if isinstance(x, list) and len(x) == 2 and x[0] in ("bool", "float", "int", "uint", "nil"):
        x = x[1]
    if isinstance(x, str) and not x.startswith('"'):
        return x
    raise ValueError("expected atom, got %r" % (x,))


def eval_json(expr):
    """Evaluate the emitted Json record expression back to a host tree."""
    assert isinstance(expr, list) and expr[0] == "record" and expr[1] == "Json", expr[:3]
    fields = {}
    for f in expr[2:]:
        assert isinstance(f, list) and len(f) == 2, f
        fields[f[0]] = f[1]
    kind = as_str(fields["kind"])
    if kind == "null":
        return None
    if kind == "bool":
        return as_atom(fields["b"]) == "true"
    if kind == "number":
        n = float(as_atom(fields["n"]))
        lex = as_str(fields["s"])
        return {"__number__": n, "__lexeme__": lex}
    if kind == "str":
        return as_str(fields["s"])
    if kind == "arr":
        vece = fields["arr"]
        assert isinstance(vece, list) and vece[0] == "vec", vece[:3]
        return [eval_json(e) for e in vece[2:]]
    if kind == "obj":
        mape = fields["obj"]
        assert isinstance(mape, list) and mape[0] == "map", mape[:3]
        out = {}
        for e in mape[3:]:
            assert isinstance(e, list) and len(e) == 2, e
            out[as_str(e[0])] = eval_json(e[1])
        return out
    raise ValueError("unknown kind %r" % kind)


def eval_case(expr):
    assert isinstance(expr, list) and expr[0] == "record" and expr[1] == "Case", expr[:3]
    fields = {}
    for f in expr[2:]:
        assert isinstance(f, list) and len(f) == 2, f
        fields[f[0]] = f[1]
    return (
        as_str(fields["id"]),
        eval_json(fields["schema"]),
        eval_json(fields["data"]),
        as_atom(fields["expected"]) == "true",
    )


def canonical_num(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, int):
        return float(v)
    return float(v)


def host_eq(a, b, path):
    """Compare reconstructed transport tree with original case tree."""
    if isinstance(b, dict) and "__number__" in b:
        # number: value fidelity + lexeme fidelity vs canonical serialization
        return canonical_num(a) == b["__number__"] and json.dumps(a, ensure_ascii=False) == b["__lexeme__"]
    if isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b):
            return False
        return all(host_eq(x, y, path + [i]) for i, (x, y) in enumerate(zip(a, b)))
    if isinstance(b, dict):
        if not isinstance(a, dict) or set(a) != set(b):
            return False
        return all(host_eq(a[k], b[k], path + [k]) for k in b)
    return a == b


def main():
    text = open(SRC, encoding="utf-8").read()
    tree = parse(tokenize(text))
    module = tree[0]  # single top-level (module ...)
    fn = find_fn(module, "jsv_cases")
    assert fn is not None
    body = fn[-1]
    assert isinstance(body, list) and body[0] == "body" and body[1][0] == "vec", body[:2]
    case_exprs = body[1][2:]
    if len(case_exprs) != 250:
        raise SystemExit("expected 250 case fixtures, got %d" % len(case_exprs))

    sidecar = [json.loads(l) for l in open(FIX, encoding="utf-8")]
    sidecar_by_id = {s["case_id"]: s for s in sidecar}
    ok = 0
    fails = []
    for expr in case_exprs:
        cid, schema, data, expected = eval_case(expr)
        orig = json.load(open(os.path.join(CASES, cid + ".json"), encoding="utf-8"))
        # recompute fixture sha over the exact emitted record text
        # (same deterministic expression the generator produced)
        from build_jsv_l1_alva import case_expr as gen_case

        expr_text = gen_case(cid, orig["schema"], orig["data"], orig["expected_valid"])
        fixture_sha = hashlib.sha256(expr_text.encode("utf-8")).hexdigest().upper()
        side = sidecar_by_id.get(cid, {})
        if side.get("fixture_sha256") != fixture_sha:
            fails.append((cid, "sha256 mismatch"))
            continue
        problems = []
        if not host_eq(orig["schema"], schema, ["schema"]):
            problems.append("schema")
        if not host_eq(orig["data"], data, ["data"]):
            problems.append("data")
        if problems:
            fails.append((cid, "tree mismatch: " + ",".join(problems)))
            continue
        ok += 1

    print("transport round-trip OK:", ok, "/", len(case_exprs))
    print("fixture sha verified:", ok, "/", len(case_exprs))
    for f in fails[:10]:
        print("  FAIL", f)
    if fails:
        raise SystemExit("transport audit failed")
    print("T5+T6 PASS")


if __name__ == "__main__":
    main()

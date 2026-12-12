#!/usr/bin/env bash
set -uo pipefail
export PATH=/home/ubuntu/.cargo/bin:$PATH
export ALVA_MAX_AST_NODES=5000000

A=/home/ubuntu/replay/bins/alva-v0.14.1-rfc0008
R=/home/ubuntu/replay/language-evidence-01a
L="$R/alva-jsv/l4b_opt"
mkdir -p "$L/src"
cat > "$L/alva.toml" <<'EOF'
[project]
name = "jsvl4bopt"

[modules]
"jsv.l4b" = "src/main.alva"
EOF

python3 - <<'PY'
import json, os
import sys
sys.path.insert(0, "/home/ubuntu/replay/language-evidence-01a")
from build_jsv_l4b_alva import json_expr, alva_str

doc = json.load(open("/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite/tests/draft2020-12/optional/dynamicRef.json"))
src = open("/home/ubuntu/replay/language-evidence-01a/jsv_l4b_validator_template.alva", encoding="utf-8").read()
head = src[: src.find("(fn run_case")]
body = []
for gi, g in enumerate(doc):
    for ti, t in enumerate(g["tests"]):
        cid = "optional_dynamicRef__g%02d__t%02d" % (gi, ti)
        exp = "true" if t["valid"] else "false"
        body.append("(record Case (id (string \"%s\")) (base (string \"http://localhost:1234/optional-dynamicRef.json\")) (schema %s) (data %s) (expected (bool %s)))"
                    % (cid, json_expr(g["schema"]), json_expr(t["data"]), exp))

reg_fn = """  (fn jsv_registry (params) (returns (map (prim string) Json)) (pure)
    (body %s))

""" % "(map (prim string) Json)"
anchor = "  (fn jsv_cases (params) (returns (vec Case)) (pure) (body "
main = """  (fn run_case (params (param c Case) (param reg (map (prim string) Json)))
    (returns (prim string)) (pure)
    (body
      (let ctx0 (record Ctx
        (base (field (ref c) "base"))
        (reg (ref reg))
        (res (map (prim string) Json))
        (anc (map (prim string) Json))
        (dyns (vec (prim string)))
        (dan (map (prim string) Json)))
        (let ctx1 (record-update Ctx (ref ctx0)
          (res (call set (field (ref ctx0) "res") (field (ref c) "base") (field (ref c) "schema"))))
          (let ctx2 (call enter (ref ctx1) (field (ref c) "schema"))
            (let ctx3 (call collect (ref ctx2) (field (ref c) "schema")
                        (field (ref ctx2) "base"))
              (let r (call validate (field (ref c) "schema") (field (ref c) "data") (ref ctx3))
                (if (call is-ok (ref r))
                  (call concat (string "CASE ")
                    (call concat (field (ref c) "id")
                      (call concat (string " ")
                        (call to-string (call unwrap (ref r))))))
                  (call concat (string "CASE ")
                    (call concat (field (ref c) "id")
                      (call concat (string " ERROR ")
                        (err-value (ref r)))))))))))))

"""
probe = head + reg_fn + main + "  (fn jsv_cases (params) (returns (vec Case)) (pure) (body " + "(vec Case " + " ".join(body) + ")))\n\n" + """
  (fn main (params) (returns (result (prim nil) (prim string))) (eff io)
    (body
      (block
        (call io.print (string "JSV-L4B-OPT-RUN v1"))
        (let reg (call jsv_registry)
          (fold i (range (int 0) (call len (call jsv_cases))) (acc acc (prim bool) (bool true))
            (block
              (call io.print (call run_case (get (call jsv_cases) (ref i)) (ref reg)))
              (ref acc))))
        (ok (nil)))))
"""
bal = probe.count("(") - probe.count(")")
orig_trail = len(probe) - len(probe.rstrip(")"))
new_trail = orig_trail + bal
probe = probe[: len(probe) - orig_trail] + ")" * new_trail
print("probe balance after fix:", probe.count("(") - probe.count(")"))
assert probe.count("(") == probe.count(")")
open("/home/ubuntu/replay/language-evidence-01a/alva-jsv/l4b_opt/src/main.alva", "w", encoding="utf-8", newline="\n").write(probe)
PY

cd "$L"
"$A" project check alva.toml 2>&1 | tail -3
"$A" project build alva.toml --out-dir out 2>&1 | tail -3
BIN=$(find out -type f -name 'jsvl4bopt' 2>/dev/null | head -1)
"$BIN" > JSV-L4B-OPT-RUN.log 2>&1
cat JSV-L4B-OPT-RUN.log

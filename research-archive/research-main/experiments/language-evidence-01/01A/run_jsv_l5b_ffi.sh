#!/usr/bin/env bash
set -uo pipefail
export PATH=/home/ubuntu/.cargo/bin:$PATH
export ALVA_MAX_AST_NODES=5000000

A=/home/ubuntu/replay/bins/alva-v0.14.1-rfc0008
R=/home/ubuntu/replay/language-evidence-01a
L="$R/alva-jsv/l5b_ffi"
mkdir -p "$L/src"
cat > "$L/alva.toml" <<'EOF'
[project]
name = "jsvl5bffi"

[modules]
"jsv.l5b" = "src/main.alva"
EOF

python3 - <<'PY'
import json, re, sys
sys.path.insert(0, "/home/ubuntu/replay/language-evidence-01a")
from build_jsv_l5a_alva import json_expr, alva_str

# build L5b cases from manifest
m = json.load(open("/home/ubuntu/replay/language-evidence-01a/JSV-L5B-MANIFEST.json"))
cases = []
for f in m["files"]:
    fpath = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite/tests/draft2020-12/" + f["file"]
    doc = json.load(open(fpath))
    for gi, g in enumerate(f["groups"]):
        if not g["included"]:
            continue
        if g.get("excluded_from_l5a_reason"):
            # group comes from unevaluatedProperties.json (appended by builder)
            src_doc = json.load(open("/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite/tests/draft2020-12/unevaluatedProperties.json"))
            gidx = next(i for i, x in enumerate(src_doc) if x.get("description") == g["description"])
            raw = src_doc[gidx]
            cid_prefix = "unevaluatedProperties"
        else:
            raw = doc[gi]
            cid_prefix = f["file"].replace(".json", "")
        for ti, t in enumerate(raw["tests"]):
            cid = "%s__g%02d__t%02d" % (cid_prefix, gi, ti)
            cases.append((cid, raw["schema"], t["data"], t["valid"]))
print("cases:", len(cases))

template = open("/home/ubuntu/replay/language-evidence-01a/jsv_l5a_validator_template.alva", encoding="utf-8").read()
template = template.replace("(cap io)", "(cap io unsafe-ffi)", 1)

# add regex extern + kw_pattern_properties before kw_dependent_schemas
externs = """
  (extern glue.regex_match
    (params (param pattern (prim string)) (param text (prim string)))
    (returns (prim bool))
    (pure)
    (unsafe)
    (rust "glue::regex_match({pattern}, {text})"))

"""
kw_pp = """
  (fn kw_pattern_properties (params (param s (map (prim string) Json))
                                     (param data Json) (param ctx Ctx))
    (returns VRes) (pure)
    (body
      (if (call contains (ref s) (string "patternProperties"))
        (if (== (call json_kind (ref data)) (string "obj"))
          (let pp (call json_obj (call unwrap (call lookup (ref s) (string "patternProperties"))))
            (let dobj (call json_obj (ref data))
              (let pks (call keys (ref pp))
                (let dks (call keys (ref dobj))
                  (fold i (range (int 0) (call len (ref dks))) (acc acc VRes (call vpass))
                    (let k (get (ref dks) (ref i))
                      (fold j (range (int 0) (call len (ref pks))) (acc acc2 VRes (ref acc))
                        (let pat (get (ref pks) (ref j))
                          (if (call glue.regex_match (ref pat) (ref k))
                            (let sub (call valid
                                       (call unwrap (call lookup (ref pp) (ref pat)))
                                       (call unwrap (call lookup (ref dobj) (ref k)))
                                       (call enter (ref ctx)
                                         (call unwrap (call lookup (ref pp) (ref pat)))))
                              (call vmk (and (call vok (ref acc2)) (call vok (ref sub)))
                                (if (call vok (ref sub))
                                  (call append (call vprops (ref acc2)) (ref k))
                                  (call vprops (ref acc2)))
                                (call union_i64 (call vitems (ref acc2)) (call vitems (ref sub)))))
                            (ref acc2))))))))))
          (call vpass))
        (call vpass))))
"""
anchor = "  (fn kw_dependent_schemas (params"
assert anchor in template
template = template.replace(anchor, externs + kw_pp + anchor, 1)

# wire kw_pattern_properties into validate chain (before unevaluated*)
# validate is one line from the rebuild; insert into the chain before dependentSchemas call
old_call = "(call kw_dependent_schemas (ref so) (ref data) (ref ctx))"
new_call = "(call vand (call kw_pattern_properties (ref so) (ref data) (ref ctx)) (call kw_dependent_schemas (ref so) (ref data) (ref ctx)))"
assert old_call in template
template = template.replace(old_call, new_call, 1)

# assemble: head (up to jsv_cases) + registry + cases + main
head = template[: template.find("  (fn jsv_cases ")]
reg_fn = """  (fn jsv_registry (params) (returns (map (prim string) Json)) (pure)
    (body %s))

""" % "(map (prim string) Json)"
body = []
for cid, schema, data, valid in cases:
    exp = "true" if valid else "false"
    body.append("(record Case (id (string \"%s\")) (base (string \"http://localhost:1234/l5b.json\")) (schema %s) (data %s) (expected (bool %s)))"
                % (cid, json_expr(schema), json_expr(data), exp))
tail = template[template.find("  (fn jsv_cases "):]
tail = tail.replace("__JSV_CASES_BODY__", "(vec Case " + " ".join(body) + ")")
probe = head + reg_fn + tail
bal = probe.count("(") - probe.count(")")
orig_trail = len(probe) - len(probe.rstrip(")"))
probe = probe[: len(probe) - orig_trail] + ")" * (orig_trail + bal)
print("probe balance:", probe.count("(") - probe.count(")"))
open("/home/ubuntu/replay/language-evidence-01a/alva-jsv/l5b_ffi/src/main.alva", "w", encoding="utf-8", newline="\n").write(probe)
PY

cd "$L"
"$A" project check alva.toml 2>&1 | tail -4
"$A" project build alva.toml --out-dir out 2>&1 | tail -3

# patch generated crate: add regex dep + glue regex_match fn
CRATE=$(find out -maxdepth 2 -name Cargo.toml | head -1)
python3 - "$CRATE" <<'PY'
import sys
p = sys.argv[1]
t = open(p, encoding="utf-8").read()
if "regex" not in t:
    t = t.replace("[dependencies]", "[dependencies]\nregex = \"1\"", 1)
open(p, "w", encoding="utf-8").write(t)
print("patched Cargo.toml")
PY
MAINRS=$(find out -name jsv_l5b.rs | head -1)
python3 - "$MAINRS" <<'PY'
import sys
p = sys.argv[1]
t = open(p, encoding="utf-8").read()
if "pub fn regex_match" not in t:
    glue = "    pub fn regex_match(pattern: String, text: String) -> bool {\n        regex::Regex::new(&pattern).map(|re| re.is_match(&text)).unwrap_or(false)\n    }\n"
    # insert after 'mod glue {'  (handle both 'mod glue {' and 'mod glue {')
    i = t.find("mod glue {")
    j = t.find("{", i)
    t = t[:j+1] + "\n" + glue + t[j+1:]
open(p, "w", encoding="utf-8").write(t)
print("patched glue")
PY

cd "$L/out/jsvl5bffi" 2>/dev/null || cd "$L/out"
find . -name Cargo.toml -maxdepth 3 | head -1 | xargs -I{} dirname {} | xargs -I{} sh -c 'cd {} && cargo build 2>&1 | tail -2'
BIN=$(find "$L/out" -type f -name 'jsvl5bffi' 2>/dev/null | head -1)
"$BIN" > JSV-L5B-FFI-RUN.log 2>&1
cat JSV-L5B-FFI-RUN.log

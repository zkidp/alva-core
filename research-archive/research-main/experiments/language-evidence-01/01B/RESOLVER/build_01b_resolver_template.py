"""Generate the 01B Resolver Alva template (single-shot, formatter-balanced).

Semantics implemented (documented in the 01B evidence report):
  - constraints: any | exact | >= | < | comma-separated intersection
  - walk collects the constraint intersection per package; key iteration is
    explicitly sorted everywhere so the graph traversal is deterministic
  - selected version = highest satisfying (numeric dotted compare)
  - dependency closure = union of dependencies declared by EVERY satisfying
    version of a package (SPEC step 1: "collect every package constraint
    reachable transitively" read as a registry-graph property; this is what
    makes R01's expected plan include c although a resolves to 1.1)
  - failures: missing / conflict(package, contributing constraints) /
    cycle(shortest chain from root)
  - plan: topological (dependencies before dependents), ties lexicographic,
    root excluded
"""

OUT = r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\research\language-evidence-01\01B\RESOLVER\jsv_01b_resolver_template.alva"


def ife(c, t, e):
    return "(if %s %s %s)" % (c, t, e)


def let(n, v, b):
    return "(let %s %s %s)" % (n, v, b)


def call(n, *a):
    return "(call %s %s)" % (n, " ".join(a))


def binop(op, a, b):
    return "(%s %s %s)" % (op, a, b)


def ok(x):
    return "(ok %s)" % x


def err(x):
    return "(err %s)" % x


def rec_update(ty, base, *fields):
    return "(record-update %s %s %s)" % (ty, base, " ".join(fields))


def st(s):
    return '(string "%s")' % s


def int_(i):
    return "(int %s)" % i


# ---------------------------------------------------------------------------
# Json helpers
# ---------------------------------------------------------------------------

def fn_json_kind():
    return ("  (fn json_kind (params (param j Json)) (returns (prim string)) (pure)\n"
            "    (body (field (ref j) \"kind\")))\n")


def fn_json_str():
    return ("  (fn json_str (params (param j Json)) (returns (prim string)) (pure)\n"
            "    (body (field (ref j) \"s\")))\n")


def fn_json_arr():
    return ("  (fn json_arr (params (param j Json)) (returns (vec Json)) (pure)\n"
            "    (body (field (ref j) \"arr\")))\n")


def fn_json_obj():
    return ("  (fn json_obj (params (param j Json)) (returns (map (prim string) Json)) (pure)\n"
            "    (body (field (ref j) \"obj\")))\n")


def fn_json_eq():
    arr_ok = let("la", call("len", '(field (ref a) "arr")'),
                 ife(binop("==", "(ref la)", call("len", '(field (ref b) "arr")')),
                     "(fold i (range (int 0) (ref la)) (acc acc (prim bool) (bool true)) "
                     "(and (ref acc) (call json_eq (get (field (ref a) \"arr\") (ref i)) "
                     "(get (field (ref b) \"arr\") (ref i)))))",
                     "(bool false)"))
    obj_ok = let("ka", call("keys", '(field (ref a) "obj")'),
                 ife(binop("==", call("len", "(ref ka)"),
                           call("len", call("keys", '(field (ref b) "obj")'))),
                     "(all k (ref ka) (and (call contains (field (ref b) \"obj\") (ref k)) "
                     "(call json_eq (call unwrap (call lookup (field (ref a) \"obj\") (ref k))) "
                     "(call unwrap (call lookup (field (ref b) \"obj\") (ref k))))))",
                     "(bool false)"))
    body = ife(binop("==", call("json_kind", "(ref a)"), call("json_kind", "(ref b)")),
               ife(binop("==", call("json_kind", "(ref a)"), '(string "null")'), "(bool true)",
                   ife(binop("==", call("json_kind", "(ref a)"), '(string "bool")'),
                       binop("==", '(field (ref a) "b")', '(field (ref b) "b")'),
                       ife(binop("==", call("json_kind", "(ref a)"), '(string "number")'),
                           binop("==", '(field (ref a) "n")', '(field (ref b) "n")'),
                           ife(binop("==", call("json_kind", "(ref a)"), '(string "str")'),
                               binop("==", '(field (ref a) "s")', '(field (ref b) "s")'),
                               ife(binop("==", call("json_kind", "(ref a)"), '(string "arr")'),
                                   arr_ok, obj_ok))))),
               "(bool false)")
    return ("  (fn json_eq (params (param a Json) (param b Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# version / constraint helpers
# ---------------------------------------------------------------------------

def fn_comp():
    body = let("pi", "(parse-int (get (ref parts) (ref i)))",
               ife(call("is-ok", "(ref pi)"), call("unwrap", "(ref pi)"), "(int 0)"))
    return ("  (fn comp (params (param parts (vec (prim string))) (param i (prim i64)))\n"
            "    (returns (prim i64)) (pure)\n    (body\n      %s))\n" % body)


def fn_ver_cmp():
    fold_body = ife(binop("!=", "(ref r)", "(int 0)"), "(ref r)",
                    let("ca", ife(binop("<", "(ref i)", "(ref na)"),
                                  call("comp", "(ref pa)", "(ref i)"), "(int 0)"),
                        let("cb", ife(binop("<", "(ref i)", "(ref nb)"),
                                      call("comp", "(ref pb)", "(ref i)"), "(int 0)"),
                            ife(binop(">", "(ref ca)", "(ref cb)"), "(int 1)",
                                ife(binop("<", "(ref ca)", "(ref cb)"), "(int -1)", "(int 0)")))))
    fold = "(fold i (range (int 0) (ref n)) (acc r (prim i64) (int 0)) %s)" % fold_body
    body = let("pa", call("split", "(ref a)", '(string ".")'),
              let("pb", call("split", "(ref b)", '(string ".")'),
                  let("na", call("len", "(ref pa)"),
                      let("nb", call("len", "(ref pb)"),
                          let("n", ife(binop(">", "(ref na)", "(ref nb)"), "(ref na)", "(ref nb)"),
                              fold)))))
    return ("  (fn ver_cmp (params (param a (prim string)) (param b (prim string)))\n"
            "    (returns (prim i64)) (pure)\n    (body\n      %s))\n" % body)


def fn_starts():
    return ("  (fn starts (params (param s (prim string)) (param p (prim string)))\n"
            "    (returns (prim bool)) (pure)\n"
            "    (body (!= (call strip-prefix (ref s) (ref p)) (ref s))))\n")


def fn_cons1_ok():
    body = ife(binop("==", "(ref cons)", '(string "any")'), "(bool true)",
               ife(call("starts", "(ref cons)", '(string ">=")'),
                   binop(">=", call("ver_cmp", "(ref ver)",
                                    call("strip-prefix", "(ref cons)", '(string ">=")')), "(int 0)"),
                   ife(call("starts", "(ref cons)", '(string "<")'),
                       binop("<", call("ver_cmp", "(ref ver)",
                                       call("strip-prefix", "(ref cons)", '(string "<")')), "(int 0)"),
                       binop("==", call("ver_cmp", "(ref ver)", "(ref cons)"), "(int 0)"))))
    return ("  (fn cons1_ok (params (param cons (prim string)) (param ver (prim string)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_cons_ok():
    body = let("parts", call("split", "(ref cons)", '(string ",")'),
               "(all c (ref parts) (call cons1_ok (ref c) (ref ver)))")
    return ("  (fn cons_ok (params (param cons (prim string)) (param ver (prim string)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_cons_all():
    return ("  (fn cons_all (params (param conses (vec (prim string))) (param ver (prim string)))\n"
            "    (returns (prim bool)) (pure)\n"
            "    (body (all c (ref conses) (call cons_ok (ref c) (ref ver)))))\n")


# ---------------------------------------------------------------------------
# version selection
# ---------------------------------------------------------------------------

def fn_sel_rec():
    body = ife(binop(">=", "(ref i)", "(ref n)"),
               '(err (string "no satisfying version"))',
               let("v", call("json_str", call("unwrap", call("lookup",
                       call("json_obj", "(get (ref versions) (ref i))"), '(string "version")'))),
                   ife(call("cons_all", "(ref conses)", "(ref v)"),
                       let("rest", call("sel_rec", "(ref versions)", "(ref conses)", "(ref n)",
                                        binop("+", "(ref i)", "(int 1)")),
                           ife(call("is-ok", "(ref rest)"),
                               let("ri", call("unwrap", "(ref rest)"),
                                   let("rv", call("json_str", call("unwrap", call("lookup",
                                           call("json_obj", "(get (ref versions) (ref ri))"), '(string "version")'))),
                                       ife(binop(">", call("ver_cmp", "(ref v)", "(ref rv)"), "(int 0)"),
                                           ok("(ref i)"), ok("(ref ri)")))),
                               ok("(ref i)"))),
                       call("sel_rec", "(ref versions)", "(ref conses)", "(ref n)",
                            binop("+", "(ref i)", "(int 1)")))))
    return ("  (fn sel_rec (params (param versions (vec Json)) (param conses (vec (prim string)))\n"
            "    (param n (prim i64)) (param i (prim i64)))\n"
            "    (returns (result (prim i64) (prim string))) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_select_ver():
    return ("  (fn select_ver (params (param versions (vec Json)) (param conses (vec (prim string)))\n"
            "    (param n (prim i64)) (param i (prim i64)))\n"
            "    (returns (result (prim i64) (prim string))) (pure)\n"
            "    (body (call sel_rec (ref versions) (ref conses) (ref n) (ref i))))\n")


# ---------------------------------------------------------------------------
# ResolveResult constructors (DOMAIN_ADT probe: status + parallel variant slots)
# ---------------------------------------------------------------------------

def fn_r_resolved():
    return ("  (fn r_resolved (params (param plan (vec (prim string)))) (returns ResolveResult) (pure)\n"
            "    (body (record ResolveResult (status (string \"resolved\")) (plan (ref plan))\n"
            "            (package (string \"\")) (constraints (vec (prim string)))\n"
            "            (packages (vec (prim string))) (message (string \"\")))))\n")


def fn_r_conflict():
    return ("  (fn r_conflict (params (param package (prim string))\n"
            "                          (param constraints (vec (prim string)))) (returns ResolveResult) (pure)\n"
            "    (body (record ResolveResult (status (string \"conflict\")) (plan (vec (prim string)))\n"
            "            (package (ref package)) (constraints (ref constraints))\n"
            "            (packages (vec (prim string))) (message (string \"\")))))\n")


def fn_r_missing():
    return ("  (fn r_missing (params (param package (prim string))) (returns ResolveResult) (pure)\n"
            "    (body (record ResolveResult (status (string \"missing\")) (plan (vec (prim string)))\n"
            "            (package (ref package)) (constraints (vec (prim string)))\n"
            "            (packages (vec (prim string))) (message (string \"\")))))\n")


def fn_r_cycle():
    return ("  (fn r_cycle (params (param packages (vec (prim string)))) (returns ResolveResult) (pure)\n"
            "    (body (record ResolveResult (status (string \"cycle\")) (plan (vec (prim string)))\n"
            "            (package (string \"\")) (constraints (vec (prim string)))\n"
            "            (packages (ref packages)) (message (string \"\")))))\n")


def fn_r_error():
    return ("  (fn r_error (params (param message (prim string))) (returns ResolveResult) (pure)\n"
            "    (body (record ResolveResult (status (string \"error\")) (plan (vec (prim string)))\n"
            "            (package (string \"\")) (constraints (vec (prim string)))\n"
            "            (packages (vec (prim string))) (message (ref message)))))\n")


# ---------------------------------------------------------------------------
# walk state
# ---------------------------------------------------------------------------

def fn_merge_cons():
    body = ife(call("contains", '(field (ref st) "cmap")', "(ref name)"),
               rec_update("WState", "(ref st)",
                          "(cmap (call set (field (ref st) \"cmap\") (ref name) "
                          "(call append (call unwrap (call lookup (field (ref st) \"cmap\") (ref name))) (ref cons))))"),
               rec_update("WState", "(ref st)",
                          "(cmap (call set (field (ref st) \"cmap\") (ref name) "
                          "(vec (prim string) (ref cons))))"))
    return ("  (fn merge_cons (params (param st WState) (param name (prim string))\n"
            "                             (param cons (prim string))) (returns WState) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_chain_suffix():
    body = let("n", call("len", "(ref chain)"),
               "(fold i (range (int 0) (ref n)) (acc r (vec (prim string)) (vec (prim string))) "
               "(let c (get (ref chain) (ref i)) "
               "(if (== (ref c) (ref name)) (call append (ref r) (ref c)) "
               "(if (== (call len (ref r)) (int 0)) (ref r) (call append (ref r) (ref c))))))")
    return ("  (fn chain_suffix (params (param chain (vec (prim string))) (param name (prim string)))\n"
            "    (returns (vec (prim string))) (pure)\n    (body\n      %s))\n" % body)


def fn_merge_deps():
    body = let("ks", call("sort", call("keys", "(ref deps)")),
               "(fold i (range (int 0) (call len (ref ks))) (acc m (map (prim string) Json) (ref acc)) "
               "(call set (ref m) (get (ref ks) (ref i)) "
               "(call unwrap (call lookup (ref deps) (get (ref ks) (ref i))))))")
    return ("  (fn merge_deps (params (param acc (map (prim string) Json)) "
            "(param deps (map (prim string) Json)))\n"
            "    (returns (map (prim string) Json)) (pure)\n    (body\n      %s))\n" % body)


def fn_union_deps():
    rec = let("entry", call("json_obj", "(get (ref versions) (ref i))"),
              let("v", call("json_str", call("unwrap", call("lookup", "(ref entry)", '(string "version")'))),
                  ife(call("cons_all", "(ref conses)", "(ref v)"),
                      let("acc2", ife(call("contains", "(ref entry)", '(string "dependencies")'),
                                      call("merge_deps", "(ref acc)",
                                           call("json_obj", call("unwrap", call("lookup",
                                               "(ref entry)", '(string "dependencies")')))),
                                      "(ref acc)"),
                          call("union_deps", "(ref versions)", "(ref conses)", "(ref n)",
                               binop("+", "(ref i)", "(int 1)"), "(ref acc2)")),
                      call("union_deps", "(ref versions)", "(ref conses)", "(ref n)",
                           binop("+", "(ref i)", "(int 1)"), "(ref acc)"))))
    body = ife(binop(">=", "(ref i)", "(ref n)"), "(ref acc)", rec)
    return ("  (fn union_deps (params (param versions (vec Json)) (param conses (vec (prim string)))\n"
            "    (param n (prim i64)) (param i (prim i64)) (param acc (map (prim string) Json)))\n"
            "    (returns (map (prim string) Json)) (pure)\n    (body\n      %s))\n" % body)


def fn_walk_deps():
    body = let("ks", call("sort", call("keys", "(ref deps)")),
               "(fold i (range (int 0) (call len (ref ks))) (acc a (result WState ResolveResult) (ref st)) "
               "(if (call is-ok (ref a)) "
               "(let k (get (ref ks) (ref i)) "
               "(let stx (call unwrap (ref a)) "
               "(call walk (ref k) (call json_str (call unwrap (call lookup (ref deps) (ref k)))) "
               "(ref reg) (ref chain) (ref stx)))) "
               "(ref a)))")
    return ("  (fn walk_deps (params (param reg Json) (param deps (map (prim string) Json))\n"
            "                         (param chain (vec (prim string)))\n"
            "                         (param st (result WState ResolveResult)))\n"
            "    (returns (result WState ResolveResult)) (pure)\n    (body\n      %s))\n" % body)


def fn_walk():
    cyc = err(call("r_cycle", call("chain_suffix", "(ref chain)", "(ref name)")))
    missing = err(call("r_missing", "(ref name)"))
    sel_ok = let("idx", call("unwrap", "(ref sel)"),
                 let("ver", call("json_str", call("unwrap", call("lookup",
                         call("json_obj", "(get (ref vers) (ref idx))"), '(string "version")'))),
                     let("deps", call("union_deps", "(ref vers)", "(ref conses)",
                                      call("len", "(ref vers)"), "(int 0)", "(map (prim string) Json)"),
                         let("st3", rec_update("WState", "(ref st2)",
                                               "(selected (call set (field (ref st2) \"selected\") "
                                               "(ref name) (ref ver)))"),
                             ife("(ref was)",
                                 ok("(ref st3)"),
                                 let("st4", rec_update("WState", "(ref st3)",
                                                       "(depmap (call set (field (ref st3) \"depmap\") "
                                                       "(ref name) (call jobj (ref deps))))"),
                                     call("walk_deps", "(ref reg)", "(ref deps)",
                                          call("append", "(ref chain)", "(ref name)"),
                                          ok("(ref st4)"))))))))
    walk_body = ife("(contains (ref chain) (ref name))", cyc,
                    ife(call("contains", call("json_obj", "(ref reg)"), "(ref name)"),
                        let("st1", call("merge_cons", "(ref st)", "(ref name)", "(ref cons)"),
                            let("was", "(contains (field (ref st1) \"order\") (ref name))",
                                let("st2", ife("(ref was)", "(ref st1)",
                                               rec_update("WState", "(ref st1)",
                                                          "(order (call append (field (ref st1) \"order\") "
                                                          "(ref name)))")),
                                    let("vers", call("json_arr", call("unwrap", call("lookup",
                                            call("json_obj", "(ref reg)"), "(ref name)"))),
                                        let("conses", call("unwrap", call("lookup",
                                                '(field (ref st2) "cmap")', "(ref name)")),
                                            let("sel", call("select_ver", "(ref vers)", "(ref conses)",
                                                    call("len", "(ref vers)"), "(int 0)"),
                                                ife(call("is-ok", "(ref sel)"), sel_ok,
                                                    err(call("r_conflict", "(ref name)", "(ref conses)"))))))))),
                        missing))
    return ("  (fn walk (params (param name (prim string)) (param cons (prim string))\n"
            "                    (param reg Json) (param chain (vec (prim string)))\n"
            "                    (param st WState))\n"
            "    (returns (result WState ResolveResult)) (pure)\n"
            "    (body\n      %s))\n" % walk_body)


def fn_fin_sel():
    inner = let("name", "(get (ref ord) (ref i))",
                let("vers", call("json_arr", call("unwrap", call("lookup", "(ref reg)", "(ref name)"))),
                    let("conses", call("unwrap", call("lookup", '(field (ref st) "cmap")', "(ref name)")),
                        let("sel", call("select_ver", "(ref vers)", "(ref conses)",
                                        call("len", "(ref vers)"), "(int 0)"),
                            ife(call("is-ok", "(ref sel)"), ok("(nil)"),
                                err(call("r_conflict", "(ref name)", "(ref conses)")))))))
    body = let("ord", '(field (ref st) "order")',
               "(fold i (range (int 0) (call len (ref ord))) "
               "(acc r (result (prim nil) ResolveResult) (ok (nil))) "
               "(if (call is-ok (ref r)) %s (ref r)))" % inner)
    return ("  (fn fin_sel (params (param reg (map (prim string) Json)) (param st WState))\n"
            "    (returns (result (prim nil) ResolveResult)) (pure)\n    (body\n      %s))\n" % body)


def fn_emit_plan():
    deps = call("json_obj", call("unwrap", call("lookup", '(field (ref st) "depmap")', "(ref name)")))
    body = ife(call("contains", "(ref visited)", "(ref name)"),
               "(vec (prim string))",
               let("entry", deps,
                   let("dks", call("sort", call("keys", "(ref entry)")),
                       let("visited2", call("set", "(ref visited)", "(ref name)",
                                            "(record Json (kind (string \"bool\")) (b (bool true)) "
                                            "(n (float 0.0)) (s (string \"\")) (arr (vec Json)) "
                                            "(obj (map (prim string) Json)))"),
                           let("pre", "(fold i (range (int 0) (call len (ref dks))) "
                                      "(acc p (vec (prim string)) (vec (prim string))) "
                                      "(call union_plan (ref p) (call emit_plan (get (ref dks) (ref i)) "
                                      "(ref st) (ref visited2))))",
                               call("append", "(ref pre)",
                                    call("concat", "(ref name)",
                                         call("concat", '(string "@")',
                                              call("unwrap", call("lookup",
                                                  '(field (ref st) "selected")', "(ref name)"))))))))))
    return ("  (fn emit_plan (params (param name (prim string)) (param st WState)\n"
            "                         (param visited (map (prim string) Json)))\n"
            "    (returns (vec (prim string))) (pure)\n    (body\n      %s))\n" % body)


def fn_union_plan():
    return ("  (fn union_plan (params (param a (vec (prim string))) (param b (vec (prim string))))\n"
            "    (returns (vec (prim string))) (pure)\n"
            "    (body (fold i (range (int 0) (call len (ref b))) (acc u (vec (prim string)) (ref a))\n"
            "      (call append (ref u) (get (ref b) (ref i))))))\n")


def fn_resolve():
    emit = ife(binop("==", call("len", "(ref ord)"), "(int 0)"),
               "(vec (prim string))",
               call("emit_all", "(ref ord)", "(ref stf)", "(int 0)", "(map (prim string) Json)"))
    resolved = let("ord", '(field (ref stf) "order")',
                   let("plan", emit, call("r_resolved", "(ref plan)")))
    body = let("root", call("json_obj", call("unwrap", call("lookup",
                    call("json_obj", "(ref input)"), '(string "root")'))),
              let("reg", call("json_obj", call("unwrap", call("lookup",
                    call("json_obj", "(ref input)"), '(string "registry")'))),
                  let("deps", call("json_obj", call("unwrap", call("lookup",
                          "(ref root)", '(string "dependencies")'))),
                      let("st0", "(record WState (cmap (map (prim string) (vec (prim string)))) "
                              "(order (vec (prim string))) "
                              "(selected (map (prim string) (prim string))) "
                              "(depmap (map (prim string) Json)))",
                          let("dks", call("sort", call("keys", "(ref deps)")),
                              let("wr", "(fold i (range (int 0) (call len (ref dks))) "
                                      "(acc a (result WState ResolveResult) (ok (ref st0))) "
                                      "(if (call is-ok (ref a)) "
                                      "(let k (get (ref dks) (ref i)) "
                                      "(let stx (call unwrap (ref a)) "
                                      "(call walk (ref k) "
                                      "(call json_str (call unwrap (call lookup (ref deps) (ref k)))) "
                                      "(call jobj (ref reg)) (vec (prim string)) (ref stx)))) "
                                      "(ref a)))",
                                  ife(call("is-ok", "(ref wr)"),
                                      let("stf", call("unwrap", "(ref wr)"),
                                          let("fr", call("fin_sel", "(ref reg)", "(ref stf)"),
                                              ife(call("is-ok", "(ref fr)"), resolved,
                                                  "(err-value (ref fr))"))),
                                      "(err-value (ref wr))")))))))
    return ("  (fn resolve (params (param input Json)) (returns ResolveResult) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# plan emission + JSON output
# ---------------------------------------------------------------------------

def fn_mark_visited():
    return ("  (fn mark_visited (params (param visited (map (prim string) Json))\n"
            "                             (param plan (vec (prim string))))\n"
            "    (returns (map (prim string) Json)) (pure)\n"
            "    (body\n"
            "      (fold i (range (int 0) (call len (ref plan)))\n"
            "        (acc v (map (prim string) Json) (ref visited))\n"
            "        (let e (get (ref plan) (ref i))\n"
            "          (let r (call split (ref e) (string \"@\"))\n"
            "            (call set (ref v) (call get (ref r) (int 0))\n"
            "              (record Json (kind (string \"bool\")) (b (bool true)) (n (float 0.0))\n"
            "                (s (string \"\")) (arr (vec Json)) (obj (map (prim string) Json)))))))))\n")


def fn_emit_all():
    return ("  (fn emit_all (params (param ord (vec (prim string))) (param st WState)\n"
            "                        (param i (prim i64)) (param visited (map (prim string) Json)))\n"
            "    (returns (vec (prim string))) (pure)\n"
            "    (body\n"
            "      (if (>= (ref i) (call len (ref ord)))\n"
            "        (vec (prim string))\n"
            "        (let sub (call emit_plan (get (ref ord) (ref i)) (ref st) (ref visited))\n"
            "          (let v2 (call mark_visited (ref visited) (ref sub))\n"
            "            (call union_plan (ref sub)\n"
            "              (call emit_all (ref ord) (ref st) (+ (ref i) (int 1)) (ref v2))))))))\n")


def fn_jstr():
    return ("  (fn jstr (params (param s (prim string))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"str\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (ref s)) (arr (vec Json)) (obj (map (prim string) Json)))))\n")


def fn_jarr():
    return ("  (fn jarr (params (param a (vec Json))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"arr\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (ref a)) (obj (map (prim string) Json)))))\n")


def fn_jobj():
    return ("  (fn jobj (params (param m (map (prim string) Json))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"obj\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (vec Json)) (obj (ref m)))))\n")


def fn_plan_json():
    return ("  (fn plan_json (params (param plan (vec (prim string))))\n"
            "    (returns (vec Json)) (pure)\n"
            "    (body\n"
            "      (fold i (range (int 0) (call len (ref plan)))\n"
            "        (acc a (vec Json) (vec Json))\n"
            "        (let e (get (ref plan) (ref i))\n"
            "          (let r (call split (ref e) (string \"@\"))\n"
            "            (call append (ref a)\n"
            "              (call jobj (map (prim string) Json\n"
            "                ((string \"name\") (call jstr (call get (ref r) (int 0))))\n"
            "                ((string \"version\") (call jstr (call get (ref r) (int 1))))))))))))\n")


def fn_strs_json():
    return ("  (fn strs_json (params (param xs (vec (prim string)))) (returns (vec Json)) (pure)\n"
            "    (body\n"
            "      (fold i (range (int 0) (call len (ref xs))) (acc a (vec Json) (vec Json))\n"
            "        (call append (ref a) (call jstr (get (ref xs) (ref i)))))))\n")


def fn_result_to_json():
    return ("  (fn result_to_json (params (param r ResolveResult)) (returns Json) (pure)\n"
            "    (body\n"
            "      (if (== (field (ref r) \"status\") (string \"resolved\"))\n"
            "        (call jobj (map (prim string) Json\n"
            "          ((string \"status\") (call jstr (string \"resolved\")))\n"
            "          ((string \"plan\") (call jarr (call plan_json (field (ref r) \"plan\"))))))\n"
            "        (if (== (field (ref r) \"status\") (string \"conflict\"))\n"
            "          (call jobj (map (prim string) Json\n"
            "            ((string \"status\") (call jstr (string \"conflict\")))\n"
            "            ((string \"package\") (call jstr (field (ref r) \"package\")))\n"
            "            ((string \"constraints\") (call jarr (call strs_json\n"
            "              (field (ref r) \"constraints\"))))))\n"
            "          (if (== (field (ref r) \"status\") (string \"missing\"))\n"
            "            (call jobj (map (prim string) Json\n"
            "              ((string \"status\") (call jstr (string \"missing\")))\n"
            "              ((string \"package\") (call jstr (field (ref r) \"package\")))))\n"
            "            (if (== (field (ref r) \"status\") (string \"cycle\"))\n"
            "              (call jobj (map (prim string) Json\n"
            "                ((string \"status\") (call jstr (string \"cycle\")))\n"
            "                ((string \"packages\") (call jarr (call strs_json\n"
            "                  (field (ref r) \"packages\"))))))\n"
            "              (call jobj (map (prim string) Json\n"
            "                ((string \"status\") (call jstr (string \"error\")))\n"
            "                ((string \"message\") (call jstr (field (ref r) \"message\")))))))))))\n")


def fn_run_case():
    body = let("r", call("resolve", '(field (ref c) "input")'),
               let("out", call("result_to_json", "(ref r)"),
                   call("concat", '(string "CASE ")',
                        call("concat", '(field (ref c) "id")',
                             call("concat", '(string " ")',
                                  call("to-string", call("json_eq", "(ref out)",
                                      '(field (ref c) "expected")')))))))
    return ("  (fn run_case (params (param c Case)) (returns (prim string)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_main():
    body = ("(block (call io.print (string \"01B-RESOLVER-RUN v1\")) "
            "(fold i (range (int 0) (call len (call jsv_cases))) (acc acc (prim bool) (bool true)) "
            "(block (call io.print (call run_case (get (call jsv_cases) (ref i)))) (ref acc))) "
            "(ok (nil)))")
    return ("  (fn main (params) (returns (result (prim nil) (prim string))) (eff io)\n"
            "    (body\n      %s))\n" % body)


HEADER = """(module
  (name "jsv.resolver")
  (version "0.1.0")
  (cap io)
  (export main)

  (type Json
    (record
      (field kind (prim string))
      (field b (prim bool))
      (field n (prim f64))
      (field s (prim string))
      (field arr (vec Json))
      (field obj (map (prim string) Json))))

  (type Case
    (record
      (field id (prim string))
      (field input Json)
      (field expected Json)))

  ;; DOMAIN_ADT probe: status + parallel variant fields (payload-enum candidate)
  (type ResolveResult
    (record
      (field status (prim string))
      (field plan (vec (prim string)))
      (field package (prim string))
      (field constraints (vec (prim string)))
      (field packages (vec (prim string)))
      (field message (prim string))))

  (type WState
    (record
      (field cmap (map (prim string) (vec (prim string))))
      (field order (vec (prim string)))
      (field selected (map (prim string) (prim string)))
      (field depmap (map (prim string) Json))))
"""


def build():
    fns = [
        fn_json_kind(), fn_json_str(), fn_json_arr(), fn_json_obj(), fn_json_eq(),
        fn_comp(), fn_ver_cmp(), fn_starts(),
        fn_cons1_ok(), fn_cons_ok(), fn_cons_all(),
        fn_sel_rec(), fn_select_ver(),
        fn_r_resolved(), fn_r_conflict(), fn_r_missing(), fn_r_cycle(), fn_r_error(),
        fn_merge_cons(), fn_chain_suffix(),
        fn_merge_deps(), fn_union_deps(), fn_walk_deps(), fn_walk(), fn_fin_sel(),
        fn_emit_plan(), fn_union_plan(), fn_resolve(),
        fn_mark_visited(), fn_emit_all(),
        fn_jstr(), fn_jarr(), fn_jobj(), fn_plan_json(), fn_strs_json(),
        fn_result_to_json(), fn_run_case(),
        "  (fn jsv_cases (params) (returns (vec Case)) (pure) (body __JSV_CASES_BODY__))\n",
        fn_main(),
    ]
    for f in fns:
        bal = f.count("(") - f.count(")")
        if bal != 0:
            raise SystemExit("unbalanced fn: %r (balance %+d)" % (f[:60], bal))
    body = HEADER + "\n".join(fns) + ")\n"
    full_bal = body.count("(") - body.count(")")
    print("fn count:", len(fns))
    print("full balance:", full_bal)
    if full_bal != 0:
        raise SystemExit("unbalanced module")
    open(OUT, "w", encoding="utf-8", newline="\n").write(body)
    print("wrote", OUT)


if __name__ == "__main__":
    build()

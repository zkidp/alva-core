"""Generate the 01B Policy Alva template (single-shot, formatter-balanced).

Semantics (per SPEC.md):
  - conditions: eq/ne (scalar, no coercion), gt/gte/lt/lte (numeric only),
    in/not_in (list membership); missing subject field -> false
  - matched rules sorted by priority desc, then rule id asc (deterministic,
    independent of input rule order) via explicit comparator + insertion sort
  - deny always decisive; else allow; else default; flags = flag:* labels
    in evaluation order; default_applied = no allow/deny matched

DOMAIN_ADT probe (negative control): PolicyResult is a plain aggregate record
(decision + matched + flags + default_applied), no variant-shaped payload.
"""

OUT = r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\research\language-evidence-01\01B\POLICY\jsv_01b_policy_template.alva"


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
# condition evaluation
# ---------------------------------------------------------------------------

def fn_scalar_eq():
    body = ife(binop("==", call("json_kind", "(ref a)"), call("json_kind", "(ref b)")),
               ife(binop("==", call("json_kind", "(ref a)"), '(string "number")'),
                   binop("==", '(field (ref a) "n")', '(field (ref b) "n")'),
                   ife(binop("==", call("json_kind", "(ref a)"), '(string "str")'),
                       binop("==", '(field (ref a) "s")', '(field (ref b) "s")'),
                       "(bool false)")),
               "(bool false)")
    return ("  (fn scalar_eq (params (param a Json) (param b Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


def num_op(name, op):
    body = ife(binop("and",
                     binop("==", call("json_kind", "(ref a)"), '(string "number")'),
                     binop("==", call("json_kind", "(ref b)"), '(string "number")')),
               binop(op, '(field (ref a) "n")', '(field (ref b) "n")'),
               "(bool false)")
    return ("  (fn %s (params (param a Json) (param b Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % (name, body))


def fn_in_list():
    body = let("ws", call("json_arr", "(ref w)"),
               "(fold i (range (int 0) (call len (ref ws))) (acc r (prim bool) (bool false)) "
               "(or (ref r) (call scalar_eq (ref v) (get (ref ws) (ref i)))))")
    return ("  (fn in_list (params (param v Json) (param w Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_not_in_list():
    body = let("ws", call("json_arr", "(ref w)"),
               "(fold i (range (int 0) (call len (ref ws))) (acc r (prim bool) (bool true)) "
               "(and (ref r) (== (call scalar_eq (ref v) (get (ref ws) (ref i))) (bool false))))")
    return ("  (fn not_in_list (params (param v Json) (param w Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_eval_op():
    body = ife(binop("==", "(ref op)", '(string "eq")'), call("scalar_eq", "(ref v)", "(ref w)"),
               ife(binop("==", "(ref op)", '(string "ne")'),
                   binop("==", call("scalar_eq", "(ref v)", "(ref w)"), "(bool false)"),
                   ife(binop("==", "(ref op)", '(string "gt")'), call("num_gt", "(ref v)", "(ref w)"),
                       ife(binop("==", "(ref op)", '(string "gte")'), call("num_ge", "(ref v)", "(ref w)"),
                           ife(binop("==", "(ref op)", '(string "lt")'), call("num_lt", "(ref v)", "(ref w)"),
                               ife(binop("==", "(ref op)", '(string "lte")'), call("num_le", "(ref v)", "(ref w)"),
                                   ife(binop("==", "(ref op)", '(string "in")'),
                                       call("in_list", "(ref v)", "(ref w)"),
                                       call("not_in_list", "(ref v)", "(ref w)"))))))))
    return ("  (fn eval_op (params (param op (prim string)) (param v Json) (param w Json))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_cond_match():
    body = ife(call("contains", "(ref subj)", '(field (ref cond) "field")'),
               let("v", call("unwrap", call("lookup", "(ref subj)", '(field (ref cond) "field")')),
                   call("eval_op", '(field (ref cond) "op")', "(ref v)", '(field (ref cond) "value")')),
               "(bool false)")
    return ("  (fn cond_match (params (param cond Cond) (param subj (map (prim string) Json)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_rule_matches():
    return ("  (fn rule_matches (params (param r Rule) (param subj (map (prim string) Json)))\n"
            "    (returns (prim bool)) (pure)\n"
            "    (body (call cond_match (field (ref r) \"cond\") (ref subj))))\n")


def fn_flag_label():
    return ("  (fn flag_label (params (param t (prim string))) (returns (prim string)) (pure)\n"
            "    (body (call strip-prefix (ref t) (string \"flag:\"))))\n")


# ---------------------------------------------------------------------------
# JSON -> domain records
# ---------------------------------------------------------------------------

def fn_json_to_cond():
    body = let("o", call("json_obj", "(ref j)"),
               "(record Cond "
               "(field %s) (op %s) (value %s))" % (
                   call("json_str", call("unwrap", call("lookup", "(ref o)", '(string "field")'))),
                   call("json_str", call("unwrap", call("lookup", "(ref o)", '(string "op")'))),
                   call("unwrap", call("lookup", "(ref o)", '(string "value")'))))
    return ("  (fn json_to_cond (params (param j Json)) (returns Cond) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_json_to_rule():
    body = let("o", call("json_obj", "(ref j)"),
               "(record Rule "
               "(id %s) (priority %s) (cond %s) (then %s))" % (
                   call("json_str", call("unwrap", call("lookup", "(ref o)", '(string "id")'))),
                   '(field (call unwrap (call lookup (ref o) (string "priority"))) "n")',
                   call("json_to_cond", call("unwrap", call("lookup", "(ref o)", '(string "if")'))),
                   call("json_str", call("unwrap", call("lookup", "(ref o)", '(string "then")')))))
    return ("  (fn json_to_rule (params (param j Json)) (returns Rule) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_collect_rules():
    rec = let("r", call("json_to_rule", "(get (ref rules) (ref i))"),
              ife(call("rule_matches", "(ref r)", "(ref subj)"),
                  call("collect_rules", "(ref rules)", "(ref subj)",
                       binop("+", "(ref i)", "(int 1)"), call("append", "(ref acc)", "(ref r)")),
                  call("collect_rules", "(ref rules)", "(ref subj)",
                       binop("+", "(ref i)", "(int 1)"), "(ref acc)")))
    body = ife(binop(">=", "(ref i)", call("len", "(ref rules)")), "(ref acc)", rec)
    return ("  (fn collect_rules (params (param rules (vec Json)) (param subj (map (prim string) Json))\n"
            "                           (param i (prim i64)) (param acc (vec Rule)))\n"
            "    (returns (vec Rule)) (pure)\n    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# deterministic ordering (priority desc, id asc)
# ---------------------------------------------------------------------------

def fn_rule_lt():
    body = ife(binop(">", '(field (ref a) "priority")', '(field (ref b) "priority")'), "(bool true)",
               ife(binop("<", '(field (ref a) "priority")', '(field (ref b) "priority")'), "(bool false)",
                   call("str_lt", '(field (ref a) "id")', '(field (ref b) "id")')))
    return ("  (fn rule_lt (params (param a Rule) (param b Rule)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_str_lt():
    body = ife(binop("==", "(ref a)", "(ref b)"), "(bool false)",
               binop("==", call("get", call("sort", "(vec (prim string) (ref a) (ref b))"), "(int 0)"),
                     "(ref a)"))
    return ("  (fn str_lt (params (param a (prim string)) (param b (prim string)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_insert_rule():
    body = let("st0", "(record SortSt (out (vec Rule)) (ins (bool false)))",
               let("stf", "(fold i (range (int 0) (call len (ref s))) (acc st SortSt (ref st0)) "
                       "(let e (get (ref s) (ref i)) "
                       "(if (and (== (field (ref st) \"ins\") (bool false)) "
                       "(call rule_lt (ref r) (ref e))) "
                       "(record-update SortSt (ref st) "
                       "(out (call append (call append (field (ref st) \"out\") (ref r)) (ref e))) "
                       "(ins (bool true))) "
                       "(record-update SortSt (ref st) "
                       "(out (call append (field (ref st) \"out\") (ref e)))))))",
                   ife(binop("==", '(field (ref stf) "ins")', "(bool false)"),
                       call("append", '(field (ref stf) "out")', "(ref r)"),
                       '(field (ref stf) "out")')))
    return ("  (fn insert_rule (params (param s (vec Rule)) (param r Rule)) (returns (vec Rule)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_sort_rules():
    body = "(fold i (range (int 0) (call len (ref rules))) (acc s (vec Rule) (vec Rule)) " \
           "(call insert_rule (ref s) (get (ref rules) (ref i))))"
    return ("  (fn sort_rules (params (param rules (vec Rule))) (returns (vec Rule)) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# accumulation + result
# ---------------------------------------------------------------------------

def fn_accumulate():
    rec = let("r", "(get (ref rs) (ref i))",
              let("t", '(field (ref r) "then")',
                  let("acc2", ife(binop("==", "(ref t)", '(string "deny")'),
                                  rec_update("Acc", "(ref acc)", "(has_deny (bool true))"),
                                  ife(binop("==", "(ref t)", '(string "allow")'),
                                      rec_update("Acc", "(ref acc)", "(has_allow (bool true))"),
                                      rec_update("Acc", "(ref acc)",
                                                 "(flags (call append (field (ref acc) \"flags\") "
                                                 "(call flag_label (ref t))))"))),
                      let("acc3", rec_update("Acc", "(ref acc2)",
                                             "(matched (call append (field (ref acc2) \"matched\") "
                                             "(field (ref r) \"id\")))"),
                          call("accumulate", "(ref rs)", binop("+", "(ref i)", "(int 1)"), "(ref acc3)")))))
    body = ife(binop(">=", "(ref i)", call("len", "(ref rs)")), "(ref acc)", rec)
    return ("  (fn accumulate (params (param rs (vec Rule)) (param i (prim i64)) (param acc Acc))\n"
            "    (returns Acc) (pure)\n    (body\n      %s))\n" % body)


def fn_mk_result():
    rec = ife("(field (ref acc) \"has_deny\")",
              "(record PolicyResult (decision (string \"deny\")) "
              "(matched (field (ref acc) \"matched\")) (flags (field (ref acc) \"flags\")) "
              "(default_applied (bool false)))",
              ife("(field (ref acc) \"has_allow\")",
                  "(record PolicyResult (decision (string \"allow\")) "
                  "(matched (field (ref acc) \"matched\")) (flags (field (ref acc) \"flags\")) "
                  "(default_applied (bool false)))",
                  "(record PolicyResult (decision (ref dflt)) "
                  "(matched (field (ref acc) \"matched\")) (flags (field (ref acc) \"flags\")) "
                  "(default_applied (bool true)))"))
    return ("  (fn mk_result (params (param acc Acc) (param dflt (prim string))) (returns PolicyResult) (pure)\n"
            "    (body\n      %s))\n" % rec)


def fn_evaluate():
    body = let("rules", call("json_arr", call("unwrap", call("lookup",
                    call("json_obj", "(ref input)"), '(string "rules")'))),
              let("subj", call("json_obj", call("unwrap", call("lookup",
                    call("json_obj", "(ref input)"), '(string "subject")'))),
                  let("dflt", call("json_str", call("unwrap", call("lookup",
                          call("json_obj", "(ref input)"), '(string "default")'))),
                      let("matched", call("collect_rules", "(ref rules)", "(ref subj)",
                                          "(int 0)", "(vec Rule)"),
                          let("sorted", call("sort_rules", "(ref matched)"),
                              let("acc", call("accumulate", "(ref sorted)", "(int 0)",
                                              "(record Acc (has_deny (bool false)) (has_allow (bool false)) "
                                              "(flags (vec (prim string))) (matched (vec (prim string))))"),
                                  call("mk_result", "(ref acc)", "(ref dflt)")))))))
    return ("  (fn evaluate (params (param input Json)) (returns PolicyResult) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# JSON output + driver
# ---------------------------------------------------------------------------

def fn_jstr():
    return ("  (fn jstr (params (param s (prim string))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"str\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (ref s)) (arr (vec Json)) (obj (map (prim string) Json)))))\n")


def fn_jbool():
    return ("  (fn jbool (params (param b (prim bool))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"bool\")) (b (ref b)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (vec Json)) (obj (map (prim string) Json)))))\n")


def fn_jarr():
    return ("  (fn jarr (params (param a (vec Json))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"arr\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (ref a)) (obj (map (prim string) Json)))))\n")


def fn_jobj():
    return ("  (fn jobj (params (param m (map (prim string) Json))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"obj\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (vec Json)) (obj (ref m)))))\n")


def fn_strs_json():
    return ("  (fn strs_json (params (param xs (vec (prim string)))) (returns (vec Json)) (pure)\n"
            "    (body\n"
            "      (fold i (range (int 0) (call len (ref xs))) (acc a (vec Json) (vec Json))\n"
            "        (call append (ref a) (call jstr (get (ref xs) (ref i)))))))\n")


def fn_result_to_json():
    return ("  (fn result_to_json (params (param r PolicyResult)) (returns Json) (pure)\n"
            "    (body\n"
            "      (call jobj (map (prim string) Json\n"
            "        ((string \"decision\") (call jstr (field (ref r) \"decision\")))\n"
            "        ((string \"matched\") (call jarr (call strs_json (field (ref r) \"matched\"))))\n"
            "        ((string \"flags\") (call jarr (call strs_json (field (ref r) \"flags\"))))\n"
            "        ((string \"default_applied\") (call jbool (field (ref r) \"default_applied\")))))))\n")


def fn_run_case():
    body = let("r", call("evaluate", '(field (ref c) "input")'),
               let("out", call("result_to_json", "(ref r)"),
                   call("concat", '(string "CASE ")',
                        call("concat", '(field (ref c) "id")',
                             call("concat", '(string " ")',
                                  call("to-string", call("json_eq", "(ref out)",
                                      '(field (ref c) "expected")')))))))
    return ("  (fn run_case (params (param c Case)) (returns (prim string)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_main():
    body = ("(block (call io.print (string \"01B-POLICY-RUN v1\")) "
            "(fold i (range (int 0) (call len (call jsv_cases))) (acc acc (prim bool) (bool true)) "
            "(block (call io.print (call run_case (get (call jsv_cases) (ref i)))) (ref acc))) "
            "(ok (nil)))")
    return ("  (fn main (params) (returns (result (prim nil) (prim string))) (eff io)\n"
            "    (body\n      %s))\n" % body)


HEADER = """(module
  (name "jsv.policy")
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

  ;; DOMAIN_ADT negative control: plain aggregate result, no variant payload
  (type PolicyResult
    (record
      (field decision (prim string))
      (field matched (vec (prim string)))
      (field flags (vec (prim string)))
      (field default_applied (prim bool))))

  (type Cond
    (record
      (field field (prim string))
      (field op (prim string))
      (field value Json)))

  (type Rule
    (record
      (field id (prim string))
      (field priority (prim f64))
      (field cond Cond)
      (field then (prim string))))

  (type SortSt
    (record
      (field out (vec Rule))
      (field ins (prim bool))))

  (type Acc
    (record
      (field has_deny (prim bool))
      (field has_allow (prim bool))
      (field flags (vec (prim string)))
      (field matched (vec (prim string)))))
"""


def build():
    fns = [
        fn_json_kind(), fn_json_str(), fn_json_arr(), fn_json_obj(), fn_json_eq(),
        fn_scalar_eq(),
        num_op("num_gt", ">"), num_op("num_ge", ">="),
        num_op("num_lt", "<"), num_op("num_le", "<="),
        fn_in_list(), fn_not_in_list(), fn_eval_op(), fn_cond_match(),
        fn_rule_matches(), fn_flag_label(),
        fn_json_to_cond(), fn_json_to_rule(), fn_collect_rules(),
        fn_rule_lt(), fn_str_lt(), fn_insert_rule(), fn_sort_rules(),
        fn_accumulate(), fn_mk_result(), fn_evaluate(),
        fn_jstr(), fn_jbool(), fn_jarr(), fn_jobj(), fn_strs_json(),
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

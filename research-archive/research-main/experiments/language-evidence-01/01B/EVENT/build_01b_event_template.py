"""Generate the 01B Event pipeline Alva template (formatter-balanced).

Semantics (per SPEC.md, with one recorded interpretation):
  - stages run left to right over a Pipe{rec, payload}: rec is the visible
    record; payload is the original event payload, retained through map so
    group (key/agg fields) and sort (by-field fallback) can read payload
    fields after a map stage (required by E01/E07/E11)
  - filter: cond ops eq/ne/gt/gte/lt/lte/in; missing field -> false
  - map: rec_i = {target: payload[target]}
  - group: ordered by first appearance; key compared with json equality
    (keys may be numbers, e.g. E04); aggs count/sum/min/max with
    non-numeric -> 0 (sum) or ignored (min/max)
  - sort: stable insertion sort by <by>: top-level field first, payload
    fallback; ties keep previous order
"""

OUT = r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\research\language-evidence-01\01B\EVENT\jsv_01b_event_template.alva"


def ife(c, t, e):
    return "(if %s %s %s)" % (c, t, e)


def let(n, v, b):
    return "(let %s %s %s)" % (n, v, b)


def call(n, *a):
    return "(call %s %s)" % (n, " ".join(a))


def binop(op, a, b):
    return "(%s %s %s)" % (op, a, b)


def rec_update(ty, base, *fields):
    return "(record-update %s %s %s)" % (ty, base, " ".join(fields))


def nest_lets(bindings, final):
    for name, value in reversed(bindings):
        final = let(name, value, final)
    return final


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
# condition evaluation (same as POLICY)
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


def fn_eval_op():
    body = ife(binop("==", "(ref op)", '(string "eq")'), call("scalar_eq", "(ref v)", "(ref w)"),
               ife(binop("==", "(ref op)", '(string "ne")'),
                   binop("==", call("scalar_eq", "(ref v)", "(ref w)"), "(bool false)"),
                   ife(binop("==", "(ref op)", '(string "gt")'), call("num_gt", "(ref v)", "(ref w)"),
                       ife(binop("==", "(ref op)", '(string "gte")'), call("num_ge", "(ref v)", "(ref w)"),
                           ife(binop("==", "(ref op)", '(string "lt")'), call("num_lt", "(ref v)", "(ref w)"),
                               ife(binop("==", "(ref op)", '(string "lte")'), call("num_le", "(ref v)", "(ref w)"),
                                   call("in_list", "(ref v)", "(ref w)")))))))
    return ("  (fn eval_op (params (param op (prim string)) (param v Json) (param w Json))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_json_to_cond():
    body = let("o", call("json_obj", "(ref j)"),
               "(record Cond "
               "(field %s) (op %s) (value %s))" % (
                   call("json_str", call("unwrap", call("lookup", "(ref o)", '(string "field")'))),
                   call("json_str", call("unwrap", call("lookup", "(ref o)", '(string "op")'))),
                   call("unwrap", call("lookup", "(ref o)", '(string "value")'))))
    return ("  (fn json_to_cond (params (param j Json)) (returns Cond) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# JSON constructors
# ---------------------------------------------------------------------------

def fn_jnull():
    return ("  (fn jnull (params) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"null\")) (b (bool false)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (vec Json)) (obj (map (prim string) Json)))))\n")


def fn_jbool():
    return ("  (fn jbool (params (param b (prim bool))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"bool\")) (b (ref b)) (n (float 0.0))\n"
            "            (s (string \"\")) (arr (vec Json)) (obj (map (prim string) Json)))))\n")


def fn_jnum():
    return ("  (fn jnum (params (param n (prim f64))) (returns Json) (pure)\n"
            "    (body (record Json (kind (string \"number\")) (b (bool false)) (n (ref n))\n"
            "            (s (call to-string (ref n))) (arr (vec Json)) (obj (map (prim string) Json)))))\n")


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


# ---------------------------------------------------------------------------
# filter / map
# ---------------------------------------------------------------------------

def fn_payload_lookup():
    body = let("po", call("json_obj", "(ref p)"),
               ife(call("contains", "(ref po)", "(ref key)"),
                   call("unwrap", call("lookup", "(ref po)", "(ref key)")),
                   call("jnull")))
    return ("  (fn payload_lookup (params (param p Json) (param key (prim string)))\n"
            "    (returns Json) (pure)\n    (body\n      %s))\n" % body)


def fn_map_one():
    body = call("jobj", call("set", "(map (prim string) Json)", "(ref target)",
                             call("payload_lookup", "(ref payload)", "(ref target)")))
    return ("  (fn map_one (params (param payload Json) (param target (prim string)))\n"
            "    (returns Json) (pure)\n    (body\n      %s))\n" % body)


def fn_field_lookup():
    body = ife(call("contains", "(ref ev)", "(ref f)"),
               call("unwrap", call("lookup", "(ref ev)", "(ref f)")),
               ife(call("contains", "(ref pl)", "(ref f)"),
                   call("unwrap", call("lookup", "(ref pl)", "(ref f)")),
                   call("jnull")))
    return ("  (fn field_lookup (params (param ev (map (prim string) Json)) "
            "(param pl (map (prim string) Json)) (param f (prim string)))\n"
            "    (returns Json) (pure)\n    (body\n      %s))\n" % body)


def fn_field_present():
    body = binop("or", call("contains", "(ref ev)", "(ref f)"),
                 call("contains", "(ref pl)", "(ref f)"))
    return ("  (fn field_present (params (param ev (map (prim string) Json)) "
            "(param pl (map (prim string) Json)) (param f (prim string)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_cond_match_ev():
    body = ife(call("field_present", "(ref ev)", "(ref pl)", '(field (ref cond) "field")'),
               call("eval_op", '(field (ref cond) "op")',
                    call("field_lookup", "(ref ev)", "(ref pl)", '(field (ref cond) "field")'),
                    '(field (ref cond) "value")'),
               "(bool false)")
    return ("  (fn cond_match_ev (params (param cond Cond) (param ev (map (prim string) Json)) "
            "(param pl (map (prim string) Json)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_stage_filter():
    def keep_fold(use_pops):
        elem = call("append", "(ref a)", "(ref e)") if not use_pops else \
            call("append", "(ref a)", call("get", "(ref pops)", "(ref i)"))
        cond = call("cond_match_ev", "(ref cond)", call("json_obj", "(ref e)"),
                    call("json_obj", "(get (ref pops) (ref i))"))
        body = let("e", call("get", "(ref recs)", "(ref i)"),
                   ife(cond, elem, "(ref a)"))
        return "(fold i (range (int 0) (ref n)) (acc a (vec Json) (vec Json)) %s)" % body

    keep = keep_fold(False)
    keepp = keep_fold(True)
    body = nest_lets([
        ("cond", call("json_to_cond", "(ref stage)")),
        ("recs", '(field (ref pipe) "rec")'),
        ("pops", '(field (ref pipe) "payload")'),
        ("n", call("len", "(ref recs)")),
        ("nr", keep),
        ("np", keepp),
    ], "(record Pipe (rec (ref nr)) (payload (ref np)))")
    return ("  (fn stage_filter (params (param pipe Pipe) (param stage Json)) (returns Pipe) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_stage_map():
    body = let("target", call("json_str", call("unwrap", call("lookup",
                    call("json_obj", "(ref stage)"), '(string "target")'))),
               let("recs", "(fold i (range (int 0) (call len (field (ref pipe) \"rec\"))) "
                       "(acc a (vec Json) (vec Json)) "
                       "(call append (ref a) (call map_one (get (field (ref pipe) \"payload\") (ref i)) (ref target))))",
                   "(record Pipe (rec (ref recs)) (payload (field (ref pipe) \"payload\")))"))
    return ("  (fn stage_map (params (param pipe Pipe) (param stage Json)) (returns Pipe) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# group + aggregates
# ---------------------------------------------------------------------------

def fn_num_or_zero():
    body = let("f", call("json_str", call("unwrap", call("lookup",
                    call("json_obj", "(ref agg)"), '(string "field")'))),
               let("po", call("json_obj", "(ref payload)"),
                   ife(call("contains", "(ref po)", "(ref f)"),
                       let("v", call("unwrap", call("lookup", "(ref po)", "(ref f)")),
                           ife(binop("==", call("json_kind", "(ref v)"), '(string "number")'),
                               '(field (ref v) "n")', "(float 0.0)")),
                       "(float 0.0)")))
    return ("  (fn num_or_zero (params (param payload Json) (param agg Json))\n"
            "    (returns (prim f64)) (pure)\n    (body\n      %s))\n" % body)


def fn_acc_min():
    body = let("f", call("json_str", call("unwrap", call("lookup",
                    call("json_obj", "(ref agg)"), '(string "field")'))),
               let("po", call("json_obj", "(ref payload)"),
                   let("v", ife(call("contains", "(ref po)", "(ref f)"),
                                call("unwrap", call("lookup", "(ref po)", "(ref f)")),
                                call("jnull")),
                       ife(binop("==", call("json_kind", "(ref v)"), '(string "number")'),
                           ife(binop("==", call("json_kind", '(field (ref ga) "min")'), '(string "null")'),
                               rec_update("GroupAcc", "(ref ga)", "(min (ref v))"),
                               ife(binop("<", '(field (ref v) "n")',
                                         '(field (field (ref ga) "min") "n")'),
                                   rec_update("GroupAcc", "(ref ga)", "(min (ref v))"),
                                   "(ref ga)")),
                           "(ref ga)"))))
    return ("  (fn acc_min (params (param ga GroupAcc) (param payload Json) "
            "(param agg Json))\n"
            "    (returns GroupAcc) (pure)\n    (body\n      %s))\n" % body)


def fn_acc_max():
    body = let("f", call("json_str", call("unwrap", call("lookup",
                    call("json_obj", "(ref agg)"), '(string "field")'))),
               let("po", call("json_obj", "(ref payload)"),
                   let("v", ife(call("contains", "(ref po)", "(ref f)"),
                                call("unwrap", call("lookup", "(ref po)", "(ref f)")),
                                call("jnull")),
                       ife(binop("==", call("json_kind", "(ref v)"), '(string "number")'),
                           ife(binop("==", call("json_kind", '(field (ref ga) "max")'), '(string "null")'),
                               rec_update("GroupAcc", "(ref ga)", "(max (ref v))"),
                               ife(binop(">", '(field (ref v) "n")',
                                         '(field (field (ref ga) "max") "n")'),
                                   rec_update("GroupAcc", "(ref ga)", "(max (ref v))"),
                                   "(ref ga)")),
                           "(ref ga)"))))
    return ("  (fn acc_max (params (param ga GroupAcc) (param payload Json) "
            "(param agg Json))\n"
            "    (returns GroupAcc) (pure)\n    (body\n      %s))\n" % body)


def fn_apply_aggs():
    rec = let("a", "(get (ref aggs) (ref j))",
              let("op", call("json_str", call("unwrap", call("lookup",
                     call("json_obj", "(ref a)"), '(string "op")'))),
                  let("ga2", ife(binop("==", "(ref op)", '(string "count")'),
                                 rec_update("GroupAcc", "(ref ga)",
                                            "(count (+ (field (ref ga) \"count\") (float 1.0)))"),
                                 ife(binop("==", "(ref op)", '(string "sum")'),
                                     rec_update("GroupAcc", "(ref ga)",
                                                "(sum (+ (field (ref ga) \"sum\") "
                                                "(call num_or_zero (ref payload) (ref a))))"),
                                     ife(binop("==", "(ref op)", '(string "min")'),
                                         call("acc_min", "(ref ga)", "(ref payload)", "(ref a)"),
                                         call("acc_max", "(ref ga)", "(ref payload)", "(ref a)")))),
                      call("apply_aggs", "(ref ga2)", "(ref payload)", "(ref aggs)",
                           binop("+", "(ref j)", "(int 1)")))))
    body = ife(binop(">=", "(ref j)", call("len", "(ref aggs)")), "(ref ga)", rec)
    return ("  (fn apply_aggs (params (param ga GroupAcc) (param payload Json)\n"
            "                          (param aggs (vec Json)) (param j (prim i64)))\n"
            "    (returns GroupAcc) (pure)\n    (body\n      %s))\n" % body)


def fn_find_group():
    body = ife(binop(">=", "(ref i)", "(ref n)"), "(ref n)",
               ife(call("json_eq", '(field (get (ref acc) (ref i)) "key")', "(ref pk)"),
                   "(ref i)",
                   call("find_group", "(ref acc)", "(ref pk)",
                        binop("+", "(ref i)", "(int 1)"), "(ref n)")))
    return ("  (fn find_group (params (param acc (vec GroupAcc)) (param pk Json)\n"
            "                              (param i (prim i64)) (param n (prim i64)))\n"
            "    (returns (prim i64)) (pure)\n    (body\n      %s))\n" % body)


def fn_set_group():
    body = "(fold i (range (int 0) (call len (ref acc))) (acc a (vec GroupAcc) (vec GroupAcc)) " \
           "(if (== (ref i) (ref idx)) (call append (ref a) (ref ga)) " \
           "(call append (ref a) (get (ref acc) (ref i)))))"
    return ("  (fn set_group (params (param acc (vec GroupAcc)) (param idx (prim i64)) (param ga GroupAcc))\n"
            "    (returns (vec GroupAcc)) (pure)\n    (body\n      %s))\n" % body)


def fn_group_events():
    new_ga = let("ga0", "(record GroupAcc (key (ref pk)) (count (float 0.0)) (sum (float 0.0)) "
                    "(min (call jnull)) (max (call jnull)))",
                 let("ga", call("apply_aggs", "(ref ga0)", "(get (ref payloads) (ref i))",
                                "(ref aggs)", "(int 0)"),
                     call("group_events", "(ref recs)", "(ref payloads)", "(ref key)", "(ref aggs)",
                          binop("+", "(ref i)", "(int 1)"),
                          call("append", "(ref acc)", "(ref ga)"))))
    rec = let("pk", call("payload_lookup", "(get (ref payloads) (ref i))", "(ref key)"),
              let("idx", call("find_group", "(ref acc)", "(ref pk)", "(int 0)", call("len", "(ref acc)")),
                  ife(binop(">=", "(ref idx)", call("len", "(ref acc)")),
                      new_ga,
                      let("ga", call("apply_aggs", "(get (ref acc) (ref idx))",
                                     "(get (ref payloads) (ref i))", "(ref aggs)", "(int 0)"),
                          call("group_events", "(ref recs)", "(ref payloads)", "(ref key)", "(ref aggs)",
                               binop("+", "(ref i)", "(int 1)"),
                               call("set_group", "(ref acc)", "(ref idx)", "(ref ga)"))))))
    body = ife(binop(">=", "(ref i)", call("len", "(ref recs)")), "(ref acc)", rec)
    return ("  (fn group_events (params (param recs (vec Json)) (param payloads (vec Json))\n"
            "                              (param key (prim string)) (param aggs (vec Json))\n"
            "                              (param i (prim i64)) (param acc (vec GroupAcc)))\n"
            "    (returns (vec GroupAcc)) (pure)\n    (body\n      %s))\n" % body)


def fn_agg_value():
    body = let("op", call("json_str", call("unwrap", call("lookup",
                   call("json_obj", "(ref agg)"), '(string "op")'))),
               ife(binop("==", "(ref op)", '(string "count")'), call("jnum", '(field (ref ga) "count")'),
                   ife(binop("==", "(ref op)", '(string "sum")'), call("jnum", '(field (ref ga) "sum")'),
                       ife(binop("==", "(ref op)", '(string "min")'),
                           '(field (ref ga) "min")', '(field (ref ga) "max")'))))
    return ("  (fn agg_value (params (param ga GroupAcc) (param agg Json)) (returns Json) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_group_records():
    m = "(fold j (range (int 0) (call len (ref aggs))) (acc m (map (prim string) Json) (ref m0)) " \
        "(let a (get (ref aggs) (ref j)) " \
        "(let nm (call json_str (call unwrap (call lookup (call json_obj (ref a)) (string \"op\")))) " \
        "(call set (ref m) (ref nm) (call agg_value (ref ga) (ref a))))))"
    rec = let("ga", "(get (ref acc) (ref i))",
              let("m0", call("set", "(map (prim string) Json)", '(string "key")', '(field (ref ga) "key")'),
                  let("m", m,
                      call("group_records", "(ref acc)", "(ref aggs)", binop("+", "(ref i)", "(int 1)"),
                           call("append", "(ref out)", call("jobj", "(ref m)"))))))
    body = ife(binop(">=", "(ref i)", call("len", "(ref acc)")), "(ref out)", rec)
    return ("  (fn group_records (params (param acc (vec GroupAcc)) (param aggs (vec Json))\n"
            "                              (param i (prim i64)) (param out (vec Json)))\n"
            "    (returns (vec Json)) (pure)\n    (body\n      %s))\n" % body)


def fn_stage_group():
    body = let("key", call("json_str", call("unwrap", call("lookup",
                    call("json_obj", "(ref stage)"), '(string "key")'))),
               let("aggs", call("json_arr", call("unwrap", call("lookup",
                       call("json_obj", "(ref stage)"), '(string "aggs")'))),
                   let("g", call("group_events", '(field (ref pipe) "rec")',
                                 '(field (ref pipe) "payload")', "(ref key)", "(ref aggs)",
                                 "(int 0)", "(vec GroupAcc)"),
                       let("recs", call("group_records", "(ref g)", "(ref aggs)", "(int 0)", "(vec Json)"),
                           "(record Pipe (rec (ref recs)) (payload (ref recs)))"))))
    return ("  (fn stage_group (params (param pipe Pipe) (param stage Json)) (returns Pipe) (pure)\n"
            "    (body\n      %s))\n" % body)


# ---------------------------------------------------------------------------
# stable sort
# ---------------------------------------------------------------------------

def fn_sort_key():
    body = ife(call("contains", call("json_obj", "(ref r)"), "(ref by)"),
               call("unwrap", call("lookup", call("json_obj", "(ref r)"), "(ref by)")),
               ife(call("contains", call("json_obj", "(ref p)"), "(ref by)"),
                   call("unwrap", call("lookup", call("json_obj", "(ref p)"), "(ref by)")),
                   call("jnull")))
    return ("  (fn sort_key (params (param r Json) (param p Json) (param by (prim string)))\n"
            "    (returns Json) (pure)\n    (body\n      %s))\n" % body)


def fn_str_gt():
    body = ife(binop("==", "(ref a)", "(ref b)"), "(bool false)",
               binop("==", call("get", call("sort", "(vec (prim string) (ref a) (ref b))"), "(int 1)"),
                     "(ref a)"))
    return ("  (fn str_gt (params (param a (prim string)) (param b (prim string)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_str_lt():
    body = ife(binop("==", "(ref a)", "(ref b)"), "(bool false)",
               binop("==", call("get", call("sort", "(vec (prim string) (ref a) (ref b))"), "(int 0)"),
                     "(ref a)"))
    return ("  (fn str_lt (params (param a (prim string)) (param b (prim string)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_key_gt():
    body = ife(binop("and",
                     binop("==", call("json_kind", "(ref a)"), '(string "number")'),
                     binop("==", call("json_kind", "(ref b)"), '(string "number")')),
               binop(">", '(field (ref a) "n")', '(field (ref b) "n")'),
               ife(binop("and",
                         binop("==", call("json_kind", "(ref a)"), '(string "str")'),
                         binop("==", call("json_kind", "(ref b)"), '(string "str")')),
                   call("str_gt", '(field (ref a) "s")', '(field (ref b) "s")'),
                   "(bool false)"))
    return ("  (fn key_gt (params (param a Json) (param b Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_key_lt():
    body = ife(binop("and",
                     binop("==", call("json_kind", "(ref a)"), '(string "number")'),
                     binop("==", call("json_kind", "(ref b)"), '(string "number")')),
               binop("<", '(field (ref a) "n")', '(field (ref b) "n")'),
               ife(binop("and",
                         binop("==", call("json_kind", "(ref a)"), '(string "str")'),
                         binop("==", call("json_kind", "(ref b)"), '(string "str")')),
                   call("str_lt", '(field (ref a) "s")', '(field (ref b) "s")'),
                   "(bool false)"))
    return ("  (fn key_lt (params (param a Json) (param b Json)) (returns (prim bool)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_comes_before():
    body = ife("(ref desc)", call("key_gt", "(ref ka)", "(ref kb)"),
               call("key_lt", "(ref ka)", "(ref kb)"))
    return ("  (fn comes_before (params (param ka Json) (param kb Json) (param desc (prim bool)))\n"
            "    (returns (prim bool)) (pure)\n    (body\n      %s))\n" % body)


def fn_insert_sorted():
    body = let("st0", "(record SortSt (out (vec Json)) (pops (vec Json)) (ins (bool false)))",
               let("stf", "(fold i (range (int 0) (call len (ref out))) (acc st SortSt (ref st0)) "
                       "(let e (get (ref out) (ref i)) "
                       "(let ep (get (ref pops) (ref i)) "
                       "(if (and (== (field (ref st) \"ins\") (bool false)) "
                       "(call comes_before (call sort_key (ref r) (ref p) (ref by)) "
                       "(call sort_key (ref e) (ref ep) (ref by)) (ref desc))) "
                       "(record-update SortSt (ref st) "
                       "(out (call append (call append (field (ref st) \"out\") (ref r)) (ref e))) "
                       "(pops (call append (call append (field (ref st) \"pops\") (ref p)) (ref ep))) "
                       "(ins (bool true))) "
                       "(record-update SortSt (ref st) "
                       "(out (call append (field (ref st) \"out\") (ref e))) "
                       "(pops (call append (field (ref st) \"pops\") (ref ep))))))))",
                   ife(binop("==", '(field (ref stf) "ins")', "(bool false)"),
                       rec_update("SortSt", "(ref stf)",
                                  "(out (call append (field (ref stf) \"out\") (ref r)))",
                                  "(pops (call append (field (ref stf) \"pops\") (ref p)))"),
                       "(ref stf)")))
    return ("  (fn insert_sorted (params (param out (vec Json)) (param pops (vec Json))\n"
            "                                  (param r Json) (param p Json) (param by (prim string))\n"
            "                                  (param desc (prim bool))) (returns SortSt) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_sort_recs():
    body = let("stf", "(fold i (range (int 0) (call len (field (ref pipe) \"rec\"))) "
                   "(acc st SortSt (record SortSt (out (vec Json)) (pops (vec Json)) (ins (bool false)))) "
                   "(call insert_sorted (field (ref st) \"out\") (field (ref st) \"pops\") "
                   "(get (field (ref pipe) \"rec\") (ref i)) "
                   "(get (field (ref pipe) \"payload\") (ref i)) (ref by) (ref desc)))",
               "(record Pipe (rec (field (ref stf) \"out\")) (payload (field (ref stf) \"pops\")))")
    return ("  (fn sort_recs (params (param pipe Pipe) (param by (prim string)) (param desc (prim bool)))\n"
            "    (returns Pipe) (pure)\n    (body\n      %s))\n" % body)


def fn_stage_sort():
    body = let("by", call("json_str", call("unwrap", call("lookup",
                    call("json_obj", "(ref stage)"), '(string "by")'))),
               let("dir", call("json_str", call("unwrap", call("lookup",
                       call("json_obj", "(ref stage)"), '(string "dir")'))),
                   call("sort_recs", "(ref pipe)", "(ref by)",
                        binop("==", "(ref dir)", '(string "desc")'))))
    return ("  (fn stage_sort (params (param pipe Pipe) (param stage Json)) (returns Pipe) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_run_pipeline():
    rec = let("st", call("json_str", call("unwrap", call("lookup",
                   call("json_obj", "(get (ref pipeline) (ref i))"), '(string "stage")'))),
              let("np", ife(binop("==", "(ref st)", '(string "filter")'),
                            call("stage_filter", "(ref pipe)", "(get (ref pipeline) (ref i))"),
                            ife(binop("==", "(ref st)", '(string "map")'),
                                call("stage_map", "(ref pipe)", "(get (ref pipeline) (ref i))"),
                                ife(binop("==", "(ref st)", '(string "group")'),
                                    call("stage_group", "(ref pipe)", "(get (ref pipeline) (ref i))"),
                                    call("stage_sort", "(ref pipe)", "(get (ref pipeline) (ref i))")))),
                  call("run_pipeline", "(ref np)", "(ref pipeline)",
                       binop("+", "(ref i)", "(int 1)"))))
    body = ife(binop(">=", "(ref i)", call("len", "(ref pipeline)")), "(ref pipe)", rec)
    return ("  (fn run_pipeline (params (param pipe Pipe) (param pipeline (vec Json)) (param i (prim i64)))\n"
            "    (returns Pipe) (pure)\n    (body\n      %s))\n" % body)


def fn_evaluate():
    body = let("events", call("json_arr", call("unwrap", call("lookup",
                    call("json_obj", "(ref input)"), '(string "events")'))),
               let("pipeline", call("json_arr", call("unwrap", call("lookup",
                       call("json_obj", "(ref input)"), '(string "pipeline")'))),
                   let("pls", "(fold i (range (int 0) (call len (ref events))) "
                           "(acc a (vec Json) (vec Json)) "
                           "(call append (ref a) (call unwrap (call lookup "
                           "(call json_obj (get (ref events) (ref i))) (string \"payload\")))))",
                       let("p0", "(record Pipe (rec (ref events)) (payload (ref pls)))",
                           '(field (call run_pipeline (ref p0) (ref pipeline) (int 0)) "rec")'))))
    return ("  (fn evaluate (params (param input Json)) (returns (vec Json)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_run_case():
    body = let("r", call("evaluate", '(field (ref c) "input")'),
               let("out", call("jarr", "(ref r)"),
                   call("concat", '(string "CASE ")',
                        call("concat", '(field (ref c) "id")',
                             call("concat", '(string " ")',
                                  call("to-string", call("json_eq", "(ref out)",
                                      '(field (ref c) "expected")')))))))
    return ("  (fn run_case (params (param c Case)) (returns (prim string)) (pure)\n"
            "    (body\n      %s))\n" % body)


def fn_main():
    body = ("(block (call io.print (string \"01B-EVENT-RUN v1\")) "
            "(fold i (range (int 0) (call len (call jsv_cases))) (acc acc (prim bool) (bool true)) "
            "(block (call io.print (call run_case (get (call jsv_cases) (ref i)))) (ref acc))) "
            "(ok (nil)))")
    return ("  (fn main (params) (returns (result (prim nil) (prim string))) (eff io)\n"
            "    (body\n      %s))\n" % body)


HEADER = """(module
  (name "jsv.event")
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

  (type Cond
    (record
      (field field (prim string))
      (field op (prim string))
      (field value Json)))

  ;; pipeline state: visible record + retained original payload
  (type Pipe
    (record
      (field rec (vec Json))
      (field payload (vec Json))))

  (type GroupAcc
    (record
      (field key Json)
      (field count (prim f64))
      (field sum (prim f64))
      (field min Json)
      (field max Json)))

  (type SortSt
    (record
      (field out (vec Json))
      (field pops (vec Json))
      (field ins (prim bool))))
"""


def build():
    fns = [
        fn_json_kind(), fn_json_str(), fn_json_arr(), fn_json_obj(), fn_json_eq(),
        fn_scalar_eq(),
        num_op("num_gt", ">"), num_op("num_ge", ">="),
        num_op("num_lt", "<"), num_op("num_le", "<="),
        fn_in_list(), fn_eval_op(), fn_json_to_cond(),
        fn_field_lookup(), fn_field_present(), fn_cond_match_ev(),
        fn_jnull(), fn_jbool(), fn_jnum(), fn_jstr(), fn_jarr(), fn_jobj(),
        fn_payload_lookup(), fn_map_one(), fn_stage_filter(), fn_stage_map(),
        fn_num_or_zero(), fn_acc_min(), fn_acc_max(), fn_apply_aggs(),
        fn_find_group(), fn_set_group(), fn_group_events(), fn_agg_value(),
        fn_group_records(), fn_stage_group(),
        fn_sort_key(), fn_str_gt(), fn_str_lt(), fn_key_gt(), fn_key_lt(),
        fn_comes_before(), fn_insert_sorted(), fn_sort_recs(), fn_stage_sort(),
        fn_run_pipeline(), fn_evaluate(), fn_run_case(),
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

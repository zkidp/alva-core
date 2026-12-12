#!/usr/bin/env python3
"""Build complete w2.alva (logic + generated acceptance tests)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import (s, string_lit, int_lit, ref, field, vec, record, let, if3,
                  fold, append, get, len_, concat, to_string, sort, call, ok,
                  err, binop, and2, or2, not_, fn)

RAW = "RawItem"
CAN = "Canonical"
REJ = "Rejected"
NORM = "NormalizeResult"
DEC = "DecParts"

def ty(t):
    return "(prim %s)" % t

# ---------- string helpers ----------
def h_lower_char():
    c = ref("c")
    pairs = list(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"))
    expr = None
    for up, lo in reversed(pairs):
        expr = if3(binop("==", c, string_lit(up)), string_lit(lo), expr if expr else c)
    return fn("lower_char", [("c", ty("string"))], ty("string"), expr)

def h_lower():
    mapped = fold("i", int_lit(0), len_(ref("chars")), "acc", "(vec (prim string))",
                  vec("(prim string)"),
                  append(ref("acc"), call("lower_char", get(ref("chars"), ref("i")))))
    return fn("lower", [("s", ty("string"))], ty("string"),
              let("chars", s("split", ref("s"), string_lit("")),
                  s("join", mapped, string_lit(""))))

def h_trim_collapse():
    parts = s("split", ref("s"), string_lit(" "))
    kept = fold("i", int_lit(0), len_(ref("parts")), "acc", "(vec (prim string))",
                vec("(prim string)"),
                if3(not_(binop("==", get(ref("parts"), ref("i")), string_lit(""))),
                    append(ref("acc"), get(ref("parts"), ref("i"))),
                    ref("acc")))
    joinv = fold("j", int_lit(0), len_(ref("kept")), "acc2", "(vec (prim string))",
                 vec("(prim string)"),
                 append(ref("acc2"), get(ref("kept"), ref("j"))))
    return fn("trim_collapse", [("s", ty("string"))], ty("string"),
              let("parts", parts,
                  let("kept", kept,
                      s("join", joinv, string_lit(" ")))))

def h_pow10():
    return fn("pow10", [("n", ty("i64"))], ty("i64"),
              fold("i", int_lit(0), ref("n"), "acc", ty("i64"), int_lit(1),
                   binop("*", ref("acc"), int_lit(10))))

def h_parse_parts():
    parts = s("split", ref("s"), string_lit("."))
    single = let("w", get(ref("parts"), int_lit(0)),
                 if3(or2(binop("==", ref("w"), string_lit("")),
                         not_(s("is-ok", s("parse-int", ref("w"))))),
                     err(string_lit("bad")),
                     ok(record(DEC,
                               ipart=s("unwrap", s("parse-int", ref("w"))),
                               fpart=int_lit(0),
                               flen=int_lit(0)))))
    two = let("w2", get(ref("parts"), int_lit(0)),
             let("f2", get(ref("parts"), int_lit(1)),
                 if3(or2(binop("==", ref("f2"), string_lit("")),
                         not_(s("is-ok", s("parse-int", ref("f2"))))),
                     err(string_lit("bad")),
                     let("wi",
                         if3(binop("==", ref("w2"), string_lit("")),
                             int_lit(0),
                             if3(not_(s("is-ok", s("parse-int", ref("w2")))),
                                 int_lit(-999999),
                                 s("unwrap", s("parse-int", ref("w2"))))),
                         if3(binop("==", ref("wi"), int_lit(-999999)),
                             err(string_lit("bad")),
                             ok(record(DEC,
                                       ipart=ref("wi"),
                                       fpart=s("unwrap", s("parse-int", ref("f2"))),
                                       flen=len_(ref("f2")))))))))
    return fn("parse_parts", [("s", ty("string"))],
              "(result %s (prim string))" % DEC,
              let("parts", parts,
                  if3(binop("==", len_(ref("parts")), int_lit(1)), single,
                      if3(binop("==", len_(ref("parts")), int_lit(2)), two,
                          err(string_lit("bad"))))))

def h_quantity_value():
    dp = ref("dp")
    return fn("quantity_value", [("dp", DEC)], ty("f64"),
              binop("+", s("as", ty("f64"), field(dp, "ipart")),
                    binop("/", s("as", ty("f64"), field(dp, "fpart")),
                          s("as", ty("f64"), call("pow10", field(dp, "flen"))))))

def h_total_cents():
    dp = ref("dp")
    pc = ref("pc")
    num = binop("*", binop("+", binop("*", field(dp, "ipart"),
                                     call("pow10", field(dp, "flen"))),
                           field(dp, "fpart")),
                pc)
    den = call("pow10", field(dp, "flen"))
    return fn("total_cents", [("dp", DEC), ("pc", ty("i64"))], ty("i64"),
              binop("/", binop("+", num, binop("/", den, int_lit(2))), den))

def h_price_cents():
    return fn("price_cents", [("dp", DEC)], ty("i64"),
              binop("+", binop("*", field(ref("dp"), "ipart"), int_lit(100)),
                    binop("*", field(ref("dp"), "fpart"),
                          call("pow10",
                               binop("-", int_lit(2), field(ref("dp"), "flen"))))))

def h_in_set():
    s_ = ref("s")
    rest = [ref("x%d" % i) for i in range(1, 8)]
    expr = None
    for x in reversed(rest):
        expr = or2(binop("==", s_, x), expr if expr else s("bool", "false"))
    return fn("in_set", [("s", ty("string"))] +
                         [("x%d" % i, ty("string")) for i in range(1, 8)],
              ty("bool"), expr)

def h_unit_canonical():
    u = call("lower", call("trim_collapse", ref("u")))
    kg = call("in_set", ref("l"),
              string_lit("kg"), string_lit("kilogram"), string_lit("kilograms"),
              string_lit(""), string_lit(""), string_lit(""), string_lit(""))
    return fn("unit_canonical", [("u", ty("string"))], ty("string"),
              let("l", u,
                  if3(kg, string_lit("kg"),
                      if3(call("in_set", ref("l"),
                               string_lit("g"), string_lit("gram"), string_lit("grams"),
                               string_lit(""), string_lit(""), string_lit(""), string_lit("")),
                          string_lit("g"),
                          if3(call("in_set", ref("l"),
                                   string_lit("l"), string_lit("liter"), string_lit("liters"),
                                   string_lit(""), string_lit(""), string_lit(""), string_lit("")),
                              string_lit("l"),
                              if3(call("in_set", ref("l"),
                                       string_lit("ml"), string_lit("milliliter"),
                                       string_lit(""), string_lit(""), string_lit(""),
                                       string_lit(""), string_lit("")),
                                  string_lit("ml"),
                                  if3(call("in_set", ref("l"),
                                           string_lit("pcs"), string_lit("pc"),
                                           string_lit("piece"), string_lit("pieces"),
                                           string_lit(""), string_lit(""), string_lit("")),
                                      string_lit("pcs"),
                                      if3(call("in_set", ref("l"),
                                               string_lit("box"), string_lit("boxes"),
                                               string_lit(""), string_lit(""), string_lit(""),
                                               string_lit(""), string_lit("")),
                                          string_lit("box"),
                                          string_lit("")))))))))

def h_currency_canonical():
    return fn("currency_canonical", [("c", ty("string"))], ty("string"),
              let("l", call("lower", call("trim_collapse", ref("c"))),
                  if3(call("in_set", ref("l"),
                           string_lit("usd"), string_lit("us$"), string_lit("$"),
                           string_lit(""), string_lit(""), string_lit(""), string_lit("")),
                      string_lit("USD"),
                      if3(binop("==", ref("l"), string_lit("eur")),
                          string_lit("EUR"),
                          if3(or2(binop("==", ref("l"), string_lit("gbp")),
                                  binop("==", ref("l"), string_lit("\u00a3"))),
                              string_lit("GBP"),
                              string_lit(""))))))

# ---------- normalize ----------
def h_compute_error():
    body = if3(binop("==", ref("name"), string_lit("")),
               string_lit("empty_name"),
               if3(not_(s("is-ok", ref("qdp"))),
                   string_lit("invalid_quantity"),
                   if3(binop("<", ref("qv"), s("float", "0.0")),
                       string_lit("invalid_quantity"),
                       if3(or2(not_(s("is-ok", ref("pdp"))),
                               binop(">", field(s("unwrap", ref("pdp")), "flen"),
                                     int_lit(2))),
                           string_lit("invalid_unit_price"),
                           if3(binop("==", ref("cur"), string_lit("")),
                               string_lit("unknown_currency"),
                               if3(binop("==", ref("uni"), string_lit("")),
                                   string_lit("unknown_unit"),
                                   string_lit("")))))))
    return fn("compute_error",
              [("name", ty("string")), ("qdp", "(result %s (prim string))" % DEC),
               ("qv", ty("f64")), ("pdp", "(result %s (prim string))" % DEC),
               ("cur", ty("string")), ("uni", ty("string"))],
              ty("string"), body)

def h_normalize_item():
    it = ref("it")
    errmsg = call("compute_error",
                  ref("name"), ref("qdp"), ref("qv"), ref("pdp"),
                  ref("cur"), ref("uni"))
    ok_rec = ok(record(CAN,
                       id=field(it, "id"),
                       name=ref("name"),
                       quantity=ref("qv"),
                       unit=ref("uni"),
                       unit_price_cents=ref("pc"),
                       currency=ref("cur"),
                       total_cents=call("total_cents",
                                        s("unwrap", ref("qdp")), ref("pc"))))
    body = let("name", call("trim_collapse", field(it, "name")),
               let("qdp", call("parse_parts", field(it, "quantity")),
                   let("pdp", call("parse_parts", field(it, "unit_price")),
                       let("cur", call("currency_canonical", field(it, "currency")),
                           let("uni", call("unit_canonical", field(it, "unit")),
                               let("qv", call("quantity_value", s("unwrap", ref("qdp"))),
                                   let("pc", call("price_cents", s("unwrap", ref("pdp"))),
                                       if3(not_(binop("==", errmsg, string_lit(""))),
                                           err(errmsg),
                                           ok_rec))))))))
    return fn("normalize_item", [("it", RAW)],
              "(result %s (prim string))" % CAN, body)

def h_normalize_items():
    it = get(ref("items"), ref("i"))
    r = call("normalize_item", it)
    acc_c = ref("acc")
    next_acc = if3(s("is-ok", r),
                   record(NORM,
                          canonical=append(field(acc_c, "canonical"),
                                           s("unwrap", r)),
                          rejected=field(acc_c, "rejected")),
                   record(NORM,
                          canonical=field(acc_c, "canonical"),
                          rejected=append(field(acc_c, "rejected"),
                                          record(REJ, id=field(it, "id"),
                                                 reason=s("err-value", r)))))
    return fn("normalize_items", [("items", "(vec %s)" % RAW)], NORM,
              fold("i", int_lit(0), len_(ref("items")), "acc", NORM,
                   record(NORM, canonical=vec(CAN), rejected=vec(REJ)),
                   next_acc))

# ---------- assemble ----------
def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    acc = json.load(open(os.path.join(base, "..", "workloads", "W2", "acceptance.json"),
                         encoding="utf-8"))
    types = "\n".join([
        s("type", RAW, s("record",
                         s("field", "id", ty("string")),
                         s("field", "name", ty("string")),
                         s("field", "quantity", ty("string")),
                         s("field", "unit", ty("string")),
                         s("field", "unit_price", ty("string")),
                         s("field", "currency", ty("string")))),
        s("type", CAN, s("record",
                         s("field", "id", ty("string")),
                         s("field", "name", ty("string")),
                         s("field", "quantity", ty("f64")),
                         s("field", "unit", ty("string")),
                         s("field", "unit_price_cents", ty("i64")),
                         s("field", "currency", ty("string")),
                         s("field", "total_cents", ty("i64")))),
        s("type", REJ, s("record",
                         s("field", "id", ty("string")),
                         s("field", "reason", ty("string")))),
        s("type", NORM, s("record",
                          s("field", "canonical", "(vec %s)" % CAN),
                          s("field", "rejected", "(vec %s)" % REJ))),
        s("type", DEC, s("record",
                         s("field", "ipart", ty("i64")),
                         s("field", "fpart", ty("i64")),
                         s("field", "flen", ty("i64")))),
    ])
    fns = "\n".join([
        h_lower_char(), h_lower(), h_trim_collapse(), h_pow10(),
        h_parse_parts(), h_quantity_value(), h_total_cents(), h_price_cents(),
        h_in_set(), h_unit_canonical(), h_currency_canonical(),
        h_compute_error(), h_normalize_item(), h_normalize_items(),
    ])
    tests = []
    for c in acc["cases"]:
        items = []
        for it in c["input"]["items"]:
            items.append(record(RAW,
                                id=string_lit(it["id"]),
                                name=string_lit(it["name"]),
                                quantity=string_lit(it["quantity"]),
                                unit=string_lit(it["unit"]),
                                unit_price=string_lit(it["unit_price"]),
                                currency=string_lit(it["currency"])))
        call_expr = call("normalize_items", vec(RAW, *items))
        exp = c["expected"]
        can = [record(CAN,
                      id=string_lit(x["id"]), name=string_lit(x["name"]),
                      quantity=s("float", str(x["quantity"])),
                      unit=string_lit(x["unit"]),
                      unit_price_cents=int_lit(x["unit_price_cents"]),
                      currency=string_lit(x["currency"]),
                      total_cents=int_lit(x["total_cents"])) for x in exp["canonical"]]
        rej = [record(REJ, id=string_lit(x["id"]), reason=string_lit(x["reason"]))
               for x in exp["rejected"]]
        expected = record(NORM, canonical=vec(CAN, *can), rejected=vec(REJ, *rej))
        tests.append(s("test", c["id"].lower().replace("-", "_"),
                       s("body", binop("==", call_expr, expected))))
    module = s("module",
               s("name", '"w2_normalizer"'),
               s("version", '"0.1.0"'),
               "(cap io)",
               s("export", "normalize_items"),
               types, fns, *tests)
    out = os.path.join(base, "W2", "w2.alva")
    header = (";; W2 — Invoice Line-Item Normalizer (frozen SPEC)\n"
              ";; Implementation in frozen System L (cd73ae8).\n"
              ";; Generated deterministically by tools/build_w2.py + acceptance.json.\n")
    open(out, "w", encoding="utf-8").write(header + module + "\n")
    print("wrote", out, "tests:", len(tests))

if __name__ == "__main__":
    main()

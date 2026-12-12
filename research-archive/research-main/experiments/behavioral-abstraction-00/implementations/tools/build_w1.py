#!/usr/bin/env python3
"""Build complete w1.alva (logic + generated acceptance tests) with a
balanced S-expression builder; no manual paren counting."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import (s, atom, string_lit, int_lit, ref, field, vec, record, let,
                  if3, fold, append, get, len_, concat, to_string, sort,
                  call, ok, err, binop, and2, or2, not_, fn)

ORDER = "Order"
DAY = "ScheduledDay"
RESULT = "ScheduleResult"
DSTATE = "DayState"
PSTATE = "PlacementState"

def order_record(o):
    return record(ORDER,
                  id=string_lit(o["id"]),
                  priority=int_lit(o["priority"]),
                  due_date=string_lit(o["due_date"]),
                  duration_days=int_lit(o["duration_days"]),
                  requested_by=string_lit(o["requested_by"]))

def day_record(d):
    ids = [string_lit(x) for x in d["order_ids"]]
    return record(DAY, day=int_lit(d["day"]),
                  order_ids=vec("(prim string)", *ids))

def result_lit(r):
    if "error" in r:
        return err(string_lit(r["error"]))
    days = [day_record(d) for d in r["schedule"]]
    uns = [string_lit(x) for x in r["unscheduled"]]
    return ok(record(RESULT,
                     schedule=vec(DAY, *days),
                     unscheduled=vec("(prim string)", *uns)))

def ty_prim(t):
    return "(prim %s)" % t

# ---------- helpers ----------
def h_sort_key(o):
    return concat(concat(to_string(field(ref("o"), "priority")),
                         field(ref("o"), "due_date")),
                  field(ref("o"), "id"))

def h_key_index(key, orders):
    body = if3(
        and2(binop("==", ref("acc"), int_lit(-1)),
             binop("==", ref("key"),
                   call("sort_key", get(ref("orders"), ref("i"))))),
        ref("i"), ref("acc"))
    return fn("key_index", [("key", "(prim string)"), ("orders", "(vec %s)" % ORDER)],
              "(prim i64)",
              fold("i", int_lit(0), len_(ref("orders")), "acc", "(prim i64)",
                   int_lit(-1), body))

def h_sorted_orders():
    keys = fold("i", int_lit(0), len_(ref("orders")), "acc", "(vec (prim string))",
                vec("(prim string)"),
                append(ref("acc"), call("sort_key", get(ref("orders"), ref("i")))))
    sk = "sk"
    inner = fold("j", int_lit(0), len_(ref(sk)), "acc", "(vec %s)" % ORDER,
                 vec(ORDER),
                 append(ref("acc"), get(ref("orders"),
                                        call("key_index", get(ref(sk), ref("j")),
                                             ref("orders")))))
    return fn("sorted_orders", [("orders", "(vec %s)" % ORDER)],
              "(vec %s)" % ORDER,
              let("keys", keys, let("sk", sort(ref("keys")), inner)))

def h_first_fit():
    cond = and2(binop("==", ref("acc"), int_lit(-1)),
                binop("<=", binop("+", field(get(ref("days"), ref("i")), "load"),
                                  ref("duration")),
                      ref("capacity")))
    return fn("first_fit_index",
              [("days", "(vec %s)" % DSTATE), ("duration", "(prim i64)"),
               ("capacity", "(prim i64)")],
              "(prim i64)",
              fold("i", int_lit(0), len_(ref("days")), "acc", "(prim i64)",
                   int_lit(-1), if3(cond, ref("i"), ref("acc"))))

def h_update_day_at():
    day = get(ref("days"), ref("i"))
    updated = s("record-update", DSTATE, day,
                s("load", binop("+", field(day, "load"),
                                field(ref("order"), "duration_days"))),
                s("order_ids", append(field(day, "order_ids"),
                                      field(ref("order"), "id"))))
    body = if3(binop("==", ref("i"), ref("idx")),
               append(ref("acc"), updated),
               append(ref("acc"), day))
    return fn("update_day_at",
              [("days", "(vec %s)" % DSTATE), ("idx", "(prim i64)"),
               ("order", ORDER)],
              "(vec %s)" % DSTATE,
              fold("i", int_lit(0), len_(ref("days")), "acc", "(vec %s)" % DSTATE,
                   vec(DSTATE), body))

def h_place_one():
    fit = "fit"
    ok_branch = record(PSTATE, days=field(ref("state"), "days"),
                       unscheduled=append(field(ref("state"), "unscheduled"),
                                          field(ref("order"), "id")))
    placed = record(PSTATE,
                    days=call("update_day_at", field(ref("state"), "days"),
                              ref(fit), ref("order")),
                    unscheduled=field(ref("state"), "unscheduled"))
    return fn("place_one",
              [("state", PSTATE), ("order", ORDER), ("capacity", "(prim i64)")],
              PSTATE,
              let(fit, call("first_fit_index",
                            field(ref("state"), "days"),
                            field(ref("order"), "duration_days"),
                            ref("capacity")),
                  if3(binop("==", ref(fit), int_lit(-1)), ok_branch, placed)))

def h_has_dup_id():
    body = if3(binop("==", ref("acc"), s("bool", "true")),
               s("bool", "true"),
               binop("==", field(get(ref("orders"), ref("j")), "id"), ref("id")))
    return fn("has_dup_id",
              [("id", "(prim string)"), ("upto", "(prim i64)"),
               ("orders", "(vec %s)" % ORDER)],
              "(prim bool)",
              fold("j", int_lit(0), ref("upto"), "acc", "(prim bool)",
                   s("bool", "false"), body))

def h_validate():
    o = get(ref("orders"), ref("i"))
    body = if3(not_(binop("==", ref("acc"), string_lit(""))), ref("acc"),
               if3(binop("<", field(o, "duration_days"), int_lit(1)),
                   string_lit("invalid duration_days"),
                   if3(or2(binop("<", field(o, "priority"), int_lit(1)),
                           binop(">", field(o, "priority"), int_lit(5))),
                       string_lit("invalid priority"),
                       if3(call("has_dup_id", field(o, "id"), ref("i"),
                                ref("orders")),
                           string_lit("duplicate id"), ref("acc")))))
    return fn("validate_orders", [("orders", "(vec %s)" % ORDER)],
              "(prim string)",
              fold("i", int_lit(0), len_(ref("orders")), "acc", "(prim string)",
                   string_lit(""), body))

def h_schedule():
    days0 = fold("d", int_lit(0), ref("horizon"), "acc", "(vec %s)" % DSTATE,
                 vec(DSTATE),
                 append(ref("acc"),
                        record(DSTATE, day=binop("+", ref("d"), int_lit(1)),
                               load=int_lit(0),
                               order_ids=vec("(prim string)"))))
    sorted_ = "sorted"
    st = "st"
    acc0 = record(PSTATE, days=ref("days0"), unscheduled=vec("(prim string)"))
    placement = fold("j", int_lit(0), len_(ref(sorted_)), "acc", PSTATE, acc0,
                     call("place_one", ref("acc"),
                          get(ref(sorted_), ref("j")), ref("capacity")))
    sched = fold("d", int_lit(0), ref("horizon"), "acc", "(vec %s)" % DAY, vec(DAY),
                 append(ref("acc"),
                        record(DAY, day=binop("+", ref("d"), int_lit(1)),
                               order_ids=field(
                                   get(field(ref(st), "days"), ref("d")),
                                   "order_ids"))))
    result = ok(record(RESULT, schedule=sched,
                       unscheduled=field(ref(st), "unscheduled")))
    body = if3(binop("<", ref("capacity"), int_lit(1)),
               err(string_lit("invalid capacity_per_day")),
               if3(binop("<", ref("horizon"), int_lit(1)),
                   err(string_lit("invalid horizon_days")),
                   let("vmsg", call("validate_orders", ref("orders")),
                       if3(not_(binop("==", ref("vmsg"), string_lit(""))),
                           err(ref("vmsg")),
                           let("days0", days0,
                               let("sorted", call("sorted_orders", ref("orders")),
                                   let("st", placement, result)))))))
    return fn("schedule_orders",
              [("orders", "(vec %s)" % ORDER), ("capacity", "(prim i64)"),
               ("horizon", "(prim i64)")],
              "(result %s (prim string))" % RESULT, body)

# ---------- assemble ----------
def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    acc = json.load(open(os.path.join(base, "..", "workloads", "W1", "acceptance.json"),
                         encoding="utf-8"))
    types = "\n".join([
        s("type", ORDER, s("record",
                           s("field", "id", "(prim string)"),
                           s("field", "priority", "(prim i64)"),
                           s("field", "due_date", "(prim string)"),
                           s("field", "duration_days", "(prim i64)"),
                           s("field", "requested_by", "(prim string)"))),
        s("type", DAY, s("record",
                         s("field", "day", "(prim i64)"),
                         s("field", "order_ids", "(vec (prim string))"))),
        s("type", RESULT, s("record",
                            s("field", "schedule", "(vec %s)" % DAY),
                            s("field", "unscheduled", "(vec (prim string))"))),
        s("type", DSTATE, s("record",
                            s("field", "day", "(prim i64)"),
                            s("field", "load", "(prim i64)"),
                            s("field", "order_ids", "(vec (prim string))"))),
        s("type", PSTATE, s("record",
                            s("field", "days", "(vec %s)" % DSTATE),
                            s("field", "unscheduled", "(vec (prim string))"))),
    ])
    fns = "\n".join([
        fn("sort_key", [("o", ORDER)], "(prim string)", h_sort_key(ref("o"))),
        h_key_index("key", "orders"),
        h_sorted_orders(),
        h_first_fit(),
        h_update_day_at(),
        h_place_one(),
        h_has_dup_id(),
        h_validate(),
        h_schedule(),
    ])
    tests = []
    for c in acc["cases"]:
        inp = c["input"]
        orders = [order_record(o) for o in inp["orders"]]
        call_expr = call("schedule_orders",
                         vec(ORDER, *orders),
                         int_lit(inp["capacity_per_day"]),
                         int_lit(inp["horizon_days"]))
        test_name = c["id"].lower().replace("-", "_")
        tests.append(s("test", test_name, s("body",
                                            binop("==", call_expr,
                                                  result_lit(c["expected"])))))
    module = s("module",
               s("name", '"w1_scheduler"'),
               s("version", '"0.1.0"'),
               "(cap io)",
               s("export", "schedule_orders"),
               types, fns, *tests)
    out = os.path.join(base, "W1", "w1.alva")
    header = (";; W1 — Maintenance Work-Order Priority Scheduler (frozen SPEC)\n"
              ";; Implementation in frozen System L (cd73ae8).\n"
              ";; Generated deterministically by tools/build_w1.py + acceptance.json.\n")
    open(out, "w", encoding="utf-8").write(header + module + "\n")
    print("wrote", out, "tests:", len(tests))

if __name__ == "__main__":
    main()

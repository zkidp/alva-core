#!/usr/bin/env python3
"""Build complete w3.alva (logic + generated acceptance tests)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import (s, string_lit, int_lit, ref, field, vec, record, let, if3,
                  fold, append, get, len_, concat, to_string, sort, call, ok,
                  err, binop, and2, or2, not_, fn)

TICKET = "Ticket"
ROUTE = "Route"
REJ = "Rejected"
RES = "RouterResult"

def ty(t):
    return "(prim %s)" % t

def eq_any(s_, xs):
    expr = None
    for x in xs:
        expr = or2(binop("==", s_, string_lit(x)), expr if expr else s("bool", "false"))
    return expr

def h_validate():
    t = ref("t")
    checks = [
        (binop("==", field(t, "id"), string_lit("")), "invalid_id"),
        (not_(eq_any(field(t, "ticket_type"), ["incident", "request", "change"])), "invalid_type"),
        (not_(eq_any(field(t, "severity"), ["low", "medium", "high", "critical"])), "invalid_severity"),
        (not_(eq_any(field(t, "product"), ["billing", "api", "web", "mobile", "core"])), "invalid_product"),
        (not_(eq_any(field(t, "customer_tier"), ["standard", "premium", "enterprise"])), "invalid_tier"),
        (and2(field(t, "contract_required"),
              binop("==", field(t, "customer_tier"), string_lit("standard"))), "contract_missing"),
    ]
    expr = string_lit("")
    for cond, msg in reversed(checks):
        expr = if3(cond, string_lit(msg), expr)
    body = expr
    return fn("validate", [("t", TICKET)], ty("string"), body)

def h_severity_rank():
    s_ = field(ref("t"), "severity")
    return fn("severity_rank", [("t", TICKET)], ty("i64"),
              if3(binop("==", s_, string_lit("critical")), int_lit(1),
                  if3(binop("==", s_, string_lit("high")), int_lit(2),
                      if3(binop("==", s_, string_lit("medium")), int_lit(3),
                          if3(binop("==", s_, string_lit("low")), int_lit(4),
                              int_lit(0))))))

def h_queue_of():
    t = ref("t")
    sev = field(t, "severity")
    typ = field(t, "ticket_type")
    return fn("queue_of", [("t", TICKET)], ty("string"),
              if3(binop("==", sev, string_lit("critical")), string_lit("sev1"),
                  if3(and2(binop("==", typ, string_lit("incident")),
                           binop("==", sev, string_lit("high"))),
                      string_lit("sev2"),
                      if3(binop("==", typ, string_lit("incident")),
                          string_lit("ops"),
                          if3(binop("==", typ, string_lit("request")),
                              string_lit("requests"),
                              string_lit("change"))))))

def h_priority_of():
    t = ref("t")
    base = call("severity_rank", t)
    tier = field(t, "customer_tier")
    reduced = if3(or2(binop("==", tier, string_lit("premium")),
                      binop("==", tier, string_lit("enterprise"))),
                  binop("-", base, int_lit(1)),
                  base)
    return fn("priority_of", [("t", TICKET)], ty("i64"),
              if3(binop("<", reduced, int_lit(1)), int_lit(1), reduced))

def h_route_key():
    r = ref("r")
    return fn("route_key", [("r", ROUTE)], ty("string"),
              concat(to_string(field(r, "priority")), field(r, "id")))

def h_key_index():
    body = if3(and2(binop("==", ref("acc"), int_lit(-1)),
                    binop("==", ref("key"),
                          call("route_key", get(ref("routes"), ref("i"))))),
               ref("i"), ref("acc"))
    return fn("key_index", [("key", ty("string")), ("routes", "(vec %s)" % ROUTE)],
              ty("i64"),
              fold("i", int_lit(0), len_(ref("routes")), "acc", ty("i64"),
                   int_lit(-1), body))

def h_sorted_routes():
    keys = fold("i", int_lit(0), len_(ref("routes")), "acc", "(vec (prim string))",
                vec("(prim string)"),
                append(ref("acc"), call("route_key", get(ref("routes"), ref("i")))))
    inner = fold("j", int_lit(0), len_(ref("sk")), "acc", "(vec %s)" % ROUTE,
                 vec(ROUTE),
                 append(ref("acc"), get(ref("routes"),
                                        call("key_index", get(ref("sk"), ref("j")),
                                             ref("routes")))))
    return fn("sorted_routes", [("routes", "(vec %s)" % ROUTE)],
              "(vec %s)" % ROUTE,
              let("keys", keys,
                  let("sk", sort(ref("keys")), inner)))

def h_route_one():
    t = ref("t")
    v = call("validate", t)
    return fn("route_one", [("t", TICKET)],
              "(result %s (prim string))" % ROUTE,
              let("v", v,
                  if3(not_(binop("==", ref("v"), string_lit(""))),
                      err(ref("v")),
                      ok(record(ROUTE,
                                id=field(t, "id"),
                                queue=call("queue_of", t),
                                priority=call("priority_of", t))))))

def h_route_all():
    t = get(ref("tickets"), ref("i"))
    r = call("route_one", t)
    acc_c = ref("acc")
    next_acc = if3(s("is-ok", r),
                   record(RES,
                          routes=append(field(acc_c, "routes"), s("unwrap", r)),
                          rejected=field(acc_c, "rejected")),
                   record(RES,
                          routes=field(acc_c, "routes"),
                          rejected=append(field(acc_c, "rejected"),
                                          record(REJ, id=field(t, "id"),
                                                 reason=s("err-value", r)))))
    body = fold("i", int_lit(0), len_(ref("tickets")), "acc", RES,
                record(RES, routes=vec(ROUTE), rejected=vec(REJ)),
                next_acc)
    return fn("route_all", [("tickets", "(vec %s)" % TICKET)], RES,
              let("st", body,
                  record(RES,
                         routes=call("sorted_routes", field(ref("st"), "routes")),
                         rejected=field(ref("st"), "rejected"))))

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    acc = json.load(open(os.path.join(base, "..", "workloads", "W3", "acceptance.json"),
                         encoding="utf-8"))
    types = "\n".join([
        s("type", TICKET, s("record",
                            s("field", "id", ty("string")),
                            s("field", "ticket_type", ty("string")),
                            s("field", "severity", ty("string")),
                            s("field", "product", ty("string")),
                            s("field", "customer_tier", ty("string")),
                            s("field", "contract_required", ty("bool")))),
        s("type", ROUTE, s("record",
                           s("field", "id", ty("string")),
                           s("field", "queue", ty("string")),
                           s("field", "priority", ty("i64")))),
        s("type", REJ, s("record",
                         s("field", "id", ty("string")),
                         s("field", "reason", ty("string")))),
        s("type", RES, s("record",
                         s("field", "routes", "(vec %s)" % ROUTE),
                         s("field", "rejected", "(vec %s)" % REJ))),
    ])
    fns = "\n".join([
        h_validate(), h_severity_rank(), h_queue_of(), h_priority_of(),
        h_route_key(), h_key_index(), h_sorted_routes(), h_route_one(),
        h_route_all(),
    ])
    tests = []
    for c in acc["cases"]:
        ts = [record(TICKET,
                     id=string_lit(x["id"]),
                     ticket_type=string_lit(x["type"]),
                     severity=string_lit(x["severity"]),
                     product=string_lit(x["product"]),
                     customer_tier=string_lit(x["customer_tier"]),
                     contract_required=s("bool", "true" if x["contract_required"] else "false"))
              for x in c["input"]["tickets"]]
        exp = c["expected"]
        routes = [record(ROUTE, id=string_lit(x["id"]),
                         queue=string_lit(x["queue"]),
                         priority=int_lit(x["priority"])) for x in exp["routes"]]
        rej = [record(REJ, id=string_lit(x["id"]), reason=string_lit(x["reason"]))
               for x in exp["rejected"]]
        expected = record(RES, routes=vec(ROUTE, *routes), rejected=vec(REJ, *rej))
        tests.append(s("test", c["id"].lower().replace("-", "_"),
                       s("body", binop("==", call("route_all", vec(TICKET, *ts)),
                                       expected))))
    module = s("module",
               s("name", '"w3_router"'),
               s("version", '"0.1.0"'),
               "(cap io)",
               s("export", "route_all"),
               types, fns, *tests)
    out = os.path.join(base, "W3", "w3.alva")
    header = (";; W3 — Support-Ticket Router (frozen SPEC)\n"
              ";; Implementation in frozen System L (cd73ae8).\n"
              ";; Generated deterministically by tools/build_w3.py + acceptance.json.\n")
    open(out, "w", encoding="utf-8").write(header + module + "\n")
    print("wrote", out, "tests:", len(tests))

if __name__ == "__main__":
    main()

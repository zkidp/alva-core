#!/usr/bin/env python3
"""Build complete w4.alva (logic + generated acceptance tests)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import (s, string_lit, int_lit, ref, field, vec, record, let, if3,
                  fold, append, get, len_, concat, sort, call, ok, binop,
                  and2, or2, not_, fn)

EV = "Event"
SUM = "Summary"
AGG = "AggregateResult"
SEEN = "SeenState"

def ty(t):
    return "(prim %s)" % t

def eq_any(s_, xs):
    expr = None
    for x in xs:
        expr = or2(binop("==", s_, string_lit(x)), expr if expr else s("bool", "false"))
    return expr

def h_valid():
    e = ref("e")
    body = and2(and2(s("is-ok", s("parse-int", field(e, "ts"))),
                     not_(binop("==", field(e, "service"), string_lit("")))),
                and2(eq_any(field(e, "level"),
                            ["debug", "info", "warn", "error", "critical"]),
                     not_(binop("==", field(e, "message_id"), string_lit("")))))
    return fn("valid", [("e", EV)], ty("bool"), body)

def h_key_of():
    e = ref("e")
    return fn("key_of", [("e", EV)], ty("string"),
              concat(concat(concat(field(e, "service"), string_lit("|")),
                            concat(field(e, "level"), string_lit("|"))),
                     field(e, "message_id")))

def h_ts_of():
    return fn("ts_of", [("e", EV)], ty("i64"),
              s("unwrap", s("parse-int", field(ref("e"), "ts"))))

def h_contains_str():
    body = s("any", "x", ref("list"), binop("==", ref("x"), ref("s")))
    return fn("contains_str", [("s", ty("string")), ("list", "(vec (prim string))")],
              ty("bool"), body)

def h_unique_keys():
    e = get(ref("events"), ref("i"))
    body = if3(and2(call("valid", e),
                    not_(call("contains_str", call("key_of", e),
                              ref("acc")))),
               append(ref("acc"), call("key_of", e)),
               ref("acc"))
    return fn("unique_keys", [("events", "(vec %s)" % EV)],
              "(vec (prim string))",
              fold("i", int_lit(0), len_(ref("events")), "acc",
                   "(vec (prim string))", vec("(prim string)"), body))

def h_total_for():
    e = get(ref("events"), ref("i"))
    body = if3(and2(call("valid", e),
                    binop("==", call("key_of", e), ref("key"))),
               binop("+", ref("acc"), int_lit(1)),
               ref("acc"))
    return fn("total_for", [("events", "(vec %s)" % EV), ("key", ty("string"))],
              ty("i64"),
              fold("i", int_lit(0), len_(ref("events")), "acc", ty("i64"),
                   int_lit(0), body))

def h_distinct_for():
    e = get(ref("events"), ref("i"))
    matches = and2(call("valid", e),
                   binop("==", call("key_of", e), ref("key")))
    body = if3(and2(matches,
                    not_(call("contains_str", field(e, "payload"),
                              field(ref("acc"), "seen")))),
               record(SEEN,
                      seen=append(field(ref("acc"), "seen"),
                                  field(e, "payload")),
                      count=binop("+", field(ref("acc"), "count"), int_lit(1))),
               ref("acc"))
    return fn("distinct_for", [("events", "(vec %s)" % EV), ("key", ty("string"))],
              SEEN,
              fold("i", int_lit(0), len_(ref("events")), "acc", SEEN,
                   record(SEEN, seen=vec("(prim string)"), count=int_lit(0)),
                   body))

def h_bounds_for(kind):
    e = get(ref("events"), ref("i"))
    ts = call("ts_of", e)
    matches = and2(call("valid", e),
                   binop("==", call("key_of", e), ref("key")))
    if kind == "first":
        update = if3(binop("==", ref("acc"), int_lit(-1)), ts,
                     if3(binop("<", ts, ref("acc")), ts, ref("acc")))
    else:
        update = if3(binop("==", ref("acc"), int_lit(-1)), ts,
                     if3(binop(">", ts, ref("acc")), ts, ref("acc")))
    body = if3(matches, update, ref("acc"))
    return fn("first_ts_for" if kind == "first" else "last_ts_for",
              [("events", "(vec %s)" % EV), ("key", ty("string"))],
              ty("i64"),
              fold("i", int_lit(0), len_(ref("events")), "acc", ty("i64"),
                   int_lit(-1), body))

def h_summary_for():
    d = call("distinct_for", ref("events"), ref("key"))
    return fn("summary_for", [("events", "(vec %s)" % EV), ("key", ty("string"))],
              SUM,
              let("d", d,
                  record(SUM,
                         key=ref("key"),
                         total_events=call("total_for", ref("events"), ref("key")),
                         distinct_payloads=field(ref("d"), "count"),
                         first_ts=call("first_ts_for", ref("events"), ref("key")),
                         last_ts=call("last_ts_for", ref("events"), ref("key")))))

def h_sorted_summaries():
    keys = fold("i", int_lit(0), len_(ref("sums")), "acc", "(vec (prim string))",
                vec("(prim string)"),
                append(ref("acc"), field(get(ref("sums"), ref("i")), "key")))
    idx = fold("j", int_lit(0), len_(ref("sk")), "acc", ty("i64"), int_lit(-1),
               if3(and2(binop("==", ref("acc"), int_lit(-1)),
                        binop("==", ref("k"),
                              field(get(ref("sums"), ref("j")), "key"))),
                   ref("j"), ref("acc")))
    inner = fold("j", int_lit(0), len_(ref("sk")), "acc", "(vec %s)" % SUM,
                 vec(SUM),
                 let("k", get(ref("sk"), ref("j")),
                     let("ix", fold("m", int_lit(0), len_(ref("sums")), "acc2",
                                    ty("i64"), int_lit(-1),
                                    if3(and2(binop("==", ref("acc2"), int_lit(-1)),
                                             binop("==", ref("k"),
                                                   field(get(ref("sums"), ref("m")),
                                                         "key"))),
                                        ref("m"), ref("acc2"))),
                         append(ref("acc"),
                                get(ref("sums"), ref("ix"))))))
    return fn("sorted_summaries", [("sums", "(vec %s)" % SUM)],
              "(vec %s)" % SUM,
              let("keys", keys,
                  let("sk", sort(ref("keys")), inner)))

def h_summarize():
    keys = call("unique_keys", ref("events"))
    sums = fold("i", int_lit(0), len_(ref("keys")), "acc", "(vec %s)" % SUM,
                vec(SUM),
                append(ref("acc"),
                       call("summary_for", ref("events"),
                            get(ref("keys"), ref("i")))))
    dropped = fold("i", int_lit(0), len_(ref("events")), "acc", ty("i64"),
                   int_lit(0),
                   if3(not_(call("valid", get(ref("events"), ref("i")))),
                       binop("+", ref("acc"), int_lit(1)),
                       ref("acc")))
    return fn("summarize", [("events", "(vec %s)" % EV)], AGG,
              let("keys", keys,
                  let("sums", sums,
                      let("dropped", dropped,
                          record(AGG,
                                 summaries=call("sorted_summaries", ref("sums")),
                                 dropped=ref("dropped"))))))

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    acc = json.load(open(os.path.join(base, "..", "workloads", "W4", "acceptance.json"),
                         encoding="utf-8"))
    types = "\n".join([
        s("type", EV, s("record",
                        s("field", "ts", ty("string")),
                        s("field", "service", ty("string")),
                        s("field", "level", ty("string")),
                        s("field", "message_id", ty("string")),
                        s("field", "payload", ty("string")))),
        s("type", SUM, s("record",
                         s("field", "key", ty("string")),
                         s("field", "total_events", ty("i64")),
                         s("field", "distinct_payloads", ty("i64")),
                         s("field", "first_ts", ty("i64")),
                         s("field", "last_ts", ty("i64")))),
        s("type", AGG, s("record",
                         s("field", "summaries", "(vec %s)" % SUM),
                         s("field", "dropped", ty("i64")))),
        s("type", SEEN, s("record",
                          s("field", "seen", "(vec (prim string))"),
                          s("field", "count", ty("i64")))),
    ])
    fns = "\n".join([
        h_valid(), h_key_of(), h_ts_of(), h_contains_str(), h_unique_keys(),
        h_total_for(), h_distinct_for(), h_bounds_for("first"),
        h_bounds_for("last"), h_summary_for(), h_sorted_summaries(),
        h_summarize(),
    ])
    tests = []
    for c in acc["cases"]:
        evs = [record(EV,
                      ts=string_lit(str(x["ts"])),
                      service=string_lit(x["service"]),
                      level=string_lit(x["level"]),
                      message_id=string_lit(x["message_id"]),
                      payload=string_lit(x["payload"])) for x in c["input"]["events"]]
        exp = c["expected"]
        sums = [record(SUM,
                       key=string_lit(x["key"]),
                       total_events=int_lit(x["total_events"]),
                       distinct_payloads=int_lit(x["distinct_payloads"]),
                       first_ts=int_lit(x["first_ts"]),
                       last_ts=int_lit(x["last_ts"])) for x in exp["summaries"]]
        expected = record(AGG, summaries=vec(SUM, *sums),
                          dropped=int_lit(exp["dropped"]))
        tests.append(s("test", c["id"].lower().replace("-", "_"),
                       s("body", binop("==", call("summarize", vec(EV, *evs)),
                                       expected))))
    module = s("module",
               s("name", '"w4_aggregator"'),
               s("version", '"0.1.0"'),
               "(cap io)",
               s("export", "summarize"),
               types, fns, *tests)
    out = os.path.join(base, "W4", "w4.alva")
    header = (";; W4 — Event-Log Aggregator with Deduplication (frozen SPEC)\n"
              ";; Implementation in frozen System L (cd73ae8).\n"
              ";; Generated deterministically by tools/build_w4.py + acceptance.json.\n")
    open(out, "w", encoding="utf-8").write(header + module + "\n")
    print("wrote", out, "tests:", len(tests))

if __name__ == "__main__":
    main()

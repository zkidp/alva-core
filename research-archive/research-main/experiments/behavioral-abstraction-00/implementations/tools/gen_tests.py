#!/usr/bin/env python3
"""Generate Alva (test ...) defs from frozen acceptance.json for W1-W4.

Deterministic JSON -> Alva literal conversion per workload. The generated
tests assert `actual == expected` and run under `alva build --test`.
"""
import json, sys, os


def q(s):
    return json.dumps(s)


def alva_string(s):
    return "(string %s)" % q(s)


def alva_int(n):
    return "(int %d)" % n


def alva_vec(ty, items):
    return "(vec %s %s)" % (ty, " ".join(items))


def alva_record(ty, fields):
    return "(record %s %s)" % (ty, " ".join("(%s %s)" % (k, v) for k, v in fields))


# ---------- W1 ----------

def w1_order(o):
    return alva_record("Order", [
        ("id", alva_string(o["id"])),
        ("priority", alva_int(o["priority"])),
        ("due_date", alva_string(o["due_date"])),
        ("duration_days", alva_int(o["duration_days"])),
        ("requested_by", alva_string(o["requested_by"])),
    ])


def w1_day(d):
    ids = " ".join(alva_string(x) for x in d["order_ids"])
    return alva_record("ScheduledDay", [
        ("day", alva_int(d["day"])),
        ("order_ids", "(vec (prim string) %s)" % ids if ids else "(vec (prim string))"),
    ])


def w1_result(r):
    if "error" in r:
        return "(err %s)" % alva_string(r["error"])
    days = " ".join(w1_day(d) for d in r["schedule"])
    uns = " ".join(alva_string(x) for x in r["unscheduled"])
    schedule = "(vec ScheduledDay %s)" % days if days else "(vec ScheduledDay)"
    unscheduled = "(vec (prim string) %s)" % uns if uns else "(vec (prim string))"
    return "(ok (record ScheduleResult (schedule %s) (unscheduled %s)))" % (schedule, unscheduled)


def gen_w1(acc, out):
    data = json.load(open(acc, encoding="utf-8"))
    lines = []
    for c in data["cases"]:
        inp = c["input"]
        orders = " ".join(w1_order(o) for o in inp["orders"])
        orders_lit = "(vec Order %s)" % orders if orders else "(vec Order)"
        call = "(call schedule_orders %s %s %s)" % (
            orders_lit, alva_int(inp["capacity_per_day"]), alva_int(inp["horizon_days"]))
        body = "(== %s %s)" % (call, w1_result(c["expected"]))
        lines.append("  (test %s\n    (body %s))" % (c["id"], body))
    src = open(acc.replace("acceptance.json", "w1.alva").replace("\\", "/"), encoding="utf-8").read()
    return src, lines


def assemble(src, lines, out):
    marker = ";;__TESTS__"
    assert marker in src, "missing test marker in logic source"
    final = src.replace(marker, "\n".join(lines), 1)
    open(out, "w", encoding="utf-8").write(final)
    print("wrote", out, "with", len(lines), "tests")


if __name__ == "__main__":
    w = sys.argv[1]
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    acc = os.path.join(base, "..", "workloads", w, "acceptance.json")
    if w == "W1":
        src = open(os.path.join(base, "W1", "w1.alva"), encoding="utf-8").read()
        data = json.load(open(acc, encoding="utf-8"))
        lines = []
        for c in data["cases"]:
            inp = c["input"]
            orders = " ".join(w1_order(o) for o in inp["orders"])
            orders_lit = "(vec Order %s)" % orders if orders else "(vec Order)"
            call = "(call schedule_orders %s %s %s)" % (
                orders_lit, alva_int(inp["capacity_per_day"]), alva_int(inp["horizon_days"]))
            body = "(== %s %s)" % (call, w1_result(c["expected"]))
            lines.append("  (test %s\n    (body %s))" % (c["id"], body))
        assemble(src, lines, os.path.join(base, "W1", "w1.alva"))
    else:
        raise SystemExit("generator for %s not implemented yet" % w)

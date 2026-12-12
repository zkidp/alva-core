#!/usr/bin/env python3
"""Scaffold A09-A11 + A12R HIGH-batch authoring files (cross-module fixtures,
canonical TEXT solutions, wrong variants, checkspecs, metadata).

A12-original is intentionally NOT scaffolded: the mechanical capability
probe showed the current AEP operation set cannot change a parameter's
type (params are slots; no op mutates slot types; parameter revisions are
not addressable), so that task class is not FULL-authorable. Per the review
rule it is retained as a capability-gap record (CHECKPOINT-HIGH.md,
TASK-SUBSTITUTION-AMENDMENT-01.md). A12R (cross-module guard/policy
propagation) is the single frozen replacement, probe-gated PASS before
authoring.
"""

import json
import os


def check_balanced(name, text):
    depth = 0
    in_str = False
    i = 0
    while i < len(text):
        ch = text[i]
        if in_str:
            if ch == '"' and text[i - 1] != "\\":
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                raise SystemExit("UNBALANCED %s: extra ')'" % name)
        i += 1
    if depth != 0:
        raise SystemExit("UNBALANCED %s: depth %d" % (name, depth))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTH = os.path.join(ROOT, "tasks", "authoring")


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def alva_toml(name, mods):
    lines = ['[project]', 'name = "%s"' % name, '', '[modules]']
    for m in mods:
        lines.append('"%s" = "src/%s.alva"' % (m, m))
    return "\n".join(lines) + "\n"


def dep(mods):
    return "\n".join('(dep "%s" "0.1.0")' % m for m in mods) + "\n"


TASKS = {
    "A09": {
        "module": "a09",
        "title": "cross-module function rename",
        "affordance": "APPLICABLE (rename_entity)",
        "coordination": {"fan_out": 4, "affected_modules": 2,
                         "dependent_sites": 4, "level": "high"},
        "modules": ["core", "app"],
        "files": {
            "core": '(module\n  (name "core")\n  (version "0.1.0")\n'
                    '  (export emit)\n'
                    '  (fn emit (params (param x (prim i64))) '
                    '(returns (prim i64)) (pure) (body (ref x))))\n',
            "app": ('(module\n  (name "app")\n  (version "0.1.0")\n' +
                    dep(["core"]) +
                    '  (export run1 run2 run3 run4)\n'
                    '  (fn run1 (params) (returns (prim i64)) (pure) '
                    '(body (call core.emit (int 1))))\n'
                    '  (fn run2 (params) (returns (prim i64)) (pure) '
                    '(body (call core.emit (int 2))))\n'
                    '  (fn run3 (params) (returns (prim i64)) (pure) '
                    '(body (call core.emit (int 3))))\n'
                    '  (fn run4 (params) (returns (prim i64)) (pure) '
                    '(body (call core.emit (int 4)))))\n'),
        },
        "text_solution": {
            "core": '(module\n  (name "core")\n  (version "0.1.0")\n'
                    '  (export publish)\n'
                    '  (fn publish (params (param x (prim i64))) '
                    '(returns (prim i64)) (pure) (body (ref x))))\n',
            "app": ('(module\n  (name "app")\n  (version "0.1.0")\n' +
                    dep(["core"]) +
                    '  (export run1 run2 run3 run4)\n'
                    '  (fn run1 (params) (returns (prim i64)) (pure) '
                    '(body (call core.publish (int 1))))\n'
                    '  (fn run2 (params) (returns (prim i64)) (pure) '
                    '(body (call core.publish (int 2))))\n'
                    '  (fn run3 (params) (returns (prim i64)) (pure) '
                    '(body (call core.publish (int 3))))\n'
                    '  (fn run4 (params) (returns (prim i64)) (pure) '
                    '(body (call core.publish (int 4)))))\n'),
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["core.emit", "core.publish", "app.run1",
                                "app.run2", "app.run3", "app.run4"],
            "structural": [
                {"kind": "entity_absent", "entity": "core.emit"},
                {"kind": "entity_exists", "entity": "core.publish"},
                {"kind": "body_call_count", "function": "app.run1",
                 "call_name": "core.emit", "count": 0},
                {"kind": "body_call_exists", "function": "app.run1",
                 "call_name": "core.publish"},
                {"kind": "body_call_count", "function": "app.run2",
                 "call_name": "core.emit", "count": 0},
                {"kind": "body_call_exists", "function": "app.run2",
                 "call_name": "core.publish"},
                {"kind": "body_call_count", "function": "app.run3",
                 "call_name": "core.emit", "count": 0},
                {"kind": "body_call_exists", "function": "app.run3",
                 "call_name": "core.publish"},
                {"kind": "body_call_count", "function": "app.run4",
                 "call_name": "core.emit", "count": 0},
                {"kind": "body_call_exists", "function": "app.run4",
                 "call_name": "core.publish"},
            ],
        },
        "functions": ["core.emit", "app.run1", "app.run2", "app.run3",
                      "app.run4"],
    },
    "A10": {
        "module": "a10",
        "title": "API evolution: add parameter across two modules",
        "affordance": "APPLICABLE (migrate_signature)",
        "coordination": {"fan_out": 4, "affected_modules": 3,
                         "dependent_sites": 5, "level": "high"},
        "modules": ["core", "app1", "app2"],
        "files": {
            "core": '(module\n  (name "core")\n  (version "0.1.0")\n'
                    '  (export save)\n'
                    '  (fn save (params (param x (prim i64))) '
                    '(returns (prim i64)) (pure) (body (ref x))))\n',
            "app1": ('(module\n  (name "app1")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export run1 run2)\n'
                     '  (fn run1 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 1))))\n'
                     '  (fn run2 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 2)))))\n'),
            "app2": ('(module\n  (name "app2")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export run3 run4)\n'
                     '  (fn run3 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 3))))\n'
                     '  (fn run4 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 4)))))\n'),
        },
        "text_solution": {
            "core": ('(module\n  (name "core")\n  (version "0.1.0")\n'
                     '  (export save)\n'
                     '  (fn save (params\n'
                     '      (param x (prim i64))\n'
                     '      (param retries (prim i64)))\n'
                     '    (returns (prim i64)) (pure) (body (ref x))))\n'),
            "app1": ('(module\n  (name "app1")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export run1 run2)\n'
                     '  (fn run1 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 1) (int 1))))\n'
                     '  (fn run2 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 2) (int 1)))))\n'),
            "app2": ('(module\n  (name "app2")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export run3 run4)\n'
                     '  (fn run3 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 3) (int 1))))\n'
                     '  (fn run4 (params) (returns (prim i64)) (pure) '
                     '(body (call core.save (int 4) (int 1)))))\n'),
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["core.save", "app1.run1", "app1.run2",
                                "app2.run3", "app2.run4"],
            "structural": [
                {"kind": "has_param", "function": "core.save",
                 "param": "retries", "type": "(prim i64)"},
                {"kind": "call_arg_count", "function": "app1.run1",
                 "call_name": "core.save", "args": 2},
                {"kind": "call_arg_literal", "function": "app1.run1",
                 "call_name": "core.save", "arg_index": 1, "value": 1},
                {"kind": "call_arg_count", "function": "app1.run2",
                 "call_name": "core.save", "args": 2},
                {"kind": "call_arg_literal", "function": "app1.run2",
                 "call_name": "core.save", "arg_index": 1, "value": 1},
                {"kind": "call_arg_count", "function": "app2.run3",
                 "call_name": "core.save", "args": 2},
                {"kind": "call_arg_literal", "function": "app2.run3",
                 "call_name": "core.save", "arg_index": 1, "value": 1},
                {"kind": "call_arg_count", "function": "app2.run4",
                 "call_name": "core.save", "args": 2},
                {"kind": "call_arg_literal", "function": "app2.run4",
                 "call_name": "core.save", "arg_index": 1, "value": 1},
            ],
        },
        "functions": ["core.save", "app1.run1", "app1.run2", "app2.run3",
                      "app2.run4"],
    },
    "A11": {
        "module": "a11",
        "title": "data-model propagation across modules",
        "affordance": "NEUTRAL",
        "coordination": {"fan_out": 5, "affected_modules": 2,
                         "dependent_sites": 6, "level": "high"},
        "modules": ["core", "svc"],
        "files": {
            "core": ('(module\n  (name "core")\n  (version "0.1.0")\n'
                     '  (export Request new_request)\n\n'
                     '  (type Request\n    (record\n'
                     '      (field name (prim string))))\n\n'
                     '  (fn new_request\n    (params (param name (prim string)))\n'
                     '    (returns Request)\n    (pure)\n'
                     '    (body (record Request (name (ref name)))))\n'
                     ')\n'),
            "svc": ('(module\n  (name "svc")\n  (version "0.1.0")\n' +
                    dep(["core"]) +
                    '  (export consume1 consume2 consume3 consume4)\n\n'
                    '  (fn consume1\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (call len (field (ref req) "name"))))\n\n'
                    '  (fn consume2\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (call len (field (ref req) "name"))))\n\n'
                    '  (fn consume3\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (call len (field (ref req) "name"))))\n\n'
                    '  (fn consume4\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (call len (field (ref req) "name")))))\n'),
        },
        "text_solution": {
            "core": ('(module\n  (name "core")\n  (version "0.1.0")\n'
                     '  (export Request new_request)\n\n'
                     '  (type Request\n    (record\n'
                     '      (field name (prim string))\n'
                     '      (field timeout (prim i64))))\n\n'
                     '  (fn new_request\n    (params (param name (prim string)))\n'
                     '    (returns Request)\n    (pure)\n'
                     '    (body (record Request (name (ref name)) '
                     '(timeout (int 1)))))\n'
                     ')\n'),
            "svc": ('(module\n  (name "svc")\n  (version "0.1.0")\n' +
                    dep(["core"]) +
                    '  (export consume1 consume2 consume3 consume4)\n\n'
                    '  (fn consume1\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (field (ref req) "timeout")))\n\n'
                    '  (fn consume2\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (field (ref req) "timeout")))\n\n'
                    '  (fn consume3\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (field (ref req) "timeout")))\n\n'
                    '  (fn consume4\n    (params (param req core.Request))\n'
                    '    (returns (prim i64))\n    (pure)\n'
                    '    (body (field (ref req) "timeout"))))\n'),
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["core.new_request", "svc.consume1",
                                "svc.consume2", "svc.consume3",
                                "svc.consume4"],
            "structural": [
                {"kind": "body_literal_values", "function": "core.new_request",
                 "values": [1]},
                {"kind": "body_call_count", "function": "svc.consume1",
                 "call_name": "len", "count": 0},
                {"kind": "body_contains_kind", "function": "svc.consume1",
                 "node_kind": "field"},
                {"kind": "body_call_count", "function": "svc.consume2",
                 "call_name": "len", "count": 0},
                {"kind": "body_contains_kind", "function": "svc.consume2",
                 "node_kind": "field"},
                {"kind": "body_call_count", "function": "svc.consume3",
                 "call_name": "len", "count": 0},
                {"kind": "body_contains_kind", "function": "svc.consume3",
                 "node_kind": "field"},
                {"kind": "body_call_count", "function": "svc.consume4",
                 "call_name": "len", "count": 0},
                {"kind": "body_contains_kind", "function": "svc.consume4",
                 "node_kind": "field"},
            ],
        },
        "functions": ["core.new_request", "svc.consume1", "svc.consume2",
                      "svc.consume3", "svc.consume4"],
    },
    "A12R": {
        "module": "a12r",
        "title": "cross-module guard/policy propagation",
        "affordance": "NEUTRAL",
        "coordination": {"fan_out": 4, "affected_modules": 3,
                         "dependent_sites": 5, "level": "high"},
        "modules": ["core", "app1", "app2"],
        "files": {
            "core": ('(module\n  (name "core")\n  (version "0.1.0")\n'
                     '  (export check)\n'
                     '  (fn check\n    (params (param x (prim i64)))\n'
                     '    (returns (prim bool))\n    (pure)\n'
                     '    (body (>= (ref x) (int 1))))\n'
                     ')\n'),
            "app1": ('(module\n  (name "app1")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export guard1 guard2)\n'
                     '  (fn guard1 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 1))))\n'
                     '  (fn guard2 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 1)))))\n'),
            "app2": ('(module\n  (name "app2")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export guard3 guard4)\n'
                     '  (fn guard3 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 1))))\n'
                     '  (fn guard4 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 1)))))\n'),
        },
        "text_solution": {
            "core": ('(module\n  (name "core")\n  (version "0.1.0")\n'
                     '  (export check)\n'
                     '  (fn check\n    (params (param x (prim i64)))\n'
                     '    (returns (prim bool))\n    (pure)\n'
                     '    (body (>= (ref x) (int 0))))\n'
                     ')\n'),
            "app1": ('(module\n  (name "app1")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export guard1 guard2)\n'
                     '  (fn guard1 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 0))))\n'
                     '  (fn guard2 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 0)))))\n'),
            "app2": ('(module\n  (name "app2")\n  (version "0.1.0")\n' +
                     dep(["core"]) +
                     '  (export guard3 guard4)\n'
                     '  (fn guard3 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 0))))\n'
                     '  (fn guard4 (params (param x (prim i64))) '
                     '(returns (prim bool)) (pure) '
                     '(body (>= (ref x) (int 0)))))\n'),
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["core.check", "app1.guard1", "app1.guard2",
                                "app2.guard3", "app2.guard4"],
            "structural": [
                {"kind": "body_literal_values", "function": "core.check",
                 "values": [0]},
                {"kind": "body_literal_values", "function": "app1.guard1",
                 "values": [0]},
                {"kind": "body_literal_values", "function": "app1.guard2",
                 "values": [0]},
                {"kind": "body_literal_values", "function": "app2.guard3",
                 "values": [0]},
                {"kind": "body_literal_values", "function": "app2.guard4",
                 "values": [0]},
            ],
        },
        "functions": ["core.check", "app1.guard1", "app1.guard2",
                      "app2.guard3", "app2.guard4"],
    },
}


def _w_a09(files, wid):
    core, app = files["core"], files["app"]
    if wid == "w1":
        # missed run4: definition + exports + 3 callers updated
        core2 = core.replace("(export emit)", "(export publish)", 1).replace(
            "(fn emit ", "(fn publish ", 1)
        app2 = app.replace("(call core.emit (int 1))",
                           "(call core.publish (int 1))", 1).replace(
            "(call core.emit (int 2))", "(call core.publish (int 2))", 1
        ).replace("(call core.emit (int 3))", "(call core.publish (int 3))", 1)
        return {"core": core2, "app": app2}
    # renamed a different function (app.run1 -> app.run1x), core unchanged
    app2 = app.replace("(fn run1\n", "(fn run1x\n", 1).replace(
        "(export run1 run2 run3 run4)", "(export run1x run2 run3 run4)", 1)
    return {"core": core, "app": app2}


def _w_a10(files, wid):
    core, app1, app2 = files["core"], files["app1"], files["app2"]
    core2 = core.replace(
        "(fn save (params (param x (prim i64)))",
        "(fn save (params (param x (prim i64)) (param retries (prim i64)))",
        1)
    if wid == "w1":
        # missed the entire app2 module
        app1b = app1.replace("(call core.save (int 1))",
                             "(call core.save (int 1) (int 1))", 1).replace(
            "(call core.save (int 2))", "(call core.save (int 2) (int 1))", 1)
        return {"core": core2, "app1": app1b, "app2": app2}
    # wrong arg value at app1.run1 (retries = 2)
    app1b = app1.replace("(call core.save (int 1))",
                         "(call core.save (int 1) (int 2))", 1).replace(
        "(call core.save (int 2))", "(call core.save (int 2) (int 1))", 1)
    app2b = app2.replace("(call core.save (int 3))",
                         "(call core.save (int 3) (int 1))", 1).replace(
        "(call core.save (int 4))", "(call core.save (int 4) (int 1))", 1)
    return {"core": core2, "app1": app1b, "app2": app2b}


def _w_a11(files, wid):
    core, svc = files["core"], files["svc"]
    core2 = core.replace(
        "(field name (prim string))))",
        "(field name (prim string))\n      (field timeout (prim i64))))", 1)
    if wid == "w1":
        # type + constructor updated; consumers unchanged (still len(name))
        core2 = core2.replace(
            '(body (record Request (name (ref name))))',
            '(body (record Request (name (ref name)) (timeout (int 1))))', 1)
        return {"core": core2, "svc": svc}
    # consumers return the wrong field (name, a string -> type error)
    svc2 = svc.replace('(call len (field (ref req) "name"))',
                       '(field (ref req) "name")')
    return {"core": core2, "svc": svc2}


def _w_a12r(files, wid):
    core, app1, app2 = files["core"], files["app1"], files["app2"]
    core2 = core.replace("(int 1)", "(int 0)", 1)
    if wid == "w1":
        # only core.check updated; the four guard sites not synced
        return {"core": core2, "app1": app1, "app2": app2}
    # core + app1 updated; app2 (guard3/guard4) missed
    app1b = app1.replace("(int 1)", "(int 0)")
    return {"core": core2, "app1": app1b, "app2": app2}


WRONG_BUILDERS = {
    "A09": _w_a09, "A10": _w_a10, "A11": _w_a11, "A12R": _w_a12r,
}
WRONG_DESC = {
    "A09": {"w1": "missed a caller (run4 still core.emit)",
            "w2": "renamed a different function (app.run1 -> run1x)"},
    "A10": {"w1": "missed the entire app2 module",
            "w2": "wrong arg value at app1.run1 (retries = 2)"},
    "A11": {"w1": "consumers unchanged (still len(name))",
            "w2": "consumers read wrong field (name, string -> type error)"},
    "A12R": {"w1": "only core.check updated; four guard sites not synced",
             "w2": "core + app1 updated; app2 (guard3/guard4) missed"},
}


def main():
    for tid, t in TASKS.items():
        base = os.path.join(AUTH, tid)
        for mod in t["modules"]:
            check_balanced(mod + " fixture", t["files"][mod])
            check_balanced(mod + " solution", t["text_solution"][mod])
            write(os.path.join(base, "fixture", "src", mod + ".alva"),
                  t["files"][mod])
            write(os.path.join(base, "solutions", "text", "src", mod + ".alva"),
                  t["text_solution"][mod])
        write(os.path.join(base, "fixture", "alva.toml"),
              alva_toml(t["module"], t["modules"]))
        write(os.path.join(base, "solutions", "text", "alva.toml"),
              alva_toml(t["module"], t["modules"]))
        for wid in ("w1", "w2"):
            w = WRONG_BUILDERS[tid](t["files"], wid)
            for mod, code in w.items():
                check_balanced(mod + " wrong " + wid, code)
                write(os.path.join(base, "wrong", wid, "src", mod + ".alva"),
                      code)
            write(os.path.join(base, "wrong", wid, "alva.toml"),
                  alva_toml(t["module"], t["modules"]))
        write(os.path.join(base, "checkspec.json"),
              json.dumps(t["checkspec"], indent=2) + "\n")
        write(os.path.join(base, "metadata.json"),
              json.dumps({
                  "task_id": tid,
                  "module": t["module"],
                  "title": t["title"],
                  "affordance": t["affordance"],
                  "coordination": t["coordination"],
                  "modules": t["modules"],
                  "functions": t["functions"],
                  "wrong_variants": WRONG_DESC[tid],
              }, indent=2) + "\n")
        print("scaffolded", tid)
    print("done ->", AUTH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

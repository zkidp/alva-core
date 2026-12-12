#!/usr/bin/env python3
"""Scaffold A05-A08 MID-batch authoring files (fixtures, canonical TEXT
solutions, wrong variants, checkspecs, metadata)."""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTH = os.path.join(ROOT, "tasks", "authoring")


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def alva_toml(name):
    return ('[project]\nname = "%s"\n\n[modules]\n"%s" = "src/main.alva"\n'
            % (name, name))


TASKS = {
    "A05": {
        "module": "a05",
        "title": "add parameter, two callers, one module",
        "affordance": "APPLICABLE (migrate_signature)",
        "coordination": {"fan_out": 2, "affected_modules": 1,
                         "dependent_sites": 3, "level": "mid"},
        "fixture": """(module
  (name "a05")
  (version "0.1.0")
  (export save run1 run2)

  (fn save
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (call save (int 1))))

  (fn run2
    (params)
    (returns (prim i64))
    (pure)
    (body (call save (int 2)))))
""",
        "text_solution": """(module
  (name "a05")
  (version "0.1.0")
  (export save run1 run2)

  (fn save
    (params
      (param x (prim i64))
      (param scale (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (call save (int 1) (int 1))))

  (fn run2
    (params)
    (returns (prim i64))
    (pure)
    (body (call save (int 2) (int 1)))))
""",
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a05.save", "a05.run1", "a05.run2"],
            "structural": [
                {"kind": "has_param", "function": "a05.save",
                 "param": "scale", "type": "(prim i64)"},
                {"kind": "call_arg_count", "function": "a05.run1",
                 "call_name": "save", "args": 2},
                {"kind": "call_arg_literal", "function": "a05.run1",
                 "call_name": "save", "arg_index": 1, "value": 1},
                {"kind": "call_arg_count", "function": "a05.run2",
                 "call_name": "save", "args": 2},
                {"kind": "call_arg_literal", "function": "a05.run2",
                 "call_name": "save", "arg_index": 1, "value": 1},
            ],
        },
        "functions": ["a05.save", "a05.run1", "a05.run2"],
    },
    "A06": {
        "module": "a06",
        "title": "rename a function called from three sites",
        "affordance": "APPLICABLE (rename_entity)",
        "coordination": {"fan_out": 3, "affected_modules": 1,
                         "dependent_sites": 3, "level": "mid"},
        "fixture": """(module
  (name "a06")
  (version "0.1.0")
  (export run apply1 apply2 apply3)

  (fn run
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x)))

  (fn apply1
    (params)
    (returns (prim i64))
    (pure)
    (body (call run (int 1))))

  (fn apply2
    (params)
    (returns (prim i64))
    (pure)
    (body (call run (int 2))))

  (fn apply3
    (params)
    (returns (prim i64))
    (pure)
    (body (call run (int 3)))))
""",
        "text_solution": """(module
  (name "a06")
  (version "0.1.0")
  (export exec apply1 apply2 apply3)

  (fn exec
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x)))

  (fn apply1
    (params)
    (returns (prim i64))
    (pure)
    (body (call exec (int 1))))

  (fn apply2
    (params)
    (returns (prim i64))
    (pure)
    (body (call exec (int 2))))

  (fn apply3
    (params)
    (returns (prim i64))
    (pure)
    (body (call exec (int 3)))))
""",
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a06.run", "a06.exec", "a06.apply1",
                                "a06.apply2", "a06.apply3"],
            "structural": [
                {"kind": "entity_absent", "entity": "a06.run"},
                {"kind": "entity_exists", "entity": "a06.exec"},
                {"kind": "body_call_count", "function": "a06.apply1",
                 "call_name": "run", "count": 0},
                {"kind": "body_call_exists", "function": "a06.apply1",
                 "call_name": "exec"},
                {"kind": "body_call_count", "function": "a06.apply2",
                 "call_name": "run", "count": 0},
                {"kind": "body_call_exists", "function": "a06.apply2",
                 "call_name": "exec"},
                {"kind": "body_call_count", "function": "a06.apply3",
                 "call_name": "run", "count": 0},
                {"kind": "body_call_exists", "function": "a06.apply3",
                 "call_name": "exec"},
            ],
        },
        "functions": ["a06.run", "a06.apply1", "a06.apply2", "a06.apply3"],
    },
    "A07": {
        "module": "a07",
        "title": "propagate an effect to two callers",
        "affordance": "APPLICABLE (set_effect)",
        "coordination": {"fan_out": 2, "affected_modules": 1,
                         "dependent_sites": 3, "level": "mid"},
        "fixture": """(module
  (name "a07")
  (version "0.1.0")
  (cap io)
  (export emit run1 run2)

  (fn emit
    (params)
    (returns (prim i64))
    (pure)
    (body (int 1)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (call emit)))

  (fn run2
    (params)
    (returns (prim i64))
    (pure)
    (body (call emit))))
""",
        "text_solution": """(module
  (name "a07")
  (version "0.1.0")
  (cap io)
  (export emit run1 run2)

  (fn emit
    (params)
    (returns (prim i64))
    (eff io)
    (body (int 1)))

  (fn run1
    (params)
    (returns (prim i64))
    (eff io)
    (body (call emit)))

  (fn run2
    (params)
    (returns (prim i64))
    (eff io)
    (body (call emit))))
""",
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a07.emit", "a07.run1", "a07.run2"],
            "structural": [
                {"kind": "function_effect", "function": "a07.emit",
                 "effect": "io"},
                {"kind": "function_effect", "function": "a07.run1",
                 "effect": "io"},
                {"kind": "function_effect", "function": "a07.run2",
                 "effect": "io"},
            ],
        },
        "functions": ["a07.emit", "a07.run1", "a07.run2"],
    },
    "A08": {
        "module": "a08",
        "title": "add a record field, two constructors",
        "affordance": "NEUTRAL",
        "coordination": {"fan_out": 2, "affected_modules": 1,
                         "dependent_sites": 3, "level": "mid"},
        "fixture": """(module
  (name "a08")
  (version "0.1.0")
  (export Config default_config make_config)

  (type Config
    (record
      (field flag (prim i64))))

  (fn default_config
    (params)
    (returns Config)
    (pure)
    (body (record Config (flag (int 1)))))

  (fn make_config
    (params (param x (prim i64)))
    (returns Config)
    (pure)
    (body (record Config (flag (ref x))))))
""",
        "text_solution": """(module
  (name "a08")
  (version "0.1.0")
  (export Config default_config make_config)

  (type Config
    (record
      (field flag (prim i64))
      (field retries (prim i64))))

  (fn default_config
    (params)
    (returns Config)
    (pure)
    (body (record Config (flag (int 1)) (retries (int 1)))))

  (fn make_config
    (params (param x (prim i64)))
    (returns Config)
    (pure)
    (body (record Config (flag (ref x)) (retries (int 1))))))
""",
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a08.default_config", "a08.make_config"],
            "structural": [
                {"kind": "body_literal_values", "function": "a08.default_config",
                 "values": [1, 1]},
                {"kind": "body_literal_values", "function": "a08.make_config",
                 "values": [1]},
            ],
        },
        "functions": ["a08.default_config", "a08.make_config"],
    },
}


WRONG_BUILDERS = {}


def _w_a05(f, wid):
    if wid == "w1":
        # missed a caller: run2 still has 1 argument
        return (f.replace("(params (param x (prim i64)))",
                          "(params (param x (prim i64)) (param scale (prim i64)))", 1)
                .replace("(body (call save (int 1)))",
                         "(body (call save (int 1) (int 1)))", 1))
    # caller argument value wrong: run1 new arg = 2
    return (f.replace("(params (param x (prim i64)))",
                      "(params (param x (prim i64)) (param scale (prim i64)))", 1)
            .replace("(body (call save (int 1)))",
                     "(body (call save (int 1) (int 2)))", 1)
            .replace("(call save (int 2))", "(call save (int 2) (int 1))", 1))


def _w_a06(f, wid):
    if wid == "w1":
        # renamed definition + two callers, missed apply2
        return (f.replace("(fn run\n", "(fn exec\n", 1)
                .replace("(export run apply1 apply2 apply3)",
                         "(export exec apply1 apply2 apply3)", 1)
                .replace("(body (call run (int 1)))",
                         "(body (call exec (int 1)))", 1)
                .replace("(body (call run (int 3)))",
                         "(body (call exec (int 3)))", 1))
    # renamed a different function (apply1 -> apply1x), run unchanged
    return (f.replace("(fn apply1\n", "(fn apply1x\n", 1)
            .replace("(export run apply1 apply2 apply3)",
                     "(export run apply1x apply2 apply3)", 1))


def _w_a07(f, wid):
    if wid == "w1":
        # callee only: emit io, callers stay pure
        return f.replace(
            "  (fn emit\n    (params)\n    (returns (prim i64))\n    (pure)",
            "  (fn emit\n    (params)\n    (returns (prim i64))\n    (eff io)",
            1)
    # wrong function: run1 io, emit stays pure
    return f.replace(
        "  (fn run1\n    (params)\n    (returns (prim i64))\n    (pure)",
        "  (fn run1\n    (params)\n    (returns (prim i64))\n    (eff io)",
        1)


def _w_a08(f, wid):
    if wid == "w1":
        # field added to type, default_config updated, make_config missed
        return (f.replace("(field flag (prim i64))",
                          "(field flag (prim i64)) (field retries (prim i64))", 1)
                .replace("(body (record Config (flag (int 1))))",
                         "(body (record Config (flag (int 1)) (retries (int 1))))", 1))
    # field added, both constructors set retries = 2
    return (f.replace("(field flag (prim i64))",
                      "(field flag (prim i64)) (field retries (prim i64))", 1)
            .replace("(body (record Config (flag (int 1))))",
                     "(body (record Config (flag (int 1)) (retries (int 2))))", 1)
            .replace("(record Config (flag (ref x)))",
                     "(record Config (flag (ref x)) (retries (int 2)))", 1))


WRONG_BUILDERS.update({
    "A05": _w_a05, "A06": _w_a06, "A07": _w_a07, "A08": _w_a08,
})


WRONG_DESC = {
    "A05": {"w1": "missed a caller (run2 not migrated)",
            "w2": "caller argument value wrong (run1 new arg = 2)"},
    "A06": {"w1": "old symbol residual (apply2 still calls run)",
            "w2": "renamed a different function (apply1 -> apply1x)"},
    "A07": {"w1": "callee only (callers not propagated)",
            "w2": "wrong function (run1 io, emit stays pure)"},
    "A08": {"w1": "one constructor missed (make_config)",
            "w2": "field added but value wrong (retries = 2)"},
}


def main():
    for tid, t in TASKS.items():
        base = os.path.join(AUTH, tid)
        write(os.path.join(base, "fixture", "src", "main.alva"), t["fixture"])
        write(os.path.join(base, "fixture", "alva.toml"),
              alva_toml(t["module"]))
        write(os.path.join(base, "solutions", "text", "main.alva"),
              t["text_solution"])
        for wid in ("w1", "w2"):
            write(os.path.join(base, "wrong", wid, "main.alva"),
                  WRONG_BUILDERS[tid](t["fixture"], wid))
        write(os.path.join(base, "checkspec.json"),
              json.dumps(t["checkspec"], indent=2) + "\n")
        write(os.path.join(base, "metadata.json"),
              json.dumps({
                  "task_id": tid,
                  "module": t["module"],
                  "title": t["title"],
                  "affordance": t["affordance"],
                  "coordination": t["coordination"],
                  "functions": t["functions"],
                  "wrong_variants": WRONG_DESC[tid],
              }, indent=2) + "\n")
        print("scaffolded", tid)
    print("done ->", AUTH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

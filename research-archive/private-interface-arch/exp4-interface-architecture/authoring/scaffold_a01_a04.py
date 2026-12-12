#!/usr/bin/env python3
"""Scaffold A01-A04 LOW-batch authoring files (fixtures, canonical TEXT
solutions, wrong variants, checkspecs, metadata).

A02 was redefined from 'local parameter rename' to 'effect declaration
change' after the mechanical capability test showed rename_entity does NOT
naturally support parameter entities (see TASK-CARDS.md). This keeps the
LOW batch authorable in all four arms and restores a 6th
AFFORDANCE-APPLICABLE task (set_effect).
"""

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
    "A01": {
        "module": "a01",
        "title": "single-local literal change",
        "affordance": "NEUTRAL",
        "coordination": {"fan_out": 1, "affected_modules": 1,
                         "dependent_sites": 1, "level": "low"},
        "fixture": """(module
  (name "a01")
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
    (body (call save (int 3)))))
""",
        "text_solution": """(module
  (name "a01")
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
    (body (call save (int 2))))

  (fn run2
    (params)
    (returns (prim i64))
    (pure)
    (body (call save (int 3)))))
""",
        "wrong": {
            "w1": "changed run1 to 3 instead of 2",
            "w2": "changed run2 to 2, left run1 at 1",
        },
        "wrong_text": {
            "w1": "(body (call save (int 3)))\n\n  (fn run2",
            "w2": "(body (call save (int 1)))\n\n  (fn run2",
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a01.run1"],
            "structural": [
                {"kind": "call_arg_literal", "function": "a01.run1",
                 "call_name": "save", "arg_index": 0, "value": 2},
                {"kind": "call_arg_literal", "function": "a01.run2",
                 "call_name": "save", "arg_index": 0, "value": 3},
            ],
        },
        "functions": ["a01.save", "a01.run1", "a01.run2"],
    },
    "A02": {
        "module": "a02",
        "title": "effect declaration change (pure -> io)",
        "affordance": "APPLICABLE (set_effect)",
        "coordination": {"fan_out": 1, "affected_modules": 1,
                         "dependent_sites": 1, "level": "low"},
        "fixture": """(module
  (name "a02")
  (version "0.1.0")
  (cap io)
  (export emit run1)

  (fn emit
    (params)
    (returns (prim i64))
    (pure)
    (body (int 1)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (int 2))))
""",
        "text_solution": """(module
  (name "a02")
  (version "0.1.0")
  (cap io)
  (export emit run1)

  (fn emit
    (params)
    (returns (prim i64))
    (eff io)
    (body (int 1)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (int 2))))
""",
        "wrong": {
            "w1": "no change (emit stays pure)",
            "w2": "declared io on run1 instead of emit",
        },
        "wrong_text": {
            "w1": "(eff io)\n    (body (int 1)))",
            "w2": "(pure)\n    (body (int 1)))\n\n  (fn run1",
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a02.emit"],
            "structural": [
                {"kind": "function_effect", "function": "a02.emit",
                 "effect": "io"},
                {"kind": "function_effect", "function": "a02.run1",
                 "effect": "pure"},
            ],
        },
        "functions": ["a02.emit", "a02.run1"],
    },
    "A03": {
        "module": "a03",
        "title": "add pure helper and change one call site",
        "affordance": "NEUTRAL",
        "coordination": {"fan_out": 1, "affected_modules": 1,
                         "dependent_sites": 2, "level": "low"},
        "fixture": """(module
  (name "a03")
  (version "0.1.0")
  (export save run1)

  (fn save
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (call save (int 1)))))
""",
        "text_solution": """(module
  (name "a03")
  (version "0.1.0")
  (export save run1)

  (fn save
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x)))

  (fn run1
    (params)
    (returns (prim i64))
    (pure)
    (body (call inc (int 1))))

  (fn inc
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (+ (ref x) (int 1)))))
""",
        "wrong": {
            "w1": "inc added but run1 still calls save(1)",
            "w2": "run1 calls inc(1) but inc body returns just x",
        },
        "wrong_text": {
            "w1": "(body (call save (int 1))))",
            "w2": "(body (ref x)))\n",
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a03.inc", "a03.run1"],
            "structural": [
                {"kind": "entity_exists", "entity": "a03.inc"},
                {"kind": "body_call_exists", "function": "a03.run1",
                 "call_name": "inc"},
                {"kind": "body_call_count", "function": "a03.run1",
                 "call_name": "save", "count": 0},
                {"kind": "body_literal_values", "function": "a03.inc",
                 "values": [1]},
            ],
        },
        "functions": ["a03.save", "a03.run1"],
    },
    "A04": {
        "module": "a04",
        "title": "change leaf return expression to x + x",
        "affordance": "NEUTRAL",
        "coordination": {"fan_out": 1, "affected_modules": 1,
                         "dependent_sites": 1, "level": "low"},
        "fixture": """(module
  (name "a04")
  (version "0.1.0")
  (export double)

  (fn double
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (ref x))))
""",
        "text_solution": """(module
  (name "a04")
  (version "0.1.0")
  (export double)

  (fn double
    (params (param x (prim i64)))
    (returns (prim i64))
    (pure)
    (body (+ (ref x) (ref x)))))
""",
        "wrong": {
            "w1": "no change (double still returns x)",
            "w2": "double returns x + 1 instead of x + x",
        },
        "wrong_text": {
            "w1": "(body (ref x))))",
            "w2": "(body (+ (ref x) (int 1)))))",
        },
        "checkspec": {
            "build_test": False,
            "allowed_touched": ["a04.double"],
            "structural": [
                {"kind": "body_contains_kind", "function": "a04.double",
                 "node_kind": "binary"},
                {"kind": "body_literal_values", "function": "a04.double",
                 "values": []},
            ],
        },
        "functions": ["a04.double"],
    },
}


def main():
    for tid, t in TASKS.items():
        base = os.path.join(AUTH, tid)
        write(os.path.join(base, "fixture", "src", "main.alva"), t["fixture"])
        write(os.path.join(base, "fixture", "alva.toml"),
              alva_toml(t["module"]))
        write(os.path.join(base, "solutions", "text", "main.alva"),
              t["text_solution"])
        for wid, wtext in t["wrong_text"].items():
            # wrong variants: start from the FIXTURE and apply the deltas
            write(os.path.join(base, "wrong", wid, "main.alva"),
                  build_wrong(t["fixture"], wtext, wid, tid))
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
                  "wrong_variants": t["wrong"],
              }, indent=2) + "\n")
        print("scaffolded", tid)
    print("done ->", AUTH)
    return 0


def build_wrong(fixture, marker, wid, tid):
    """Wrong variants are constructed per task with explicit transforms;
    implemented in the per-task blocks below for clarity and correctness.
    The `marker` is not used generically; see TASKS['A0X']['wrong_build'].
    """
    builder = WRONG_BUILDERS[tid]
    return builder(fixture, wid)


def _w_a01(f, wid):
    if wid == "w1":
        return f.replace("(call save (int 1))", "(call save (int 3))", 1)
    return f.replace("(call save (int 3))", "(call save (int 2))", 1)


def _w_a02(f, wid):
    if wid == "w1":
        return f  # unchanged
    return f.replace(
        "  (fn emit\n    (params)\n    (returns (prim i64))\n    (pure)",
        "  (fn emit\n    (params)\n    (returns (prim i64))\n    (pure)",
        1).replace(
        "  (fn run1\n    (params)\n    (returns (prim i64))\n    (pure)",
        "  (fn run1\n    (params)\n    (returns (prim i64))\n    (eff io)",
        1)


def _w_a03(f, wid):
    if wid == "w1":
        # add inc but leave run1 unchanged
        return f.replace(
            "    (body (call save (int 1)))))\n",
            "    (body (call save (int 1))))\n\n"
            "  (fn inc\n    (params (param x (prim i64)))\n"
            "    (returns (prim i64))\n    (pure)\n"
            "    (body (+ (ref x) (int 1)))))\n")
    # run1 calls inc(1) but inc body returns just x
    return f.replace(
        "    (body (call save (int 1)))))\n",
        "    (body (call inc (int 1))))\n\n"
        "  (fn inc\n    (params (param x (prim i64)))\n"
        "    (returns (prim i64))\n    (pure)\n"
        "    (body (ref x))))\n")


def _w_a04(f, wid):
    if wid == "w1":
        return f  # unchanged
    return f.replace("(body (ref x))", "(body (+ (ref x) (int 1)))", 1)


WRONG_BUILDERS = {
    "A01": _w_a01, "A02": _w_a02, "A03": _w_a03, "A04": _w_a04,
}


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Independent model-visible writer-intent renderer for SS3 R1."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ss3_r1_intention_oracle_builder import derive_intent, project_features


def line(item: dict) -> str:
    kind = item["kind"]
    if kind == "record_field_value":
        return f"change record field {item['field']} from {item['old']} to {item['new']}"
    if kind == "rename":
        return f"rename entity {item['old']} to {item['new']} and update affected references"
    if kind == "signature":
        return f"change signature of {item['function']} from arity {item['old']} to {item['new']} and update affected callers"
    if kind == "effect":
        return f"change effect/contract of {item['function']} from {item['old']} to {item['new']} and propagate required capabilities"
    if kind == "precondition":
        return f"change contract precondition of {item['function']} from x >= {item['old']} to x >= {item['new']}"
    if kind == "function_output":
        return f"change function {item['function']} semantic output at input 0 from {item['old']} to {item['new']}"
    if kind == "additive_contribution":
        return f"add independently observable contribution {item['value']} to the body result of {item['function']}"
    if kind == "caller_argument":
        old = ", ".join(str(x[1]) for x in item["old_args"])
        new = ", ".join(str(x[1]) for x in item["new_args"])
        return f"change caller {item['function']} semantic input to {item['target']} from ({old}) to ({new})"
    raise ValueError("unsupported intent")


def render(p0: Path, target: Path) -> str:
    intent = derive_intent(project_features(p0), project_features(target))
    return "Implement only the following requested change in your isolated workspace:\n\n" + "\n".join("- " + line(item) for item in intent) + "\n\nDo not inspect or depend on the other writer's subtask.\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--p0", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(render(args.p0, args.target).encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

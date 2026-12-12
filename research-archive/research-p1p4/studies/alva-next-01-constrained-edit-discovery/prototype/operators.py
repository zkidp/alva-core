"""Deterministic research-side constrained-edit prototypes.

The graph deliberately models the minimum ALVA concepts needed to test the
mechanical/semantic boundary: stable entity ids, references, imports, call
arguments, enum matches, typed holes, revision binding, and atomic publish.
"""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


@dataclass
class Program:
    functions: dict[str, dict] = field(default_factory=dict)
    calls: list[dict] = field(default_factory=list)
    imports: list[dict] = field(default_factory=list)
    enums: dict[str, list[str]] = field(default_factory=dict)
    matches: list[dict] = field(default_factory=list)
    holes: list[dict] = field(default_factory=list)

    @property
    def revision(self) -> str:
        return hashlib.sha256(canonical(self.to_dict())).hexdigest()

    def to_dict(self) -> dict:
        return {
            "functions": self.functions,
            "calls": self.calls,
            "imports": self.imports,
            "enums": self.enums,
            "matches": self.matches,
            "holes": self.holes,
        }


class Store:
    def __init__(self, program: Program):
        self.current = copy.deepcopy(program)

    def _begin(self, base_revision: str) -> Program:
        if base_revision != self.current.revision:
            raise ValueError("STALE_REVISION")
        return copy.deepcopy(self.current)

    def _publish(self, candidate: Program, fail_validation: bool = False) -> dict:
        if fail_validation:
            return {"ok": False, "error": "VALIDATION_FAILED", "revision": self.current.revision}
        problems = validate(candidate)
        if problems:
            return {"ok": False, "error": "STRUCTURAL_INVALID", "problems": problems, "revision": self.current.revision}
        self.current = candidate
        return {"ok": True, "revision": self.current.revision}

    def rename_entity_safe(self, base_revision: str, entity: str, new_name: str, fail_validation: bool = False) -> dict:
        c = self._begin(base_revision)
        if entity not in c.functions:
            return {"ok": False, "error": "UNKNOWN_ENTITY", "revision": self.current.revision}
        spec = c.functions.pop(entity)
        target = entity.rsplit(".", 1)[0] + "." + new_name
        spec["name"] = new_name
        c.functions[target] = spec
        updates = 1
        for edge in c.calls:
            if edge["target"] == entity:
                edge["target"] = target
                updates += 1
        for imp in c.imports:
            if imp["entity"] == entity:
                imp["entity"] = target
                updates += 1
        result = self._publish(c, fail_validation)
        return {**result, "mechanical_updates": updates, "holes_created": 0, "semantic_guesses": 0}

    def change_signature(self, base_revision: str, entity: str, new_params: list[dict], bindings: dict[str, dict] | None = None, fail_validation: bool = False) -> dict:
        c = self._begin(base_revision)
        if entity not in c.functions:
            return {"ok": False, "error": "UNKNOWN_ENTITY", "revision": self.current.revision}
        bindings = bindings or {}
        old_names = [p["name"] for p in c.functions[entity]["params"]]
        c.functions[entity]["params"] = copy.deepcopy(new_params)
        updates = 1
        holes = 0
        for edge in c.calls:
            if edge["target"] != entity:
                continue
            args = edge.setdefault("args", {})
            for param in new_params:
                name = param["name"]
                if name in old_names or name in args:
                    continue
                key = f'{edge["caller"]}:{name}'
                if key in bindings:
                    args[name] = copy.deepcopy(bindings[key])
                else:
                    hid = "hole:" + hashlib.sha256(canonical([entity, edge["caller"], name])).hexdigest()[:12]
                    hole = {"id": hid, "owner": edge["caller"], "position": name, "expected_type": param["type"], "status": "UNRESOLVED"}
                    c.holes.append(hole)
                    args[name] = {"hole": hid}
                    holes += 1
                updates += 1
        result = self._publish(c, fail_validation)
        return {**result, "mechanical_updates": updates, "holes_created": holes, "semantic_guesses": 0}

    def enum_variant_evolve(self, base_revision: str, enum: str, variant: str, fail_validation: bool = False) -> dict:
        c = self._begin(base_revision)
        if enum not in c.enums:
            return {"ok": False, "error": "UNKNOWN_ENUM", "revision": self.current.revision}
        if variant in c.enums[enum]:
            return {"ok": False, "error": "DUPLICATE_VARIANT", "revision": self.current.revision}
        c.enums[enum].append(variant)
        updates = 1
        holes = 0
        for match in c.matches:
            if match["enum"] != enum or match.get("wildcard") or variant in match["arms"]:
                continue
            hid = "hole:" + hashlib.sha256(canonical([enum, match["owner"], variant])).hexdigest()[:12]
            match["arms"][variant] = {"hole": hid}
            c.holes.append({"id": hid, "owner": match["owner"], "position": variant, "expected_type": match["result_type"], "status": "UNRESOLVED"})
            updates += 1
            holes += 1
        result = self._publish(c, fail_validation)
        return {**result, "mechanical_updates": updates, "holes_created": holes, "semantic_guesses": 0}


def validate(p: Program) -> list[str]:
    out: list[str] = []
    for edge in p.calls:
        target = p.functions.get(edge["target"])
        if target is None:
            out.append("DANGLING_CALL:" + edge["target"])
            continue
        required = {x["name"] for x in target["params"]}
        if set(edge.get("args", {})) != required:
            out.append("INVALID_ARITY:" + edge["caller"])
    for imp in p.imports:
        if imp["entity"] not in p.functions:
            out.append("BROKEN_IMPORT:" + imp["entity"])
    for match in p.matches:
        if not match.get("wildcard") and set(match["arms"]) != set(p.enums[match["enum"]]):
            out.append("NONEXHAUSTIVE_MATCH:" + match["owner"])
    return sorted(out)


def base_program(callers: int = 3, modules: int = 3, transitive: bool = False) -> Program:
    f = {"m0.compute": {"name": "compute", "module": "m0", "params": [{"name": "x", "type": "int"}], "returns": "int"}}
    calls = []
    imports = []
    for i in range(callers):
        caller = f"m{1 + i % max(1, modules - 1)}.caller{i}"
        f[caller] = {"name": f"caller{i}", "module": caller.split('.')[0], "params": [{"name": "x", "type": "int"}], "returns": "int"}
        calls.append({"caller": caller, "target": "m0.compute", "args": {"x": {"ref": caller + ":x"}}})
        imports.append({"module": caller.split('.')[0], "entity": "m0.compute"})
    if transitive:
        f["m9.top"] = {"name": "top", "module": "m9", "params": [{"name": "x", "type": "int"}], "returns": "int"}
        calls.append({"caller": "m9.top", "target": next(iter(sorted(k for k in f if '.caller' in k))), "args": {"x": {"ref": "m9.top:x"}}})
    return Program(functions=f, calls=calls, imports=imports, enums={"m0.State": ["READY", "DONE"]}, matches=[{"owner": f"m{i}.render", "enum": "m0.State", "arms": {"READY": "ready", "DONE": "done"}, "result_type": "string", "wildcard": False} for i in range(1, max(2, modules))])

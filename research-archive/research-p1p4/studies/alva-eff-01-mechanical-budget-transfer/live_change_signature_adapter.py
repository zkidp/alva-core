"""Research-side live constrained signature propagation for EFF-01."""
from __future__ import annotations

import ast
import hashlib
import shutil
import tempfile
import time
from pathlib import Path


VERSION = "LIVE_CHANGE_SIGNATURE_ADAPTER_V1"


def revision(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(Path(root).glob("*.py")):
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def _annotation(name: str) -> str:
    allowed = {"str": "str", "int": "int", "bool": "bool"}
    if name not in allowed:
        raise ValueError("UNSUPPORTED_PARAMETER_TYPE")
    return allowed[name]


def _index(root: Path) -> dict:
    functions = {}
    imports = {}
    calls = []
    reads = []
    for path in sorted(root.glob("*.py")):
        reads.append(str(path.resolve()))
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        module = path.stem
        module_imports = {}
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module:
                for alias in node.names:
                    module_imports[alias.asname or alias.name] = f"{node.module}.{alias.name}"
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions[f"{module}.{node.name}"] = {"path": path, "node": node, "text": text}
        imports[module] = module_imports
    def resolve(module: str, name: str) -> str:
        seen = set()
        entity = imports.get(module, {}).get(name, f"{module}.{name}")
        while entity not in functions and entity not in seen and "." in entity:
            seen.add(entity)
            mod, local = entity.rsplit(".", 1)
            entity = imports.get(mod, {}).get(local, entity)
        return entity
    for entity, item in functions.items():
        module = entity.rsplit(".", 1)[0]
        for node in ast.walk(item["node"]):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls.append({"caller": entity, "target": resolve(module, node.func.id), "node": node, "path": item["path"]})
    return {"functions": functions, "calls": calls, "reads": reads}


def _offset(text: str, line: int, column: int) -> int:
    lines = text.splitlines(keepends=True)
    return sum(len(row) for row in lines[: line - 1]) + column


def _target(index: dict, requested: str) -> str:
    if requested in index["functions"]:
        return requested
    matches = [name for name in index["functions"] if name.rsplit(".", 1)[-1] == requested]
    if len(matches) != 1:
        raise ValueError("UNKNOWN_OR_AMBIGUOUS_TARGET_ENTITY")
    return matches[0]


def _plan(root: Path, target: str, parameter: str, parameter_type: str) -> dict:
    index = _index(root)
    target = _target(index, target)
    affected = {target}
    changed = True
    while changed:
        changed = False
        for edge in index["calls"]:
            if edge["target"] in affected and edge["caller"] not in affected:
                affected.add(edge["caller"])
                changed = True
    if len(affected) == 1:
        raise ValueError("NO_MECHANICALLY_AFFECTED_CALLERS")
    annotation = _annotation(parameter_type)
    replacements = {}
    relations = []
    for entity in sorted(affected):
        item = index["functions"][entity]
        node = item["node"]
        if any(arg.arg == parameter for arg in node.args.args):
            raise ValueError("PARAMETER_ALREADY_EXISTS")
        if not node.args.args:
            raise ValueError("UNSUPPORTED_EMPTY_SIGNATURE")
        text = item["text"]
        last = node.args.args[-1]
        end = _offset(text, last.end_lineno, last.end_col_offset)
        replacements.setdefault(item["path"], []).append((end, end, f", {parameter}: {annotation}"))
        relations.append("signature:" + entity)
    for edge in index["calls"]:
        if edge["caller"] not in affected or edge["target"] not in affected:
            continue
        node = edge["node"]
        text = edge["path"].read_text(encoding="utf-8")
        if not node.args:
            raise ValueError("UNSUPPORTED_EMPTY_CALL")
        last = node.args[-1]
        end = _offset(text, last.end_lineno, last.end_col_offset)
        replacements.setdefault(edge["path"], []).append((end, end, f", {parameter}"))
        relations.append(f"call:{edge['caller']}->{edge['target']}")
    return {"target": target, "affected": sorted(affected), "replacements": replacements, "relations": sorted(relations), "reads": index["reads"]}


def apply_change_signature(root: Path, base_revision: str, target_entity: str,
                           new_parameter_name: str, new_parameter_type: str,
                           inject_publish_failure: bool = False) -> dict:
    started = time.monotonic()
    root = Path(root).resolve()
    if revision(root) != base_revision:
        return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": revision(root)}, "adapter_version": VERSION}
    if not new_parameter_name.isidentifier() or new_parameter_name.startswith("_"):
        return {"ok": False, "error": {"code": "INVALID_PARAMETER_NAME"}, "adapter_version": VERSION}
    try:
        plan = _plan(root, target_entity, new_parameter_name, new_parameter_type)
    except (SyntaxError, ValueError) as error:
        return {"ok": False, "error": {"code": str(error)}, "adapter_version": VERSION}
    with tempfile.TemporaryDirectory(prefix="eff01-adapter-") as temp:
        staged = Path(temp) / "workspace"
        shutil.copytree(root, staged)
        for original, edits in plan["replacements"].items():
            path = staged / original.name
            text = path.read_text(encoding="utf-8")
            for start, end, replacement in sorted(edits, reverse=True):
                text = text[:start] + replacement + text[end:]
            path.write_text(text, encoding="utf-8", newline="\n")
        try:
            staged_index = _index(staged)
        except SyntaxError:
            return {"ok": False, "error": {"code": "STRUCTURAL_VALIDATION_FAILED"}, "adapter_version": VERSION}
        for relation in plan["relations"]:
            if relation.startswith("signature:"):
                entity = relation.split(":", 1)[1]
                if not any(arg.arg == new_parameter_name for arg in staged_index["functions"][entity]["node"].args.args):
                    return {"ok": False, "error": {"code": "STRUCTURAL_VALIDATION_FAILED"}, "adapter_version": VERSION}
        changed_files = sorted(path.name for path in plan["replacements"])
        backups = {name: (root / name).read_bytes() for name in changed_files}
        try:
            if inject_publish_failure:
                raise OSError("INJECTED_PUBLISH_FAILURE")
            for name in changed_files:
                (root / name).write_bytes((staged / name).read_bytes())
        except Exception as error:
            for name, content in backups.items():
                (root / name).write_bytes(content)
            return {"ok": False, "error": {"code": "ATOMIC_PUBLISH_FAILED", "detail": type(error).__name__}, "adapter_version": VERSION, "partial_application": False}
    return {
        "ok": True,
        "accepted_mutation": True,
        "revision": revision(root),
        "adapter_version": VERSION,
        "target_entity": plan["target"],
        "mechanical_relations_handled": len(plan["relations"]),
        "mechanically_touched_entities": plan["affected"],
        "mechanically_touched_files": changed_files,
        "typed_holes": [],
        "typed_holes_created": 0,
        "semantic_guesses": 0,
        "accessed_paths": plan["reads"],
        "partial_application": False,
        "local_runtime_seconds": time.monotonic() - started,
    }


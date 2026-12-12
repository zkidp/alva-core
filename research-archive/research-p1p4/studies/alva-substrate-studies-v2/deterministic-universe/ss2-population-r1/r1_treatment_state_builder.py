#!/usr/bin/env python3
"""Construction-side root-only treatment state builder for SS2 R1."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
from pathlib import Path


def load_r0(repo: Path):
    path = repo / "studies/alva-substrate-studies-v2/deterministic-universe/ss2-fidelity-correction-01/ss2_treatment_state_builder.py"
    spec = importlib.util.spec_from_file_location("r0_treatment_builder_frozen", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def _function_map(module, project: Path) -> dict[str, str]:
    result = {}
    for path in sorted((project / "src").glob("*.alva")):
        text = path.read_text(encoding="utf-8")
        module_match = re.search(r'\(name\s+"([^"]+)"\)', text)
        if not module_match:
            continue
        for name in re.findall(r"\(fn\s+([A-Za-z_][A-Za-z0-9_]*)\b", text):
            result[module_match.group(1) + "." + name] = module.form(text, "fn", name)[2]
    return result


def build(candidate: Path, destination: Path) -> dict[str, object]:
    repo = next(parent for parent in Path(__file__).resolve().parents if (parent / ".git").exists() or (parent / ".git").is_file())
    r0 = load_r0(repo)
    transform = json.loads((candidate / "TRANSFORMATION.json").read_text(encoding="utf-8"))
    stratum = int(transform["stratum"])
    if stratum not in (4, 6):
        record = r0.build(candidate, destination)
        record["schema_version"] = "ss2-v2-r1-root-projection-v1"
        record["population_revision"] = "R1"
        return record

    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(candidate / "P0", destination)
    projection = transform["root_projection"]
    old_entity, new_entity = projection["pre_entity"], projection["post_entity"]
    old_name, new_name = old_entity.rsplit(".", 1)[1], new_entity.rsplit(".", 1)[1]
    logic_path = destination / "src/logic.alva"
    reference_path = candidate / "reference/src/logic.alva"
    before = logic_path.read_text(encoding="utf-8")
    reference = reference_path.read_text(encoding="utf-8")
    old_form = r0.form(before, "fn", old_name)
    new_form = r0.form(reference, "fn", new_name)[2]
    after = r0.replace_form(before, old_form, new_form)
    after = r0._rename_export(after, old_name, new_name)
    logic_path.write_text(after, encoding="utf-8", newline="\n")

    p0_functions = _function_map(r0, candidate / "P0")
    treatment_functions = _function_map(r0, destination)
    dependent_bindings = []
    for entity in transform["dependent_entities"]:
        dependent_bindings.append({
            "entity": entity,
            "p0_sha256": r0.sha_bytes(p0_functions[entity].encode()),
            "treatment_sha256": r0.sha_bytes(treatment_functions[entity].encode()),
            "unchanged": p0_functions[entity] == treatment_functions[entity],
        })
    treatment_hash = r0.tree_hash(destination)
    return {
        "schema_version": "ss2-v2-r1-root-projection-v1", "population_revision": "R1",
        "candidate_id": transform["candidate_id"], "candidate_tree_sha256": r0.tree_hash(candidate),
        "p0_tree_sha256": r0.tree_hash(candidate / "P0"), "treatment_state_tree_sha256": treatment_hash,
        "root_operations": [projection["operation"]], "pre_projection_root_entity": old_entity,
        "post_projection_root_entity": new_entity, "changed_semantic_entities": [old_entity, new_entity],
        "unchanged_dependent_entities": transform["dependent_entities"],
        "unchanged_dependent_entity_bindings": dependent_bindings,
        "arm_tree_sha256": {"P": treatment_hash, "S": treatment_hash, "R": treatment_hash},
        "construction_inputs": {
            "P0_tree_sha256": r0.tree_hash(candidate / "P0"),
            "TRANSFORMATION_sha256": r0.sha_bytes((candidate / "TRANSFORMATION.json").read_bytes()),
            "reference_tree_sha256": r0.tree_hash(candidate / "reference"),
            "reference_use": "hidden root-projection validation only",
        },
    }

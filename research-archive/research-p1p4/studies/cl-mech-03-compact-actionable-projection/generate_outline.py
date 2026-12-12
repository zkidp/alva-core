"""Generate a complete compact outline from existing native ALVA read-only views."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
GENERATOR = "cl-mech-03-native-outline-v1"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MAP = load("clmech03_native_views", HERE.parent / "wf-02-common-dev-04" / "generate_semantic_map.py")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def export_application(core, commit, destination):
    for relative in ("alva.toml", "src/engine.alva", "src/fs.alva", "src/main.alva", "src/model.alva", "src/store.alva"):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(git(core, "show", f"{commit}:examples/build_system/{relative}"))


def field_string(value, key):
    item = value.get("fields", {}).get(key)
    return item if isinstance(item, str) else ""


def field_names(value, key):
    item = value.get("fields", {}).get(key, [])
    return sorted(x for x in item if isinstance(x, str)) if isinstance(item, list) else []


def slot_ids(value, key):
    item = value.get("slots", {}).get(key, [])
    return sorted(x for x in item if isinstance(x, str)) if isinstance(item, list) else []


def build(binary, project):
    files = sorted(path.relative_to(project).as_posix() for path in project.rglob("*") if path.is_file())
    modules = []
    with MAP.NativeViews(binary, project) as views:
        project_view = views.call("inspect_project")
        for module_identity, module_revision in sorted(project_view["modules"].items()):
            module = MAP.entity(views, module_revision)
            rendered = views.call("inspect_module", name=module_identity)
            signatures = MAP.module_signature_lines(rendered.get("view", ""))
            types = []
            for identity in slot_ids(module, "types"):
                value = MAP.entity(views, identity)
                types.append(field_string(value, "name"))
            functions = []
            for identity in slot_ids(module, "functions"):
                value = MAP.entity(views, identity)
                name = field_string(value, "name")
                functions.append({"name": name, "signature": signatures.get(name, f"fn {name}")})
            modules.append({"name": field_string(module, "name"), "dependencies": field_names(module, "deps"),
                            "exports": field_names(module, "exports"), "types": sorted(types),
                            "functions": sorted(functions, key=lambda row: row["name"])})
    lines = ["ALVA COMPACT PROJECT OUTLINE", "files: " + ", ".join(files)]
    for module in sorted(modules, key=lambda row: row["name"]):
        lines += ["", "module " + module["name"], "deps: " + (", ".join(module["dependencies"]) or "-"),
                  "exports: " + (", ".join(module["exports"]) or "-"),
                  "types: " + (", ".join(module["types"]) or "-")]
        lines.extend("fn: " + row["signature"] for row in module["functions"])
    return "\n".join(lines) + "\n", project_view["project_revision"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--application-commit", required=True)
    args = parser.parse_args()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()
    with tempfile.TemporaryDirectory(prefix="clmech03-outline-") as tmp:
        project = Path(tmp)
        export_application(core, args.application_commit, project)
        outline, semantic_revision = build(binary, project)
    data = outline.encode("utf-8")
    (HERE / "PROJECT-OUTLINE.txt").write_bytes(data)
    manifest = {"schema": "alva.cl-mech-03.projection.v1", "status": "TOKEN_COUNT_PENDING",
                "generator": GENERATOR, "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "application_commit": args.application_commit, "semantic_project_revision": semantic_revision,
                "outline_sha256": hashlib.sha256(data).hexdigest(), "outline_utf8_bytes": len(data),
                "outline_provider_tokens": None, "task_inputs_read": 0, "complete_top_level_outline": True,
                "contains_function_bodies": False, "contains_reference_slices": False,
                "contains_task_relevance_or_ranking": False}
    (HERE / "PROJECTION.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

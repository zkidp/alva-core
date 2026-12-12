"""Build a bounded, task-independent map from existing native ALVA views."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


GENERATOR = "wf02-delivered-semantic-map-v1"
LIMITS = {
    "modules": 32,
    "dependencies_per_module": 64,
    "exports_per_module": 128,
    "types_per_module": 128,
    "fields_per_type": 128,
    "functions_per_module": 256,
    "direct_calls_per_function": 128,
    "traversed_nodes_per_function": 4096,
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def load_exact(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("EXPLICIT_MODULE_SPEC_FAILED:" + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def export_initial_source(core, commit, tasks, destination):
    names = git(core, "ls-tree", "-r", "--name-only", commit, "examples/build_system").decode().splitlines()
    for name in names:
        target = destination / Path(name).relative_to("examples/build_system")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(git(core, "show", f"{commit}:{name}"))
    # TASKS.md is copied only to reproduce the exact source-authority revision used
    # by the runner. Its bytes are never parsed by this generator.
    shutil.copyfile(tasks, destination / "TASKS.md")


class NativeViews:
    def __init__(self, binary, project):
        self.binary = str(binary)
        self.project = Path(project)
        self.process = None
        self.ordinal = 0

    def __enter__(self):
        self.process = subprocess.Popen(
            [self.binary, "agent"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, bufsize=1,
        )
        self.call("begin_transaction", project=str(self.project / "alva.toml"))
        return self

    def call(self, tool, **arguments):
        request = {"request_id": str(self.ordinal), "tool": tool, **arguments}
        self.ordinal += 1
        self.process.stdin.write(json.dumps(request, separators=(",", ":")) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("NATIVE_VIEW_EOF:" + self.process.stderr.read())
        row = json.loads(line)
        if not row.get("ok"):
            raise RuntimeError("NATIVE_VIEW_FAILED:" + json.dumps(row, sort_keys=True))
        return row.get("result")

    def __exit__(self, exc_type, exc, tb):
        try:
            if self.process and self.process.poll() is None:
                self.call("abort_transaction")
        finally:
            if self.process:
                self.process.stdin.close()
                self.process.wait(timeout=10)


def bounded(values, maximum):
    ordered = sorted(dict.fromkeys(values))
    return ordered[:maximum], max(0, len(ordered) - maximum)


def entity(views, identity):
    value = views.call("inspect_entity", entity=identity)
    if not isinstance(value, dict):
        raise RuntimeError("ENTITY_VIEW_NOT_OBJECT")
    return value


def field_string(value, key):
    fields = value.get("fields", {})
    item = fields.get(key)
    return item if isinstance(item, str) else ""


def field_names(value, key):
    fields = value.get("fields", {})
    item = fields.get(key, [])
    return [x for x in item if isinstance(x, str)] if isinstance(item, list) else []


def slot_ids(value, key):
    slots = value.get("slots", {})
    item = slots.get(key, [])
    return [x for x in item if isinstance(x, str)] if isinstance(item, list) else []


def direct_calls(views, function_value):
    roots = slot_ids(function_value, "body")
    pending = list(reversed(sorted(roots)))
    seen, calls = set(), []
    while pending:
        identity = pending.pop()
        if identity in seen:
            continue
        if len(seen) >= LIMITS["traversed_nodes_per_function"]:
            return bounded(calls, LIMITS["direct_calls_per_function"])[0], True
        seen.add(identity)
        node = entity(views, identity)
        if node.get("kind") == "call":
            name = field_string(node, "name")
            calls.append(name or node.get("entity", identity))
        children = [kid for ids in node.get("slots", {}).values() if isinstance(ids, list)
                    for kid in ids if isinstance(kid, str)]
        pending.extend(reversed(sorted(children)))
    kept, omitted = bounded(calls, LIMITS["direct_calls_per_function"])
    return kept, bool(omitted)


def module_signature_lines(view_text):
    lines = {}
    for line in view_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("fn ") and "(" in stripped:
            name = stripped[3:stripped.index("(")]
            lines[name] = stripped.rsplit(" (", 1)[0]
    return lines


def build_map(binary, project, source_revision):
    omitted = {}
    with NativeViews(binary, project) as views:
        project_view = views.call("inspect_project")
        module_pairs = sorted(project_view["modules"].items())
        if len(module_pairs) > LIMITS["modules"]:
            omitted["modules"] = len(module_pairs) - LIMITS["modules"]
        modules = []
        for module_identity, module_revision in module_pairs[:LIMITS["modules"]]:
            module_value = entity(views, module_revision)
            module_view = views.call("inspect_module", name=module_identity)
            signatures = module_signature_lines(module_view.get("view", ""))
            deps, deps_omitted = bounded(field_names(module_value, "deps"), LIMITS["dependencies_per_module"])
            exports, exports_omitted = bounded(field_names(module_value, "exports"), LIMITS["exports_per_module"])
            type_ids, type_omitted = bounded(slot_ids(module_value, "types"), LIMITS["types_per_module"])
            function_ids, function_omitted = bounded(slot_ids(module_value, "functions"), LIMITS["functions_per_module"])
            types = []
            for type_id in type_ids:
                type_value = entity(views, type_id)
                field_ids, field_omitted = bounded(slot_ids(type_value, "fields"), LIMITS["fields_per_type"])
                fields = []
                for field_id in field_ids:
                    field_value = entity(views, field_id)
                    field_types = slot_ids(field_value, "type")
                    fields.append({
                        "name": field_string(field_value, "name"),
                        "semantic_identity": field_value.get("entity", field_id),
                        "type_identity": field_types[0] if field_types else None,
                    })
                types.append({
                    "name": field_string(type_value, "name"),
                    "kind": type_value.get("kind"),
                    "semantic_identity": type_value.get("entity", type_id),
                    "revision": type_value.get("revision", type_id),
                    "fields": sorted(fields, key=lambda x: (x["name"], x["semantic_identity"])),
                    "fields_omitted": field_omitted,
                })
            functions = []
            for function_id in function_ids:
                function_value = entity(views, function_id)
                name = field_string(function_value, "name")
                calls, calls_truncated = direct_calls(views, function_value)
                functions.append({
                    "name": name,
                    "semantic_identity": function_value.get("entity", function_id),
                    "revision": function_value.get("revision", function_id),
                    "signature": signatures.get(name, ""),
                    "direct_calls": calls,
                    "direct_calls_truncated": calls_truncated,
                })
            modules.append({
                "name": field_string(module_value, "name"),
                "semantic_identity": module_value.get("entity", module_identity),
                "revision": module_value.get("revision", module_revision),
                "dependencies": deps,
                "dependencies_omitted": deps_omitted,
                "exports": exports,
                "exports_omitted": exports_omitted,
                "types": sorted(types, key=lambda x: (x["name"], x["semantic_identity"])),
                "types_omitted": type_omitted,
                "functions": sorted(functions, key=lambda x: (x["name"], x["semantic_identity"])),
                "functions_omitted": function_omitted,
            })
    return {
        "schema": "wf02-bounded-semantic-program-map-v1",
        "generator": GENERATOR,
        "source_revision": source_revision,
        "semantic_project_revision": project_view["project_revision"],
        "limits": LIMITS,
        "modules": sorted(modules, key=lambda x: (x["name"], x["semantic_identity"])),
        "omitted": omitted,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--tasks", required=True)
    parser.add_argument("--application-commit", required=True)
    parser.add_argument("--output-map", required=True)
    parser.add_argument("--output-manifest", required=True)
    args = parser.parse_args()
    core, binary, tasks = Path(args.core).resolve(), Path(args.binary).resolve(), Path(args.tasks).resolve()
    source_workbench = load_exact("wf02_map_source_workbench", core / "scripts/source_workbench.py")
    with tempfile.TemporaryDirectory(prefix="wf02-map-source-") as tmp:
        project = Path(tmp)
        export_initial_source(core, args.application_commit, tasks, project)
        source_revision, _, _ = source_workbench.Workbench(project, binary, "T", project.parent / "unused").snapshot()
        value = build_map(binary, project, source_revision)
    data = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    output_map = Path(args.output_map)
    output_map.write_bytes(data)
    manifest = {
        "schema": "wf02-bounded-semantic-program-map-manifest-v1",
        "generator": GENERATOR,
        "generator_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "application_commit": args.application_commit,
        "tasks_revision_binding_sha256": sha256_bytes(tasks.read_bytes()),
        "source_revision": source_revision,
        "map_sha256": sha256_bytes(data),
        "map_utf8_bytes": len(data),
        "task_inputs_read": 0,
        "tasks_file_copied_only_for_revision_binding": True,
        "limits": LIMITS,
    }
    Path(args.output_manifest).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

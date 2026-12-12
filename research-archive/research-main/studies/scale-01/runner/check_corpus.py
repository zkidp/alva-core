"""Check source nesting, public dependencies, reachability and symbol noise."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tomllib

ALLOWED = frozenset(("build.model.BuildState", "build.model.Package", "build.model.state_label",
    "build.model.serialize_package", "build.model.parse_package", "build.model.find_package",
    "store.model.RouteResult", "store.model.text_response", "store.storage_model.StorageError",
    "store.storage_model.StoredObject", "store.storage_commit.head_object", "store.storage_commit.list_objects",
    "store.storage_commit.list_buckets", "store.storage_commit.bucket_exists"))


def audit(corpus, binary):
    projects = {}
    for size in ("S1", "S2", "S3", "S4"):
        root = corpus / size
        manifest = tomllib.loads((root / "alva.toml").read_text(encoding="utf-8"))
        files = {path: (root / path).read_bytes() for path in manifest["modules"].values()}
        index = json.loads(subprocess.check_output([binary, "air", "project-index", root / "alva.toml"]))
        projects[size] = {"manifest": manifest, "files": files, "index": index}
    core_modules = set(projects["S1"]["manifest"]["modules"])
    public_symbols = {row["symbol"] for row in projects["S1"]["index"]["definitions"]}
    nesting = []
    for left, right in (("S1", "S2"), ("S2", "S3"), ("S3", "S4")):
        a, b = projects[left]["files"], projects[right]["files"]
        nesting.append({"from": left, "to": right, "passed": all(path in b and b[path] == data for path, data in a.items())})
    sizes, noise = {}, {}
    for size, info in projects.items():
        modules = info["manifest"]["modules"]
        stats = json.loads((corpus / size / "MANIFEST.json").read_text(encoding="utf-8"))
        violations = [row for row in info["index"]["references"]
                      if row["symbol"] in public_symbols and row["symbol"] not in ALLOWED
                      and not any(row["owner"].startswith(module + ".") for module in core_modules)]
        dependencies = {module: re.findall(r"^dep ([\w.]+) ", info["files"][path].decode(), re.M)
                        for module, path in modules.items()}
        entry = "scale.entry" if size == "S1" else "scale.workload_" + size.lower()
        reached, pending = set(), [entry]
        while pending:
            module = pending.pop()
            if module in reached:
                continue
            reached.add(module)
            pending.extend(dependencies[module])
        external = set(modules) - core_modules
        testless = [module for module in external
                    if not re.search(r"^test ", info["files"][modules[module]].decode(), re.M)]
        sizes[size] = {"tokens": stats["tokens"], "size_pass": stats["size_pass"],
                       "modules": len(modules), "public_api_violations": violations,
                       "unreachable_added_modules": sorted(external - reached), "added_modules_without_tests": testless,
                       "source_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in info["files"].items()}}
        texts = [data.decode() for data in info["files"].values()]
        for symbol in sorted(public_symbols):
            local = symbol.rsplit(".", 1)[-1]
            pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(local) + r"(?![A-Za-z0-9_])")
            hits = sum(bool(pattern.search(line)) for text in texts for line in text.splitlines())
            definitions = sum(row["symbol"].rsplit(".", 1)[-1] == local for row in info["index"]["definitions"])
            noise.setdefault(symbol, {})[size] = {"matching_lines": hits, "same_name_definitions": definitions}
    for values in noise.values():
        values["growth_pass"] = values["S4"]["matching_lines"] >= 5 * values["S1"]["matching_lines"]
    return {"sizes": sizes, "nesting": nesting, "public_symbol_noise": noise,
            "all_public_symbol_growth_pass": all(row["growth_pass"] for row in noise.values()),
            "writable_core_symbol_growth_pass": all(row["growth_pass"] for symbol, row in noise.items()
                                                     if not symbol.startswith("scale.entry."))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("corpus", "binary", "output"):
        parser.add_argument("--" + key, type=lambda value: Path(value).resolve(), required=True)
    args = parser.parse_args()
    result = audit(args.corpus, args.binary)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    passed = all(row["passed"] for row in result["nesting"]) and all(
        row["size_pass"] and not any(row[key] for key in
            ("public_api_violations", "unreachable_added_modules", "added_modules_without_tests"))
        for row in result["sizes"].values())
    raise SystemExit(not passed)

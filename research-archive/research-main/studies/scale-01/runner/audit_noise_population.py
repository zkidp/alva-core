"""One registered, all-definition-name comparison of Layout 2 S4 and DVC."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tomllib


DVC = "5fb8986dbde6c1e797f6e69df0498670fb02a250"
COMPILER_SHA256 = "fd82fb5617b7b7827e96d0a34357fa05071da9c6138a4deee837ae664478fe42"
WORD = re.compile(r"[A-Za-z0-9_]+")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def distribution(names, sources):
    definitions = Counter(names)
    if not definitions:
        raise ValueError("EMPTY_DEFINITION_POPULATION")
    hits = dict.fromkeys(definitions, 0)
    exceptional = {name: re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")
                   for name in definitions if not WORD.fullmatch(name)}
    for source in sources:
        for line in source.decode("utf-8").splitlines():
            found = definitions.keys() & set(WORD.findall(line))
            found.update(name for name, pattern in exceptional.items() if pattern.search(line))
            for name in found:
                hits[name] += 1
    return [{"name": name, "same_name_definitions": definitions[name], "matching_lines": hits[name]}
            for name in sorted(definitions)]


def summaries(rows):
    result = {}
    for key in ("same_name_definitions", "matching_lines"):
        values = sorted(row[key] for row in rows)
        n = len(values)
        result[key] = {"median": values[(n + 1) // 2 - 1], "p75": values[(3 * n + 3) // 4 - 1]}
    return result


def measure(dvc, s4, binary, manifest):
    manifest_bytes = manifest.read_bytes()
    data = json.loads(manifest_bytes)
    if data["layout_version"] != 2:
        raise ValueError("REQUIRED_LAYOUT_2")
    compiler_sha = sha(binary.read_bytes())
    if compiler_sha != COMPILER_SHA256:
        raise ValueError("COMPILER_HASH_MISMATCH")
    toml = (s4 / "alva.toml").read_bytes()
    if sha(toml) != data["S4"]["manifest_sha256"]:
        raise ValueError("S4_PROJECT_MANIFEST_MISMATCH")
    filenames = tomllib.loads(toml.decode())["modules"].values()
    if set(filenames) != data["S4"]["source"].keys():
        raise ValueError("S4_SOURCE_SET_MISMATCH")
    sources = {path: (s4 / path).read_bytes() for path in filenames}
    if any(sha(source) != data["S4"]["source"][path]["sha256"] for path, source in sources.items()):
        raise ValueError("S4_SOURCE_HASH_MISMATCH")
    index_bytes = subprocess.check_output([binary, "air", "project-index", s4 / "alva.toml"])
    indexed = json.loads(index_bytes)["definitions"]
    if any(row["path"] not in sources or row["kind"] not in ("function", "extern", "type") for row in indexed):
        raise ValueError("S4_INDEX_OUTSIDE_REGISTERED_SCOPE")
    alva_rows = distribution((row["symbol"].rsplit(".", 1)[-1] for row in indexed), sources.values())

    def git(*args):
        return subprocess.check_output(["git", "-C", str(dvc), *args])

    if git("rev-parse", "HEAD").decode().strip() != DVC:
        raise ValueError("DVC_REVISION_MISMATCH")
    paths = [path.decode() for path in git("ls-tree", "-rz", "--name-only", DVC, "--", "dvc/").split(b"\0")
             if path.endswith(b".py")]
    dvc_sources = [git("show", DVC + ":" + path) for path in paths]
    definitions = (node.name for path, source in zip(paths, dvc_sources, strict=True)
                   for node in ast.walk(ast.parse(source, filename=path))
                   if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
    dvc_rows = distribution(definitions, dvc_sources)
    left, right = summaries(alva_rows), summaries(dvc_rows)
    pass_cells = {metric: {q: value >= right[metric][q] for q, value in row.items()}
                  for metric, row in left.items()}
    return {
        "registered_method": "PROTOCOL-DRAFT.md section 5, all-name nearest-rank",
        "inputs": {"dvc_commit": DVC, "s4_registration_sha256": sha(manifest_bytes),
                   "compiler_sha256": compiler_sha, "s4_index_sha256": sha(index_bytes)},
        "s4": {"files": len(sources), "definition_names": len(alva_rows), "summary": left, "rows": alva_rows},
        "dvc": {"files": len(paths), "definition_names": len(dvc_rows), "summary": right, "rows": dvc_rows},
        "pass_by_metric": pass_cells,
        "external_noise_status": "PASS" if all(cell for row in pass_cells.values() for cell in row.values()) else "FAIL",
        "model_calls": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dvc", "s4", "binary", "manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = measure(args.dvc, args.s4, args.binary, args.manifest)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")

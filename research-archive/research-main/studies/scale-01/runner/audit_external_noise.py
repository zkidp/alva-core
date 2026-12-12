"""Compare Layout-2 public probes with pinned DVC runtime source."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess


DVC = "5fb8986dbde6c1e797f6e69df0498670fb02a250"
# Match operations by role. These public probes do not use sealed task cards.
PROBES = {
    "build.model.find_package": "get",
    "build.model.parse_package": "load",
    "store.storage_commit.head_object": "info",
    "store.storage_commit.list_objects": "ls",
}


def audit(repository, alva_audit):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repository), *args])

    if git("rev-parse", "HEAD").decode().strip() != DVC:
        raise ValueError("DVC_REVISION_MISMATCH")
    paths = [path for path in git("ls-tree", "-rz", "--name-only", DVC, "--", "dvc/").split(b"\0")
             if path.endswith(b".py")]
    if not paths:
        raise ValueError("DVC_RUNTIME_SOURCE_MISSING")
    dvc = {symbol: {"matching_lines": 0, "same_name_definitions": 0} for symbol in PROBES.values()}
    for path in paths:
        # Read Git blobs so the checkout's line ending settings cannot affect the comparison.
        source = git("show", DVC + ":" + path.decode())
        definitions = [node.name for node in ast.walk(ast.parse(source))
                       if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        lines = source.decode().splitlines()
        for symbol, counts in dvc.items():
            pattern = re.compile(r"\b" + re.escape(symbol) + r"\b")
            counts["matching_lines"] += sum(bool(pattern.search(line)) for line in lines)
            counts["same_name_definitions"] += definitions.count(symbol)
    evidence = json.loads(alva_audit)
    if evidence["layout_version"] != 2:
        raise ValueError("REQUIRED_LAYOUT_2")
    rows = []
    for alva, symbol in PROBES.items():
        sample = evidence["public_symbol_noise"][alva]["S4"]
        external = dvc[symbol]
        rows.append({"alva_symbol": alva, "dvc_symbol": symbol, "alva_s4": sample,
                     "dvc": external, "at_least_dvc_on_both_counts":
                         all(sample[key] >= external[key] for key in external)})
    return {"dvc_commit": DVC, "dvc_source_files": len(paths), "scope": "dvc/**/*.py at pinned Git tree",
            "alva_audit_sha256": hashlib.sha256(alva_audit).hexdigest(), "rows": rows,
            "all_public_probes_at_least_dvc": all(row["at_least_dvc_on_both_counts"] for row in rows),
            "task_card_comparison": "NOT_MEASURED", "model_calls": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dvc", "alva-audit", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.dvc, args.alva_audit.read_bytes())
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")

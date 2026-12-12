"""Task-blind, pre-registered literal-name noise comparison (no model calls)."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

RIPGREP_COMMIT = "4649aa9700619f94cf9c66876e9549d83420e16c"


def run(args):
    import tree_sitter
    import tree_sitter_rust
    parser = tree_sitter.Parser(tree_sitter.Language(tree_sitter_rust.language()))
    commit = subprocess.check_output(["git", "-C", str(args.external), "rev-parse", "HEAD"]).decode().strip()
    if commit != RIPGREP_COMMIT:
        raise ValueError("Unexpected external baseline revision")
    paths = subprocess.check_output(["git", "-C", str(args.external), "ls-files", "-z", "*.rs"]).decode().split("\0")
    paths = sorted(p for p in paths if p)
    sources = {p: (args.external / p).read_bytes() for p in paths}
    counts, errors = Counter(), []
    categories = {"function_item": "function", "function_signature_item": "function",
                  "struct_item": "type", "enum_item": "type", "type_item": "type"}
    detail = Counter()
    for path, data in sources.items():
        root = parser.parse(data).root_node
        if root.has_error:
            errors.append(path)
        stack = [root]
        while stack:
            node = stack.pop()
            if node.type in categories:
                name = node.child_by_field_name("name")
                if name is not None:
                    name = name.text.decode()
                    counts[categories[node.type], name] += 1
                    detail[node.type] += 1
            # Macro token trees are not expanded or interpreted as Rust items.
            if node.type not in ("token_tree", "macro_definition"):
                stack.extend(node.children)

    def index(root):
        return json.loads(subprocess.check_output([str(args.alva), "air", "project-index", str(root / "alva.toml")]))
    s1, s4 = index(args.s1), index(args.s4)
    definitions = [row for row in s1["definitions"] if row["kind"] in ("function", "type")]
    if len(definitions) != 155:
        raise ValueError("Unexpected original definition universe")
    import tomllib
    manifest = tomllib.loads((args.s4 / "alva.toml").read_text(encoding="utf-8"))
    alva_sources = {p: (args.s4 / p).read_bytes() for p in manifest["modules"].values()}
    rows = []
    for row in definitions:
        name = row["symbol"].rsplit(".", 1)[-1]
        pattern = re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(name.encode()) + rb"(?![A-Za-z0-9_])")
        hits = lambda data: sum(bool(pattern.search(line)) for text in data.values() for line in text.splitlines())
        external_hits, alva_hits = hits(sources), hits(alva_sources)
        external_defs = counts[row["kind"], name]
        alva_defs = sum(d["kind"] == row["kind"] and d["symbol"].rsplit(".", 1)[-1] == name for d in s4["definitions"])
        rows.append({"symbol": row["symbol"], "kind": row["kind"], "name": name,
                     "writable": row["module"] != "scale.entry", "external_hits": external_hits,
                     "s4_hits": alva_hits, "external_definitions": external_defs, "s4_definitions": alva_defs,
                     "hits_at_least_external": alva_hits >= external_hits,
                     "definitions_at_least_external": alva_defs >= external_defs})
    return {"method": "external-noise-v1", "external_commit": commit,
            "parser": {"tree_sitter": "0.25.2", "tree_sitter_rust": "0.24.0"},
            "external_source_sha256": {p: hashlib.sha256(b).hexdigest() for p, b in sources.items()},
            "external_bytes": sum(map(len, sources.values())), "parse_errors": errors,
            "definition_categories": dict(detail), "rows": rows,
            "writable_superset_passed": not errors and all(r["hits_at_least_external"] and r["definitions_at_least_external"] for r in rows if r["writable"])}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("external", "s1", "s4", "alva", "output"):
        p.add_argument("--" + name, type=lambda s: Path(s).resolve(), required=True)
    args = p.parse_args()
    result = run(args)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({k: result[k] for k in ("external_commit", "external_bytes", "parse_errors", "writable_superset_passed")}))

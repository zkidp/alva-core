"""Compare T1 AST references with Native caller and type-use views."""
import argparse
import hashlib
import json
from pathlib import Path
import tomllib

from integrations.codex.maintenance_host import AgentProcess
from navigation import Navigation


def check(project, binary, *, core_only=False, definition_modules=None):
    manifest = tomllib.loads(project.read_text(encoding="utf-8"))
    files = {name: (project.parent / name).read_bytes()
             for name in (project.name, *manifest["modules"].values())}
    nav = Navigation(files, binary)
    native = AgentProcess(binary)
    def call(name, **arguments):
        result = native.request("tools/call", {"name": name, "arguments": arguments})
        if result["isError"]:
            raise RuntimeError("Native navigation check failed")
        return result["structuredContent"]
    mismatches = []
    queried = 0
    try:
        transaction = call("begin_transaction", project=str(project))["transaction_id"]
        functions = {row["symbol"] for row in nav.index["definitions"] if row["kind"] == "function"}
        for definition in nav.index["definitions"]:
            if definition["kind"] not in ("function", "type"):
                continue
            if core_only and not (definition["path"].startswith("core/") or definition["module"] == "scale.entry"):
                continue
            if definition_modules is not None and definition["module"] not in definition_modules:
                continue
            queried += 1
            symbol, kind = definition["symbol"], definition["kind"]
            offset, found = 0, set()
            while offset is not None:
                result = call("search_functions", transaction_id=transaction,
                              query=symbol, impact=kind, offset=offset)
                found.update(row["function"] for row in result["matches"])
                offset = result["next_offset"]
            indexed = {row["owner"] for row in nav.index["references"]
                       if row["symbol"] == symbol and row["kind"] == kind and row["owner"] in functions}
            if found != indexed:
                mismatches.append({"symbol": symbol, "missing": sorted(found - indexed),
                                   "extra": sorted(indexed - found)})
    finally:
        native.close()
    return {"compiler_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "functions": len(functions), "definitions": len(nav.index["definitions"]),
            "queries": queried, "mismatches": mismatches,
            "query_scope": "selected module definitions with whole-project references" if definition_modules is not None
                else ("core definitions with whole-project references" if core_only else "all definitions"),
            "definition_modules": sorted(definition_modules) if definition_modules is not None else None,
            "source_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--binary", type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--core-only", action="store_true")
    parser.add_argument("--definition-project", type=Path)
    args = parser.parse_args()
    modules = None if args.definition_project is None else set(tomllib.loads(
        args.definition_project.read_text(encoding="utf-8"))["modules"])
    result = check(args.project, args.binary, core_only=args.core_only, definition_modules=modules)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    raise SystemExit(bool(result["mismatches"]))

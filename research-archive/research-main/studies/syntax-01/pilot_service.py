"""Trusted Linux service for one synthetic WP4 slot."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_evaluator import LinuxProjectEvaluator
from integrations.codex.maintenance_host import AgentProcess, MaintenanceHost, TOOLS, project_source_loader, tool_result

PRIMITIVES = {"i64", "bool", "string"}
MANIFEST = b'[project]\nname="pilot"\n[modules]\nm="m.alva"\n'


def baseline_expr(text):
    text = text.removeprefix("{ ").removesuffix(" }")
    if text == "false":
        return "(bool false)"
    if text == "0":
        return "(int 0)"
    parts = text.split()
    if len(parts) == 3:
        return f"({parts[1]} (ref {parts[0]}) (ref {parts[2]}))"
    return f"(ref {text})"


def source(task):
    name, params, result, base, *_ = task
    assert result in PRIMITIVES
    arglist = " ".join(f"(param {n} (prim {t}))" for n, t in
                       (p.split(": ") for p in params.split(", ")))
    return (f'(module (name "m") (version "0.1.0") (export {name} anchor) '
            f'(fn {name} (params {arglist}) (returns (prim {result})) (pure) (body {baseline_expr(base)})) '
            '(fn anchor (params) (returns (prim i64)) (pure) (body (int 7))))').encode()


def checks(task):
    name, *_, cases = task
    return "\n#[test] fn expected_behavior() {" + "".join(
        f"assert_eq!(crate::m::{name}({args}), {value});" for args, value in cases
    ) + "} #[test] fn anchor_preserved() { assert_eq!(crate::m::anchor(), 7); }"


def slot(root, arm, task, requests):
    target = "m." + task[0]
    compiler = root / ("alva-old" if arm == "old" else "alva")
    sdk = SDK(root / "alva", root / "toolchain", root / "registry")
    with tempfile.TemporaryDirectory(dir=root, prefix="wp4-") as tmp:
        project = Path(tmp)
        manifest = project / "alva.toml"
        manifest.write_bytes(MANIFEST)
        original = source(task)
        (project / "m.alva").write_bytes(original)
        evaluator = LinuxProjectEvaluator(sdk, "pilot", assertions=checks(task))
        host = MaintenanceHost(lambda: AgentProcess(compiler), manifest,
                               {"authorized_functions":[target], "modules":{"m":{"functions":[task[0],"anchor"], "types":[]}}},
                               project_source_loader(manifest, ["alva.toml", "m.alva"]), evaluator,
                               projection="sexpr" if arm == "sexpr" else "compact")
        try:
            for req in requests:
                if req["action"] == "finish":
                    yield {"source_unchanged": (project / "m.alva").read_bytes() == original}
                    break
                value = host.invoke(req["name"], req["arguments"])
                yield tool_result(value)
        finally:
            host.close()


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, required=True)
    options.add_argument("--arm", choices=("sexpr", "old", "new"), required=True)
    args = options.parse_args()
    task = json.loads(sys.stdin.readline())
    print(json.dumps({"ready": True, "tools": TOOLS}), flush=True)
    for reply in slot(args.root, args.arm, task, (json.loads(line) for line in sys.stdin)):
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()

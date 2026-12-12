"""Run all sealed reference witnesses on the nested SCALE-01 corpus."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from qualify_linux import SEAL
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost, SharedTextPipeline, source_edits


def project_reference(archive, patch_name, original, compiler, destination):
    shutil.copytree(original, destination)
    patch = destination.parent / "reference.patch"
    patch.write_bytes(archive.read(patch_name))
    subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=destination,
                   check=True, capture_output=True)
    _, modules = compiler.describe(project_files(destination))
    paths = tomllib.loads((destination / "alva.toml").read_text(encoding="utf-8"))["modules"]
    return {relative: modules[module]["source"].encode() for module, relative in paths.items()}


def run(args):
    compiler = CompilerDrafts(args.alva)
    sdk = SDK(args.alva, args.toolchain, args.registry)
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SEAL:
        raise ValueError("Unexpected sealed archive digest")
    with zipfile.ZipFile(args.archive) as archive, tempfile.TemporaryDirectory(prefix="scale01-witnesses-") as tmp:
        root = Path(tmp)
        tasks = sorted(name for name in archive.namelist() if name.endswith("/reference.patch"))
        if len(tasks) != 18:
            raise ValueError("Expected 18 sealed references")
        prepared_references = {}
        for patch in tasks:
            task = Path(patch).parent
            folder = root / task.name
            folder.mkdir()
            prepared_references[task.name] = project_reference(archive, patch, args.original_s1,
                                                               compiler, folder / "reference")
        with args.receipts.open("x", encoding="utf-8") as receipts:
            for size in args.sizes:
                base = args.corpus / size
                baseline = project_files(base)
                _, before = compiler.describe(baseline)
                core_modules = tomllib.loads((args.original_s1 / "alva.toml").read_text(encoding="utf-8"))["modules"]
                policy = {"component_modules": [module for module in core_modules if module != "scale.entry"],
                          "allow_component_externs": True}
                target = next(module + "." + function for module in policy["component_modules"]
                              for function in before[module]["functions"])
                for patch in tasks:
                    task = Path(patch).parent
                    candidate = dict(baseline, **prepared_references[task.name])
                    expected, after = compiler.describe(candidate)
                    edits = source_edits(before, after, candidate)
                    assertions = "\n#[cfg(test)]\nmod wp2 {\n" + archive.read(
                        (task / "verifier/behavior.rs").as_posix()).decode() + "\n}\n"
                    for arm in ("T0", "T1", "N"):
                        with tempfile.TemporaryDirectory(dir=root, prefix=f"{size}-{task.name}-{arm}-") as slot:
                            project = Path(slot)
                            for name, data in baseline.items():
                                path = project / name
                                path.parent.mkdir(parents=True, exist_ok=True)
                                path.write_bytes(data)
                            evaluator = RecordedEvaluator(sdk, "scale01", assertions=assertions)
                            host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml", policy,
                                              project_source_loader(project / "alva.toml"), evaluator,
                                              projection="compact_multiline")
                            try:
                                view = host.invoke("read_target", {"function": target})
                                if view["status"] != "READY":
                                    raise RuntimeError("Could not open witness session")
                                if arm == "N":
                                    prepared = host.invoke("prepare_change", {"view_id": view["view_id"], "edits": edits})
                                else:
                                    replacements = [{"path": name, "old": data.decode(), "new": candidate[name].decode()}
                                                    for name, data in baseline.items() if data != candidate[name]]
                                    prepared = SharedTextPipeline(host, compiler).prepare(replacements, view["view_id"])
                                matches = (prepared["status"] == "PREPARED"
                                           and host._export(include_air=False)[0]["project_revision"] == expected)
                                published = host.invoke("publish_change", {"proposal_id": prepared["proposal_id"]}) if matches else {}
                                passed = matches and published.get("status") == "PUBLISHED"
                                evaluation = getattr(evaluator, "last_receipt", None)
                                row = {"size": size, "task": task.name, "arm": arm, "passed": passed,
                                       "prepared": prepared, "published": published, "evaluation": evaluation}
                                receipts.write(json.dumps(row) + "\n")
                                receipts.flush()
                                print(json.dumps({"size": size, "task": task.name, "arm": arm,
                                                  "passed": passed, "status": prepared["status"]}), flush=True)
                                if prepared["status"] == "BLOCKED":
                                    raise RuntimeError("Shared executor fault, inspect receipt before resuming")
                            finally:
                                host.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "original-s1", "corpus", "alva", "toolchain", "registry", "receipts"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--sizes", nargs="+", choices=("S1", "S2", "S3", "S4"), default=["S2", "S3", "S4"])
    run(parser.parse_args())

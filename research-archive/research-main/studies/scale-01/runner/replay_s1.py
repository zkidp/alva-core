"""Replay sealed references through T0/T1/N writes and the shared Linux Host."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_evaluator import LinuxProjectEvaluator
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from qualify_linux import SEAL
from shared_pipeline import CompilerDrafts, SharedHost, SharedTextPipeline, source_edits


def project_files(root):
    manifest = tomllib.loads((root / "alva.toml").read_text(encoding="utf-8"))
    return {relative: (root / relative).read_bytes()
            for relative in ("alva.toml", *manifest["modules"].values())}


def multiline(binary, project, output):
    output.mkdir()
    shutil.copyfile(project / "alva.toml", output / "alva.toml")
    manifest = tomllib.loads((project / "alva.toml").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="scale01-project-") as temporary:
        air_dir = Path(temporary)
        subprocess.run([binary, "air", "export", project / "alva.toml", "--out-dir", air_dir],
                       check=True, capture_output=True)
        air = air_dir / (manifest["project"]["name"] + ".air")
        for name, relative in manifest["modules"].items():
            path = output / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(subprocess.check_output([
                binary, "air", "project-compact", air, name, "--multiline"]))
        subprocess.run([binary, "air", "export", output / "alva.toml",
                        "--out-dir", air_dir / "recheck"], check=True, capture_output=True)
        if air.read_bytes() != (air_dir / "recheck" / air.name).read_bytes():
            raise ValueError("Reference AIR changed during projection")


class RecordedEvaluator(LinuxProjectEvaluator):
    def __call__(self, snapshot, expected_revision):
        self.last_receipt = super().__call__(snapshot, expected_revision)
        return self.last_receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "s1", "alva", "toolchain", "registry", "receipts"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.alva = args.alva.resolve()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SEAL:
        raise ValueError("Unexpected delivery archive digest")
    compiler = CompilerDrafts(args.alva)
    sdk = SDK(args.alva, args.toolchain.resolve(), args.registry.resolve())
    counts = collections.Counter()
    with zipfile.ZipFile(args.archive) as archive, tempfile.TemporaryDirectory(prefix="scale01-replay-") as tmp:
        root = Path(tmp)
        base = root / "base"
        multiline(args.alva, args.s1, base)
        baseline = project_files(base)
        _, before = compiler.describe(baseline)
        policy = {"component_modules": [module for module in before if module != "scale.entry"],
                  "allow_component_externs": True}
        tasks = sorted(name for name in archive.namelist() if name.endswith("/reference.patch"))
        if len(tasks) != 18:
            raise ValueError("Expected 18 sealed references")
        with args.receipts.open("x", encoding="utf-8") as receipts:
            for patch_name in tasks:
                task = Path(patch_name).parent
                work = root / task.name
                work.mkdir()
                original = work / "original"
                shutil.copytree(args.s1, original)
                patch = work / "reference.patch"
                patch.write_bytes(archive.read(patch_name))
                subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)],
                               cwd=original, check=True, capture_output=True)
                candidate = work / "candidate"
                multiline(args.alva, original, candidate)
                expected, after = compiler.describe(project_files(candidate))
                edits = source_edits(before, after, project_files(candidate))
                target = next(module + "." + function for module in policy["component_modules"]
                              for function in before[module]["functions"])
                assertions = "\n#[cfg(test)]\nmod wp2 {\n" + archive.read(
                    (task / "verifier/behavior.rs").as_posix()).decode() + "\n}\n"
                for arm in ("T0", "T1", "N"):
                    project = work / arm
                    shutil.copytree(base, project)
                    evaluator = RecordedEvaluator(sdk, "scale01", assertions=assertions)
                    host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml", policy,
                                      project_source_loader(project / "alva.toml"), evaluator,
                                      projection="compact_multiline")
                    try:
                        view = host.invoke("read_target", {"function": target})
                        if view["status"] != "READY":
                            raise RuntimeError("Witness session could not start")
                        if arm == "N":
                            prepared = host.invoke("prepare_change", {"view_id": view["view_id"], "edits": edits})
                        else:
                            candidate_files = project_files(candidate)
                            replacements = [{"path": name, "old": data.decode(),
                                             "new": candidate_files[name].decode()}
                                            for name, data in baseline.items() if data != candidate_files[name]]
                            prepared = SharedTextPipeline(host, compiler).prepare(replacements, view["view_id"])
                        matches = (prepared["status"] == "PREPARED"
                                   and host._export(include_air=False)[0]["project_revision"] == expected)
                        published = host.invoke("publish_change", {"proposal_id": prepared["proposal_id"]}) if matches else {}
                        passed = matches and published.get("status") == "PUBLISHED"
                        row = {"task": task.name, "arm": arm, "passed": passed,
                               "prepared": prepared, "published": published,
                               "evaluation": getattr(evaluator, "last_receipt", None)}
                        counts[(arm, passed)] += 1
                        receipts.write(json.dumps(row) + "\n")
                        receipts.flush()
                    finally:
                        host.close()
    print(json.dumps({f"{arm}:{passed}": value for (arm, passed), value in sorted(counts.items())}))


if __name__ == "__main__":
    main()

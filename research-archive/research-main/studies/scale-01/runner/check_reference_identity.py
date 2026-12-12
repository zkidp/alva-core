"""Verify that formatting sealed references preserves their AIR identity."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

from qualify_linux import SEAL
from replay_s1 import project_files
from shared_pipeline import CompilerDrafts


def check(args):
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SEAL:
        raise ValueError("Unexpected sealed archive")
    compiler = CompilerDrafts(args.binary)
    rows = []
    with zipfile.ZipFile(args.archive) as archive, tempfile.TemporaryDirectory(prefix="scale01-identity-") as temporary:
        names = sorted(name for name in archive.namelist() if name.endswith("/reference.patch"))
        if len(names) != 18:
            raise ValueError("Expected 18 sealed references")
        for name in names:
            task = Path(name).parent.name
            root = Path(temporary) / task
            shutil.copytree(args.original_s1, root)
            patch = Path(temporary) / "reference.patch"
            patch.write_bytes(archive.read(name))
            subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=root,
                           check=True, capture_output=True)
            files = project_files(root)
            before, modules = compiler.describe(files)
            paths = tomllib.loads(files["alva.toml"].decode())["modules"]
            for module, relative in paths.items():
                files[relative] = modules[module]["source"].encode()
            after, _ = compiler.describe(files)
            if before != after:
                raise ValueError(f"Reference identity changed for {task}")
            rows.append({"task": task, "reference_revision": before, "projected_revision": after, "passed": True})
    return {"archive_sha256": SEAL, "compiler_sha256": hashlib.sha256(args.binary.read_bytes()).hexdigest(),
            "model_calls": 0, "checks": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("archive", "binary", "original-s1", "output"):
        parser.add_argument("--" + key, type=lambda value: Path(value).resolve(), required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(check(args), output, indent=2)
        output.write("\n")

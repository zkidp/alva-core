"""Build the compact SCALE-01 core and verify each original project revision."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib

PROJECTS = ("build_system", "store_split")


def build(core, compiler, destination, *, multiline=False):
    def alva(*args):
        return subprocess.check_output([compiler, *map(str, args)])

    info = {}
    with tempfile.TemporaryDirectory(prefix="scale01-core-") as temporary:
        work = Path(temporary)
        for name in PROJECTS:
            original = core / "examples" / name
            project = tomllib.loads((original / "alva.toml").read_text(encoding="utf-8"))
            output = destination / name
            output.mkdir(parents=True)
            shutil.copyfile(original / "alva.toml", output / "alva.toml")
            before, after = work / name / "original", work / name / "compact"
            air_name = project["project"]["name"] + ".air"
            alva("air", "export", original / "alva.toml", "--out-dir", before)
            for module, path in project["modules"].items():
                target = output / path
                target.parent.mkdir(parents=True, exist_ok=True)
                layout = ("--multiline",) if multiline else ()
                target.write_bytes(alva("air", "project-compact", before / air_name, module, *layout))
            alva("project", "check", output / "alva.toml")
            alva("air", "export", output / "alva.toml", "--out-dir", after)
            expected = (before / air_name).read_bytes()
            if (after / air_name).read_bytes() != expected:
                raise RuntimeError(f"Compact AIR differs from source AIR for {name}")
            files = {relative: (output / relative).read_bytes()
                     for relative in sorted({"alva.toml", *project["modules"].values()})}
            info[name] = {
                "module_count": len(project["modules"]),
                "air_sha256": hashlib.sha256(expected).hexdigest(),
                "source_bytes": sum(len(data) for path, data in files.items() if path.endswith(".alva")),
                "files": {path: hashlib.sha256(data).hexdigest() for path, data in files.items()},
            }
    return {"compiler_sha256": hashlib.sha256(compiler.read_bytes()).hexdigest(),
            "projects": info}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("core", "compiler", "output"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--multiline", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error("--output must name a new directory")
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".scale01-") as tmp:
        stage = Path(tmp) / "core"
        manifest = build(args.core.resolve(), args.compiler.resolve(), stage, multiline=args.multiline)
        (stage / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                             encoding="utf-8", newline="\n")
        stage.rename(output)


if __name__ == "__main__":
    main()

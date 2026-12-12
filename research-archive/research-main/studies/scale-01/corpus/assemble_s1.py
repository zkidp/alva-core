"""Assemble the two unchanged compact cores into one S1 project."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib

from tokenizers import Tokenizer

from generate_core import PROJECTS, build


def assemble(core, compiler, tokenizer_path, output, *, multiline=False):
    if output.exists():
        raise FileExistsError(output)
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".scale01-s1-") as tmp:
        work = Path(tmp)
        roots = work / "core"
        provenance = build(core, compiler, roots, multiline=multiline)
        stage = work / "project"
        stage.mkdir()
        modules = {}
        for name in PROJECTS:
            project = roots / name
            data = tomllib.loads((project / "alva.toml").read_text(encoding="utf-8"))
            for module, path in data["modules"].items():
                target = Path("core") / name / path
                (stage / target).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(project / path, stage / target)
                modules[module] = target.as_posix()
        entry = Path(__file__).with_name("entry.alva")
        (stage / "entry.alva").write_text(entry.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        modules["scale.entry"] = "entry.alva"
        manifest = stage / "alva.toml"
        manifest.write_text('[project]\nname = "scale01"\n\n[modules]\n' + "".join(
            f'{json.dumps(module)} = {json.dumps(path)}\n' for module, path in modules.items()
        ), encoding="utf-8", newline="\n")
        subprocess.run([compiler, "project", "check", manifest], check=True)
        if multiline:
            air = work / "air"
            subprocess.run([compiler, "air", "export", manifest, "--out-dir", air], check=True)
            (stage / "entry.alva").write_bytes(subprocess.check_output([
                compiler, "air", "project-compact", air / "scale01.air", "scale.entry", "--multiline",
            ]))
            subprocess.run([compiler, "air", "export", manifest, "--out-dir", work / "recheck"], check=True)
            if (air / "scale01.air").read_bytes() != (work / "recheck" / "scale01.air").read_bytes():
                raise RuntimeError("Multiline entry changed the assembled AIR")
        files = {}
        for path in sorted(modules.values()):
            data = (stage / path).read_bytes()
            files[path] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                           "tokens": len(tokenizer.encode(data.decode(), add_special_tokens=False).ids)}
        total = sum(info["tokens"] for info in files.values())
        result = {"source_tokens": total, "core_tokens": total - files["entry.alva"]["tokens"],
                  "tokenizer_sha256": hashlib.sha256(tokenizer_path.read_bytes()).hexdigest(),
                  "compiler_sha256": provenance["compiler_sha256"],
                  "original_projects": provenance["projects"],
                  "project_manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
                  "source": files}
        (stage / "MANIFEST.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
        stage.rename(output)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("core", "compiler", "tokenizer", "output"):
        parser.add_argument("--" + key, type=lambda x: Path(x).resolve(), required=True)
    parser.add_argument("--multiline", action="store_true")
    args = parser.parse_args()
    print(assemble(args.core, args.compiler, args.tokenizer, args.output,
                   multiline=args.multiline)["source_tokens"])

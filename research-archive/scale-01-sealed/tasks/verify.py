import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

def main():
    parser = argparse.ArgumentParser(description="Run one WP2 behavior verifier in an isolated S1 copy.")
    parser.add_argument("s1", type=Path, help="S1 directory")
    parser.add_argument("task", type=Path, help="Task directory containing verifier/behavior.rs")
    parser.add_argument("--variant", choices=("base", "reference", "negative"), default="base")
    parser.add_argument("--alva", default=os.environ.get("ALVA", "alva"))
    args = parser.parse_args()
    source, task = args.s1.resolve(), args.task.resolve()
    alva_path = Path(args.alva)
    alva = str(alva_path.resolve()) if alva_path.is_file() else args.alva
    env = os.environ.copy()
    env.pop("WP2_INVOKE_BUILD", None)
    patches = {"reference": task / "reference.patch", "negative": task / "verifier/negative/wrong.patch"}
    with tempfile.TemporaryDirectory(prefix="wp2-") as scratch:
        work = Path(scratch)
        project = work / "S1"
        shutil.copytree(source, project)
        if args.variant in patches:
            subprocess.run(["git", "apply", "--whitespace=nowarn", str(patches[args.variant])],
                           cwd=project, env=env, check=True)
        manifest = str(project / "alva.toml")
        for command in ("check", "build"):
            subprocess.run([alva, "project", command, manifest], cwd=work, env=env, check=True)
        crate = work / "out/scale01"
        shutil.copyfile(task / "verifier/behavior.rs", crate / "src/wp2.rs")
        with (crate / "src/main.rs").open("a", encoding="utf-8") as main_rs:
            main_rs.write("\n#[cfg(test)]\nmod wp2;\n")
        result = subprocess.run(["cargo", "test", "--", "--test-threads=1"], cwd=crate, env=env)
        return result.returncode

if __name__ == "__main__":
    raise SystemExit(main())

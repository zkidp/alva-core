"""Compare successful and rejected AEP edit sequences at the project hash boundary."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def exercise(exe, manifest):
    results = []
    with subprocess.Popen([exe, "agent"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          encoding="utf-8") as agent:
        def call(tool, **arguments):
            agent.stdin.write(json.dumps({"tool": tool, "request_id": str(len(results)), **arguments}) + "\n")
            agent.stdin.flush()
            reply = json.loads(agent.stdout.readline())
            results.append((tool, reply["ok"], reply["error_code"]))
            return reply["result"]

        begin = call("begin_transaction", project=str(manifest))
        baseline = begin["project_revision"]
        project = call("inspect_project")
        modules = project["modules"]
        for entity, head in modules.items():
            descriptor = call("inspect_entity", entity=head)
            name = descriptor["fields"]["name"]
            for rev in descriptor["slots"]["functions"][:1]:
                function = call("inspect_entity", entity=rev)
                symbol = name + "." + function["fields"]["name"]
                read = call("read_function", function=symbol)
                call("replace_function_body", function=symbol, expected_body_revision="0" * 64,
                     body=read["body"])
                call("replace_function_body", function=symbol, expected_body_revision=read["body_revision"],
                     body=read["body"])
            call("change_field", entity=head, field="version", value="1.2.3")
        changed = call("inspect_project")
        call("check_transaction")
        commit = call("commit_transaction")
        reopened = call("begin_transaction", project=str(manifest))
        call("abort_transaction")
        agent.stdin.close()
        assert agent.wait(timeout=15) == 0
    return {"initial": baseline, "staged": changed, "commit": commit, "reopened": reopened["project_revision"],
            "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("old", "new", "core", "out"):
        parser.add_argument(f"--{key}", required=True, type=Path)
    args = parser.parse_args()
    core = args.core.resolve()
    projects = sorted((core / "examples").rglob("alva.toml"))
    projects.extend(sorted((core / "tests/air").rglob("alva.toml")))
    outcomes = []
    with tempfile.TemporaryDirectory(prefix="alva-air-parity-") as tmp:
        for index, project in enumerate(projects):
            copies = []
            for name in ("old", "new"):
                dest = Path(tmp) / f"{index}-{name}"
                shutil.copytree(project.parent, dest, ignore=shutil.ignore_patterns("alva-air", "out", "target"))
                copies.append(dest / project.name)
            old, new = (exercise(exe.resolve(), manifest) for exe, manifest in zip((args.old, args.new), copies))
            outcomes.append({"project": project.relative_to(core).as_posix(), "equal": old == new,
                             "old": old, "new": new})
    args.out.write_text(json.dumps(outcomes, indent=2) + "\n", encoding="utf-8")
    for row in outcomes:
        print(row["project"], "match" if row["equal"] else "DIFFERENT")
    if not all(row["equal"] for row in outcomes):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

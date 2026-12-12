"""Count sealed CARD.md search terms without exporting terms or source text."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tomllib
from collections import Counter
from zipfile import ZipFile


SIZES = ("S1", "S2", "S3", "S4")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_projects(args):
    manifest = json.loads(args.manifest.read_bytes())
    projects = {}
    for size in SIZES:
        root = args.corpus / size
        config = (root / "alva.toml").read_bytes()
        spec = manifest[size]
        paths = set(tomllib.loads(config.decode())["modules"].values())
        if sha(config) != spec["manifest_sha256"] or paths != set(spec["source"]):
            raise ValueError(f"Corpus manifest mismatch at {size}")
        texts = []
        for path in sorted(paths):
            data = (root / path).read_bytes()
            if sha(data) != spec["source"][path]["sha256"]:
                raise ValueError(f"Corpus source mismatch at {size}")
            texts.extend(data.decode().splitlines())
        index = json.loads(subprocess.check_output(
            [str(args.alva.resolve()), "air", "project-index", str(root / "alva.toml")],
            stderr=subprocess.DEVNULL))
        definitions = Counter(row["symbol"].rsplit(".", 1)[-1] for row in index["definitions"])
        projects[size] = texts, definitions
    return projects


def counts_for(term, projects):
    pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(term) + r"(?![A-Za-z0-9_])")
    return {size: {"matching_lines": sum(bool(pattern.search(line)) for line in lines),
                   "same_name_definitions": definitions[term]}
            for size, (lines, definitions) in projects.items()}


def card_terms(archive, task):
    card = archive.read(f"tasks/{task}/CARD.md").decode()
    field = "- 可搜索关键词 "
    entries = [line[len(field):] for line in card.splitlines() if line.startswith(field)]
    if len(entries) != 1:
        raise ValueError(f"Expected one keyword field for {task}")
    terms = [term.strip() for term in re.split(r"[,，、]", entries[0])]
    if not all(terms):
        raise ValueError(f"Empty keyword for {task}")
    return terms


def growth_status(counts):
    s1, s4 = (counts[size]["matching_lines"] for size in ("S1", "S4"))
    return "UNDEFINED_BASELINE" if s1 == 0 else ("PASS" if s4 >= 5 * s1 else "FAIL")


def export(args):
    seal = json.loads(args.seal.read_bytes())
    archive_hash = sha(args.archive.read_bytes())
    if archive_hash != seal["sha256"]:
        raise ValueError("Archive seal mismatch")
    draw = json.loads(args.draw.read_bytes())
    tasks = [task for group in draw["draw"].values() for task in group["formal"]]
    if len(tasks) != 12 or len(set(tasks)) != 12:
        raise ValueError("Expected 12 formal tasks")
    projects = load_projects(args)
    rows = []
    with ZipFile(args.archive) as archive:
        for task in sorted(tasks):
            for ordinal, term in enumerate(card_terms(archive, task), 1):
                counts = counts_for(term, projects)
                rows.append({"task_id": task, "keyword_index": ordinal, "counts": counts,
                             "fivefold_status": growth_status(counts)})
    return {"study": "SCALE-01", "archive_sha256": archive_hash,
            "draw_sha256": sha(args.draw.read_bytes()), "manifest_sha256": sha(args.manifest.read_bytes()),
            "compiler_sha256": sha(args.alva.read_bytes()), "formal_tasks": len(tasks), "rows": rows,
            "fivefold_status_counts": dict(Counter(row["fivefold_status"] for row in rows)),
            "model_calls": 0}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "seal", "draw", "manifest", "corpus", "alva", "output"):
        p.add_argument(f"--{name}", type=Path, required=True)
    a = p.parse_args()
    result = export(a)
    with a.output.open("x", encoding="utf-8", newline="\n") as destination:
        json.dump(result, destination, indent=2)
        destination.write("\n")
    print(json.dumps(result["fivefold_status_counts"]))

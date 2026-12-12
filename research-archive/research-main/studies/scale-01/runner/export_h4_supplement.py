"""Derive H4 noise evidence from sealed cards and reference declarations."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from export_h4_keyword_counts import SIZES, card_terms, counts_for, growth_status, load_projects, sha
from qualify_linux import SEAL
from replay_s1 import project_files
from shared_pipeline import CompilerDrafts


IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_][A-Za-z0-9_-]*)*")
# The compact renderer escapes literal strings onto a single source line.
LEXEME = re.compile(r'"(?:\\.|[^"\\])*"|[A-Za-z_][A-Za-z0-9_.-]*')
EXTERN = re.compile(r"extern fn (?:`((?:\\.|[^`\\])+)`|([^ (]+))\(")


def declarations(modules):
    entries = {}
    module_without_definitions = {}
    exports = {}
    for module, data in modules.items():
        for kind, key in (("function", "functions"), ("type", "types")):
            for name, source in data[key].items():
                entries[(module, kind, name)] = source
        other_lines = []
        for line in data["fixed_source"].splitlines():
            if line.startswith("extern "):
                match = EXTERN.match(line)
                if not match:
                    raise ValueError("Unexpected compiler extern projection")
                quoted, plain = match.groups()
                name = plain if plain is not None else re.sub(r"\\([\\`])", r"\1", quoted)
                entries[(module, "extern", name)] = line
            else:
                other_lines.append(line)
        module_without_definitions[module] = tuple(other_lines)
        exports[module] = set(data["exports"])
    return entries, module_without_definitions, exports


def name_candidates(entries, modules):
    names = {name for _, _, name in entries}
    names.update(f"{module}.{name}" for module, _, name in entries)
    for data in modules.values():
        names.update(word for word in LEXEME.findall(data["source"]) if not word.startswith('"'))
    return names


def zero_reason(term, introduced_names):
    if not IDENTIFIER.fullmatch(term):
        return {"reason": "NON_IDENTIFIER"}
    if term in introduced_names:
        return {"reason": "NEW_NAME"}
    return {"reason": "OTHER",
            "note": "Identifier-shaped literal absent from the baseline and not identified as newly introduced by the reference."}


def export(args):
    input_hashes = {f"{k}_sha256": sha(getattr(args, k).read_bytes())
                    for k in ("archive", "draw", "manifest")}
    input_hashes["compiler_sha256"] = sha(args.alva.read_bytes())
    if input_hashes["archive_sha256"] != SEAL or SEAL != json.loads(args.seal.read_bytes())["sha256"]:
        raise ValueError("Sealed archive digest mismatch")
    prior = json.loads(args.prior.read_bytes())
    if any(prior[k] != v for k, v in input_hashes.items()):
        raise ValueError("Input differs from the original keyword export")
    prior_rows = {(r["task_id"], r["keyword_index"]): r for r in prior["rows"]}
    audited = json.loads(args.wp1_audit.read_bytes())["public_symbol_noise"]
    draw = json.loads(args.draw.read_bytes())["draw"]
    cohorts = {task: cohort for group in draw.values()
               for cohort, tasks in (("formal", group["formal"]), ("pilot", [group["pilot"]]))
               for task in tasks}
    if Counter(cohorts.values()) != {"formal": 12, "pilot": 3}:
        raise ValueError("Incorrect sealed task selection")
    projects = load_projects(args)
    compiler = CompilerDrafts(args.alva)
    files = project_files(args.original_s1)
    _, before = compiler.describe(files)
    fixed, module_headers, old_exports = declarations(before)
    old_names = name_candidates(fixed, before)
    keyword_rows, task_rows = [], []
    with ZipFile(args.archive) as archive, tempfile.TemporaryDirectory(prefix="scale01-h4-") as temp:
        for task, cohort in sorted(cohorts.items()):
            with tempfile.TemporaryDirectory(dir=temp) as case:
                project = Path(case) / "reference"
                shutil.copytree(args.original_s1, project)
                patch = Path(case) / "reference.patch"
                patch.write_bytes(archive.read(f"tasks/{task}/reference.patch"))
                status = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)],
                                        cwd=project, capture_output=True)
                if status.returncode:
                    raise ValueError(f"Sealed patch application failed for {task}")
                try:
                    _, after = compiler.describe(project_files(project))
                except Exception:
                    raise ValueError(f"Reference declaration export failed for {task}") from None
            changed, new_headers, new_exports = declarations(after)
            new_names = name_candidates(changed, after) - old_names
            for index, term in enumerate(card_terms(archive, task), 1):
                counts = counts_for(term, projects)
                row = {"task_id": task, "keyword_index": index, "counts": counts,
                       "fivefold_status": growth_status(counts)}
                if cohort == "formal" and prior_rows.pop((task, index), None) != row:
                    raise ValueError(f"Existing keyword counts changed for {task}")
                if row["fivefold_status"] == "UNDEFINED_BASELINE":
                    row.update(zero_reason(term, new_names))
                keyword_rows.append(row)
            symbols = []
            keys = sorted(key for key in fixed.keys() | changed.keys()
                          if fixed.get(key) != changed.get(key))
            for index, key in enumerate(keys, 1):
                module, kind, name = key
                counts = counts_for(name, projects)
                old_audit = audited.get(f"{module}.{name}")
                in_wp1 = key in fixed and module != "scale.entry" and old_audit is not None
                if in_wp1 and (not old_audit["growth_pass"] or
                               any(counts[size] != old_audit[size] for size in SIZES)):
                    raise ValueError(f"WP1 covered counts changed for {task}")
                s1 = counts["S1"]["matching_lines"]
                symbols.append({"symbol_index": index, "counts": counts,
                                "change": "ADDED" if key not in fixed else
                                ("REMOVED" if key not in changed else "MODIFIED"),
                                "definition_kind": kind,
                                "s4_over_s1": counts["S4"]["matching_lines"] / s1 if s1 else None,
                                "fivefold_status": growth_status(counts),
                                "wp1_writable_core_symbol": in_wp1})
            if not symbols:
                raise ValueError(f"No named changes found for {task}")
            ratios = [row["s4_over_s1"] for row in symbols if row["s4_over_s1"] is not None]
            task_rows.append({"task_id": task, "cohort": cohort, "symbols": symbols,
                              "symbol_count": len(symbols),
                              "minimum_measurable_s4_over_s1": min(ratios, default=None),
                              "undefined_baseline_symbols": len(symbols) - len(ratios),
                              "all_symbols_fivefold": all(row["fivefold_status"] == "PASS" for row in symbols),
                              "module_fixed_sections_changed": sum(module_headers.get(m) != new_headers.get(m)
                                  for m in module_headers.keys() | new_headers.keys()),
                              "export_membership_changes": sum(len(old_exports.get(m, set()) ^ new_exports.get(m, set()))
                                  for m in old_exports.keys() | new_exports.keys())})
    if prior_rows:
        raise ValueError("Incomplete comparison with original formal keyword rows")
    return {"study": "SCALE-01", **input_hashes,
            "original_keyword_export_sha256": sha(args.prior.read_bytes()),
            "wp1_audit_sha256": sha(args.wp1_audit.read_bytes()),
            "formal_tasks": 12, "pilot_tasks": 3, "model_calls": 0,
            "keyword_rows": keyword_rows, "task_rows": task_rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("archive", "seal", "draw", "manifest", "corpus", "alva",
                   "original-s1", "prior", "wp1-audit", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    result = export(args)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2)
        out.write("\n")

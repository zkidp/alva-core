"""Zero-model qualification of C1 against frozen CL-MECH-01 edit replay."""
import argparse
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SOURCE = HERE.parent / "cl-pilot-01-raw-source"
PILOT = HERE.parent / "cl-pilot-02-raw-source"
MECH = load("clmech02_reference", HERE.parent / "cl-mech-01-pilot-failure-mechanism-audit" / "audit.py")
PREP = MECH.PREP
ADAPTER = load("clmech02_adapter", HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py")
POST = load("clmech02_post", HERE / "post_edit_check.py")


def host_path(value):
    if os.name != "nt" and re.match(r"^[A-Za-z]:/", value):
        return Path("/mnt") / value[0].lower() / value[3:]
    return Path(value)


def accepted_edits(archive_path):
    values = []
    with zipfile.ZipFile(archive_path) as archive:
        for name in archive.namelist():
            match = re.fullmatch(r"evidence/tool-(\d+)-(\d+)\.json", name)
            if not match:
                continue
            row = json.loads(archive.read(name))
            if row.get("call", {}).get("name") == "edit" and row.get("response", {}).get("ok") is True:
                values.append(((int(match.group(1)), int(match.group(2))), row))
    return [row for _, row in sorted(values)]


def normalize(value):
    value = copy.deepcopy(value)
    if isinstance(value, dict):
        value.pop("accounting", None)
        return {key: normalize(item) for key, item in value.items()}
    if isinstance(value, list):
        return [normalize(item) for item in value]
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--research-git", required=True)
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    args = parser.parse_args()
    research_git, core, binary = map(lambda value: Path(value).resolve(),
                                     (args.research_git, args.core, args.binary))
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    results = json.loads((PILOT / "results/RESULTS.json").read_text(encoding="utf-8"))
    reference = json.loads((HERE.parent / "cl-mech-01-pilot-failure-mechanism-audit" / "EDIT-REPLAY.json").read_text(encoding="utf-8"))
    manifests = {row["slot"]: row for row in results["raw_archives"]}
    reference_slots = {row["slot"]: row for row in reference["slots"]}
    checks, traces = {}, {}
    with tempfile.TemporaryDirectory(prefix="cl-mech-02-validation-") as temporary:
        root = Path(temporary)
        trusted = root / "trusted"
        PREP.trusted(core, trusted, config["application_commit"])
        for task, slot_id in (("W02-1", "CLP02-W02-1-ALVA"), ("W02-2", "CLP02-W02-2-ALVA")):
            project = root / task / "source"
            project.parent.mkdir()
            project.mkdir()
            MECH.export_baseline(research_git, core, project, config["application_commit"], task, "ALVA")
            host = PREP.make_host("ALVA", project, trusted, task, binary, root / task)
            edits = accepted_edits(host_path(manifests[slot_id]["local_path"]))
            expected = reference_slots[slot_id]["edits"]
            rows = []
            for index, (record, expected_row) in enumerate(zip(edits, expected), 1):
                arguments = json.loads(record["call"]["arguments"])
                answer, terminal, automatic = POST.execute("edit", arguments, host, {"edits": index - 1},
                    "C1", ADAPTER, config["limits"]["max_post_edit_check_delivery_utf8_bytes"])
                diagnostic_text = "" if automatic["status"] == "PASS" else json.dumps(automatic["result"], ensure_ascii=False)
                diagnostic = MECH.diagnostic_class(diagnostic_text) if diagnostic_text else None
                rows.append({"edit": index, "edit_ok": answer.get("ok") is True, "terminal": terminal,
                             "revision": answer.get("source_revision"), "revision_after_check": automatic["source_revision_after_check"],
                             "check": automatic["status"], "category": diagnostic["category"] if diagnostic else None,
                             "code": diagnostic["code"] if diagnostic else None,
                             "expected_category": expected_row["diagnostic"]["category"] if expected_row["diagnostic"] else None,
                             "expected_code": expected_row["diagnostic"]["code"] if expected_row["diagnostic"] else None,
                             "bounded": automatic["delivered_result_utf8_bytes"] <= config["limits"]["max_post_edit_check_delivery_utf8_bytes"],
                             "diagnostic_bytes": automatic["diagnostic_utf8_bytes"]})
            revision = host.snapshot()[0]
            rejected, rejected_terminal, rejected_auto = POST.execute("edit", {"revision": revision,
                "path": "src/main.alva", "old": "CL_MECH_NEVER_PRESENT", "new": "x"}, host,
                {"edits": len(edits)}, "C1", ADAPTER, config["limits"]["max_post_edit_check_delivery_utf8_bytes"])
            traces[task] = rows
            checks[f"{task}_all_edits_accepted"] = all(row["edit_ok"] for row in rows)
            checks[f"{task}_diagnostics_exact"] = all((row["category"], row["code"]) == (row["expected_category"], row["expected_code"]) for row in rows)
            checks[f"{task}_failures_nonterminal"] = all(row["terminal"] is None for row in rows)
            checks[f"{task}_checks_preserve_revision"] = all(row["revision"] == row["revision_after_check"] for row in rows)
            checks[f"{task}_bounded"] = all(row["bounded"] for row in rows)
            checks[f"{task}_final_revision_exact"] = revision == reference_slots[slot_id]["final_revision"]
            checks[f"{task}_rejected_edit_no_check"] = rejected.get("ok") is False and rejected_auto is None and rejected_terminal is None

        c0a, c0b = root / "c0a/source", root / "c0b/source"
        c0a.parent.mkdir(); c0b.parent.mkdir(); c0a.mkdir(); c0b.mkdir()
        for project in (c0a, c0b):
            MECH.export_baseline(research_git, core, project, config["application_commit"], "W02-1", "ALVA")
        host_a = PREP.make_host("ALVA", c0a, trusted, "W02-1", binary, root / "c0a")
        host_b = PREP.make_host("ALVA", c0b, trusted, "W02-1", binary, root / "c0b")
        first = json.loads(accepted_edits(host_path(manifests["CLP02-W02-1-ALVA"]["local_path"]))[0]["call"]["arguments"])
        base_answer, base_terminal = ADAPTER.execute_call("edit", first, host_a, {"edits": 0})
        c0_answer, c0_terminal, c0_auto = POST.execute("edit", first, host_b, {"edits": 0}, "C0", ADAPTER,
            config["limits"]["max_post_edit_check_delivery_utf8_bytes"])
        checks["C0_model_facing_behavior_unchanged"] = normalize(base_answer) == normalize(c0_answer) and base_terminal == c0_terminal and c0_auto is None
        checks["C0_revision_unchanged"] = host_a.snapshot()[0] == host_b.snapshot()[0]
    result = {"schema": "alva.cl-mech-02.zero-model-validation.v1",
              "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
              "traces": traces, "model_generation_calls": 0, "input_token_counter_calls": 0}
    (HERE / "ZERO-MODEL-VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

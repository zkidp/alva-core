#!/usr/bin/env python3
"""Zero-model qualification and slot-001 retrospective resolution."""
from __future__ import annotations

import argparse, copy, hashlib, json, shutil, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
from evaluator import EvaluatorInfrastructureError, evaluate

def canon(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")
def sha(data): return hashlib.sha256(data).hexdigest()
def load(path): return json.loads(Path(path).read_text(encoding="utf-8"))
def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True); Path(path).write_bytes(canon(value))

def apply_variant(root, variant):
    path = root / variant["path"]
    if "result_bytes_utf8" in variant:
        path.write_text(variant["result_bytes_utf8"], encoding="utf-8", newline="\n")
    elif variant.get("operation") == "remove_final_two_bytes":
        path.write_bytes(path.read_bytes()[:-2])
    elif "append_utf8" in variant:
        path.write_text(path.read_text(encoding="utf-8") + variant["append_utf8"],
                        encoding="utf-8", newline="\n")
    else:
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(variant["old"], variant["new"], 1),
                        encoding="utf-8", newline="\n")

def eval_step(binary, root, sid, hashes, build):
    spec = STUDY / f"freeze/evaluators/{sid}.json"
    return evaluate(binary, root, spec, hashes[sid], build)

def must_incident(fn, code):
    try: fn()
    except EvaluatorInfrastructureError as exc: return str(exc) == code, str(exc)
    return False, "NO_INCIDENT"

def verify_private(root):
    manifest = load(root / "PRIVATE-EVIDENCE-MANIFEST.json")
    errors = []
    for row in manifest["records"]:
        path = root / row["path"]
        if not path.is_file() or path.stat().st_size != row["bytes"] or sha(path.read_bytes()) != row["sha256"]:
            errors.append(row["path"])
    if sha(canon(manifest["records"])) != manifest["aggregate_sha256"]:
        errors.append("aggregate")
    episode = root / "episodes/001-STORE-E01-S0"
    attempts = sorted((episode / "attempts").glob("*"))
    sent = [path for path in attempts if (path / "receipt.json").is_file()]
    receipts = [load(path / "receipt.json") for path in sent]
    tools = [load(path) for path in sorted((episode / "tools").glob("*.json"))]
    usage = {key: sum(row["usage"][key] for row in receipts)
             for key in ("input_tokens", "output_tokens", "total_tokens")}
    return {"errors": errors, "evidence_aggregate_sha256": manifest["aggregate_sha256"],
            "sealed_requests": len(attempts), "provider_attempts": len(sent),
            "completed_responses": sum(row["response_status"] == "completed" for row in receipts),
            "tool_dispatches": len(tools), "exact_source_edits": sum(
                row["name"] == "exact_source_edit" for row in tools), "usage": usage,
            "request_hashes": [load(path / "seal.json")["sha256"] for path in attempts],
            "response_hashes": [row["response_sha256"] for row in receipts],
            "tool_hashes": [sha(path.read_bytes()) for path in sorted((episode / "tools").glob("*.json"))],
            "terminal_pre_verifier_state": load(attempts[-1] / "admission.json")["reason"]}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--private-evidence",type=Path,required=True); args=parser.parse_args()
    binary=args.binary.resolve(); private=args.private_evidence.resolve()
    specs=sorted((STUDY/"freeze/evaluators").glob("*.json"))
    hashes={path.stem:sha(path.read_bytes()) for path in specs}
    rows=[]
    with tempfile.TemporaryDirectory(prefix="alva-p2-03-amend-") as td:
        temp=Path(td)
        reference_pass=target_fail=malformed_fail=0
        predecessor_checks=[]
        for spec in specs:
            sid=spec.stem; project="store_split" if sid.startswith("STORE") else "build_system"
            number=int(sid[-2:]); ref=STUDY/f"freeze/chains/{project}/P{number}"
            result=eval_step(binary,ref,sid,hashes,temp/f"ref-{sid}")
            reference_pass += result["joint_correctness"]
            wrong=temp/f"wrong-{sid}"; shutil.copytree(ref,wrong)
            apply_variant(wrong,load(STUDY/f"freeze/variants/{sid}-targeted-wrong.json"))
            wrong_result=eval_step(binary,wrong,sid,hashes,temp/f"wrong-build-{sid}")
            target_fail += not wrong_result["joint_correctness"]
            malformed=temp/f"malformed-{sid}"; shutil.copytree(ref,malformed)
            apply_variant(malformed,load(STUDY/f"freeze/variants/{sid}-malformed.json"))
            malformed_result=eval_step(binary,malformed,sid,hashes,temp/f"bad-build-{sid}")
            malformed_fail += not malformed_result["joint_correctness"]
            pred=STUDY/f"freeze/chains/{project}/P{number-1}"
            pred_result=eval_step(binary,pred,sid,hashes,temp/f"pred-{sid}")
            new_positive=[rule for rule in load(spec)["rules"] if rule["kind"]=="contains" and
                (not (STUDY/f"freeze/chains/{project}/P{number-1}"/rule["file"]).is_file() or
                 rule["value"] not in (STUDY/f"freeze/chains/{project}/P{number-1}"/rule["file"]).read_text(encoding="utf-8"))]
            if new_positive:
                predecessor_checks.append({"transition":sid,"expected_fail":True,
                                           "ordinary_fail":not pred_result["joint_correctness"]})
        synthetic=temp/"synthetic-missing"; shutil.copytree(STUDY/"freeze/chains/store_split/P1",synthetic)
        (synthetic/"src/evolution_policy.alva").unlink()
        synthetic_result=eval_step(binary,synthetic,"STORE-E01",hashes,temp/"synthetic-build")
        missing_reason=any(row["reason"]=="MISSING_REQUIRED_SOURCE_PATH" for row in synthetic_result["rules"])
        corrupt=temp/"corrupt.json"; corrupt.write_text("{",encoding="utf-8")
        corrupt_hash=sha(corrupt.read_bytes())
        bad_spec=must_incident(lambda:evaluate(binary,STUDY/"freeze/chains/store_split/P1",corrupt,corrupt_hash),"MALFORMED_EVALUATOR_CONTRACT")
        missing_root=must_incident(lambda:evaluate(binary,temp/"absent",specs[0],hashes[specs[0].stem]),"AUTHORITATIVE_PROJECT_ROOT_UNAVAILABLE")
        mismatch=must_incident(lambda:evaluate(binary,STUDY/"freeze/chains/store_split/P1",STUDY/"freeze/evaluators/STORE-E01.json","0"*64),"EVALUATOR_HASH_MISMATCH")
        slot1=eval_step(binary,private/"authoritative-primary/store_split/S0","STORE-E01",hashes,temp/"slot1")
    evidence=verify_private(private)
    checks={"A_all_16_reference_states_pass":reference_pass==16,
            "B_all_16_targeted_wrong_ordinary_fail":target_fail==16,
            "C_all_16_malformed_ordinary_fail":malformed_fail==16,
            "D_introduction_predecessors_ordinary_fail":bool(predecessor_checks) and all(x["ordinary_fail"] for x in predecessor_checks),
            "E_synthetic_missing_path_structured_fail":not synthetic_result["joint_correctness"] and missing_reason,
            "F_corrupt_spec_fail_closed":bad_spec[0],
            "G_unavailable_root_fail_closed":missing_root[0],
            "H_hash_mismatch_fail_closed":mismatch[0],
            "slot_001_exact_P0_is_ordinary_fail":slot1["status"]=="FAIL" and any(x["reason"]=="MISSING_REQUIRED_SOURCE_PATH" for x in slot1["rules"]),
            "slot_001_private_evidence_exact":not evidence["errors"] and evidence["provider_attempts"]==5 and evidence["tool_dispatches"]==5 and evidence["exact_source_edits"]==0 and evidence["usage"]=={"input_tokens":188912,"output_tokens":406,"total_tokens":189318}}
    qualification={"checks":[{"check":k,"status":"PASS" if v else "FAIL"} for k,v in checks.items()],
        "counts":{"malformed_ordinary_fail":malformed_fail,"reference_pass":reference_pass,
                  "targeted_wrong_ordinary_fail":target_fail,"introduction_predecessors":len(predecessor_checks)},
        "model_calls_executed":0,"status":"PASS" if all(checks.values()) else "FAIL"}
    write(HERE/"P2-03-EVALUATOR-QUALIFICATION.json",qualification)
    slot1_summary={"compiler_pass":slot1["compiler_pass"],
        "failure_class":slot1["failure_class"],"host_contract_pass":slot1["host_contract_pass"],
        "joint_correctness":slot1["joint_correctness"],"public_tests_pass":slot1["public_tests_pass"],
        "rules":slot1["rules"],"status":slot1["status"]}
    resolution={"incident":"P2-03-INCIDENT-01","model_trajectory":"ORIGINAL_INCIDENT_WAVE_EVIDENCE",
        "original_provider_attempts":5,"repaired_evaluator_result":slot1_summary,"rerun":False,
        "scientific_disposition":"ORDINARY_TASK_FAIL","slot":1,
        "source_tree_sha256":"7603a39a507c71191d3c4fe75207dc3d15b974d9ceade81c9785fffae2b91bf7",
        "trajectory_binding":evidence,"transition":"STORE-E01"}
    write(HERE/"P2-03-SLOT-001-RESOLUTION.json",resolution)
    print(json.dumps({"qualification":qualification["status"],"slot_001":"ORDINARY_TASK_FAIL",
        "model_calls":0,"counts":qualification["counts"]},sort_keys=True))
    return 0 if all(checks.values()) else 1
if __name__=="__main__": raise SystemExit(main())

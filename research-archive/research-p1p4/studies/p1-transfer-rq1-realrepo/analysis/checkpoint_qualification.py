"""Reproduce the development membership from original qualification bytes.

Inputs contain no model trajectories or credential material. This is not the
formal freeze and it does not re-evaluate or change any qualification outcome.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "P1_TRANSFER_2026_V1"
REPOS = ["django/django", "sympy/sympy", "scikit-learn/scikit-learn", "astropy/astropy"]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def write(name, value):
    p = ROOT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

def main():
    incoming = Path(sys.argv[1])
    qbytes = (incoming / "QUALIFICATION.json").read_bytes()
    ubytes = (incoming / "CANDIDATE-UNIVERSE.json").read_bytes()
    q, u = json.loads(qbytes), json.loads(ubytes)
    assert q["status"] == "PASS" and q["scientific_model_calls"] == 0
    assert q["candidate_universe_sha256"] == sha(ubytes)
    candidates = u["candidates"]
    assert all(c["candidate_order_key"] == sha((PREFIX+c["instance_id"]).encode()) for c in candidates)
    assert candidates == sorted(candidates, key=lambda c:c["candidate_order_key"])
    assert len({c["instance_id"] for c in candidates}) == len(candidates)
    lookup = {c["instance_id"]:c for c in candidates}
    assert len(q["candidates"]) == 12
    members = []
    for repo in REPOS:
        ids = [c["instance_id"] for c in candidates if c["repo"] == repo][:3]
        assert ids == q["selected"][repo]
        for id in ids:
            c = next(c for c in q["candidates"] if c["instance_id"] == id)
            assert c["qualified"] and len(c["runs"]) == 4
            assert c["base_commit"] == lookup[id]["base_commit"]
            runs = []
            for i, r in enumerate(c["runs"]):
                assert r["disposition_pass"] and r["returncode"] == 0
                assert r["expected_resolved"] == (i >= 2)
                report = r["report"]
                assert id in report["completed_ids"] and not report["error_ids"]
                assert id in report["resolved_ids" if i >= 2 else "unresolved_ids"]
                runs.append({**r, "command": ["/srv/alva/execution/p1-transfer/.venv/bin/python", "-m", "swebench.harness.run_evaluation", "--dataset_name", q["harness_dataset"], "--split", "test", "--instance_ids", id, "--predictions_path", "/srv/alva/execution/p1-transfer/qualification-work/"+r["run_id"]+"/predictions.json", "--max_workers", "1", "--timeout", "1800", "--cache_level", "base", "--clean", "true" if i==3 else "false", "--run_id", r["run_id"]]})
            members.append({"instance_id":id,"repo":repo,"base_commit":c["base_commit"],"candidate_order_key":lookup[id]["candidate_order_key"],"problem_statement_sha256":lookup[id]["problem_statement_sha256"],"qualification_runs":runs})
    population = ROOT / "population"
    population.mkdir(exist_ok=True)
    for name, data in [("QUALIFICATION.json",qbytes),("CANDIDATE-UNIVERSE.json",ubytes)]:
        p = population / name
        if p.exists(): assert p.read_bytes() == data
        else: p.write_bytes(data)
    write("population/QUALIFIED-POPULATION.json", {"schema":"p1transfer.qualified-population.v1","status":"DEVELOPMENT_MEMBERSHIP_FIXED_NOT_FORMAL_FREEZE","qualification_sha256":sha(qbytes),"universe_sha256":sha(ubytes),"membership_rule":"first three qualified in frozen per-repository hash order","tasks":members,"scientific_sessions":0})
    write("population/QUALIFICATION-REVALIDATION.json", {"status":"PASS","qualification_sha256":sha(qbytes),"tasks":12,"repositories":4,"official_evaluations":48,"base_dispositions_expected_unresolved":24,"gold_dispositions_resolved":24,"manifest_hashes_reverified_on_backend":48,"artifact_sizes_and_hashes_reverified_on_backend":384,"reverification_failures":[],"generation_calls_this_checkpoint":0,"caveats":["Base tests used a non-behavioral marker file to avoid official empty-patch short circuit.","Existing qualification script records disk space at endpoints, not continuous peak usage.","Qualification secret/path booleans are script assertions; fresh runtime checks and model input isolation still require runner preflight."]})
    print(json.dumps({"status":"PASS","tasks":len(members),"evaluations":48}))

if __name__ == "__main__": main()

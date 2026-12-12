#!/usr/bin/env python3
"""Blind raw case evidence for migration coding.

Input : raw cases JSON {run_id: evidence} (extract_cases.py output).
Output:
  BLINDED-CASES/case-NNNN.json   (no stage/run/version/RFC/date metadata)
  BLIND-MANIFEST.json            case_id -> sha256 (no stage info)
  UNBLIND-KEY.json               case_id -> original identity (sealed)
  MIGRATION-FREEZE.json          seed, counts, artifact hashes
"""
import argparse, hashlib, json, os, random, re, sys

STAGE_LEAK_KEYS = {"task", "arm", "rep", "run_id", "stage", "started_at",
                   "completed_at", "wall_clock_s", "final_air_hash",
                   "session", "binary", "version", "harness", "date"}

SCRUBS = [
    (re.compile(r"\bCONFIRMATORY-01\b", re.I), "HELDOUT-SUITE"),
    (re.compile(r"\bRFC-\d{4}\b", re.I), "RFC"),
    (re.compile(r"\b[Hh]\d{2}\b"), "TASKID"),
    (re.compile(r"\b[Tt]\d{2}\b"), "TASKID"),
    (re.compile(r"\bWave \d+\b", re.I), "Wave N"),
    (re.compile(r"\b(FORMAL|CONFIRMATORY)\b", re.I), "STAGE"),
    (re.compile(r"\brun-\d+\b", re.I), "run-N"),
]


def scrub_strings(obj):
    if isinstance(obj, str):
        s = obj
        for rx, repl in SCRUBS:
            s = rx.sub(repl, s)
        return s
    if isinstance(obj, dict):
        return {k: scrub_strings(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub_strings(x) for x in obj]
    return obj


def strip_stage(obj):
    """Remove stage-identifying fields recursively."""
    if isinstance(obj, dict):
        return {k: strip_stage(v) for k, v in obj.items()
                if k.lower() not in STAGE_LEAK_KEYS}
    if isinstance(obj, list):
        return [strip_stage(x) for x in obj]
    return obj


def sha256(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest().upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="raw cases JSON")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--seed", type=int, default=20260822)
    args = ap.parse_args()
    raw = json.load(open(args.raw))
    os.makedirs(os.path.join(args.out_dir, "BLINDED-CASES"), exist_ok=True)

    rng = random.Random(args.seed)
    run_ids = sorted(raw.keys())
    rng.shuffle(run_ids)
    case_ids = ["CASE-%04d" % i for i in range(1, len(run_ids) + 1)]

    manifest = {}
    unblind = {}
    frozen_files = {}
    stage_counts = {}
    for cid, rid in zip(case_ids, run_ids):
        case = strip_stage(raw[rid])
        case["case_id"] = cid
        # keep the evidence the rubric needs; ensure no raw identifiers survive
        text = json.dumps(case, sort_keys=True)
        case = scrub_strings(case)
        if case.get("run_meta") == {}:
            case.pop("run_meta", None)
        text = json.dumps(case, sort_keys=True)
        assert re.search(r"\b(H\d{2}|T\d{2}|RFC-\d{4}|Wave \d+|FORMAL|CONFIRMATORY|r\d+)\b", text, re.I) is None, \
            ("stage leak in " + cid)
        fp = os.path.join(args.out_dir, "BLINDED-CASES", cid + ".json")
        with open(fp, "w", encoding="utf-8") as f:
            json.dump(case, f, indent=1, sort_keys=True)
        manifest[cid] = sha256(open(fp, encoding="utf-8").read())
        unblind[cid] = raw[rid]["run_meta"]
        stage = raw[rid]["run_meta"].get("stage") or "UNKNOWN"
        stage_counts[stage] = stage_counts.get(stage, 0) + 1
        frozen_files[fp] = manifest[cid]

    json.dump(manifest, open(os.path.join(args.out_dir, "BLIND-MANIFEST.json"), "w"),
              indent=1, sort_keys=True)
    json.dump(unblind, open(os.path.join(args.out_dir, "UNBLIND-KEY.json"), "w"),
              indent=1, sort_keys=True)
    freeze = {
        "freeze_date": "2026-08-22",
        "seed": args.seed,
        "n_cases": len(run_ids),
        "stage_counts": stage_counts,
        "protocol": "MIGRATION-CODING-PROTOCOL.md",
        "sealed_key": "UNBLIND-KEY.json (do not open until coding frozen)",
        "artifact_sha256": frozen_files,
    }
    json.dump(freeze, open(os.path.join(args.out_dir, "MIGRATION-FREEZE.json"), "w"),
              indent=1, sort_keys=True)
    print("blinded", len(case_ids), "cases; stage_counts:", stage_counts)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Shared E3 frozen-analysis utilities.

Reads ONLY e3-execution/out/RUN-* (the 96 formal runs). The
out-defect-hold-* archive is never touched. Everything here is deterministic
and mirrors the frozen definitions in CHURN-CLASSIFIER.md, D-ANALYSIS-PLAN.md
(v1.1), D-AMENDMENT-01 and experiment3-preregistration.md (v2.4).
"""

import csv
import importlib.util
import json
import os
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.dirname(HERE)                 # .../e3-feasibility/analysis
FEAS = os.path.dirname(ANALYSIS)                 # .../e3-feasibility
EVIDENCE = os.path.join(FEAS, "e3-execution", "out")
LOG_PATH = os.path.join(FEAS, "e3-execution",
                        "schedule-execution-log.jsonl")
FINGERPRINT_PATH = os.path.join(EVIDENCE, "FINGERPRINT.json")

TASKS = ["M%02d" % i for i in range(1, 13)] + \
        ["N%02d" % i for i in range(1, 13)]
ARMS = ["LOW", "HIGH"]
REPS = ["r1", "r2"]

RUN_RE = re.compile(r"^RUN-([MN]\d\d)-(LOW|HIGH)-(r[12])$")
ISO_FMT = "%Y-%m-%dT%H:%M:%SZ"


def load_classifier():
    path = os.path.join(FEAS, "scripts", "churn_classifier.py")
    spec = importlib.util.spec_from_file_location("e3_churn_classifier", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CLASSIFIER = load_classifier()


def parse_iso(s):
    return datetime.strptime(s, ISO_FMT)


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run_key_from_dir(name):
    m = RUN_RE.match(name)
    if not m:
        return None
    return {"task_id": m.group(1), "arm": m.group(2), "rep": m.group(3)}


def run_dir_path(task_id, arm, rep):
    return os.path.join(EVIDENCE, "RUN-%s-%s-%s" % (task_id, arm, rep))


def load_run(task_id, arm, rep):
    d = run_dir_path(task_id, arm, rep)
    return {
        "prov": read_json(os.path.join(d, "provenance.json")),
        "traj": [json.loads(ln) for ln in
                 open(os.path.join(d, "trajectory.jsonl"), encoding="utf-8")
                 if ln.strip()],
        "ver": read_json(os.path.join(d, "verifier.json")),
        "fs": read_json(os.path.join(d, "final-state.json")),
        "churn": read_json(os.path.join(d, "churn-derived.json")),
        "tel": [json.loads(ln) for ln in
                open(os.path.join(d, "telemetry.jsonl"), encoding="utf-8")
                if ln.strip()],
        "dir": d,
    }


def recompute_churn(run):
    """Re-derive the frozen churn score from raw trajectory + final state."""
    traj = {
        "calls": [{"tool": c["tool"], "ok": c["ok"],
                   "output_revision": c.get("output_revision")}
                  for c in run["traj"]],
        "final_reachable_revisions":
            list(run["fs"].get("reachable_revisions") or []),
    }
    return CLASSIFIER.classify(traj)


def read_csv_rows(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, fieldnames, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def merge_json(path, section, value):
    data = {}
    if os.path.exists(path):
        data = read_json(path)
    data[section] = value
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
    return data


def cp_interval(x, n, alpha=0.05):
    """Exact Clopper-Pearson 95% interval for x successes / n trials."""
    from scipy.stats import beta
    if n <= 0:
        return (float("nan"), float("nan"))
    lo = beta.ppf(alpha / 2, x, n - x + 1) if x > 0 else 0.0
    hi = beta.ppf(1 - alpha / 2, x + 1, n - x) if x < n else 1.0
    return (float(lo), float(hi))

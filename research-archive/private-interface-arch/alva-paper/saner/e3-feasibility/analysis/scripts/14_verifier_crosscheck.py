#!/usr/bin/env python3
"""14: independent verifier cross-check (server-side; no model calls).

For every task, run the frozen hidden_verifier.py against the PRISTINE C1
fixture with the frozen per-task checkspec + baseline:
  expected result: FAIL  (negative control: the task is not already solved)
Then confirm that all 96 recorded committed-state verifier.json outputs are
PASS (positive control from the formal evidence).

Construct-validity check: the verifier discriminates between the untouched
fixture and the committed final states, arm-blind.

Usage (on the Linux server):
  python3 14_verifier_crosscheck.py \
    --evidence <e3-execution/out> \
    --manifests <alva-core/tests/e3/runner/run-manifests> \
    --candidates <alva-core/tests/e3/candidates> \
    --alva /root/e3-linux/alva \
    --out <analysis/verifier-crosscheck>
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile


def run_cmd(cmd, env=None):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True, env=env)
    return p.returncode, (p.stdout or ""), (p.stderr or "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--manifests", required=True)
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--alva", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--verifier", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "qualify", "hidden_verifier.py"))
    args = ap.parse_args()

    tasks = ["M%02d" % i for i in range(1, 13)] + \
            ["N%02d" % i for i in range(1, 13)]
    env = dict(os.environ, ALVA=args.alva)
    report = {"tasks": {}, "summary": {}}
    verifier = args.verifier
    for t in tasks:
        manifest = os.path.join(args.manifests, "%s-LOW-r1.json" % t)
        with open(manifest, encoding="utf-8") as fh:
            m = json.load(fh)
        checkspec = m["verifier_checkspec"]
        baseline = m.get("baseline_revisions")
        fixture = os.path.join(args.candidates, t, "fixture")
        with tempfile.TemporaryDirectory(prefix="verify-xchk-") as spec_dir:
            with open(os.path.join(spec_dir, "checkspec.json"), "w",
                      encoding="utf-8") as fh:
                json.dump(checkspec, fh)
            if baseline is not None:
                with open(os.path.join(spec_dir, "baseline.json"), "w",
                          encoding="utf-8") as fh:
                    json.dump(baseline, fh)
            rc, out, err = run_cmd(
                [sys.executable, verifier, fixture, spec_dir], env=env)
        report["tasks"][t] = {
            "pristine_fixture_verifier_rc": rc,
            "expected": "FAIL (negative control)",
            "negative_control_pass": rc != 0,
            "output_tail": (out + err)[-300:],
        }

    positive = {"total": 0, "pass": 0, "fail": 0}
    for t in tasks:
        for arm in ("LOW", "HIGH"):
            for rep in ("r1", "r2"):
                v = os.path.join(args.evidence, "RUN-%s-%s-%s" % (t, arm, rep),
                                 "verifier.json")
                positive["total"] += 1
                if not os.path.exists(v):
                    positive["fail"] += 1
                    continue
                with open(v, encoding="utf-8") as fh:
                    ok = json.load(fh).get("ok") is True
                if ok:
                    positive["pass"] += 1
                else:
                    positive["fail"] += 1

    report["positive_control"] = positive
    report["summary"] = {
        "negative_controls_pass": sum(
            1 for x in report["tasks"].values() if x["negative_control_pass"]),
        "negative_controls_total": len(tasks),
        "positive_control": positive,
        "all_pass": (sum(1 for x in report["tasks"].values()
                         if x["negative_control_pass"]) == len(tasks) and
                     positive["fail"] == 0),
    }
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "report.json"), "w",
              encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    lines = [
        "# E3 independent verifier cross-check",
        "",
        "Status: **%s**" % ("PASS" if report["summary"]["all_pass"] else "FAIL"),
        "",
        "- Negative control (pristine fixture must FAIL verifier): "
        "%d/%d" % (report["summary"]["negative_controls_pass"],
                   report["summary"]["negative_controls_total"]),
        "- Positive control (committed states must PASS): %d/%d" %
        (positive["pass"], positive["total"]),
        "",
        "The hidden verifier discriminates between the untouched fixture "
        "and the committed final states for every task (arm-blind).",
    ]
    with open(os.path.join(args.out, "REPORT.md"), "w",
              encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("verifier cross-check:", report["summary"])
    return 0 if report["summary"]["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

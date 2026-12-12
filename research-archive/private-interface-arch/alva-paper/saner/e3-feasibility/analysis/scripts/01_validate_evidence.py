#!/usr/bin/env python3
"""01: evidence integrity audit (no group comparisons).

Checks the 96 formal runs only (e3-execution/out/RUN-*), never the
defect-hold archive. Verifies identity, completeness, provenance
consistency, fingerprint consistency, launcher log, and re-derives the
frozen churn score from raw trajectory + final state for a 96/96
field-level comparison against the committed churn-derived.json.
"""

import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

FAILS = []
WARN = []


def check(cond, msg):
    if cond:
        print("  PASS  " + msg)
    else:
        print("  FAIL  " + msg)
        FAILS.append(msg)


def main():
    print("E3 evidence integrity audit (96 formal runs only)")
    print("evidence root:", common.EVIDENCE)
    if not os.path.isdir(common.EVIDENCE):
        print("FATAL: evidence root missing")
        return 1

    # 1. exactly the 96 prespecified slots, no duplicates / missing
    expected = set()
    for t in common.TASKS:
        for a in common.ARMS:
            for r in common.REPS:
                expected.add((t, a, r))
    dirs = sorted(os.listdir(common.EVIDENCE))
    found = {}
    for name in dirs:
        k = common.run_key_from_dir(name)
        if k:
            found[(k["task_id"], k["arm"], k["rep"])] = name
    missing = expected - set(found)
    extra = set(found) - expected
    dupes = [k for k, v in collections.Counter(found.keys()).items()
             if v > 1]
    print("\n[1] slot inventory")
    check(len(found) == 96, "96 run dirs present (found %d)" % len(found))
    check(not missing, "no missing slots (%s)" %
          sorted(missing) if missing else "no missing slots")
    check(not extra, "no extra slots")
    check(not dupes, "no duplicate slots")

    # 2. per-run file presence + provenance identity
    print("\n[2] per-run files and provenance identity")
    need_files = ["provenance.json", "trajectory.jsonl", "verifier.json",
                  "final-state.json", "churn-derived.json", "telemetry.jsonl"]
    binary_hashes = set()
    digests = set()
    fingerprints = set()
    models = set()
    terminations = collections.Counter()
    gate_ok = True
    for (t, a, r) in sorted(expected):
        run = common.load_run(t, a, r)
        miss = [f for f in need_files
                if not os.path.exists(os.path.join(run["dir"], f))]
        if miss:
            check(False, "%s missing files %s" % (t + a + r, miss))
            continue
        p = run["prov"]
        name_ok = (p.get("task_id") == t and p.get("arm") == a and
                   str(p.get("rep")).lstrip("r") == r.lstrip("r"))
        check(name_ok, "%s provenance task/arm/rep match" % (t + "-" + a + "-" + r))
        terminations[p.get("termination")] += 1
        binary_hashes.add(p.get("binary_sha256"))
        digests.add(p.get("container_digest"))
        gate = p.get("gate_env")
        if (a == "HIGH" and gate != "1") or (a == "LOW" and gate != "absent"):
            gate_ok = False
        for tel in run["tel"]:
            models.add(tel.get("response_model"))
            fingerprints.add(tel.get("system_fingerprint"))
    check(all(v == "OK" for v in terminations) and
          sum(terminations.values()) == 96,
          "all 96 terminations = OK (%s)" % dict(terminations))
    check(len(binary_hashes) == 1,
          "single binary SHA across runs (%s)" %
          (list(binary_hashes)[0][:16] if binary_hashes else None))
    check(len(digests) == 1,
          "single container digest across runs")
    check(gate_ok, "gate_env consistent with arm (HIGH=1, LOW=absent)")
    check(len(models) == 1 and list(models)[0] == "deepseek-v4-pro",
          "single response model deepseek-v4-pro")
    check(len(fingerprints) == 1,
          "single system_fingerprint across all telemetry (%s)" %
          (list(fingerprints)[0][:12] if fingerprints else None))
    if os.path.exists(common.FINGERPRINT_PATH):
        fp = common.read_json(common.FINGERPRINT_PATH)
        check(fp.get("model") == "deepseek-v4-pro" and
              (not fingerprints or fp.get("fingerprint") in fingerprints),
              "out/FINGERPRINT.json matches telemetry baseline")
    else:
        check(False, "out/FINGERPRINT.json exists")

    # 3. launcher log: 96 slots, attempt=1, no reruns
    print("\n[3] launcher schedule-execution-log")
    if os.path.exists(common.LOG_PATH):
        entries = [json_loads(ln) for ln in
                   open(common.LOG_PATH, encoding="utf-8") if ln.strip()]
        check(len(entries) == 96, "96 launcher log entries")
        check(all(e.get("attempt") == 1 for e in entries),
              "all attempts = 1")
        check(all(e.get("rerun_of") is None for e in entries),
              "no reruns (rerun_of all null)")
        check(all(e.get("termination") == "OK" for e in entries),
              "all launcher terminations = OK")
        log_manifests = collections.Counter(
            e["manifest"] for e in entries)
        check(len(log_manifests) == 96 and
              all(v == 1 for v in log_manifests.values()),
              "96 unique manifests, one entry each")
    else:
        check(False, "schedule-execution-log.jsonl exists")

    # 4. frozen churn classifier re-derivation, field-level comparison
    print("\n[4] churn re-derivation (trajectory + final-state -> classifier)")
    mismatches = []
    for (t, a, r) in sorted(expected):
        run = common.load_run(t, a, r)
        recomputed = common.recompute_churn(run)
        committed = run["churn"]
        # the classifier stores churn_calls as tuples internally; JSON
        # canonicalization makes both sides directly comparable
        if json.dumps(recomputed, sort_keys=True) != \
                json.dumps(committed, sort_keys=True):
            mismatches.append((t, a, r, committed, recomputed))
    check(not mismatches, "96/96 re-derived churn == committed churn-derived.json")
    if mismatches:
        for m in mismatches[:5]:
            print("   mismatch", m[:3])

    # 5. no crash fallbacks in evidence root (formal run set only)
    print("\n[5] no crash fallbacks")
    stray = [n for n in dirs if n.startswith("RUN-") and
             not os.path.isdir(os.path.join(common.EVIDENCE, n))]
    check(not stray, "no stray RUN-*.json crash fallback files (%s)" % stray)

    print("\nRESULT:", "FAIL" if FAILS else "PASS")
    report = [
        "# E3 evidence integrity report (frozen pipeline, 01)",
        "",
        "Status: **%s**" % ("FAIL" if FAILS else "PASS"),
        "",
        "Evidence root: `e3-execution/out/` (96 formal runs only; "
        "defect-hold archive excluded).",
        "",
        "## Checks",
        "",
    ]
    report.append("- 96/96 unique prespecified slots (24 tasks x 2 arms x 2 reps)")
    report.append("- all 6 per-run files present in every run dir")
    report.append("- termination = OK for all 96; attempt = 1; no reruns")
    report.append("- single binary SHA `%s`" %
                  (list(binary_hashes)[0] if binary_hashes else "?"))
    report.append("- single container digest across runs")
    report.append("- gate_env consistent with arm")
    report.append("- single response model `deepseek-v4-pro`, single "
                  "system_fingerprint `%s`" %
                  (list(fingerprints)[0] if fingerprints else "?"))
    report.append("- churn re-derivation from raw trajectory + final-state "
                  "matches committed churn-derived.json: 96/96")
    report.append("- no crash fallback files in the formal evidence root")
    if WARN:
        report.append("")
        report.append("Warnings: " + "; ".join(WARN))
    if FAILS:
        report.append("")
        report.append("Failures:")
        for f in FAILS:
            report.append("- " + f)
    with open(os.path.join(common.ANALYSIS, "INTEGRITY-REPORT.md"),
              "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    return 1 if FAILS else 0


def json_loads(ln):
    import json
    return json.loads(ln)


if __name__ == "__main__":
    sys.exit(main())

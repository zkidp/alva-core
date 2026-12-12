#!/usr/bin/env python3
"""E3 FORMAL SCHEDULE LAUNCHER (orchestration only).

Loads the frozen execution-schedule.json and runs formal_runner.py per slot
in the fixed schedule order. It never inspects verifier.json,
churn-derived.json, final-state.json, or any outcome field other than the
termination taxonomy in provenance.json (used only to classify infra
failures for the frozen rerun rule).

Execution model (see EXECUTION-OPERATIONAL-RECORD.json):
  - slot 1 runs serially to atomically establish the DeepSeek provider
    fingerprint baseline (out_dir/FINGERPRINT.json);
  - slots 2..95 run in contiguous pairs (2+3, 4+5, ..., 94+95), launched
    in schedule order; the next pair starts only after both prior slots
    terminate (barrier); slot 96 (the final odd remainder) runs serially
    last;
  - infra retry (in place, after the pair barrier): slots whose
    termination is API_UNREACHABLE or INFRA_FAILURE (excluding
    HOLD_MODEL_VERSION_DRIFT / HOLD_MODEL_FINGERPRINT_DRIFT, which HOLD)
    are retried once with rerun_of=<slot-attempt>; RUNNER_CRASH holds;
  - valid outcomes (OK / BAD_SOLUTION / NO_COMMIT) are never rerun;
  - no interim outcome review, no early stopping, no task substitution.

The launcher is idempotent: slots that already produced a valid-outcome
provenance are skipped on restart, so an interrupted run can be resumed.

Usage:
  python3 run_formal_schedule.py \
    --runner /root/alva-core/tests/e3/runner/formal_runner.py \
    --schedule /root/alva-core/tests/e3/runner/execution-schedule.json \
    --manifests /root/alva-core/tests/e3/runner/run-manifests \
    --out-dir /root/e3-run/out \
    --freeze-manifest <C1-FREEZE-MANIFEST.md> \
    --execution-freeze /root/alva-core/tests/e3/runner/EXECUTION-FREEZE.json \
    --concurrency 2 \
    --log /root/e3-run/schedule-execution-log.jsonl
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

VALID_OUTCOMES = ("OK", "BAD_SOLUTION", "NO_COMMIT")
INFRA_RETRYABLE = ("API_UNREACHABLE", "INFRA_FAILURE")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def utcnow():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def run_cmd(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def preflight(args):
    if os.environ.get("E3_EXECUTION_AUTHORIZED") != "1":
        sys.exit("FAIL_CLOSED: E3_EXECUTION_AUTHORIZED != 1")
    for var in ("DEEPSEEK_API_KEY", "ALVA", "E3_CHURN_CLASSIFIER"):
        if not os.environ.get(var, ""):
            sys.exit("FAIL_CLOSED: %s unset" % var)
    if not os.path.exists(args.runner):
        sys.exit("FAIL_CLOSED: formal runner not found: %s" % args.runner)
    if not os.path.exists(args.schedule) or not os.path.isdir(args.manifests):
        sys.exit("FAIL_CLOSED: schedule or manifests path missing")
    freeze = json.load(open(args.execution_freeze, encoding="utf-8"))
    sched = json.load(open(args.schedule, encoding="utf-8"))
    canon = json.dumps(sched, sort_keys=True).encode("utf-8")
    if hashlib.sha256(canon).hexdigest() != freeze["execution_schedule_hash"]:
        sys.exit("FAIL_CLOSED: execution-schedule.json hash mismatch")
    index_path = os.path.join(args.manifests, "MANIFEST-INDEX.json")
    if sha256_file(index_path) != freeze["task_manifest_set_hash"]:
        sys.exit("FAIL_CLOSED: MANIFEST-INDEX.json hash mismatch")
    runner_dir = os.path.dirname(os.path.abspath(args.runner))
    rc, head, _ = run_cmd(["git", "-C", runner_dir, "rev-parse", "HEAD"])
    rc2, rec, _ = run_cmd(["git", "-C", runner_dir, "log", "-1",
                           "--format=%H", "--", "EXECUTION-FREEZE.json"])
    if rc != 0 or rc2 != 0 or head != rec:
        sys.exit("FAIL_CLOSED: alva-core checkout HEAD != freeze-record "
                 "commit (%s)" % rec)
    slots = sched["slots"]
    if len(slots) != 96:
        sys.exit("FAIL_CLOSED: schedule has %d slots (expected 96)" %
                 len(slots))
    index = json.load(open(index_path, encoding="utf-8"))
    by_name = {e["manifest"]: e for e in index["manifests"]}
    for s in slots:
        m = os.path.join(args.manifests, s["manifest"])
        if not os.path.exists(m):
            sys.exit("FAIL_CLOSED: manifest missing: %s" % s["manifest"])
        if s["manifest"] not in by_name:
            sys.exit("FAIL_CLOSED: manifest not in frozen index: %s" %
                     s["manifest"])
    return freeze, slots


def slot_key(slot):
    return "%s-%s-r%s" % (slot["task_id"], slot["arm"], slot["rep"])


def read_log(log_path):
    entries = []
    if log_path and os.path.exists(log_path):
        with open(log_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    return entries


def attempts_so_far(entries, manifest):
    return [e for e in entries if e["manifest"] == manifest]


def provenance_of(slot, out_dir):
    d = os.path.join(out_dir, "RUN-" + slot_key(slot))
    prov_path = os.path.join(d, "provenance.json")
    if os.path.exists(prov_path):
        with open(prov_path, encoding="utf-8") as fh:
            return d, prov_path, json.load(fh), "run_dir"
    # formal_runner's top-level crash handler writes a fallback record at
    # out_dir/RUN-<key>.json (termination RUNNER_CRASH) when the normal
    # run_dir artifact was never completed.
    fallback = os.path.join(out_dir, "RUN-" + slot_key(slot) + ".json")
    if os.path.exists(fallback):
        with open(fallback, encoding="utf-8") as fh:
            return d, fallback, json.load(fh), "crash_fallback"
    return d, prov_path, None, None


def already_valid(entries, slot, out_dir):
    _, _, prov, _ = provenance_of(slot, out_dir)
    if prov is not None and prov.get("termination") in VALID_OUTCOMES:
        return True
    # a completed run whose provenance is infra-classified must be retried
    # per the frozen rule, so it is NOT "already valid".
    return False


def runner_cmd(args, slot, attempt, rerun_of):
    manifest_path = os.path.join(args.manifests, slot["manifest"])
    return [
        sys.executable, args.runner,
        "--run-manifest", manifest_path,
        "--out-dir", args.out_dir,
        "--relay", "deepseek",
        "--transport", "container",
        "--freeze-manifest", args.freeze_manifest,
        "--execution-freeze", args.execution_freeze,
    ]


def launch_slot(args, slot, attempt, rerun_of):
    started = utcnow()
    # if a previous incomplete attempt left a run dir (crash/defect-hold),
    # archive it so the rerun starts from a clean, single-attempt state
    # (telemetry.jsonl is append-mode and must not mix attempts).
    key = slot_key(slot)
    stale = os.path.join(args.out_dir, "RUN-" + key)
    if os.path.isdir(stale):
        _, _, prov, _ = provenance_of(slot, args.out_dir)
        if prov is None or prov.get("termination") not in VALID_OUTCOMES:
            archived = os.path.join(
                args.out_dir, "RUN-%s-incomplete-%s" % (
                    key, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())))
            os.rename(stale, archived)
    logs = os.path.join(args.out_dir, "launcher-logs")
    os.makedirs(logs, exist_ok=True)
    log_path = os.path.join(logs, "%s-attempt%d.log" %
                            (slot["manifest"], attempt))
    fh = open(log_path, "ab")
    proc = subprocess.Popen(runner_cmd(args, slot, attempt, rerun_of),
                            stdout=fh, stderr=subprocess.STDOUT)
    return proc, fh, log_path, started


def collect_slot(args, slot, attempt, rerun_of, proc, fh, started, log_fh):
    exit_code = proc.wait()
    fh.close()
    run_dir, prov_path, prov, prov_src = provenance_of(slot, args.out_dir)
    if prov is None:
        termination = "NO_PROVENANCE"
    else:
        termination = prov.get("termination", "UNKNOWN")
    rec = {
        "ts_utc": utcnow(),
        "slot": slot["slot"],
        "manifest": slot["manifest"],
        "task_id": slot["task_id"],
        "group": slot["group"],
        "arm": slot["arm"],
        "rep": slot["rep"],
        "attempt": attempt,
        "rerun_of": rerun_of,
        "started_utc": started,
        "exit_code": exit_code,
        "termination": termination,
        "artifact_dir": run_dir,
        "provenance_source": prov_src,
    }
    if prov is not None and termination == "INFRA_FAILURE":
        rec["infra_detail"] = prov.get("infra_detail", "")
    if prov is not None and termination == "RUNNER_CRASH":
        rec["crash_detail"] = prov.get("crash_detail", "")
    log_fh.write(json.dumps(rec) + "\n")
    log_fh.flush()
    return rec


def retry_decision(args, slot, rec, log_fh):
    if rec["termination"] in VALID_OUTCOMES:
        print("[%s] slot %03d %s attempt=%d exit=%d %s" % (
            utcnow(), slot["slot"], slot_key(slot), rec["attempt"],
            rec["exit_code"], rec["termination"]))
        return rec
    if rec["termination"] in ("RUNNER_CRASH", "NO_PROVENANCE"):
        sys.exit("HOLD: %s at %s (%s; do not auto-rerun)" % (
            rec["termination"], slot["manifest"],
            rec.get("crash_detail") or rec.get(
                "infra_detail", "no provenance produced")))
    if rec["termination"] in INFRA_RETRYABLE:
        detail = rec.get("infra_detail", "")
        if "HOLD_MODEL" in detail:
            sys.exit("HOLD: %s" % detail)
        if rec["attempt"] >= 2:
            print("[%s] slot %03d %s attempt=%d %s -> giving up, "
                  "manual review required" % (
                      utcnow(), slot["slot"], slot_key(slot),
                      rec["attempt"], rec["termination"]))
            return rec
        print("[%s] slot %03d %s attempt=%d %s -> retry once" % (
            utcnow(), slot["slot"], slot_key(slot), rec["attempt"],
            rec["termination"]))
        return handle_single(args, slot, read_log(args.log), log_fh)
    if rec["termination"] == "RUNNER_CRASH":
        sys.exit("HOLD: RUNNER_CRASH at %s (code defect; do not auto-rerun)"
                 % slot["manifest"])
    print("[%s] slot %03d %s attempt=%d exit=%d %s" % (
        utcnow(), slot["slot"], slot_key(slot), rec["attempt"],
        rec["exit_code"], rec["termination"]))
    return rec


def handle_single(args, slot, entries, log_fh):
    prior = attempts_so_far(entries, slot["manifest"])
    attempt = len(prior) + 1
    rerun_of = None
    if prior:
        rerun_of = "%s-attempt%d" % (slot["manifest"], len(prior))
    proc, fh, _, started = launch_slot(args, slot, attempt, rerun_of)
    rec = collect_slot(args, slot, attempt, rerun_of, proc, fh, started,
                       log_fh)
    return retry_decision(args, slot, rec, log_fh)


def handle_pair(args, a, b, entries, log_fh):
    pa_prior = attempts_so_far(entries, a["manifest"])
    pb_prior = attempts_so_far(entries, b["manifest"])
    aa = len(pa_prior) + 1
    ab = len(pb_prior) + 1
    ra = "%s-attempt%d" % (a["manifest"], len(pa_prior)) if pa_prior else None
    rb = "%s-attempt%d" % (b["manifest"], len(pb_prior)) if pb_prior else None
    # launch both in schedule order
    pa, fa, _, sa = launch_slot(args, a, aa, ra)
    pb, fb, _, sb = launch_slot(args, b, ab, rb)
    # barrier: wait for both to terminate
    rec_a = collect_slot(args, a, aa, ra, pa, fa, sa, log_fh)
    rec_b = collect_slot(args, b, ab, rb, pb, fb, sb, log_fh)
    # infra retries happen in place, after the pair barrier
    retry_decision(args, a, rec_a, log_fh)
    retry_decision(args, b, rec_b, log_fh)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner", required=True)
    ap.add_argument("--schedule", required=True)
    ap.add_argument("--manifests", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--freeze-manifest", required=True)
    ap.add_argument("--execution-freeze", required=True)
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--log", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.concurrency != 2:
        sys.exit("FAIL_CLOSED: frozen formal concurrency is 2")
    freeze, slots = preflight(args)
    args.log = args.log or os.path.join(args.out_dir,
                                        "schedule-execution-log.jsonl")
    os.makedirs(args.out_dir, exist_ok=True)
    if args.dry_run:
        print("preflight OK: schedule hash %s, %d slots" % (
            freeze["execution_schedule_hash"][:16], len(slots)))
        print("first slot:", slots[0]["manifest"])
        print("first pair:", slots[1]["manifest"], slots[2]["manifest"])
        return 0
    entries = read_log(args.log)
    with open(args.log, "a", encoding="utf-8") as log_fh:
        # slot 1 serial: establishes the DeepSeek fingerprint baseline
        if not already_valid(entries, slots[0], args.out_dir):
            handle_single(args, slots[0], entries, log_fh)
        else:
            print("[%s] slot %03d %s already complete, skipping" % (
                utcnow(), slots[0]["slot"], slot_key(slots[0])))
        # remaining slots in contiguous pairs (2+3, 4+5, ..., 94+95)
        for i in range(1, len(slots) - 1, 2):
            a, b = slots[i], slots[i + 1]
            if not already_valid(entries, a, args.out_dir) or \
               not already_valid(entries, b, args.out_dir):
                handle_pair(args, a, b, entries, log_fh)
            else:
                print("[%s] slot %03d %s and %03d %s already complete, "
                      "skipping" % (
                          utcnow(), a["slot"], slot_key(a), b["slot"],
                          slot_key(b)))
        # trailing slot (96) runs serially last, per the operational record
        last = slots[-1]
        if not already_valid(entries, last, args.out_dir):
            handle_single(args, last, entries, log_fh)
        else:
            print("[%s] slot %03d %s already complete, skipping" % (
                utcnow(), last["slot"], slot_key(last)))
    print("[%s] schedule launcher finished all slots" % utcnow())
    return 0


if __name__ == "__main__":
    sys.exit(main())

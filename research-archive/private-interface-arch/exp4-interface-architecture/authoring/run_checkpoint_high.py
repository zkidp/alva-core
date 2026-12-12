#!/usr/bin/env python3
"""A09-A11 HIGH-batch zero-model checkpoint driver (server-side).

Cross-module fixtures. A12 is NOT run: the mechanical probe showed the AEP
operation set cannot change a parameter's type (capability gap; recorded in
CHECKPOINT-HIGH.md). Zero model calls.

Usage:
  python3 run_checkpoint_high.py \
    --tasks <authoring dir with A09..A11> \
    --alva /root/e3-linux/alva-exp4 \
    --verifier /root/alva-core/tests/e3/qualify/hidden_verifier.py \
    --out <output dir>
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fixture_tree_sha256(fixture_dir):
    h = hashlib.sha256()
    for root, _, files in os.walk(fixture_dir):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, fixture_dir).replace("\\", "/")
            h.update(rel.encode())
            h.update(sha256_file(fp).encode())
    return h.hexdigest()


def edit_begin(alva, toml):
    p = subprocess.Popen([alva, "edit"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, universal_newlines=True,
                         encoding="utf-8")
    p.stdin.write(json.dumps({"op": "begin", "project": toml}) + "\n")
    p.stdin.flush()
    line = p.stdout.readline()
    p.stdin.close()
    p.wait()
    return json.loads(line)


class Sess:
    def __init__(self, alva, toml, high=False):
        env = dict(os.environ, ALVA_AEP_ENABLE_EXPERIMENTAL_A1="1")
        if high:
            env["ALVA_AEP_ENABLE_E3_HIGH"] = "1"
        else:
            env.pop("ALVA_AEP_ENABLE_E3_HIGH", None)
        self.p = subprocess.Popen([alva, "agent"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE,
                                  universal_newlines=True, encoding="utf-8",
                                  env=env)
        self.i = 0
        self.toml = toml

    def call(self, tool, **kw):
        self.i += 1
        req = {"request_id": str(self.i), "tool": tool}
        req.update(kw)
        self.p.stdin.write(json.dumps(req) + "\n")
        self.p.stdin.flush()
        line = self.p.stdout.readline()
        if not line.strip():
            raise RuntimeError("agent process closed at %s" % tool)
        return json.loads(line)

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def rev_of(r):
    res = r.get("result")
    if isinstance(res, dict):
        for k in ("new_revision", "revision", "rev"):
            if res.get(k):
                return res[k]
    return None


def _finish(s, tag):
    ck = s.call("check_transaction", )
    cm = s.call("commit_transaction", )
    s.close()
    if not (ck.get("ok") and cm.get("ok")):
        raise RuntimeError("%s FULL: check/commit failed: %s / %s" %
                           (tag, ck.get("message"), cm.get("message")))


def full_ops_a09(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    rn = s.call("rename_entity", entity="core.emit", new_name="publish")
    if not rn.get("ok"):
        raise RuntimeError("A09 rename_entity: %s" % rn.get("message"))
    _finish(s, "A09")


def full_ops_a10(alva, toml):
    s = Sess(alva, toml, high=True)
    s.call("begin_transaction", project=toml)
    mg = s.call("migrate_signature", function="core.save", param="retries",
                type="i64", value="1")
    if not mg.get("ok"):
        raise RuntimeError("A10 migrate_signature: %s" % mg.get("message"))
    _finish(s, "A10")


def full_ops_a11(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    af = s.call("add_field", type="core.Request", name="timeout",
                type_name="i64")
    if not af.get("ok"):
        raise RuntimeError("A11 add_field: %s" % af.get("message"))
    lit = s.call("create_literal", type="i64", value="1")
    nb = s.call("inspect_function", name="core.new_request")["result"]["body"]
    m = re.search(r"record type=(?:core\.)?Request rev=([0-9a-f]{64})", nb)
    if not m:
        raise RuntimeError("A11: new_request record not found")
    r = s.call("add_record_field", record=m.group(1), name="timeout",
               value=rev_of(lit))
    if not r.get("ok"):
        raise RuntimeError("A11 add_record_field: %s" % r.get("message"))
    for fn in ("svc.consume1", "svc.consume2", "svc.consume3", "svc.consume4"):
        body = s.call("inspect_function", name=fn)["result"]["body"]
        mb = re.search(r"block rev=([0-9a-f]{64})", body)
        if not mb:
            raise RuntimeError("A11: block not found in %s" % fn)
        ref = s.call("create_reference", name="req")
        cf = s.call("construct_expression", kind="field", name="timeout",
                    expected_type="i64", value=rev_of(ref))
        if not cf.get("ok"):
            raise RuntimeError("A11 construct field %s: %s" %
                               (fn, cf.get("message")))
        rp = s.call("replace_expression", parent=mb.group(1),
                    child=rev_of(cf), position="step")
        if not rp.get("ok"):
            raise RuntimeError("A11 replace %s: %s" %
                               (fn, rp.get("message")))
    _finish(s, "A11")


def full_ops_a12r(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    for fn in ("core.check", "app1.guard1", "app1.guard2",
               "app2.guard3", "app2.guard4"):
        body = s.call("inspect_function", name=fn)["result"]["body"]
        mb = re.search(r"block rev=([0-9a-f]{64})", body)
        if not mb:
            raise RuntimeError("A12R: block not found in %s" % fn)
        rx = s.call("create_reference", name="x")
        l0 = s.call("create_literal", type="i64", value="0")
        bx = s.call("create_binary", op=">=", left=rev_of(rx), right=rev_of(l0))
        rp = s.call("replace_expression", parent=mb.group(1),
                    child=rev_of(bx), position="step")
        if not (bx.get("ok") and rp.get("ok")):
            raise RuntimeError("A12R replace %s: %s" %
                               (fn, (rp.get("message") or "")))
    _finish(s, "A12R")


FULL_OPS = {"A09": full_ops_a09, "A10": full_ops_a10, "A11": full_ops_a11,
            "A12R": full_ops_a12r}
AFFORDANCE = {"A09": "rename_entity", "A10": "migrate_signature",
              "A11": None, "A12R": None}


def baseline_revisions(alva, toml, functions):
    out = {}
    for fn in functions:
        s = Sess(alva, toml)
        s.call("begin_transaction", project=toml)
        r = s.call("inspect_function", name=fn)
        s.close()
        if not r.get("ok"):
            raise RuntimeError("baseline inspect %s failed" % fn)
        out[fn] = r["result"]["revision"]
    return out


def run_verifier(alva, verifier, workspace, checkspec, baseline):
    spec_dir = tempfile.mkdtemp(prefix="vspec-")
    with open(os.path.join(spec_dir, "checkspec.json"), "w",
              encoding="utf-8") as fh:
        json.dump(checkspec, fh)
    with open(os.path.join(spec_dir, "baseline.json"), "w",
              encoding="utf-8") as fh:
        json.dump(baseline, fh)
    env = dict(os.environ, ALVA=alva)
    p = subprocess.run([sys.executable, verifier, workspace, spec_dir],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True, env=env)
    shutil.rmtree(spec_dir, ignore_errors=True)
    return p.returncode, (p.stdout + p.stderr)


def project_check(alva, toml):
    p = subprocess.run([alva, "project", "check", toml],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    return p.returncode, p.stdout, p.stderr


def copy_text_solution(tdir, ws, mods):
    src = os.path.join(tdir, "solutions", "text", "src")
    for mod in mods:
        shutil.copy(os.path.join(src, mod + ".alva"),
                    os.path.join(ws, "src", mod + ".alva"))
    shutil.copy(os.path.join(tdir, "solutions", "text", "alva.toml"),
                os.path.join(ws, "alva.toml"))


def copy_wrong(tdir, ws, wid, mods):
    src = os.path.join(tdir, "wrong", wid, "src")
    for mod in mods:
        shutil.copy(os.path.join(src, mod + ".alva"),
                    os.path.join(ws, "src", mod + ".alva"))
    shutil.copy(os.path.join(tdir, "wrong", wid, "alva.toml"),
                os.path.join(ws, "alva.toml"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--alva", required=True)
    ap.add_argument("--verifier", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    qual = {"tasks": {}, "summary": {}, "cross_module_capability": {}}
    conv = {"tasks": {}, "summary": {}}
    for tid in ("A09", "A10", "A11", "A12R"):
        tdir = os.path.join(args.tasks, tid)
        fixture = os.path.join(tdir, "fixture")
        checkspec = json.load(open(os.path.join(tdir, "checkspec.json"),
                                   encoding="utf-8"))
        meta = json.load(open(os.path.join(tdir, "metadata.json"),
                              encoding="utf-8"))
        mods = meta["modules"]
        tree_sha = fixture_tree_sha256(fixture)

        tmp = tempfile.mkdtemp(prefix="ckpt-")
        base_ws = os.path.join(tmp, "base")
        shutil.copytree(fixture, base_ws)
        base_toml = os.path.join(base_ws, "alva.toml")
        base_res = edit_begin(args.alva, base_toml)
        base_hash = base_res["result"]["base_hash"]
        base_revs = baseline_revisions(args.alva, base_toml,
                                       meta["functions"])

        def workspace(kind):
            ws = os.path.join(tmp, kind)
            shutil.copytree(fixture, ws)
            return ws

        ws = workspace("t1")
        rc1, _ = run_verifier(args.alva, args.verifier, ws, checkspec,
                              base_revs)
        ws = workspace("t2")
        copy_text_solution(tdir, ws, mods)
        rc2, out2 = run_verifier(args.alva, args.verifier, ws, checkspec,
                                 base_revs)
        h_text = edit_begin(args.alva, os.path.join(ws, "alva.toml"))
        rc_txt, txt_out, txt_err = project_check(
            args.alva, os.path.join(ws, "alva.toml"))
        ws = workspace("t3")
        toml3 = os.path.join(ws, "alva.toml")
        FULL_OPS[tid](args.alva, toml3)
        rc3, out3 = run_verifier(args.alva, args.verifier, ws, checkspec,
                                 base_revs)
        h_full = edit_begin(args.alva, toml3)
        rc_full, full_out, full_err = project_check(args.alva, toml3)
        wrong = {}
        for wid in ("w1", "w2"):
            ws = workspace("t4" + wid)
            copy_wrong(tdir, ws, wid, mods)
            rcw, _ = run_verifier(args.alva, args.verifier, ws, checkspec,
                                  base_revs)
            wrong[wid] = rcw != 0

        converged = (h_text.get("result", {}).get("base_hash") ==
                     h_full.get("result", {}).get("base_hash"))
        parity = (rc_txt == rc_full and txt_out == full_out and
                  txt_err == full_err)
        affordance = AFFORDANCE[tid]
        qual["tasks"][tid] = {
            "fixture_tree_sha": tree_sha,
            "baseline_semantic_hash": base_hash,
            "coordination": meta["coordination"],
            "affordance": affordance or "NEUTRAL",
            "unmodified_fixture_fails": rc1 != 0,
            "canonical_text_passes": rc2 == 0,
            "canonical_full_passes": rc3 == 0,
            "wrong_variants_rejected": wrong,
        }
        qual["cross_module_capability"][tid] = (
            "PASS" if affordance and rc3 == 0 else
            ("N/A" if affordance is None else "FAIL"))
        conv["tasks"][tid] = {
            "baseline_hash": base_hash,
            "S_text_hash": h_text.get("result", {}).get("base_hash"),
            "S_full_hash": h_full.get("result", {}).get("base_hash"),
            "converged": converged,
            "verifier_text_pass": rc2 == 0,
            "verifier_full_pass": rc3 == 0,
            "check_diagnostics_identical": parity,
        }
        shutil.rmtree(tmp, ignore_errors=True)
        print(tid, "done; converged:", converged, "parity:", parity,
              "capability:", qual["cross_module_capability"][tid])

    qual["summary"] = {
        "unmodified_rejected": all(
            t["unmodified_fixture_fails"] for t in qual["tasks"].values()),
        "canonical_passes": all(
            t["canonical_text_passes"] and t["canonical_full_passes"]
            for t in qual["tasks"].values()),
        "all_wrong_variants_rejected": all(
            all(t["wrong_variants_rejected"].values())
            for t in qual["tasks"].values()),
        "cross_module_capability": qual["cross_module_capability"],
    }
    conv["summary"] = {
        "all_converged": all(t["converged"] for t in conv["tasks"].values()),
        "all_verifier_pass": all(
            t["verifier_text_pass"] and t["verifier_full_pass"]
            for t in conv["tasks"].values()),
        "all_diagnostics_identical": all(
            t["check_diagnostics_identical"]
            for t in conv["tasks"].values()),
        "zero_model_calls": True,
    }
    with open(os.path.join(args.out, "QUALIFICATION-RECORD.json"), "w",
              encoding="utf-8") as fh:
        json.dump(qual, fh, indent=2)
    with open(os.path.join(args.out, "CONVERGENCE-RECORD.json"), "w",
              encoding="utf-8") as fh:
        json.dump(conv, fh, indent=2)
    print("summary:", qual["summary"])
    print("convergence:", conv["summary"])
    return 0 if (qual["summary"]["all_wrong_variants_rejected"] and
                 conv["summary"]["all_converged"] and
                 conv["summary"]["all_diagnostics_identical"]) else 1


if __name__ == "__main__":
    sys.exit(main())

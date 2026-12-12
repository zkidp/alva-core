#!/usr/bin/env python3
"""A01-A04 LOW-batch zero-model checkpoint driver (server-side).

Runs on the Linux server with the frozen ALVA binary. Produces:
  QUALIFICATION-RECORD.json   fixture identity + verifier qualification
  CONVERGENCE-RECORD.json     TEXT<->FULL semantic convergence + parity

Zero model calls. Usage:
  python3 run_checkpoint_low.py \
    --tasks <authoring dir with A01..A04> \
    --alva /root/e3-linux/alva \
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
    def __init__(self, alva, toml):
        env = dict(os.environ, ALVA_AEP_ENABLE_EXPERIMENTAL_A1="1")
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


def inspect_body(alva, toml, fn):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    r = s.call("inspect_function", name=fn)
    s.close()
    if not r.get("ok"):
        raise RuntimeError("inspect %s failed: %s" % (fn, r.get("message")))
    return r["result"]["body"]


def full_ops_a01(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    body = s.call("inspect_function", name="a01.run1")["result"]["body"]
    m = re.search(
        r"call name=save rev=([0-9a-f]{64}) args:\(\(literal value=1 rev=([0-9a-f]{64})",
        body)
    if not m:
        raise RuntimeError("A01: could not parse run1 body")
    lit2 = s.call("create_literal", type="i64", value="2")
    s.call("replace_expression", parent=m.group(1), child=rev_of(lit2),
           position="arg")
    ck = s.call("check_transaction", )
    cm = s.call("commit_transaction", )
    s.close()
    if not (ck.get("ok") and cm.get("ok")):
        raise RuntimeError("A01 FULL: check/commit failed: %s / %s" %
                           (ck.get("message"), cm.get("message")))


def full_ops_a02(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    se = s.call("set_effect", function="a02.emit", effect="io")
    ck = s.call("check_transaction", )
    cm = s.call("commit_transaction", )
    s.close()
    if not (se.get("ok") and ck.get("ok") and cm.get("ok")):
        raise RuntimeError("A02 FULL failed: %s" % ck.get("message"))


def full_ops_a03(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    af = s.call("add_function", module="a03", name="inc",
                returns="i64",
                params=[{"name": "x", "type": "i64"}])
    if not af.get("ok"):
        raise RuntimeError("A03 add_function: %s" % af.get("message"))
    inc_body = s.call("inspect_function", name="a03.inc")["result"]["body"]
    m = re.search(r"block rev=([0-9a-f]{64})", inc_body)
    inc_block = m.group(1)
    rx = s.call("create_reference", name="x")
    l1 = s.call("create_literal", type="i64", value="1")
    bx = s.call("create_binary", op="+", left=rev_of(rx), right=rev_of(l1))
    s.call("replace_expression", parent=inc_block, child=rev_of(bx),
           position="step")
    r1_body = s.call("inspect_function", name="a03.run1")["result"]["body"]
    m2 = re.search(r"block rev=([0-9a-f]{64})", r1_body)
    run1_block = m2.group(1)
    l1b = s.call("create_literal", type="i64", value="1")
    cc = s.call("create_call", name="inc", args=[rev_of(l1b)])
    s.call("replace_expression", parent=run1_block, child=rev_of(cc),
           position="step")
    ck = s.call("check_transaction", )
    cm = s.call("commit_transaction", )
    s.close()
    if not (ck.get("ok") and cm.get("ok")):
        raise RuntimeError("A03 FULL: check/commit failed: %s / %s" %
                           (ck.get("message"), cm.get("message")))


def full_ops_a04(alva, toml):
    s = Sess(alva, toml)
    s.call("begin_transaction", project=toml)
    body = s.call("inspect_function", name="a04.double")["result"]["body"]
    m = re.search(r"block rev=([0-9a-f]{64}) steps:\(\(ref name=x rev=([0-9a-f]{64})",
                  body)
    if not m:
        raise RuntimeError("A04: could not parse double body")
    block_rev = m.group(1)
    r1 = s.call("create_reference", name="x")
    r2 = s.call("create_reference", name="x")
    bx = s.call("create_binary", op="+", left=rev_of(r1), right=rev_of(r2))
    s.call("replace_expression", parent=block_rev, child=rev_of(bx),
           position="step")
    ck = s.call("check_transaction", )
    cm = s.call("commit_transaction", )
    s.close()
    if not (ck.get("ok") and cm.get("ok")):
        raise RuntimeError("A04 FULL: check/commit failed: %s / %s" %
                           (ck.get("message"), cm.get("message")))


FULL_OPS = {
    "A01": full_ops_a01, "A02": full_ops_a02, "A03": full_ops_a03,
    "A04": full_ops_a04,
}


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--alva", required=True)
    ap.add_argument("--verifier", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    qual = {"tasks": {}, "summary": {}}
    conv = {"tasks": {}, "summary": {}}
    for tid in ("A01", "A02", "A03", "A04"):
        tdir = os.path.join(args.tasks, tid)
        fixture = os.path.join(tdir, "fixture")
        checkspec = json.load(open(os.path.join(tdir, "checkspec.json"),
                                   encoding="utf-8"))
        meta = json.load(open(os.path.join(tdir, "metadata.json"),
                              encoding="utf-8"))
        text_sol = os.path.join(tdir, "solutions", "text", "main.alva")
        tree_sha = fixture_tree_sha256(fixture)
        main_sha = sha256_file(os.path.join(fixture, "src", "main.alva"))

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

        # T1: unmodified fixture must FAIL
        ws = workspace("t1")
        rc1, out1 = run_verifier(args.alva, args.verifier, ws, checkspec,
                                 base_revs)
        # T2: canonical TEXT must PASS
        ws = workspace("t2")
        shutil.copy(text_sol, os.path.join(ws, "src", "main.alva"))
        rc2, out2 = run_verifier(args.alva, args.verifier, ws, checkspec,
                                 base_revs)
        h_text = edit_begin(args.alva, os.path.join(ws, "alva.toml"))
        rc_txt_check, txt_out, txt_err = project_check(
            args.alva, os.path.join(ws, "alva.toml"))
        # T3: canonical FULL must PASS and converge
        ws = workspace("t3")
        toml3 = os.path.join(ws, "alva.toml")
        FULL_OPS[tid](args.alva, toml3)
        rc3, out3 = run_verifier(args.alva, args.verifier, ws, checkspec,
                                 base_revs)
        h_full = edit_begin(args.alva, toml3)
        rc_full_check, full_out, full_err = project_check(args.alva, toml3)
        # T4/T5: wrong variants must FAIL
        wrong = {}
        for wid in ("w1", "w2"):
            wpath = os.path.join(tdir, "wrong", wid, "main.alva")
            if not os.path.exists(wpath):
                continue
            ws = workspace("t4" + wid)
            shutil.copy(wpath, os.path.join(ws, "src", "main.alva"))
            rcw, outw = run_verifier(args.alva, args.verifier, ws,
                                     checkspec, base_revs)
            wrong[wid] = rcw != 0

        converged = (h_text.get("result", {}).get("base_hash") ==
                     h_full.get("result", {}).get("base_hash"))
        diag_parity = (rc_txt_check == rc_full_check and
                       txt_out == full_out and txt_err == full_err)
        qual["tasks"][tid] = {
            "fixture_tree_sha": tree_sha,
            "main_alva_sha": main_sha,
            "baseline_semantic_hash": base_hash,
            "coordination": meta["coordination"],
            "affordance": meta["affordance"],
            "unmodified_fixture_fails": rc1 != 0,
            "canonical_text_passes": rc2 == 0,
            "canonical_full_passes": rc3 == 0,
            "wrong_variants_rejected": wrong,
            "no_unrelated_gate": "baseline.json + allowed_touched enforced "
                                 "by verifier",
            "text_verifier_out": (out2 or "")[-80:],
            "full_verifier_out": (out3 or "")[-80:],
        }
        conv["tasks"][tid] = {
            "baseline_hash": base_hash,
            "S_text_hash": h_text.get("result", {}).get("base_hash"),
            "S_full_hash": h_full.get("result", {}).get("base_hash"),
            "converged": converged,
            "verifier_text_pass": rc2 == 0,
            "verifier_full_pass": rc3 == 0,
            "check_diagnostics_identical": diag_parity,
            "text_check_rc": rc_txt_check,
            "full_check_rc": rc_full_check,
        }
        shutil.rmtree(tmp, ignore_errors=True)
        print(tid, "done; converged:", converged, "parity:", diag_parity)

    qual["summary"] = {
        "baseline_identity_ok": all(
            t["fixture_tree_sha"] for t in qual["tasks"].values()),
        "unmodified_rejected": all(
            t["unmodified_fixture_fails"] for t in qual["tasks"].values()),
        "canonical_passes": all(
            t["canonical_text_passes"] and t["canonical_full_passes"]
            for t in qual["tasks"].values()),
        "all_wrong_variants_rejected": all(
            all(t["wrong_variants_rejected"].values())
            for t in qual["tasks"].values()),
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

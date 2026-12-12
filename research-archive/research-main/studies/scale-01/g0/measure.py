"""SCALE-01 G0: toolchain scalability measurement. Zero model calls.

For each target size: generate the probe corpus, then time and size the
operations an agent session depends on. Byte counts are tool-result sizes,
not provider tokens.

usage: python measure.py <alva_exe> <core_dir> <work_dir> <out_json> [--probe]
"""
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).parent
OP_TIMEOUT_S = 120  # one agent operation; a 480 s active-time slot cannot absorb more
# Approximate source-projection sizes for S1..S4 (20k/80k/250k/600k tokens at ~3.8 B/token).
TARGETS = {"S1": 76_000, "S2": 304_000, "S3": 950_000, "S4": 2_280_000}


class Agent:
    def __init__(self, exe: str):
        self.p = subprocess.Popen([exe, "agent"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.dead = False

    def call(self, **req):
        if self.dead:
            return {"tool": req["tool"], "seconds": None, "reply_bytes": 0, "ok": False,
                    "error_code": "SKIPPED_AFTER_TIMEOUT"}, {}
        line = (json.dumps(req) + "\n").encode()
        t = time.perf_counter()
        self.p.stdin.write(line)
        self.p.stdin.flush()
        box = []
        reader = threading.Thread(target=lambda: box.append(self.p.stdout.readline()), daemon=True)
        reader.start()
        reader.join(OP_TIMEOUT_S)
        if not box:
            self.dead = True
            self.p.kill()
            print(f"    TIMEOUT {req['tool']} > {OP_TIMEOUT_S}s", flush=True)
            return {"tool": req["tool"], "seconds": None, "reply_bytes": 0, "ok": False,
                    "error_code": f"TIMEOUT_{OP_TIMEOUT_S}S"}, {}
        raw = box[0]
        dt = time.perf_counter() - t
        print(f"    {req['tool']:<24} {dt:8.3f}s {len(raw):>10} B", flush=True)
        try:
            body = json.loads(raw)
        except Exception:
            body = {"ok": False, "error_code": "NO_JSON", "message": raw[:200].decode(errors="replace")}
        return {"tool": req["tool"], "seconds": round(dt, 4), "reply_bytes": len(raw),
                "ok": body.get("ok"), "error_code": body.get("error_code")}, body

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()


def timed(cmd):
    t = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True)
    return {"seconds": round(time.perf_counter() - t, 4), "exit": r.returncode,
            "stdout_bytes": len(r.stdout), "stderr_head": r.stderr[:300].decode(errors="replace")}


def session(exe, manifest, probe=False):
    a = Agent(exe)
    steps = []
    plan = [
        dict(tool="begin_transaction", project=manifest),
        dict(tool="inspect_project"),
        dict(tool="inspect_module", name="build.store"),
        dict(tool="resolve_entity", name="state_dir", kind="function", module="build.store"),
        dict(tool="inspect_function", name="build.store.state_dir"),
        dict(tool="read_function_context", function="build.store.state_dir"),
        # Host scope guard and draft-evaluation paths (P34 / maintenance host).
        dict(tool="inspect_scope_snapshot"),
        dict(tool="export_transaction", include_air=False),
        dict(tool="export_transaction"),
        dict(tool="inspect_body", function="build.store.manifest_dir"),
    ]
    body_reply = None
    for i, req in enumerate(plan):
        m, body = a.call(request_id=f"r{i}", **req)
        steps.append(m)
        if probe:
            print(json.dumps(body)[:1200], "\n")
        if req["tool"] == "inspect_body":
            body_reply = body
    rev = None
    if body_reply and isinstance(body_reply.get("result"), dict):
        hit = re.search(r"literal value=/manifest\w* rev=([0-9a-f]{64})", str(body_reply["result"].get("body")))
        rev = hit.group(1) if hit else None
    if rev:
        m, body = a.call(request_id="mut", tool="change_field", entity=rev, field="value",
                         value="/manifest" + "x" * (1 + int(time.time()) % 5))
        steps.append(m)
        if probe:
            print(json.dumps(body)[:600], "\n")
    for tool in ("preview_semantic_diff", "check_transaction", "commit_transaction"):
        m, body = a.call(request_id=tool, tool=tool)
        steps.append(m)
        if probe:
            print(json.dumps(body)[:600], "\n")
    a.close()
    return steps, rev is not None


def main():
    exe, core, work, out = sys.argv[1:5]
    probe = "--probe" in sys.argv
    targets = {"S1": TARGETS["S1"]} if probe else TARGETS
    results = {}
    for label, target in targets.items():
        d = Path(work) / label
        gen = subprocess.run([sys.executable, str(HERE / "gen_corpus.py"), core, str(d), str(target)],
                             capture_output=True, text=True, check=True).stdout.strip()
        manifest = str(d / "alva.toml").replace("\\", "/")
        src_bytes = sum(p.stat().st_size for p in (d / "src").glob("*.alva"))
        row = {"generator": gen, "source_bytes": src_bytes, "approx_tokens": round(src_bytes / 3.8)}
        print(f"== {label} {gen} approx_tokens={row['approx_tokens']}", flush=True)
        row["project_check_source"] = timed([exe, "project", "check", manifest, "--json"])
        print(f"    project check (source)   {row['project_check_source']['seconds']:8.3f}s "
              f"exit={row['project_check_source']['exit']}", flush=True)
        row["session_1_creates_air"], row["literal_found"] = session(exe, manifest, probe)
        air = d / "alva-air"
        row["air_exists"] = air.exists()
        row["air_bytes"] = sum(p.stat().st_size for p in air.rglob("*") if p.is_file()) if air.exists() else 0
        row["air_files"] = sum(1 for p in air.rglob("*") if p.is_file()) if air.exists() else 0
        if air.exists():
            print("  -- second session, AIR authoritative", flush=True)
            row["session_2_air_authority"], _ = session(exe, manifest)
            row["project_check_air"] = timed([exe, "project", "check", manifest, "--json"])
            print(f"    project check (AIR)      {row['project_check_air']['seconds']:8.3f}s "
                  f"exit={row['project_check_air']['exit']}", flush=True)
        results[label] = row
        Path(out).write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

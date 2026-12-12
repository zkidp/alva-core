#!/usr/bin/env python3
"""01C cross-language baseline runner: 4 languages x 3 workloads, 3 replays."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "cases"
RUNS = ROOT / "runs"

WORKLOADS = {
    "resolver": ("RESOLVER-CASES.json", ["R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R09", "R10", "R11"]),
    "policy": ("POLICY-CASES.json", ["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12"]),
    "event": ("EVENT-CASES.json", ["E01", "E02", "E03", "E04", "E05", "E06", "E07", "E08", "E09", "E10", "E11"]),
}

LANG = ["rust", "go", "ts", "py"]


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def find_go():
    g = shutil.which("go")
    if g:
        return g
    env_go = os.environ.get("GO_BIN", "").strip()
    if env_go:
        cand = Path(env_go)
        if cand.is_file():
            return str(cand)
    for p in [
        Path.home() / ".cross-tools" / "go" / "bin" / "go.exe",
        Path("%USERPROFILE%/Desktop/Code Language for ai/.cross-tools/go/bin/go.exe"),
    ]:
        if p.exists():
            return str(p)
    raise SystemExit("go not found; set GO_BIN")


def cmd(args, cwd):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(
            "command failed: %s\nstdout:\n%s\nstderr:\n%s" % (" ".join(args), r.stdout, r.stderr)
        )
    return r


def ensure_rust_bins():
    out = {}
    for w in WORKLOADS:
        d = ROOT / w / "rust"
        cmd(["cargo", "build", "--release", "--quiet"], d)
        name = {"resolver": "r1_resolver_rust", "policy": "r2_policy_rust", "event": "r3_event_rust"}[w]
        out[w] = d / "target" / "release" / (name + ".exe")
    return out


def ensure_go_bins():
    go = find_go()
    out = {}
    for w in WORKLOADS:
        d = ROOT / w / "go"
        b = d / ("r1_resolver_go.exe" if w == "resolver" else "r2_policy_go.exe" if w == "policy" else "r3_event_go.exe")
        cmd([go, "build", "-o", str(b), "."], d)
        out[w] = b
    return out


def ensure_ts_bins():
    out = {}
    tsc = ROOT / "node_modules" / "typescript" / "bin" / "tsc"
    if not tsc.exists():
        raise SystemExit("typescript not installed; run `npm install` in 01C")
    for w in WORKLOADS:
        d = ROOT / w / "ts"
        o = d / "out"
        cmd(["node", str(tsc), "--strict", "--target", "ES2022", "--module", "commonjs",
             "--esModuleInterop", "--skipLibCheck", "--noEmitOnError", "--outDir", str(o),
             str(d / (w + ".ts"))], ROOT)
        out[w] = o / (w + ".js")
    return out


def run_case(w, lang, bin_path, cases_path):
    if lang == "rust":
        return cmd([str(bin_path), str(cases_path)], ROOT / w / "rust").stdout
    if lang == "go":
        return cmd([str(bin_path), str(cases_path)], ROOT / w / "go").stdout
    if lang == "ts":
        return cmd(["node", str(bin_path), str(cases_path)], ROOT).stdout
    if lang == "py":
        return cmd([sys.executable, str(bin_path), str(cases_path)], ROOT).stdout
    raise ValueError(lang)


def verify_log(text, ids):
    lines = [l for l in text.splitlines() if l.startswith("CASE ")]
    if len(lines) != len(ids):
        return False
    for line, cid in zip(lines, ids):
        if line != "CASE %s true" % cid:
            return False
    return True


def main():
    RUNS.mkdir(exist_ok=True)
    rust_bins = ensure_rust_bins()
    go_bins = ensure_go_bins()
    ts_bins = ensure_ts_bins()
    results = {}
    for w, (casefile, ids) in WORKLOADS.items():
        cases_path = CASES / casefile
        for lang in LANG:
            if lang == "rust":
                b = rust_bins[w]
            elif lang == "go":
                b = go_bins[w]
            elif lang == "ts":
                b = ts_bins[w]
            else:
                b = ROOT / w / "py" / (w + ".py")
            logs = [run_case(w, lang, b, cases_path) for _ in range(3)]
            ok = verify_log(logs[0], ids)
            identical = logs[0] == logs[1] == logs[2]
            for k, lg in enumerate(logs, start=1):
                (RUNS / ("%s-%s.run%d.log" % (w, lang, k))).write_text(lg, encoding="utf-8")
            results.setdefault(w, {})[lang] = {
                "pass": ok,
                "deterministic_3x": identical,
                "run1_sha": sha(logs[0].encode("utf-8")),
                "run2_sha": sha(logs[1].encode("utf-8")),
                "run3_sha": sha(logs[2].encode("utf-8")),
            }
            print("%-9s %-5s pass=%s deterministic=%s" % (w, lang, ok, identical))
    summary = {
        "freeze_id": "language-evidence-01c-cross-language-baseline",
        "status": "FROZEN",
        "compiler": "alva-v0.14.1-rfc0008 (f54155f) unchanged; reference languages: "
                    "rust %s, go %s, ts %s, python %s"
                    % (rustc_version(), go_version(), "5.9.3", sys.version.split()[0]),
        "results": results,
    }
    (ROOT / "01C-RESULTS.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("wrote 01C-RESULTS.json")


def rustc_version():
    r = subprocess.run(["rustc", "--version"], capture_output=True, text=True)
    return r.stdout.strip()


def go_version():
    r = subprocess.run([find_go(), "version"], capture_output=True, text=True)
    return r.stdout.strip()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Public black-box acceptance for three independent WF-02 maintenance tasks."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


def setup(root):
    for d in ("manifest", "src", "config"):
        (root / d).mkdir()
    for n, deps in {"core": "", "util": "core", "app": "util", "tool": "util", "e": ""}.items():
        (root / "manifest" / n).write_text(deps)
        (root / "src" / n).write_text(n + " source")


def run(exe, root, **extra):
    env = {k: v for k, v in os.environ.items()
           if k not in {"ALVA_BUILD_ROOT", "ALVA_BUILD_TARGETS", "ALVA_BUILD_DRY_RUN", "ALVA_FAILPOINT"}}
    env.update(ALVA_BUILD_ROOT=str(root), **extra)
    p = subprocess.run([exe], env=env, capture_output=True, text=True, timeout=30)
    rows = [line.split() for line in p.stdout.splitlines() if line.strip()]
    return p, rows


def success(p):
    assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)


def tree(root, only=None):
    return {p.relative_to(root).as_posix(): (p.read_bytes() if p.is_file() else None)
            for p in root.rglob("*")
            if only is None or (p.is_file() and p.relative_to(root).parts[0] in only)}


def missing(exe, root):
    for warm in (False, True):
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            r = Path(tmp)
            setup(r)
            if warm:
                success(run(exe, r)[0])
                # A removed package's saved metadata must not resurrect it.
                (r / "manifest" / "util").unlink()
                referrer, name = "app", "util"
            else:
                (r / "manifest" / "app").write_text("ghost")
                referrer, name = "app", "ghost"
            before = tree(r, {"out", "state"})
            p, _ = run(exe, r)
            assert p.returncode != 0, "missing dependency must reject"
            assert all(n in p.stdout + p.stderr for n in (referrer, name)), (p.stdout, p.stderr)
            assert tree(r, {"out", "state"}) == before, "must validate before publication"
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        r = Path(tmp)
        setup(r)
        (r / "manifest" / "core").write_text("missing1,missing2")
        p, _ = run(exe, r)
        assert p.returncode != 0 and "core" in p.stdout + p.stderr
        assert "missing1" in p.stdout + p.stderr or "missing2" in p.stdout + p.stderr
        assert not tree(r, {"out", "state"})


def targets(exe, root):
    setup(root)
    p, rows = run(exe, root, ALVA_BUILD_TARGETS="app,app")
    success(p)
    assert rows == [[n, "BUILT"] for n in ("core", "util", "app")], rows
    assert {p.name for p in (root / "state").iterdir()} == {"core", "util", "app"}
    p, rows = run(exe, root, ALVA_BUILD_TARGETS="app")
    success(p)
    assert rows == [[n, "CACHED"] for n in ("core", "util", "app")]
    (root / "config" / "util").write_text("release")
    p, rows = run(exe, root, ALVA_BUILD_TARGETS="util")
    success(p)
    assert rows == [["core", "CACHED"], ["util", "BUILT"]]
    p, rows = run(exe, root)
    success(p)
    assert dict(rows) == {"core": "CACHED", "util": "CACHED", "app": "BUILT", "tool": "BUILT", "e": "BUILT"}
    before = tree(root, {"out", "state"})
    for value in ("ghost", "app,,tool", ",app", "app,"):
        p, _ = run(exe, root, ALVA_BUILD_TARGETS=value)
        assert p.returncode != 0 and (p.stdout + p.stderr).strip(), value
        assert tree(root, {"out", "state"}) == before
    (root / "src" / "e").unlink()
    p, rows = run(exe, root, ALVA_BUILD_TARGETS="tool,app")
    success(p)
    assert rows == [[n, "CACHED"] for n in ("core", "util", "app", "tool")]
    (root / "src" / "e").write_text("e source")
    p, rows = run(exe, root, ALVA_BUILD_TARGETS="")
    success(p)
    assert set(dict(rows)) == {"core", "util", "app", "tool", "e"}


def preview(exe, root):
    setup(root)
    for mode in ("cold", "cached", "config", "source", "legacy"):
        if mode == "config":
            (root / "config" / "util").write_text("release")
        elif mode == "source":
            (root / "src" / "core").write_text("updated")
        elif mode == "legacy":
            p = root / "state" / "util"
            p.write_text("\n".join(l for l in p.read_text().splitlines()
                                    if not l.startswith(("format=", "config_hash="))) + "\n")
        before = tree(root)
        p, predicted = run(exe, root, ALVA_BUILD_DRY_RUN="1", ALVA_FAILPOINT="wf-build-before-promote")
        success(p)
        assert tree(root) == before, (mode, "preview wrote filesystem")
        assert all(status in {"WOULD_BUILD", "CACHED"} for _, status in predicted)
        p, actual = run(exe, root)
        success(p)
        assert [[n, "BUILT" if s == "WOULD_BUILD" else s] for n, s in predicted] == actual
        if mode in {"config", "source"}:
            assert dict(predicted)["app"] == "WOULD_BUILD", "must propagate simulated output"
    (root / "manifest" / "core").write_text("app")
    before = tree(root)
    p, _ = run(exe, root, ALVA_BUILD_DRY_RUN="1")
    assert p.returncode != 0 and "cycle" in p.stdout + p.stderr
    assert tree(root) == before


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True)
    ap.add_argument("--task", choices=["W02-1", "W02-2", "W02-3"], required=True)
    args = ap.parse_args()
    if not Path(args.exe).is_file():
        print(json.dumps({"status": "INFRASTRUCTURE_HOLD", "reason": "executable unavailable"}))
        raise SystemExit(2)
    try:
        with tempfile.TemporaryDirectory(prefix="wf02-acceptance-") as tmp:
            {"W02-1": missing, "W02-2": targets, "W02-3": preview}[args.task](args.exe, Path(tmp))
    except (AssertionError, FileNotFoundError, ValueError, subprocess.TimeoutExpired) as e:
        print(json.dumps({"status": "FAIL", "task": args.task, "reason": type(e).__name__ + ": " + str(e)}))
        raise SystemExit(1)
    print(json.dumps({"status": "PASS", "task": args.task}))


if __name__ == "__main__":
    main()

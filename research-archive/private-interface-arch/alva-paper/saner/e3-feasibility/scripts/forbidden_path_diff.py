#!/usr/bin/env python3
"""Mechanical purity gate for E3: forbidden implementation paths must be
unchanged between two EXPLICIT DISTINCT refs.

Usage:
    forbidden_path_diff.py <alva-core-baseline-SHA> <alva-core-E3-SHA>

Exit codes:
    0 = PASS (clean)
    1 = FAIL (forbidden path changed)
    2 = USAGE error (missing or identical refs; same-ref has no evidentiary
        value and is rejected)

Forbidden paths (stricter than CONFIRMATORY-01 -- air.rs is included because
E3's HIGH op must be expressible with existing EditSession APIs):
    alva/src/ast.rs, check.rs, codegen.rs, s_expr.rs, diag.rs, manifest.rs,
    project.rs, air.rs
"""

import subprocess
import sys

REPO = r"%USERPROFILE%\Desktop\alva-repos\alva-core"
FORBIDDEN = [
    "alva/src/ast.rs",
    "alva/src/check.rs",
    "alva/src/codegen.rs",
    "alva/src/s_expr.rs",
    "alva/src/diag.rs",
    "alva/src/manifest.rs",
    "alva/src/project.rs",
    "alva/src/air.rs",
]


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "USAGE: forbidden_path_diff.py <baseline-sha> <head-sha>",
            file=sys.stderr,
        )
        return 2
    base, head = sys.argv[1], sys.argv[2]
    if base == head:
        print(
            f"FAIL: explicit distinct baseline/head required "
            f"(got {base}..{head}); same-ref has no evidentiary value",
            file=sys.stderr,
        )
        return 2
    names = subprocess.run(
        ["git", "-C", REPO, "diff", "--name-only", base, head],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    changed = [p for p in names if p.strip()]
    hits = [p for p in changed
            if p in FORBIDDEN
            or p.startswith(tuple(f + "/" for f in FORBIDDEN))]
    if hits:
        print(f"FORBIDDEN PATH CHANGES {base}..{head}:")
        for h in hits:
            print("  ", h)
        return 1
    print(f"forbidden-path diff {base}..{head}: CLEAN "
          f"({len(changed)} changed files, none on forbidden paths)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

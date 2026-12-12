#!/usr/bin/env python3
"""Tool-surface gates for E3 (SAME BINARY + env-gate design).

Two independent checks:

  source <base> <head>
      Static registry diff of `spec("...")` entries in alva/src/aep.rs.
      PASS iff exactly ONE spec is added, that spec is GATED (Some(env)),
      and nothing is removed.  (LOW source and HIGH source share the same
      registry; this confirms the only registry delta is the gated op.)

  runtime <cargo-test-filter>
      Runs `cargo test <filter>` in alva-core. The Rust test asserts the
      RUNTIME EXPOSED SURFACE of one binary:
        gate OFF -> 41 public operations
        gate ON  -> 42 public operations, added exactly migrate_signature
      Exit 0 = PASS; nonzero = FAIL.

Exit codes: 0 = PASS, 1 = FAIL, 2 = USAGE.
"""

import re
import subprocess
import sys

REPO = r"%USERPROFILE%\Desktop\alva-repos\alva-core"
CRATE = r"%USERPROFILE%\Desktop\alva-repos\alva-core\alva"
EXPECTED_ADDED = {"migrate_signature"}


def _split_top_level(s: str) -> list[str]:
    """Split on commas at paren/bracket/brace depth 0, honoring quotes."""
    parts, depth, cur, quote = [], 0, "", None
    for ch in s:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            cur += ch
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


def _parse_specs(src: str) -> list[tuple[str, bool]]:
    """Return (name, gated) for every spec(...) registry entry."""
    out = []
    i = 0
    while True:
        j = src.find("spec(", i)
        if j < 0:
            break
        depth, k, quote = 1, j + 5, None  # spec( opening paren already seen
        while k < len(src):
            if quote:
                if src[k] == quote and (k == 0 or src[k - 1] != "\\"):
                    quote = None
                k += 1
                continue
            if src[k] in "\"'":
                quote = src[k]
                k += 1
                continue
            if src[k] == "(":
                depth += 1
            elif src[k] == ")":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        block = src[j:k + 1]
        m = re.match(r'spec\(\s*"([a-z_0-9]+)"', block)
        if m:
            inner = block[len("spec("):-1]
            args = _split_top_level(inner)
            gate = args[-1].strip() if args else ""
            out.append((m.group(1), gate.startswith("Some(")))
        i = k + 1
    return out


def _ref_specs(ref: str) -> dict[str, bool]:
    src = subprocess.run(
        ["git", "-C", REPO, "show", f"{ref}:alva/src/aep.rs"],
        capture_output=True, text=True, check=True,
    ).stdout
    return dict(_parse_specs(src))


def cmd_source(base: str, head: str) -> int:
    if base == head:
        print("FAIL: source mode requires distinct baseline/head refs",
              file=sys.stderr)
        return 2
    lb, lh = _ref_specs(base), _ref_specs(head)
    added = sorted(set(lh) - set(lb))
    removed = sorted(set(lb) - set(lh))
    print(f"source registry {base}: {len(lb)} | {head}: {len(lh)}")
    print("added:  ", added if added else "none")
    print("removed:", removed if removed else "none")
    if removed:
        print("FAIL: registry entries removed")
        return 1
    if len(added) != 1:
        print(f"FAIL: expected exactly one added spec, got {len(added)}")
        return 1
    name = added[0]
    if name not in EXPECTED_ADDED:
        print(f"FAIL: added spec {name!r} is not the expected compound op "
              f"({sorted(EXPECTED_ADDED)})")
        return 1
    if not lh[name]:
        print(f"FAIL: added spec {name!r} must be GATED (Some(env var)); "
              f"the SAME BINARY design requires gate OFF to hide it")
        return 1
    print(f"SOURCE REGISTRY: PASS (+1 gated spec {name!r}, nothing removed)")
    return 0


def cmd_runtime(filter_name: str) -> int:
    proc = subprocess.run(
        ["cargo", "test", filter_name, "--quiet"],
        cwd=CRATE, capture_output=True, text=True,
    )
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-8:]
    print("\n".join(tail))
    if proc.returncode != 0:
        print("RUNTIME EXPOSED SURFACE: FAIL "
              "(expected gate OFF=41, gate ON=42, added exactly "
              "migrate_signature)")
        return 1
    print("RUNTIME EXPOSED SURFACE: PASS "
          "(gate OFF=41, gate ON=42, added exactly migrate_signature)")
    return 0


def main() -> int:
    if len(sys.argv) < 2:
        print("USAGE: tool_surface_diff.py source <base> <head> | "
              "runtime <cargo-test-filter>", file=sys.stderr)
        return 2
    mode = sys.argv[1]
    if mode == "source" and len(sys.argv) == 4:
        return cmd_source(sys.argv[2], sys.argv[3])
    if mode == "runtime" and len(sys.argv) == 3:
        return cmd_runtime(sys.argv[2])
    print("USAGE: tool_surface_diff.py source <base> <head> | "
          "runtime <cargo-test-filter>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

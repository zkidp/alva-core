"""SCALE-01 G0 corpus generator (toolchain-scalability probe only).

Copies the unchanged build_system example as the core and appends generated
modules until the source projection reaches a target byte size. Generated
modules compile, form a dependency chain, and call into the core
(`build.store.state_dir`), so the core gains real callers as size grows.

This corpus is deliberately regular. It answers "does the toolchain work at
this size", not "is search realistically hard"; it must not be used for any
model comparison.

usage: python gen_corpus.py <core_dir> <out_dir> <target_bytes>
"""
import shutil
import sys
from pathlib import Path

FNS_PER_MODULE = 12
VERSION = "0.8.0-dev"


def module_text(i: int) -> str:
    name = f"gen.m{i:04d}"
    prev = f"gen.m{i - 1:04d}" if i > 0 else None
    exports = ["Kind", "Item"]
    fns = []
    for k in range(FNS_PER_MODULE):
        exports += [f"label_{k}", f"path_{k}", f"pick_{k}", f"describe_{k}"]
        inner = (
            f"(call {prev}.path_{k} (ref root) (ref name))"
            if prev
            else "(call concat (call build.store.state_dir (ref root)) (ref name))"
        )
        fns.append(f"""
  (fn label_{k}
    (params (param s Kind))
    (returns (prim string))
    (pure)
    (body
      (match Kind (ref s)
        (case idle (string "IDLE-{i}-{k}"))
        (case active (string "ACTIVE-{i}-{k}"))
        (case retired (string "RETIRED-{i}-{k}")))))

  (fn path_{k}
    (params (param root (prim string)) (param name (prim string)))
    (returns (prim string))
    (pure)
    (body
      (call concat {inner} (string "/seg-{i}-{k}"))))

  (fn pick_{k}
    (params (param s (prim string)))
    (returns Kind)
    (pure)
    (body
      (if (== (ref s) (string "ACTIVE-{i}-{k}"))
        (variant Kind active)
        (if (== (ref s) (string "RETIRED-{i}-{k}"))
          (variant Kind retired)
          (variant Kind idle)))))

  (fn describe_{k}
    (params (param it Item) (param root (prim string)))
    (returns (prim string))
    (pure)
    (body
      (call concat
        (call path_{k} (call build.store.state_dir (ref root)) (field (ref it) "name"))
        (call concat (string ":") (call label_{k} (field (ref it) "kind"))))))
""")
    deps = f'  (dep "build.store" "{VERSION}")\n'
    if prev:
        deps += f'  (dep "{prev}" "{VERSION}")\n'
    return (
        f'(module\n  (name "{name}")\n  (version "{VERSION}")\n{deps}'
        f"  (export {' '.join(exports)})\n\n"
        "  (type Kind\n    (enum (variant idle) (variant active) (variant retired)))\n\n"
        "  (type Item\n    (record\n      (field name (prim string))\n      (field kind Kind)))\n"
        + "".join(fns)
        + ")\n"
    )


def main() -> None:
    core, out, target = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(core / "src", out / "src")
    manifest = (core / "alva.toml").read_text(encoding="utf-8").rstrip("\n") + "\n"
    total = sum(p.stat().st_size for p in (out / "src").glob("*.alva"))
    i = 0
    while total < target:
        text = module_text(i)
        (out / "src" / f"gen_m{i:04d}.alva").write_text(text, encoding="utf-8", newline="\n")
        manifest += f'"gen.m{i:04d}" = "src/gen_m{i:04d}.alva"\n'
        total += len(text.encode())
        i += 1
    (out / "alva.toml").write_text(manifest, encoding="utf-8", newline="\n")
    print(f"modules_generated={i} source_bytes={total}")


if __name__ == "__main__":
    main()

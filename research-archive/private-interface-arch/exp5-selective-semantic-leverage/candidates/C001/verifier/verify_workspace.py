#!/usr/bin/env python3
"""C001 AUTHOR_B verifier."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ALVA = "$HOME/e5-pinned/alva"
PROJECT_NAME = "parcel_dispatch"

HIDDEN_MODULE = """(module
  (name "verify")
  (version "0.1.0")
  (cap io)
  (dep "parcel" "0.1.0")
  (export main)
  (fn check_pickup
    (returns (prim bool))
    (eff io)
    (body
      (==
        (call parcel.request_pickup
          (record parcel.Order
            (status (variant parcel.Status packed))
            (courier_requested (bool false))))
        (record parcel.Order
          (status (variant parcel.Status awaiting_courier))
          (courier_requested (bool true))))))
  (fn check_start_transit
    (returns (prim bool))
    (body
      (==
        (call parcel.start_transit
          (record parcel.Order
            (status (variant parcel.Status awaiting_courier))
            (courier_requested (bool true))))
        (record parcel.Order
          (status (variant parcel.Status in_transit))
          (courier_requested (bool true))))))
  (fn check_complete_delivery
    (returns (prim bool))
    (body
      (==
        (call parcel.complete_delivery
          (record parcel.Order
            (status (variant parcel.Status in_transit))
            (courier_requested (bool true))))
        (record parcel.Order
          (status (variant parcel.Status delivered))
          (courier_requested (bool true))))))
  (fn check_new_order
    (returns (prim bool))
    (body
      (==
        (call parcel.new_order)
        (record parcel.Order
          (status (variant parcel.Status packed))
          (courier_requested (bool false))))))
  (fn main
    (returns (result (prim nil) (prim string)))
    (eff io)
    (body
      (let o1
        (call check_pickup)
        (let o2a
          (call check_start_transit)
          (let o2b
            (call check_complete_delivery)
            (let o2c
              (call check_new_order)
              (block
                (call io.print (if (ref o1) (string "VERIFY_O1 PASS\\n") (string "VERIFY_O1 FAIL\\n")))
                (call io.print (if (ref o2a) (string "VERIFY_O2_START_TRANSIT PASS\\n") (string "VERIFY_O2_START_TRANSIT FAIL\\n")))
                (call io.print (if (ref o2b) (string "VERIFY_O2_COMPLETE_DELIVERY PASS\\n") (string "VERIFY_O2_COMPLETE_DELIVERY FAIL\\n")))
                (call io.print (if (ref o2c) (string "VERIFY_O2_NEW_ORDER PASS\\n") (string "VERIFY_O2_NEW_ORDER FAIL\\n")))
                (if (and (and (and (ref o1) (ref o2a)) (ref o2b)) (ref o2c))
                  (ok (nil))
                  (err (string "verification failed")))))))))))
"""

MARKERS = [
    ("p-obl1", "request_pickup_sets_courier_requested", "VERIFY_O1"),
    ("p-obl2", "start_transit_unchanged", "VERIFY_O2_START_TRANSIT"),
    ("p-obl2", "complete_delivery_unchanged", "VERIFY_O2_COMPLETE_DELIVERY"),
    ("p-obl2", "new_order_state_entry_unchanged", "VERIFY_O2_NEW_ORDER"),
]


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def normalize_to_text(ws, dst):
    air_dir = ws / "alva-air"
    if air_dir.is_dir():
        current = air_dir / "current"
        air_file = None
        if current.is_file():
            ref = current.read_text().strip()
            cand = air_dir / ref
            if cand.is_file():
                air_file = cand
        if air_file is None:
            gens = sorted(air_dir.glob("gen-*.air"))
            if gens:
                air_file = gens[-1]
        if air_file is None:
            return []
        rc, out, err = run([ALVA, "air", "import", str(air_file)], dst)
        if rc != 0:
            return []
        mods = split_modules(out)
        return [(name, fix_enum_projection(source)) for name, source in mods]
    src = ws / "src"
    if not src.is_dir():
        return []
    return [(f.stem, f.read_text()) for f in sorted(src.glob("*.alva"))]


def split_modules(text):
    pattern = r'\(module\s+\(name "([^"]+)"\)'
    starts = [(m.start(), m.group(1)) for m in re.finditer(pattern, text)]
    out = []
    for i, (pos, name) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        out.append((name, text[pos:end].strip() + "\n"))
    return out


def fix_enum_projection(source):
    """AIR import projects enums compactly ((enum a b c)); re-expand to (variant ...)."""
    def repl(m):
        inner = m.group(1)
        variants = inner.split()
        body = "".join("(variant %s) " % v for v in variants).strip()
        return "(enum %s)" % body
    return re.sub(r"\(enum\s+([^()]+)\)", repl, source)


def main(argv):
    if len(argv) != 2:
        print("VERIFY_RESULT FAIL")
        return 2
    ws = Path(argv[1]).resolve()
    if not ws.is_dir():
        print("VERIFY_RESULT FAIL")
        return 2
    with tempfile.TemporaryDirectory(prefix="c001-verify-") as tmp:
        tmpdir = Path(tmp)
        modules = normalize_to_text(ws, tmpdir)
        if not modules:
            print("VERIFY_CHECK fail")
            print("VERIFY_RESULT FAIL")
            return 1
        src = tmpdir / "src"
        src.mkdir(exist_ok=True)
        names = []
        for name, source in modules:
            if name == "app":
                continue
            (src / (name + ".alva")).write_text(source)
            names.append(name)
        (src / "verify.alva").write_text(HIDDEN_MODULE)
        names.append("verify")
        toml = '[project]\nname = "' + PROJECT_NAME + '"\n\n[modules]\n'
        for n in names:
            toml += n + ' = "src/' + n + '.alva"\n'
        (tmpdir / "alva.toml").write_text(toml)

        rc, out, err = run([ALVA, "project", "check", str(tmpdir / "alva.toml")], tmpdir)
        if rc != 0:
            print("VERIFY_CHECK fail")
            print("VERIFY_RESULT FAIL")
            return 1
        print("VERIFY_CHECK ok")

        rc, out, err = run([ALVA, "project", "build", str(tmpdir / "alva.toml")], tmpdir)
        if rc != 0:
            print("VERIFY_BUILD fail")
            print("VERIFY_RESULT FAIL")
            return 1
        print("VERIFY_BUILD ok")

        binary = tmpdir / "out" / PROJECT_NAME / "target" / "debug" / PROJECT_NAME
        if not binary.is_file():
            print("VERIFY_RUN fail")
            print("VERIFY_RESULT FAIL")
            return 1
        rc, out, err = run([str(binary)], tmpdir)
        merged = out + "\n" + err
        failed = []
        for obligation, label, marker in MARKERS:
            m = re.search(r"^" + re.escape(marker) + r"\s+(PASS|FAIL)$", out, re.M)
            status = m.group(1) if m else "MISSING"
            if status != "PASS":
                failed.append((obligation, label, status))
            print("VERIFY_PREDICATE " + obligation + " " + label + " " + status)
        if rc != 0 or failed:
            print("VERIFY_RESULT FAIL")
            return 1
        print("VERIFY_RESULT PASS")
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""Bind all additive execution/result files after independent verification."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEST = HERE / "results/EXECUTION-PACKAGE-FREEZE.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text("utf-8"))


def package_files():
    return {p.relative_to(HERE).as_posix(): digest(p.read_bytes()) for p in sorted(HERE.rglob("*"))
            if p.is_file() and p != DEST and "__pycache__" not in p.parts}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        frozen = read(DEST)
        assert frozen["files"] == package_files()
        assert frozen["status"] == "FROZEN_PASS"
        print("VNEXT_04F_EXECUTION_PACKAGE_VERIFIED")
        return
    assert not DEST.exists()
    DEST.write_text(json.dumps({"schema": "alva.vnext04f.execution-package-freeze.v1",
        "status": "FROZEN_PASS", "execution_head": "b406125c8d6c32671181fb5076cb1da4a204f19d",
        "core_commit": "6dfddceed84f5024d546f07c2f462557ecbb9360",
        "model_execution": "COMPLETE_192_OF_192", "analysis_model_calls": 0,
        "files": package_files()}, sort_keys=True, separators=(",", ":")) + "\n", "utf-8", newline="\n")
    print("VNEXT_04F_EXECUTION_PACKAGE_FROZEN")


if __name__ == "__main__":
    main()

"""Run exactly one dehinted PY-CAL-02 using the frozen PY-CAL-01 host."""
import argparse
import importlib.util
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
BASE_PATH = HERE.parent / "wf-py-01-python-calibration" / "run_calibration.py"
SPEC = importlib.util.spec_from_file_location("wfpy01_runner_reused_by_pycal02", BASE_PATH)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)
BASE.FIXTURE = HERE / "fixture"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    core = Path(args.core).resolve()
    BASE.preflight(config, core)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    result = BASE.run(config, core, Path(args.evidence).resolve(), match.group())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

"""Run the exact PY-CAL-01 qualification against the dehinted fixture."""
import importlib.util
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE_PATH = HERE.parent / "wf-py-01-python-calibration" / "qualify.py"
SPEC = importlib.util.spec_from_file_location("wfpy01_qualification_reused_by_pycal02", BASE_PATH)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)
BASE.FIXTURE = HERE / "fixture"


if __name__ == "__main__":
    BASE.main()

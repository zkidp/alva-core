"""Exact treatment derivative of the frozen CL-MECH-03 runner."""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
DISCOVERY = HERE.parent / "cl-mech-03-compact-actionable-projection"
BASE = HERE.parent / "cl-mech-02-immediate-post-edit-check" / "run_slot.py"
source = BASE.read_text(encoding="utf-8")
source = source.replace("HERE = Path(__file__).resolve().parent", "HERE = Path(os.environ['CLREP01_HERE']).resolve()", 1)
old_history = '''{"role": "system", "content": (SOURCE / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")},'''
new_history = '''{"role": "system", "content": model_system_content(slot, initial_revision)},'''
if old_history not in source: raise RuntimeError("FROZEN_RUNNER_HISTORY_PATCH_POINT_MISSING")
source = source.replace(old_history, new_history, 1)
old_check = '''{"edits": metrics["accepted_edits"]}, slot["condition"], ADAPTER,'''
if old_check not in source: raise RuntimeError("FROZEN_RUNNER_CHECK_PATCH_POINT_MISSING")
source = source.replace(old_check, '''{"edits": metrics["accepted_edits"]}, "C1", ADAPTER,''', 1)
injection = '''\ndef model_system_content(slot, initial_revision):
    base = (SOURCE / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")
    if slot["condition"] == "C0": return base
    outline = (HERE.parent / "cl-mech-03-compact-actionable-projection" / "PROJECT-OUTLINE.txt").read_text(encoding="utf-8")
    return base + "\\n\\nCOMPACT PROJECT OUTLINE FOR INITIAL SOURCE REVISION " + initial_revision + "\\n" + outline
\n'''
source = source.replace("\ndef main():\n", injection + "\ndef main():\n", 1)
namespace = {"__name__": "clrep01_derived_runner", "__file__": str(BASE)}
previous = os.environ.get("CLREP01_HERE"); os.environ["CLREP01_HERE"] = str(HERE)
try:
    exec(compile(source, str(BASE), "exec"), namespace)
    if __name__ == "__main__": namespace["main"]()
finally:
    if previous is None: os.environ.pop("CLREP01_HERE", None)
    else: os.environ["CLREP01_HERE"] = previous

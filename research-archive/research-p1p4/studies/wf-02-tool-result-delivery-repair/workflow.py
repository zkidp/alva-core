"""Prospective WF-02 adapter with type-safe Workbench result delivery."""
import importlib.util
from pathlib import Path


BASE_PATH = Path(__file__).resolve().parents[1] / "wf-02-common-workflow-repair" / "workflow.py"
SPEC = importlib.util.spec_from_file_location("wf02_common_workflow_frozen", BASE_PATH)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

CONFLICT_ERRORS = BASE.CONFLICT_ERRORS
tools_for = BASE.tools_for
drain_completed_response = BASE.drain_completed_response


def explicit_failure_code(answer):
    """Extract a code only from an explicit failed Workbench envelope."""
    if not isinstance(answer, dict):
        raise TypeError("host response envelope must be an object")
    if answer.get("ok") is True:
        return None
    if answer.get("ok") is not False:
        raise ValueError("host response envelope requires boolean ok")
    payload = answer.get("result")
    if not isinstance(payload, dict):
        return None
    code = payload.get("error")
    return code if isinstance(code, str) else None


def execute_call(name, arguments, host, state):
    """Dispatch one returned action without assuming that result is a mapping."""
    if name == "submit_impact":
        if state.get("impact") is not None:
            return {"ok": False, "error": "IMPACT_ALREADY_RECORDED"}, None
        state["impact"] = str(arguments["text"])
        state["impact_after_edits"] = state.get("edits", 0) > 0
        return {"ok": True, "recorded_after_edits": state["impact_after_edits"]}, None
    if name == "finish":
        return {"ok": True}, "MODEL_FINISHED"
    try:
        answer = host.handle({"tool": name, **arguments})
        error = explicit_failure_code(answer)
    except Exception as exception:
        return {
            "ok": False,
            "adapter_error": {
                "code": "UNEXPECTED_HOST_ADAPTER_EXCEPTION",
                "exception_type": type(exception).__name__,
                "message": str(exception),
            },
        }, "HOST_ADAPTER_EXCEPTION_HOLD"
    if name == "edit" and answer.get("ok") is True:
        state["edits"] = state.get("edits", 0) + 1
    return answer, "CONFLICT_ACTION_TAIL_STOP" if error in CONFLICT_ERRORS else None

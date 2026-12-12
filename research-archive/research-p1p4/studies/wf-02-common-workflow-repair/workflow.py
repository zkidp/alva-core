"""Common future T/T+V tool contract and completed-response action drain."""
import json


CONFLICT_ERRORS = {"STALE_SOURCE_REVISION", "SOURCE_CHANGED_DURING_OPERATION"}


def tools_for(workbench_module, arm):
    tools = []
    for name in workbench_module.COMMON:
        tools.append({"type": "function", "name": name,
                      "description": f"Source workbench {name}. Source revisions must be current.",
                      "parameters": workbench_module.common_parameters(name), "strict": False})
    if arm == "T+V":
        tools.append({"type": "function", "name": "observe",
                      "description": "Optional read-only semantic observation of this exact source revision. No mutation or AIR commit.",
                      "parameters": {"type": "object", "properties": {
                          "revision": {"type": "string"},
                          "view": {"type": "string", "enum": list(workbench_module.VIEWS)},
                          "args": {"type": "object", "properties": {
                              key: {"type": "string"} for key in ("name", "kind", "module", "function")},
                              "additionalProperties": False}},
                          "required": ["revision", "view", "args"], "additionalProperties": False},
                      "strict": False})
    for name, description in (
        ("submit_impact", "Optionally record an impact assessment. This record is not required before editing and does not authorize edits."),
        ("finish", "End this run. Independent host verification determines correctness, not your declaration.")):
        tools.append({"type": "function", "name": name, "description": description,
                      "parameters": {"type": "object", "properties": {"text": {"type": "string"}},
                                     "required": ["text"], "additionalProperties": False}, "strict": False})
    return tools


def execute_call(name, arguments, host, state):
    """Dispatch one legal returned action. Missing impact never blocks edit."""
    if name == "submit_impact":
        if state.get("impact") is not None:
            return {"ok": False, "error": "IMPACT_ALREADY_RECORDED"}, None
        state["impact"] = str(arguments["text"])
        state["impact_after_edits"] = state.get("edits", 0) > 0
        return {"ok": True, "recorded_after_edits": state["impact_after_edits"]}, None
    if name == "finish":
        return {"ok": True}, "MODEL_FINISHED"
    answer = host.handle({"tool": name, **arguments})
    if name == "edit" and answer.get("ok"):
        state["edits"] = state.get("edits", 0) + 1
    error = answer.get("result", {}).get("error") if isinstance(answer, dict) else None
    return answer, "CONFLICT_ACTION_TAIL_STOP" if error in CONFLICT_ERRORS else None


def drain_completed_response(response, dispatch, seen, gate=lambda: None):
    """Drain complete returned calls in order; request/token budget is intentionally absent."""
    if response.get("status") != "completed":
        return {"records": [], "stop": "MODEL_RESPONSE_INCOMPLETE"}
    records = []
    for item in response.get("output", []):
        if item.get("type") != "function_call":
            continue
        stop = gate()
        if stop:
            return {"records": records, "stop": stop}
        call_id = item.get("call_id")
        if not call_id or call_id in seen:
            return {"records": records, "stop": "DUPLICATE_OR_MISSING_CALL_ID_HOLD"}
        seen.add(call_id)
        try:
            arguments = json.loads(item["arguments"])
            if not isinstance(arguments, dict):
                raise ValueError("arguments must be object")
            answer, terminal = dispatch(item["name"], arguments)
        except Exception as error:
            answer, terminal = {"ok": False, "error": type(error).__name__ + ": " + str(error)}, None
        records.append({"call": item, "response": answer})
        if terminal:
            return {"records": records, "stop": terminal}
    return {"records": records, "stop": None}

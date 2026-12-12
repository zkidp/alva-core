"""Prospective common argument-envelope validation and action delivery."""
import json


def _failure(code, **details):
    return {
        "ok": False,
        "source_revision": None,
        "result": {"error": code, **details},
    }


def validate_arguments(arguments, schema):
    if not isinstance(arguments, dict):
        return _failure("NON_OBJECT_ARGUMENT_PAYLOAD", actual_type=type(arguments).__name__)
    properties = schema.get("properties", {})
    missing = [name for name in schema.get("required", []) if name not in arguments]
    if missing:
        return _failure("MISSING_REQUIRED_ARGUMENT", arguments=missing)
    unknown = sorted(set(arguments) - set(properties))
    if unknown and schema.get("additionalProperties") is False:
        return _failure("UNKNOWN_ARGUMENT", arguments=unknown)
    for name, value in arguments.items():
        rule = properties.get(name, {})
        expected = rule.get("type")
        valid = {
            "string": isinstance(value, str),
            "integer": type(value) is int,
            "object": isinstance(value, dict),
            "boolean": type(value) is bool,
        }.get(expected, True)
        if not valid:
            return _failure("INVALID_ARGUMENT_TYPE", argument=name,
                            expected=expected, actual=type(value).__name__)
    return None


def drain_completed_response(response, dispatch, seen, schemas, gate=lambda: None):
    """Drain complete calls in order, validating against the frozen schemas."""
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
        name = item.get("name")
        schema = schemas.get(name)
        if schema is None:
            answer, terminal = _failure("TOOL_NOT_ALLOWED", tool=name), None
        else:
            try:
                arguments = json.loads(item.get("arguments", ""))
            except (TypeError, json.JSONDecodeError) as error:
                answer, terminal = _failure("INVALID_ARGUMENT_JSON", detail=str(error)), None
            else:
                answer = validate_arguments(arguments, schema)
                if answer is None:
                    try:
                        answer, terminal = dispatch(name, arguments)
                    except Exception as error:
                        answer = {"ok": False, "adapter_error": {
                            "code": "UNEXPECTED_HOST_ADAPTER_EXCEPTION",
                            "exception_type": type(error).__name__, "message": str(error)}}
                        terminal = "HOST_ADAPTER_EXCEPTION_HOLD"
                else:
                    terminal = None
        records.append({"call": item, "response": answer})
        if terminal:
            return {"records": records, "stop": terminal}
    return {"records": records, "stop": None}

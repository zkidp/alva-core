"""C1 delivery helper: preserve edit, then append a bounded ordinary check."""
import hashlib
import json
import resource
import time


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _bounded_result(full_text, limit):
    """Return a JSON value whose serialized representation is at most limit bytes."""
    full_bytes = full_text.encode("utf-8")
    if len(full_bytes) <= limit:
        return json.loads(full_text), False
    digest = hashlib.sha256(full_bytes).hexdigest()
    low, high = 0, len(full_bytes)
    best = {"truncated_utf8_prefix": "", "full_result_sha256": digest}
    while low <= high:
        midpoint = (low + high) // 2
        prefix = full_bytes[:midpoint].decode("utf-8", errors="ignore")
        candidate = {"truncated_utf8_prefix": prefix, "full_result_sha256": digest}
        if len(_json_bytes(candidate)) <= limit:
            best = candidate
            low = midpoint + 1
        else:
            high = midpoint - 1
    if len(_json_bytes(best)) > limit:
        raise ValueError("delivery limit cannot hold the truncation envelope")
    return best, True


def diagnostic_bytes(result):
    return len((str(result.get("stdout", "")) + str(result.get("stderr", ""))).encode("utf-8"))


def execute(name, arguments, host, state, condition, adapter, delivery_limit):
    answer, terminal = adapter.execute_call(name, arguments, host, state)
    telemetry = None
    if condition == "C1" and name == "edit" and isinstance(answer, dict) and answer.get("ok") is True:
        revision = answer["source_revision"]
        before_cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
        started = time.monotonic()
        check = host.handle({"tool": "check", "revision": revision})
        elapsed = time.monotonic() - started
        after_cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
        check_result = check.get("result", {}) if isinstance(check, dict) else {}
        full = json.dumps(check_result, ensure_ascii=False, separators=(",", ":"))
        delivered, truncated = _bounded_result(full, delivery_limit)
        status = "PASS" if check.get("ok") is True and check_result.get("returncode") == 0 else (
            "HOLD" if check.get("ok") is not True or "infrastructure_error" in check_result else "FAIL")
        telemetry = {
            "revision": revision,
            "source_revision_after_check": check.get("source_revision"),
            "status": status,
            "result": delivered,
            "truncated": truncated,
            "full_result_utf8_bytes": len(full.encode("utf-8")),
            "delivered_result_utf8_bytes": len(_json_bytes(delivered)),
            "diagnostic_utf8_bytes": diagnostic_bytes(check_result),
            "wall_seconds": elapsed,
            "child_user_cpu_seconds": after_cpu.ru_utime - before_cpu.ru_utime,
            "child_system_cpu_seconds": after_cpu.ru_stime - before_cpu.ru_stime,
        }
        telemetry["delivery_envelope_utf8_bytes"] = 0
        while True:
            size = len(_json_bytes(telemetry))
            if size == telemetry["delivery_envelope_utf8_bytes"]:
                break
            telemetry["delivery_envelope_utf8_bytes"] = size
        answer = {**answer, "automatic_post_edit_check": telemetry}
    return answer, terminal, telemetry

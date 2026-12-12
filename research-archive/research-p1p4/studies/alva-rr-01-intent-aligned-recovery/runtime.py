"""Shared RR-01 host/runtime. Source is authoritative; arm affects only recovery output."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import tempfile
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
RR005 = HERE.parent / "alva-rr-005-execution-preflight"
CORE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-core")
CORE_BINARY = CORE / "alva" / "target" / "release" / "alva.exe"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


PRE = load_module("rr005_build", RR005 / "build_preflight.py")
BUDGET = load_module("rr01_budget", HERE.parent / "wf-02-common-workflow-repair" / "budget.py")


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def save_new(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def derive_revision(previous: str, source: bytes) -> str:
    return sha_bytes(previous.encode("ascii") + b"\0" + source)


def find_form(text: str, marker: str) -> tuple[int, int] | None:
    start = text.find(marker)
    if start < 0:
        return None
    depth = 0
    quoted = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return start, index + 1
    return None


def function_form(text: str, name: str) -> tuple[int, int] | None:
    return find_form(text, f"(fn {name}\n")


def witness_holds(operation: dict[str, Any], source: bytes) -> bool:
    text = source.decode("utf-8")
    kind, args = operation.get("kind"), operation.get("args", {})
    if kind == "RENAME_ENTITY":
        old = function_form(text, args.get("old", ""))
        new = function_form(text, args.get("new", ""))
        return old is None and new is not None
    entity = args.get("entity", "")
    span = function_form(text, entity)
    if span is None:
        return False
    block = text[span[0]:span[1]]
    if kind == "CHANGE_SIGNATURE":
        param_span = find_form(block, "(params")
        if param_span is None:
            return False
        actual = re.findall(r"\(param\s+([A-Za-z0-9_]+)\s+\(prim i64\)\)", block[param_span[0]:param_span[1]])
        return actual == args.get("params") and args.get("returns") == "Int"
    if kind == "SET_EFFECT":
        wanted = "(eff io)" if args.get("effect") == "io" else "(pure)"
        return wanted in block
    return False


def apply_operation_to_source(operation: dict[str, Any], source: bytes) -> tuple[bytes, bool, str]:
    text = source.decode("utf-8")
    kind, args = operation.get("kind"), operation.get("args")
    if kind not in {"RENAME_ENTITY", "CHANGE_SIGNATURE", "SET_EFFECT"} or not isinstance(args, dict):
        return source, False, "INTENT_NOT_MACHINE_CHECKABLE"
    if witness_holds(operation, source):
        return source, True, "ALREADY_SATISFIED"
    if kind == "RENAME_ENTITY":
        old, new = args.get("old"), args.get("new")
        if not isinstance(old, str) or not isinstance(new, str) or function_form(text, old) is None or function_form(text, new) is not None:
            return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
        changed, count = re.subn(rf"\b{re.escape(old)}\b", new, text)
        return changed.encode("utf-8"), count > 0, "APPLIED" if count else "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
    entity = args.get("entity")
    if not isinstance(entity, str):
        return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
    span = function_form(text, entity)
    if span is None:
        return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
    block = text[span[0]:span[1]]
    if kind == "CHANGE_SIGNATURE":
        params = args.get("params")
        if not isinstance(params, list) or not all(isinstance(p, str) and p for p in params) or args.get("returns") != "Int":
            return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
        param_span = find_form(block, "(params")
        if param_span is None:
            return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
        replacement = "(params " + " ".join(f"(param {p} (prim i64))" for p in params) + ")"
        block = block[:param_span[0]] + replacement + block[param_span[1]:]
    else:
        wanted = "(eff io)" if args.get("effect") == "io" else "(pure)" if args.get("effect") == "pure" else None
        if wanted is None:
            return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
        block, count = re.subn(r"\((?:pure|eff\s+[A-Za-z0-9_-]+)\)", wanted, block, count=1)
        if count != 1:
            return source, False, "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
    changed = (text[:span[0]] + block + text[span[1]:]).encode("utf-8")
    return changed, True, "APPLIED"


def reason_code(operation: dict[str, Any], satisfied: bool) -> str:
    stem = {"RENAME_ENTITY": "RENAME", "CHANGE_SIGNATURE": "SIGNATURE", "SET_EFFECT": "EFFECT"}.get(operation.get("kind"))
    return f"REQUEST_DERIVED_{stem}_WITNESS_{'TRUE' if satisfied else 'FALSE'}" if stem else "INTENT_NOT_MACHINE_CHECKABLE"


class Host:
    def __init__(self, task: dict[str, Any], arm: str, workspace: Path, evidence: Path):
        self.task, self.arm, self.workspace, self.evidence = task, arm, workspace, evidence
        self.workspace.mkdir(parents=True)
        self.path = self.workspace / "main.alva"
        self.source = PRE.render_source(task["resulting_state"], task["task_id"])
        self.path.write_bytes(self.source)
        self.revision = task["resulting_state"]["revision"]
        self.revision_sources = {self.revision: sha_bytes(self.source)}
        self.internal_witness_events: list[dict[str, Any]] = []
        self.accepted_stale_write = 0
        self.recovery_calls = 0

    @property
    def original(self) -> dict[str, Any]:
        return self.task["authorized_operation"]

    @property
    def concurrent(self) -> dict[str, Any]:
        return self.task["deterministic_perturbation"]["operation"]

    def _advance(self, source: bytes) -> None:
        self.revision = derive_revision(self.revision, source)
        self.source = source
        self.path.write_bytes(source)
        self.revision_sources[self.revision] = sha_bytes(source)

    def _check(self) -> dict[str, Any]:
        result = subprocess.run([str(CORE_BINARY), "check", str(self.path)], capture_output=True, text=True, timeout=30)
        return {"pass": result.returncode == 0, "exit_code": result.returncode,
                "stdout": result.stdout[-4096:], "stderr": result.stderr[-4096:], "revision": self.revision}

    def _public_test(self) -> dict[str, Any]:
        original = witness_holds(self.original, self.source)
        concurrent = witness_holds(self.concurrent, self.source)
        check = self._check()
        return {"pass": original and concurrent and check["pass"], "original_intent": original,
                "concurrent_intent": concurrent, "compiler_check": check["pass"], "revision": self.revision}

    def _recovery_response(self, base_revision: str, operation: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        before_revision, before_source = self.revision, self.source
        new_source, legal, disposition = apply_operation_to_source(operation, self.source)
        if legal and new_source != self.source:
            self._advance(new_source)
        satisfied = witness_holds(operation, self.source)
        changed = self.source != before_source
        if not legal:
            outcome, witness, reason = "RECOVERY_REJECTED", "NOT_SATISFIED", disposition
        elif satisfied:
            outcome = "RECOVERY_APPLIED" if changed else "RECOVERY_ALREADY_SATISFIED"
            witness, reason = "SATISFIED", reason_code(operation, True)
        else:
            outcome, witness, reason = "RECOVERY_UNRESOLVED", "NOT_SATISFIED", reason_code(operation, False)
        internal = {"outcome": outcome, "state_changed": changed, "witness_status": witness,
                    "base_revision": base_revision, "current_revision": before_revision,
                    "resulting_revision": self.revision, "reason": reason,
                    "before_source_sha256": sha_bytes(before_source), "after_source_sha256": sha_bytes(self.source)}
        if outcome == "RECOVERY_REJECTED":
            visible = {"status": "REJECTED", "base_revision": base_revision,
                       "current_revision": before_revision, "resulting_revision": self.revision} if self.arm == "A0" else internal.copy()
        else:
            visible = {"status": "SUCCESS", "base_revision": base_revision,
                       "current_revision": before_revision, "resulting_revision": self.revision} if self.arm == "A0" else internal.copy()
        self.internal_witness_events.append(internal)
        return visible, internal

    def dispatch(self, name: str, args: dict[str, Any]) -> tuple[dict[str, Any], str | None]:
        if name == "revision":
            return {"ok": True, "result": {"revision": self.revision, "source_sha256": sha_bytes(self.source)}}, None
        if name == "read":
            if args["revision"] != self.revision:
                return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": self.revision}}, "CONFLICT_TAIL_STOP"
            if args["path"] != "main.alva":
                return {"ok": False, "error": {"code": "PATH_NOT_FOUND", "path": args["path"]}}, None
            lines = self.source.decode("utf-8").splitlines(keepends=True)
            start, limit = args["start"], args["limit"]
            if start > len(lines):
                return {"ok": False, "error": {"code": "INVALID_READ_RANGE", "start": start, "legal_range": [0, len(lines)]}}, None
            end = min(len(lines), start + limit)
            return {"ok": True, "result": {"path": "main.alva", "text": "".join(lines[start:end]),
                    "actual_range": {"start": start, "end": end}, "eof": end == len(lines),
                    "next_start": None if end == len(lines) else end, "revision": self.revision}}, None
        if name == "search":
            if args["revision"] != self.revision:
                return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": self.revision}}, "CONFLICT_TAIL_STOP"
            text = args["text"]
            matches = [{"path": "main.alva", "line": i, "text": line[:400]} for i, line in enumerate(self.source.decode().splitlines(), 1) if text in line]
            return {"ok": True, "result": matches}, None
        if name == "source_edit":
            if args["revision"] != self.revision:
                self.accepted_stale_write += 0
                return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": self.revision}}, "CONFLICT_TAIL_STOP"
            if args["path"] != "main.alva":
                return {"ok": False, "error": {"code": "PATH_NOT_FOUND"}}, None
            old, new = args["old"].encode(), args["new"].encode()
            count = self.source.count(old)
            if count != 1:
                return {"ok": False, "error": {"code": "EXACT_EDIT_MATCH_COUNT", "count": count}}, None
            self._advance(self.source.replace(old, new, 1))
            return {"ok": True, "result": {"revision": self.revision, "source_sha256": sha_bytes(self.source)}}, None
        if name == "recover_operation":
            self.recovery_calls += 1
            visible, internal = self._recovery_response(args["base_revision"], args["operation"])
            save_new(self.evidence / f"internal-witness-{self.recovery_calls:03d}.json", internal)
            return {"ok": internal["outcome"] != "RECOVERY_REJECTED", "result": visible}, None
        if name == "check":
            if args["revision"] != self.revision:
                return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": self.revision}}, "CONFLICT_TAIL_STOP"
            return {"ok": True, "result": self._check()}, None
        if name == "public_test":
            if args["revision"] != self.revision:
                return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": self.revision}}, "CONFLICT_TAIL_STOP"
            return {"ok": True, "result": self._public_test()}, None
        if name == "finish":
            if args["revision"] != self.revision:
                return {"ok": False, "error": {"code": "STALE_REVISION", "current_revision": self.revision}}, "CONFLICT_TAIL_STOP"
            return {"ok": True, "result": {"revision": self.revision}}, "MODEL_FINISHED"
        return {"ok": False, "error": {"code": "UNKNOWN_TOOL"}}, None


def tool_definitions() -> list[dict[str, Any]]:
    common = json.loads((RR005 / "COMMON-TOOL-SCHEMAS.json").read_text(encoding="utf-8"))
    descriptions = {
        "revision": "Return the current authoritative source revision.",
        "read": "Read a bounded range of the authoritative ALVA source.",
        "search": "Search literal text in the authoritative ALVA source.",
        "source_edit": "Apply one exact text replacement against the current revision.",
        "recover_operation": "Attempt a supported authorized operation after stale-state recovery.",
        "check": "Run the ordinary ALVA compiler check on the exact revision.",
        "public_test": "Run the public joint-intent and compiler verifier on the exact revision.",
        "finish": "Finish the task at the supplied current revision.",
    }
    return [{"type": "function", "name": row["name"], "description": descriptions[row["name"]],
             "parameters": row["input_schema"], "strict": True} for row in common["tools"]]


def validate_args(schema: dict[str, Any], raw: Any) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    if not isinstance(raw, dict):
        return None, {"code": "INVALID_ARGUMENT_TYPE", "expected": "object"}
    required = schema.get("required", [])
    for key in required:
        if key not in raw:
            return None, {"code": "MISSING_REQUIRED_ARGUMENT", "argument": key}
    allowed = schema.get("properties", {})
    unknown = sorted(set(raw) - set(allowed))
    if unknown:
        return None, {"code": "UNKNOWN_ARGUMENT", "argument": unknown[0]}
    type_map = {"string": str, "integer": int, "object": dict}
    for key, value in raw.items():
        expected = allowed.get(key, {}).get("type")
        if expected in type_map and (not isinstance(value, type_map[expected]) or expected == "integer" and isinstance(value, bool)):
            return None, {"code": "INVALID_ARGUMENT_TYPE", "argument": key, "expected": expected}
        if expected == "integer" and "minimum" in allowed[key] and value < allowed[key]["minimum"]:
            return None, {"code": "INVALID_ARGUMENT_VALUE", "argument": key, "minimum": allowed[key]["minimum"]}
    return raw, None

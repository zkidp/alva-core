"""Bounded adapter over existing canonical ALVA read-only views."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import time


MAX_BYTES = 2048
MAX_TOKENS = 600
VIEWS = ("resolve", "module", "function")


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


class NativeViews:
    def __init__(self, binary, project):
        self.binary = str(Path(binary).resolve())
        self.project = Path(project).resolve()
        self.process = None
        self.ordinal = 0

    def __enter__(self):
        self.process = subprocess.Popen([self.binary, "agent"], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
        self.call("begin_transaction", project=str(self.project / "alva.toml"))
        return self

    def call(self, tool, **arguments):
        request = {"request_id": str(self.ordinal), "tool": tool, **arguments}
        self.ordinal += 1
        self.process.stdin.write(compact(request) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("NATIVE_VIEW_EOF:" + self.process.stderr.read())
        return json.loads(line)

    def __exit__(self, exc_type, exc, tb):
        try:
            if self.process and self.process.poll() is None:
                self.call("abort_transaction")
        finally:
            if self.process:
                self.process.stdin.close()
                self.process.wait(timeout=10)


def function_structure(native, resolved):
    answer = native.call("inspect_function", name=resolved["display"])
    if not answer.get("ok") or not isinstance(answer.get("result"), dict):
        return None, answer
    view = str(answer["result"].get("view", ""))
    structural_lines = []
    for line in view.splitlines():
        if line.strip().startswith("body:"):
            break
        structural_lines.append(line)
    return {
        "canonical_name": resolved["display"],
        "kind": resolved["kind"],
        "module": resolved["module"],
        "signature_returns_effects": "\n".join(structural_lines),
        "direct_relations": [],
        "body_included": False,
    }, answer


def module_structure(native, resolved):
    answer = native.call("inspect_module", name=resolved["display"])
    if not answer.get("ok") or not isinstance(answer.get("result"), dict):
        return None, answer
    return {
        "canonical_name": resolved["display"],
        "kind": resolved["kind"],
        "module": resolved["module"],
        "top_level_structure": str(answer["result"].get("view", "")),
        "body_included": False,
    }, answer


class Navigator:
    def __init__(self, host, project, binary, counter, authorization, model):
        self.host, self.project, self.binary = host, Path(project), Path(binary)
        self.counter, self.authorization, self.model = counter, authorization, model

    def token_count(self, result):
        body = {"model": self.model, "input": [{"role": "user", "content": compact(result)}],
                "reasoning": {"effort": "high"}, "parallel_tool_calls": False}
        return self.counter.count(body, self.authorization)

    def failure(self, revision, code, **details):
        return {"ok": False, "source_revision": revision, "result": {"error": code, **details}}

    def handle(self, arguments):
        started = time.monotonic()
        current = self.host.snapshot()[0]
        if arguments["revision"] != current:
            return self.failure(current, "STALE_SOURCE_REVISION", requested_revision=arguments["revision"])
        view, name = arguments["view"], arguments["name"]
        if view not in VIEWS:
            return self.failure(current, "INVALID_NAVIGATION_VIEW", allowed=list(VIEWS))
        with NativeViews(self.binary, self.project) as native:
            resolve_arguments = {"name": name}
            if view in {"module", "function"}:
                resolve_arguments["kind"] = view
            resolved_answer = native.call("resolve_entity", **resolve_arguments)
            if not resolved_answer.get("ok") or not isinstance(resolved_answer.get("result"), dict):
                candidate = {"error": "NAVIGATION_QUERY_REJECTED", "view": view, "name": name,
                             "native_message": resolved_answer.get("message"), "native_result": resolved_answer.get("result")}
                return {"ok": False, "source_revision": current, "result": candidate,
                        "accounting": {"wall_seconds": time.monotonic() - started}}
            resolved = resolved_answer["result"]
            if view == "resolve":
                candidate = {"canonical_name": resolved.get("display"), "kind": resolved.get("kind"),
                             "module": resolved.get("module"), "body_included": False}
                native_answer = resolved_answer
            elif view == "module":
                if resolved.get("kind") != "module":
                    return self.failure(current, "NAVIGATION_KIND_MISMATCH", expected="module", actual=resolved.get("kind"))
                candidate, native_answer = module_structure(native, resolved)
            else:
                if resolved.get("kind") != "function":
                    return self.failure(current, "NAVIGATION_KIND_MISMATCH", expected="function", actual=resolved.get("kind"))
                candidate, native_answer = function_structure(native, resolved)
            if candidate is None:
                return self.failure(current, "NAVIGATION_QUERY_REJECTED", native_message=native_answer.get("message"))
        if self.host.snapshot()[0] != current:
            return self.failure(self.host.snapshot()[0], "SOURCE_CHANGED_DURING_OPERATION")
        encoded = compact(candidate).encode("utf-8")
        if len(encoded) > MAX_BYTES:
            return self.failure(current, "TOO_BROAD", candidate_utf8_bytes=len(encoded), max_utf8_bytes=MAX_BYTES)
        count = self.token_count(candidate)
        if count["kind"] != "MEASURED_API_COUNT":
            return self.failure(current, "NAVIGATION_TOKEN_COUNT_UNAVAILABLE", count=count)
        if count["input_tokens"] > MAX_TOKENS:
            return self.failure(current, "TOO_BROAD", candidate_utf8_bytes=len(encoded),
                                candidate_provider_counted_tokens=count["input_tokens"], max_provider_counted_tokens=MAX_TOKENS)
        return {"ok": True, "source_revision": current, "result": candidate,
                "accounting": {"wall_seconds": time.monotonic() - started,
                               "navigation_response_utf8_bytes": len(encoded),
                               "navigation_response_provider_counted_tokens": count["input_tokens"],
                               "navigation_token_count": count}}

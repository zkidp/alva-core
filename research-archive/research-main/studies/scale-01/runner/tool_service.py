"""Three acquisition surfaces over the existing checked publication pipeline.

No provider access. Core imports must be configured by the trusted launcher.
Evaluator, policy and source paths are never accepted from model arguments.
"""
import copy
import json
import re
import threading
import time

from plain_reply import code_page, REPLY_BYTES
from text_sources import TextSources


class AdapterHold(RuntimeError):
    """Unexpected internal failure: stop this slot and the remaining wave."""


def obj(properties=None, required=()):
    return {"type": "object", "properties": properties or {}, "required": list(required),
            "additionalProperties": False}


STRING = {"type": "string"}
OFFSET = {"type": "integer", "minimum": 0}


def tool(name, description, schema):
    return {"type": "function", "function": {"name": name, "description": description,
                                               "parameters": schema}}


def schemas(arm):
    if arm not in ("T0", "T1", "N"):
        raise ValueError("Unknown arm")
    tools = [tool("revision", "Open the current project view; no task location is selected.", obj()),
             tool("check", "Run the ordinary compiler check on the current Native draft.", obj()),
             tool("test", "Run the same isolated checks and behavioral tests used by prepare.", obj()),
             tool("publish_change", "Publish an exact passing proposal; ends this slot.",
                  obj({"proposal_id": STRING}, ("proposal_id",))),
             tool("finish", "Stop without automatically publishing any draft.", obj()),
             tool("continue_result", "Read a byte page of a prior result, bound to this view.",
                  obj({"handle": STRING, "offset": OFFSET}, ("handle", "offset")))]
    if arm in ("T0", "T1"):
        tools += [tool("list_files", "List all public project sources.", obj()),
                  tool("read", "Read exact source lines; original source is not staged AIR.", obj(
                      {"path": STRING, "start": {"type": "integer", "minimum": 1},
                       "count": {"type": "integer", "minimum": 1, "maximum": 120}},
                      ("path", "start", "count"))),
                  tool("search", "Bounded regex search across all public source paths.",
                       obj({"pattern": {"type": "string", "minLength": 1, "maxLength": 256}}, ("pattern",))),
                  tool("prepare_change", "Apply exact replacements to the source base as one candidate; check, test and scope-verify without publication.", obj(
                      {"view_id": STRING, "replacements": {"type": "array", "minItems": 1, "maxItems": 64,
                       "items": obj({"path": STRING, "old": {"type": "string", "minLength": 1}, "new": STRING},
                                    ("path", "old", "new"))}}, ("view_id", "replacements")))]
    else:
        tools += [tool("read_target", "Read any project function in the shared multiline syntax.",
                       obj({"function": STRING}, ("function",))),
                  tool("read_type", "Read a project type declaration.", obj({"name": STRING}, ("name",))),
                  tool("search_functions", "Find project functions or callers/type users; bounded and task independent.", obj(
                      {"query": {"type": "string", "minLength": 1, "maxLength": 256},
                       "impact": {"type": "string", "enum": ["function", "type"]}, "offset": OFFSET}, ("query",))),
                  tool("prepare_change", "Prepare one atomic declaration batch through the same checks, tests and Guard.", obj(
                      {"view_id": STRING, "edits": {"type": "array", "minItems": 1, "maxItems": 64,
                       "items": obj({"kind": {"type": "string", "enum": ["body", "function", "type", "add_function", "add_type", "delete_function", "delete_type", "exports", "module"]},
                                     "target": STRING, "source": STRING}, ("kind", "target", "source"))}},
                      ("view_id", "edits")))]
    if arm == "T1":
        tools += [tool("definition", "Compiler-indexed definition locations.", obj({"symbol": STRING}, ("symbol",))),
                  tool("references", "Compiler-indexed reference locations.", obj(
                      {"symbol": STRING, "kind": {"type": "string", "enum": ["function", "type"]}}, ("symbol", "kind"))),
                  tool("outline", "Module declaration outline, without bodies.", obj({"module": STRING}, ("module",)))]
    return tools


def validate(value, schema, path="arguments"):
    """The closed subset of JSON Schema used by the actual advertised tools."""
    kind = schema.get("type")
    types = {"object": dict, "array": list, "string": str, "integer": int}
    if kind in types and type(value) is not types[kind]:
        raise ValueError(f"INVALID_ARGUMENT_TYPE:{path}:{kind}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"INVALID_ARGUMENT_VALUE:{path}")
    if kind == "object":
        for name in schema["required"]:
            if name not in value:
                raise ValueError(f"MISSING_REQUIRED_ARGUMENT:{path}.{name}")
        for name in value:
            if name not in schema["properties"]:
                raise ValueError(f"UNKNOWN_ARGUMENT:{path}.{name}")
            validate(value[name], schema["properties"][name], path + "." + name)
    if kind == "array":
        if not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", 10**9):
            raise ValueError(f"INVALID_ARGUMENT_RANGE:{path}")
        for index, item in enumerate(value):
            validate(item, schema["items"], f"{path}[{index}]")
    if kind == "integer" and value < schema.get("minimum", 0):
        raise ValueError(f"INVALID_ARGUMENT_RANGE:{path}")
    if kind == "integer" and value > schema.get("maximum", 10**12):
        raise ValueError(f"INVALID_ARGUMENT_RANGE:{path}")
    if kind == "string" and not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 1024**2):
        raise ValueError(f"INVALID_ARGUMENT_RANGE:{path}")


class ToolService:
    def __init__(self, arm, host, compiler, files, *, search_seconds=5):
        from integrations.codex.maintenance_host import ToolFailure
        from shared_pipeline import SharedTextPipeline
        self._tool_failure_type = ToolFailure
        self.arm, self.host, self.compiler = arm, host, compiler
        self.tools = schemas(arm)
        self._schemas = {t["function"]["name"]: t["function"]["parameters"] for t in self.tools}
        self._reader = self._read_tx = self._baseline_revision = None
        self.text = TextSources(files)
        self.pipeline = SharedTextPipeline(host, compiler)
        self.search_seconds = search_seconds
        self.navigation = None
        self.finished = False
        self.hold = None
        self.last_conflict = False
        self.calls = []
        self._pages = {}
        self._sequence = 0
        self._lock = threading.RLock()
        self.initial_files = dict(files)

    def _view(self):
        if self.host.view and self.host.clock() > self.host.view['expires']:
            self.host._reset()
            self._pages.clear()
        if not self.host.view:
            # Generic project bootstrap, never chosen from a task/card/evaluator.
            _, modules = self.compiler.describe({p: t.encode() for p, t in self.text.files.items()})
            first = next((m + "." + n for m in sorted(modules)
                          for n in sorted(modules[m]["functions"])), None)
            if first is None:
                raise AdapterHold("PROJECT_HAS_NO_FUNCTION")
            ready = self.host.invoke("read_target", {"function": first})
            if ready.get("status") != "READY":
                raise AdapterHold("PROJECT_VIEW_UNAVAILABLE")
        revision = self.host.view["base_revision"]
        if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{64}", revision):
            raise AdapterHold("EXPLORATION_BASE_REVISION_INVALID")
        if self._baseline_revision is None:
            self._baseline_revision = revision
        elif revision != self._baseline_revision:
            raise AdapterHold("EXPLORATION_BASE_MISMATCH")
        return self.host.view

    def _reader_call(self, operation, **arguments):
        reply = self._reader.request("tools/call", {"name": operation, "arguments": arguments})
        if reply.get("isError"):
            raise self._tool_failure_type(reply)
        return reply["structuredContent"]

    def _explore_native(self, operation, **arguments):
        if self._reader is None:
            self._reader = self.host._new_native()
            try:
                begun = self._reader_call("begin_transaction", project=self.host.project)
                self._read_tx = begun["transaction_id"]
                if begun["project_revision"] != self._baseline_revision:
                    raise AdapterHold("EXPLORATION_BASE_MISMATCH")
            except Exception:
                self._close_reader()
                raise
        return self._reader_call(operation, transaction_id=self._read_tx, **arguments)

    def _close_reader(self):
        if self._reader is not None:
            try:
                if self._read_tx is not None:
                    self._reader_call("abort_transaction", transaction_id=self._read_tx)
            finally:
                self._reader.close()
                self._reader = self._read_tx = None

    def _page(self, label, content):
        self._sequence += 1
        handle = f"r{self._sequence}"
        view = self._view()["id"]
        self._pages[handle] = (view, label, content)
        page = code_page(f"{handle} {label}", content)
        return page.text

    def _perform(self, name, args):
        if name == "finish":
            self.finished = True
            return {"status": "FINISHED_WITHOUT_PUBLICATION"}
        view = self._view()
        if name == "revision":
            return {"status": "READY", "view_id": view["id"], "revision": view["base_revision"]}
        if name == "continue_result":
            prior_view, label, content = self._pages[args["handle"]]
            if prior_view != view["id"]:
                return {"status": "REJECTED", "reason": "STALE_RESULT_READ_AGAIN"}
            return code_page(f'{args["handle"]} {label}', content, args["offset"]).text
        if name == "list_files":
            return self._page("project-files", "\n".join(self.text.files))
        if name == "read":
            page = self.text.read_lines(**args)
            # Store the complete requested range for lossless continuation.
            lines = self.text.files[args["path"]].splitlines(keepends=True)
            content = "".join(lines[args["start"] - 1:args["start"] - 1 + args["count"]])
            return self._page(f'{args["path"]}:{args["start"]}', content)
        if name == "search":
            page = self.text.search(args["pattern"], wall_seconds=self.search_seconds)
            # Search already has bounded process lifetime and UTF-8 pagination.
            self._sequence += 1
            handle = f"r{self._sequence}"
            self._pages[handle] = (view["id"], "regex", ("regex", args["pattern"]))
            return page.text.replace("code project-search", f"code {handle} project-search", 1)
        if name in ("definition", "references", "outline"):
            if self.navigation is None:
                from navigation import Navigation
                self.navigation = Navigation({p: t.encode() for p, t in self.text.files.items()}, self.compiler.binary)
            page = getattr(self.navigation, {"definition": "definitions", "references": "references", "outline": "outline"}[name])(**args)
            # These indexed results can also be paged by the native navigation API.
            self._sequence += 1
            handle = f"r{self._sequence}"
            self._pages[handle] = (view["id"], name, (name, copy.deepcopy(args)))
            return page.text.replace("code ", f"code {handle} ", 1)
        if name == "read_target":
            projection = {"projection": self.host.projection} if self.host.projection != "sexpr" else {}
            result = self._explore_native("read_function", **args, **projection)
            code = result["declaration"] + " " + result["body"]
            return self._page(f'{args["function"]} view={view["id"]}', code)
        if name in ("search_functions", "read_type"):
            if name == "search_functions" and (len(args["query"].encode()) > 256 or args.get("offset", 0) > 1_000_000):
                return {"status": "REJECTED", "reason": "INVALID_SEARCH_ARGUMENTS"}
            if name == "read_type" and len(args["name"]) > 256:
                return {"status": "REJECTED", "reason": "INVALID_TYPE_ARGUMENTS"}
            result = self._explore_native(name, **args)
            content = result.get("code", result.get("declaration"))
            if content is None:
                content = json.dumps(result, ensure_ascii=False)
            return self._page(name, content)
        if name == "prepare_change":
            self._pages.clear()
            if self.arm in ("T0", "T1"):
                return self.pipeline.prepare(args["replacements"], args["view_id"])
            return self.host.invoke(name, args)
        if name == "publish_change":
            result = self.host.invoke(name, args)
            if result.get("status") in ("PUBLISHED", "PUBLISHED_UNVERIFIED"):
                self.finished = True
            return result
        if name == "check":
            self.host._call("check_transaction")
            return {"status": "PASS", "check": "compiler"}
        if name == "test":
            return self.host._evaluate_candidate()
        raise AdapterHold("UNIMPLEMENTED_ADVERTISED_TOOL")

    def call(self, name, arguments):
        with self._lock:
            self.last_conflict = False
            if self.finished or self.hold:
                raise AdapterHold("SERVICE_ALREADY_TERMINAL")
            started = time.monotonic()
            try:
                if name not in self._schemas:
                    raise ValueError("TOOL_NOT_EXPOSED")
                validate(arguments, self._schemas[name])
                if name != 'finish' and self.host._load_sources() != self.initial_files:
                    raise ValueError('SOURCE_CHANGED_FROZEN_INPUT_NO_CONTINUATION')
                if name == "read" and arguments["path"] not in self.text.files:
                    raise ValueError("NOT_A_PUBLIC_SOURCE_PATH")
                if name == "continue_result":
                    view = self._view()
                    if arguments["handle"] not in self._pages:
                        raise ValueError("UNKNOWN_RESULT_HANDLE")
                    prior_view, label, content = self._pages[arguments["handle"]]
                    if prior_view != view["id"]:
                        raise ValueError("STALE_RESULT_READ_AGAIN")
                    if isinstance(content, tuple):
                        action, payload = content
                        if action == "regex":
                            page = self.text.search(payload, arguments["offset"], wall_seconds=self.search_seconds)
                        else:
                            methods = {"definition": "definitions", "references": "references", "outline": "outline"}
                            page = getattr(self.navigation, methods[action])(**payload, offset=arguments["offset"])
                        result = page.text.replace("code ", f'code {arguments["handle"]} ', 1)
                    else:
                        result = code_page(f'{arguments["handle"]} {label}', content, arguments["offset"]).text
                else:
                    result = self._perform(name, arguments)
            except (ValueError, re.error, TimeoutError) as exc:
                result = {"status": "REJECTED", "reason": f"{type(exc).__name__}:{exc}"}
            except self._tool_failure_type as exc:
                result = {"status": "REJECTED", "reason": str(exc)}
            except Exception as exc:
                self.hold = type(exc).__name__
                raise AdapterHold("HOST_ADAPTER_EXCEPTION:" + self.hold) from exc
            if isinstance(result, dict) and result.get("status") in ("BLOCKED", "UNVERIFIED_TEST_RECEIPT", "DRAFT_CHANGED_DURING_EVALUATION"):
                self.hold = result["status"]
                raise AdapterHold(self.hold)
            if isinstance(result, dict) and result.get("status") == "PUBLISHED_UNVERIFIED":
                self.hold = result["status"]
                raise AdapterHold(self.hold)
            if not isinstance(result, str):
                reason = str(result.get("reason", ""))
                if reason in ("Edit outside authorized source", "INVALID_OR_OUT_OF_SCOPE_DECLARATION_BATCH"):
                    result = {"status": "REJECTED", "reason": "WRITE_SCOPE_OR_INVALID_EDIT"}
                self.last_conflict = any(reason.startswith(tag) or tag in reason for tag in
                                         ("SOURCE_CHANGED", "BASE_CHANGED", "VIEW_EXPIRED", "UNKNOWN_VIEW", "STALE", "CONFLICT"))
                # Decision receipts are short text too; never expose trusted evaluator details.
                result = json.dumps({k: v for k, v in result.items() if k not in ("test_receipt",)}, ensure_ascii=False)
                if len(result.encode()) > REPLY_BYTES:
                    result = self._page("decision", result)
            if len(result.encode()) > REPLY_BYTES:
                raise AdapterHold("REPLY_BOUND_EXCEEDED")
            self.calls.append({"name": name, "arguments": copy.deepcopy(arguments), "reply_bytes": len(result.encode()),
                               "seconds": time.monotonic() - started})
            return result

    def close(self):
        try:
            self._close_reader()
        finally:
            self.host.close()

"""Three-arm dispatcher over the same trusted Host. Never calls a model."""
import hashlib
import json
import time
from pathlib import Path

from integrations.codex.maintenance_host import ToolFailure, snapshot_digest
from navigation import Navigation
from plain_reply import Page, code_page, source_fragment
from shared_pipeline import SharedTextPipeline
from text_sources import TextSources
from tool_schema import schemas, validate


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


class InfrastructureFault(RuntimeError):
    pass


class LocalWorkerTimeout(Exception):
    pass


class ToolService:
    def __init__(self, arm, host, compiler, tokenize, *, clock=time.monotonic, regex_seconds=120, language=None):
        self.arm, self.host, self.compiler = arm, host, compiler
        self.tokenize, self.clock, self.regex_seconds = tokenize, clock, regex_seconds
        self.tools = schemas(arm)
        self.records, self.replies = [], {}
        self.navigation = None
        self.navigation_digest = None
        self.text = SharedTextPipeline(host, compiler)
        self.blocked = False
        self.handles = {"v": {}, "p": {}, "r": {}}
        self.trusted_results = []
        self.trusted_events = []
        self.reply_source_ranges = {}
        self.read_native = self.read_tx = self.read_view = self.read_files = None
        self.published = False
        self.language = language if language is not None else (Path(__file__).resolve().parents[2] / "syntax-01" / "GRAMMAR.md").read_bytes().decode("utf-8").replace("\r\n", "\n")

    def _handle(self, kind, actual):
        table = self.handles[kind]
        if actual not in table.values():
            table[kind + str(len(table) + 1)] = actual
        return next(key for key, value in table.items() if value == actual)

    def _feedback(self, result):
        status = result.get("status")
        if status == "READY":
            return {"status": status, "view_id": self._handle("v", result["view_id"]),
                    "read_scope": "whole_project",
                    "write_modules": sorted(self.host.policy["component_modules"])}
        if status == "PREPARED":
            return {"status": status, "proposal_id": self._handle("p", result["proposal_id"]),
                    "checks": result["checks"], "scope": result["scope"], "can_publish": True}
        if status == "PUBLISHED":
            return {"status": status, "revision": self._handle("r", result["commit"]["revision"]),
                    "fresh_authority_matches": result["fresh_authority_matches"]}
        return result

    def _open(self):
        # Selection is internal plumbing, never a model-visible location hint.
        # All arms pay this work during their first open_project call.
        files = self.host._load_sources()
        _, modules = self.compiler.describe(files)
        target = next(module + "." + function for module in sorted(modules)
                      for function in sorted(modules[module]["functions"]))
        self.host._reset()
        result = self.host.invoke("read_target", {"function": target})
        if result.get("status") != "READY":
            return result
        self._close_reader()
        self.read_native = self.host._new_native()
        begun = self._reader_call("begin_transaction", project=self.host.project)
        self.read_tx = begun["transaction_id"]
        if begun.get("project_revision") != self.host.view.get("base_revision"):
            raise InfrastructureFault("EXPLORATION_BASE_MISMATCH")
        self.read_view = dict(self.host.view)
        self.read_files = dict(files)
        self.seed_target = target
        return {"status": "READY", "view_id": result["view_id"]}

    def _reader_call(self, operation, **arguments):
        if operation != "begin_transaction":
            arguments["transaction_id"] = self.read_tx
        response = self.read_native.request("tools/call", {"name": operation, "arguments": arguments})
        if response.get("isError"):
            raise ToolFailure(response)
        return response["structuredContent"]

    def _close_reader(self):
        if self.read_native is not None:
            try:
                if self.read_tx is not None:
                    self._reader_call("abort_transaction")
            finally:
                self.read_native.close()
                self.read_native = self.read_tx = self.read_view = self.read_files = None

    def _read_ready(self):
        if not self.read_view:
            return {"status": "REJECTED", "reason": "OPEN_PROJECT_REQUIRED"}
        if self.host.clock() > self.read_view["expires"]:
            return {"status": "REJECTED", "reason": "VIEW_EXPIRED_READ_TARGET"}
        if snapshot_digest(self.host._load_sources()) != self.read_view["source_digest"]:
            return {"status": "REJECTED", "reason": "SOURCE_CHANGED_READ_TARGET"}
        return None

    def _restore_writer(self, view_id):
        """Failed evaluation can discard writer state without discarding reads."""
        if self.host.view or not self.read_view or self.read_view["id"] != view_id:
            return None
        rejected = self._read_ready()
        if rejected:
            return rejected
        opened = self.host.invoke("read_target", {"function": self.seed_target})
        if opened.get("status") != "READY":
            return opened
        if any(self.host.view.get(key) != self.read_view.get(key)
               for key in ("source_digest", "base_revision")):
            self.host._reset()
            return {"status": "REJECTED", "reason": "BASE_CHANGED_READ_TARGET"}
        self.host.view["id"] = self.read_view["id"]
        self.host.view["expires"] = self.read_view["expires"]
        return None

    def _native(self, operation, **arguments):
        rejected = self._read_ready()
        return rejected if rejected else self._reader_call(operation, **arguments)

    def _dispatch(self, name, args):
        if name == "open_project":
            return self._open()
        if name == "read_language":
            return code_page("language-reference", self.language, args.get("offset", 0)), False
        if name == "continue_reply":
            original_name, original_args, text = self.replies[args["reply_id"]]
            if text is not None:
                page = code_page("result", text, args["offset"])
                ranges = self.reply_source_ranges.get(args["reply_id"])
                if ranges is not None:
                    page = Page(page.text, page.next_offset, page.code,
                                source_fragment(text, ranges, args["offset"], len(page.code.encode())))
                return page, False
            return self._dispatch(original_name, dict(original_args, offset=args["offset"]))
        if name == "publish_change":
            result = self.host.invoke(name, args)
            if result.get("status") == "PUBLISHED":
                self.published = True
            return result
        if name == "prepare_change":
            # Common preflight makes stale source/TTL feedback identical.
            restored = self._restore_writer(args["view_id"])
            if restored:
                return restored
            view = self.host.view
            self.host.proposal = None
            if not view or view["id"] != args["view_id"]:
                return {"status": "REJECTED", "reason": "UNKNOWN_VIEW_READ_TARGET"}
            if self.host.clock() > view["expires"]:
                self.host._reset()
                return {"status": "REJECTED", "reason": "VIEW_EXPIRED_READ_TARGET"}
            if snapshot_digest(self.host._load_sources()) != view["source_digest"]:
                self.host._reset()
                return {"status": "REJECTED", "reason": "SOURCE_CHANGED_READ_TARGET"}
            try:
                result = (self.host.invoke(name, args) if self.arm == "N" else
                          self.text.prepare(args["replacements"], args["view_id"]))
            except ToolFailure as error:
                result = {"status": "REJECTED", "reason": str(error)[:2400]}
            self.trusted_results.append(result)
            if result.get("status") not in ("PREPARED", "BLOCKED", "UNVERIFIED_TEST_RECEIPT", "DRAFT_CHANGED_DURING_EVALUATION"):
                # Both frontends expose exactly one common diagnostic envelope.
                # Compiler/native parser implementation strings remain private.
                return {"status": "REJECTED", "reason": "CANDIDATE_REJECTED", "can_publish": False,
                        "checks": result.get("checks", {"check": "NOT_RUN", "build": "NOT_RUN", "test": "NOT_RUN"})}
            return result
        if name == "read_target":
            result = self._native("read_function", function=args["function"], projection=self.host.projection)
            if "declaration" not in result:
                return result
            # Canonical source files terminate each declaration with LF. Keep
            # that same boundary byte in the entity projection.
            code = result["declaration"] + " " + result["body"] + "\n"
            return code_page(f'{self._handle("v", self.read_view["id"])} {args["function"]}', code, args.get("offset", 0)), True
        if name == "read_type":
            result = self._native(name, name=args["name"])
            if "declaration" not in result:
                return result
            return code_page(args["name"], result["declaration"], args.get("offset", 0)), True
        if name == "search_functions":
            mode = args["mode"]
            native_args = {"query": args["query"], "offset": args.get("offset", 0)}
            if mode in ("callers", "type_users"):
                native_args["impact"] = "function" if mode == "callers" else "type"
            result = self._native(name, **native_args)
            # Preserve all bounded native rows, with a distinct native offset.
            result = dict(result)
            if "next_offset" in result:
                result["native_next"] = result.pop("next_offset")
            return result
        rejected = self._read_ready()
        if rejected:
            return rejected
        files = self.read_files
        sources = TextSources(files)
        if name in ("list_files", "read_lines"):
            return getattr(sources, name)(**args), name == "read_lines"
        if name == "search_text":
            try:
                return sources.search(args["pattern"], args.get("offset", 0), wall_seconds=self.regex_seconds), False
            except TimeoutError:
                raise LocalWorkerTimeout() from None
        digest = snapshot_digest(files)
        if self.navigation_digest != digest:
            self.navigation = Navigation(files, self.compiler.binary)
            self.navigation_digest = digest
        return getattr(self.navigation, name)(**args), False

    def call(self, name, arguments):
        if self.blocked:
            raise InfrastructureFault("SERVICE_STOPPED_AFTER_INFRASTRUCTURE_FAULT")
        started = self.clock()
        before_eval = self.host.work.get("evaluation_seconds", 0)
        record = {"name": name, "request_sha256": hashlib.sha256(canonical({"name": name, "arguments": arguments})).hexdigest()}
        try:
            definitions = {row["function"]["name"]: row["function"]["parameters"] for row in self.tools}
            if name not in definitions:
                raise ValueError("TOOL_NOT_EXPOSED")
            validate(arguments, definitions[name])
            if self.published:
                raise ValueError("SESSION_PUBLISHED")
            actual_args = dict(arguments)
            for key, kind in (("view_id", "v"), ("proposal_id", "p")):
                if key in actual_args:
                    actual_args[key] = self.handles[kind].get(actual_args[key], "INVALID_HANDLE")
            try:
                result = self._dispatch(name, actual_args)
            except ToolFailure as error:
                result = {"status": "REJECTED", "reason": str(error)[:2400]}
            if isinstance(result, tuple):
                page, is_code = result
                result_status = None
                full_text = None
                source_ranges = None
            else:
                self.trusted_events.append({"request_sha256": record["request_sha256"], "result": result})
                result_status = result.get("status")
                if result_status in ("BLOCKED", "PUBLISHED_UNVERIFIED", "UNVERIFIED_TEST_RECEIPT", "DRAFT_CHANGED_DURING_EVALUATION"):
                    raise InfrastructureFault(result_status)
                feedback = self._feedback(result)
                if name == "search_functions" and "matches" in result:
                    full_text = "native_next=" + str(result.get("native_next")) + "\n"
                    source_ranges = []
                    for row in result["matches"]:
                        full_text += row["function"] + " "
                        start = len(full_text.encode())
                        full_text += row["signature"]
                        source_ranges.append((start, len(full_text.encode())))
                        full_text += "\n"
                else:
                    full_text = "\n".join(f"{key}={json.dumps(value, ensure_ascii=False)}" for key, value in feedback.items())
                    source_ranges = None
                page, is_code = code_page("result", full_text), False
                if source_ranges is not None:
                    page = Page(page.text, page.next_offset, page.code,
                                source_fragment(full_text, source_ranges, 0, len(page.code.encode())))
            # Stable id identifies the complete response, including paginated data.
            # Existing Page methods page their own data; retain the entire source
            # by requesting subsequent pages through the original tool arguments.
            reply_id = "q" + str(len(self.records) + 1)
            if name == "continue_reply":
                self.replies[reply_id] = self.replies[arguments["reply_id"]]
                self.reply_source_ranges[reply_id] = self.reply_source_ranges.get(arguments["reply_id"])
            else:
                self.replies[reply_id] = (name, actual_args, full_text)
                self.reply_source_ranges[reply_id] = source_ranges
            # Prefix reserve keeps every wire response within the shared bound.
            header, body = page.text.split("\n", 1)
            content = header + " reply=" + reply_id + "\n" + body
            if len(content.encode()) > 12000:
                raise InfrastructureFault("REPLY_BOUND_EXCEEDED")
            record.update({"status": result_status, "reply_id": reply_id,
                           "reply_bytes": len(content.encode()), "reply_tokens": len(self.tokenize(content)),
                           "code_tokens": len(self.tokenize(page.source_code if page.source_code is not None else page.code)) if is_code or page.source_code is not None else 0,
                           "reply_sha256": hashlib.sha256(content.encode()).hexdigest()})
            return {"content": content, "status": result_status, "reply_id": reply_id,
                    "result": result if isinstance(result, dict) else None,
                    "feedback": self._feedback(result) if isinstance(result, dict) else None}
        except LocalWorkerTimeout:
            content = code_page("result", "status=TIMEOUT\nreason=LOCAL_WORKER_TERMINATED").text
            record.update({"status": "TIMEOUT", "reply_bytes": len(content.encode()),
                           "reply_tokens": len(self.tokenize(content)), "code_tokens": 0})
            return {"content": content, "status": "TIMEOUT"}
        except (ValueError, KeyError, TypeError) as error:
            content = code_page("result", "status=REJECTED\nreason=" + str(error)[:2400]).text
            record.update({"status": "REJECTED", "reply_bytes": len(content.encode()),
                           "reply_tokens": len(self.tokenize(content)), "code_tokens": 0})
            return {"content": content, "status": "REJECTED"}
        except Exception as error:
            self.blocked = True
            record.update({"status": "UNKNOWN", "fault": type(error).__name__})
            raise InfrastructureFault(type(error).__name__) from error
        finally:
            record["seconds"] = self.clock() - started
            record["evaluation_seconds"] = self.host.work.get("evaluation_seconds", 0) - before_eval
            self.records.append(record)

    def receipt(self):
        return {"arm": self.arm, "tools": self.records,
                "snapshot_sha256": snapshot_digest(self.host._load_sources()),
                "exploration_snapshot_sha256": snapshot_digest(self.read_files) if self.read_files else None,
                "host_work": dict(self.host.work),
                "trusted_results": self.trusted_results,
                "trusted_events": self.trusted_events,
                "verification_receipt": getattr(getattr(self.host, "evaluator", None), "last_receipt", None),
                "binary_sha256": hashlib.sha256(self.compiler.binary.read_bytes()).hexdigest()}

    def close(self):
        try:
            self._close_reader()
        finally:
            self.host.close()

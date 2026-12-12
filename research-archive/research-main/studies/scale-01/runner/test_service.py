import hashlib
from pathlib import Path
import tempfile
import types
import unittest

from integrations.codex.maintenance_host import snapshot_digest
from local_scheduler import ConfirmedTimeout, Limits, QuotaFault, Scheduler, UnconfirmedTimeout
from tool_schema import schemas, validate
from local_tool_service import InfrastructureFault, ToolService


class FakeHost:
    def __init__(self):
        self.files = {"alva.toml": b"manifest", "core.alva": b"original"}
        self.clock = lambda: 1
        self.view = {"id": "unpredictable", "expires": 10, "source_digest": snapshot_digest(self.files)}
        self.work = {"evaluation_seconds": 0}
        self.proposal = None
        self.closed = False
        self.blocked = False
        self.policy = {"component_modules": ["core"]}
        self.project = "fake-project"
        self.projection = "compact_multiline"
        self.draft = "baseline"

    def _new_native(self):
        return FakeReader()

    def _load_sources(self):
        return self.files

    def _reset(self):
        self.view = None

    def close(self):
        self.closed = True

    def invoke(self, name, args):
        if name == "read_target":
            self.view = {"id": "unpredictable", "expires": 10, "source_digest": snapshot_digest(self.files)}
            return {"status": "READY", "view_id": "unpredictable", "code": 'fn x() -> string { "line\\nquoted" }'}
        if name == "prepare_change":
            return {"status": "REJECTED", "reason": "native parser internal diagnostic"}
        if name == "publish_change":
            return {"status": "BLOCKED", "reason": "injected"}


class FakeReader:
    def request(self, method, params):
        name = params["name"]
        if name == "begin_transaction":
            value = {"transaction_id": "reader"}
        elif name == "read_function":
            value = {"declaration": "fn x() -> string", "body": '{ "baseline" }'}
        elif name == "read_type":
            value = {"declaration": "type X = string;"}
        elif name == "search_functions":
            value = {"matches": [{"function": "core.x", "signature": "fn x() -> string"}], "next_offset": None}
        else:
            value = {}
        return {"structuredContent": value}

    def close(self):
        pass


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.binary = Path(self.tmp.name) / "compiler"
        self.binary.write_bytes(b"test compiler identity")
        self.compiler = types.SimpleNamespace(binary=self.binary, describe=lambda files: ("revision", {"core": {"functions": {"x": ""}}}))

    def tearDown(self):
        self.tmp.cleanup()

    def service(self, arm):
        return ToolService(arm, FakeHost(), self.compiler, lambda text: list(text), language='a"\n' + "文" * 20000)

    def test_schema_arm_boundaries_and_closed_arguments(self):
        names = lambda arm: {row["function"]["name"] for row in schemas(arm)}
        self.assertLess(names("T0"), names("T1"))
        self.assertNotIn("read_target", names("T1"))
        self.assertNotIn("search_text", names("N"))
        for value in ({"offset": True}, {"offset": -1}, {"unknown": 2}):
            schema = next(row["function"]["parameters"] for row in schemas("T0") if row["function"]["name"] == "list_files")
            with self.assertRaises(ValueError):
                validate(value, schema)

    def test_reference_pagination_is_identical_and_complete(self):
        replies = []
        for arm in ("T0", "T1", "N"):
            service = self.service(arm)
            result = service.call("read_language", {})
            chunks = []
            messages = []
            while True:
                self.assertLessEqual(len(result["content"].encode()), 12000)
                header, body = result["content"].split("\n", 1)
                chunks.append(body)
                messages.append(result["content"])
                if " next=" not in header:
                    break
                offset = int(header.split(" next=")[1].split()[0])
                self.assertIn("reply=" + result["reply_id"], header)
                result = service.call("continue_reply", {"reply_id": result["reply_id"], "offset": offset})
            self.assertEqual("".join(chunks), service.language)
            replies.append(messages)
        self.assertEqual(replies[0], replies[1])
        self.assertEqual(replies[1], replies[2])

    def test_stale_expired_and_invalid_handles_do_not_modify_sources(self):
        for arm in ("T0", "T1", "N"):
            for fault, reason in (("expired", "VIEW_EXPIRED_READ_TARGET"), ("stale", "SOURCE_CHANGED_READ_TARGET")):
                service = self.service(arm)
                service._handle("v", "unpredictable")
                if fault == "expired":
                    service.host.clock = lambda: 11
                else:
                    service.host.files["core.alva"] = b"concurrent edit"
                before = dict(service.host.files)
                args = {"view_id": "v1", **({"edits": [{"kind": "body", "target": "core.x", "source": "x"}]} if arm == "N" else {"replacements": [{"path": "core.alva", "old": "original", "new": "new"}]})}
                result = service.call("prepare_change", args)
                self.assertEqual(result["result"]["reason"], reason)
                self.assertEqual(service.host.files, before)

    def test_preparation_feedback_is_identical_and_retains_private_diagnostics(self):
        results = []
        for arm in ("T0", "T1", "N"):
            service = self.service(arm)
            service._handle("v", "unpredictable")
            service.text.prepare = lambda *args: {"status": "REJECTED", "reason": "text parser diagnostic"}
            args = {"view_id": "v1", **({"edits": [{"kind": "body", "target": "core.x", "source": "invalid"}]} if arm == "N" else {"replacements": [{"path": "core.alva", "old": "original", "new": "invalid"}]})}
            results.append(service.call("prepare_change", args)["content"])
            self.assertIn("parser", service.trusted_results[-1]["reason"])
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[1], results[2])

    def test_open_hides_internal_target_and_uses_short_handle(self):
        service = self.service("T0")
        result = service.call("open_project", {})
        self.assertEqual(result["feedback"]["view_id"], "v1")
        self.assertNotIn("core.x", result["content"])
        self.assertNotIn("unpredictable", result["content"])

    def test_blocked_host_is_fatal_and_cannot_continue(self):
        service = self.service("N")
        service._handle("p", "private_proposal")
        with self.assertRaises(InfrastructureFault):
            service.call("publish_change", {"proposal_id": "p1"})
        with self.assertRaises(InfrastructureFault):
            service.call("open_project", {})

    def test_search_accounts_only_returned_source_and_keeps_signatures_plain(self):
        text = self.service("T0")
        text.call("open_project", {})
        result = text.call("search_text", {"pattern": "original"})
        self.assertIn("core.alva:1: original", result["content"])
        self.assertEqual(text.records[-1]["code_tokens"], len("original"))
        native = self.service("N")
        signature = 'fn quoted(x: string) -> string'
        native._native = lambda *args, **kwargs: {"matches": [{"function": "core.quoted", "signature": signature}], "next_offset": None}
        result = native.call("search_functions", {"query": "quoted", "mode": "name"})
        self.assertIn(signature, result["content"])
        self.assertEqual(native.records[-1]["code_tokens"], len(signature))

    def test_exploration_is_pinned_after_prepare_and_validation_reset(self):
        for arm in ("T0", "T1", "N"):
            service = self.service(arm)
            view = service.call("open_project", {})["feedback"]["view_id"]
            read_name, read_args = (("read_target", {"function": "core.x"}) if arm == "N" else
                                    ("read_lines", {"path": "core.alva", "start": 1, "count": 1}))
            first = service.call(read_name, read_args)["content"].split("\n", 1)[1]
            original_invoke = service.host.invoke
            def invoke(name, args):
                if name == "prepare_change":
                    service.host.draft = "unpublished candidate"
                    return {"status": "PREPARED", "proposal_id": "private", "checks": {"check": "PASS", "build": "PASS", "test": "PASS"}, "scope": "SCOPE_ALLOWED"}
                return original_invoke(name, args)
            service.host.invoke = invoke
            service.text.prepare = lambda edits, view_id: invoke("prepare_change", {})
            args = {"view_id": view, **({"edits": [{"kind": "body", "target": "core.x", "source": "candidate"}]} if arm == "N" else {"replacements": [{"path": "core.alva", "old": "original", "new": "candidate"}]})}
            self.assertEqual(service.call("prepare_change", args)["status"], "PREPARED")
            after = service.call(read_name, read_args)["content"].split("\n", 1)[1]
            self.assertEqual(first, after)
            # Simulate the actual Host's reset after failed isolated evaluation.
            service.host._reset()
            after_reset = service.call(read_name, read_args)["content"].split("\n", 1)[1]
            self.assertEqual(first, after_reset)
            self.assertEqual(service.call("prepare_change", args)["status"], "PREPARED")
            self.assertEqual(service.host.view["expires"], service.read_view["expires"])
            service.close()

    def test_all_reads_reject_source_change_and_expiry_and_publication_is_terminal(self):
        for arm in ("T0", "T1", "N"):
            service = self.service(arm)
            service.call("open_project", {})
            name, args = (("read_target", {"function": "core.x"}) if arm == "N" else ("list_files", {}))
            service.host.files["core.alva"] = b"concurrent"
            self.assertEqual(service.call(name, args)["result"]["reason"], "SOURCE_CHANGED_READ_TARGET")
            service.host.clock = lambda: 11
            self.assertEqual(service.call(name, args)["result"]["reason"], "VIEW_EXPIRED_READ_TARGET")
            service.published = True
            self.assertIn("SESSION_PUBLISHED", service.call("open_project", {})["content"])
            service.close()


class ControllerService:
    tools = []
    records = []
    tokenize = staticmethod(lambda text: list(text))

    def __init__(self):
        self.closed = False

    def receipt(self):
        return {"tools": [], "snapshot_sha256": hashlib.sha256(b"snapshot").hexdigest()}

    def close(self):
        self.closed = True


class SchedulerTests(unittest.TestCase):
    def run_controller(self, transport):
        self.services = []
        def factory(entry):
            service = ControllerService()
            self.services.append(service)
            return service
        scheduler = Scheduler()
        results = scheduler.run([{"arm": "T0", "task": "public"}] * 3, factory, transport,
                                {"T0": "system"}, {"public": "task"}, Limits(150, 2000000, 2), {"model": "fake"})
        return scheduler, results

    def test_first_quota_fault_stops_new_slots_without_retry(self):
        requests = []
        def transport(payload, timeout):
            requests.append(payload)
            raise QuotaFault()
        scheduler, results = self.run_controller(transport)
        self.assertTrue(scheduler.stopped)
        self.assertEqual(len(results), 1)
        self.assertEqual(len(requests), 1)
        self.assertEqual(results[0]["status"], "UNKNOWN")
        self.assertTrue(self.services[0].closed)

    def test_unconfirmed_timeout_stops_but_confirmed_timeout_is_failure(self):
        for error, count, status in ((UnconfirmedTimeout, 1, "UNKNOWN"), (ConfirmedTimeout, 3, "FAIL")):
            def transport(payload, timeout):
                raise error()
            _, rows = self.run_controller(transport)
            self.assertEqual(len(rows), count)
            self.assertEqual(rows[0]["status"], status)

    def test_usage_remains_separate_and_token_cap_preserves_failed_cost(self):
        def transport(payload, timeout):
            return {"model": "fake", "usage": {"prompt_tokens": 20, "prompt_cache_hit_tokens": 4,
                    "completion_tokens": 8, "completion_tokens_details": {"reasoning_tokens": 6}, "total_tokens": 2000001},
                    "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "done"}}]}
        _, rows = self.run_controller(transport)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["reported_token_total"], 2000001)
        self.assertEqual(rows[0]["usage"][0], {"input": 20, "cached_input": 4, "output": 8, "reasoning": 6, "total": 2000001})
        self.assertEqual(rows[0]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()

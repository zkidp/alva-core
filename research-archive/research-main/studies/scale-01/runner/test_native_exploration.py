"""Auditor regressions for the formal H3 ToolService reader."""
import types, unittest
import tool_service as TS
A, B = "a"*64, "b"*64
class Reader:
    def __init__(s, rev): s.rev, s.calls = rev, []
    def request(s, m, p):
        s.calls.append(p["name"])
        if p["name"] == "begin_transaction": return {"structuredContent": {"transaction_id": "r", "project_revision": s.rev}}
        return {"structuredContent": {"declaration": "fn f()", "body": "{ base }"}}
    def close(s): pass
class Host:
    projection, project = "compact_multiline", "p"
    def __init__(s, rev): s.view = {"id": "v", "expires": 9, "base_revision": A}; s.rev = rev; s.readers = []
    def clock(s): return 1
    def _load_sources(s): return {"alva.toml": b"x"}
    def _new_native(s): r = Reader(s.rev); s.readers.append(r); return r
    def close(s): pass
def svc(rev):
    return TS.ToolService("N", Host(rev), types.SimpleNamespace(), {"alva.toml": b"x"})
class NativeExplorationMismatchTests(unittest.TestCase):
    def test_reader_base_mismatch_holds_slot(self):
        s = svc(B)
        with self.assertRaises(TS.AdapterHold) as c: s.call("read_target", {"function": "m.f"})
        self.assertIn("EXPLORATION_BASE_MISMATCH", str(c.exception.__cause__))
        self.assertEqual(s.host.readers[0].calls, ["begin_transaction", "abort_transaction"])  # reader closed
        with self.assertRaises(TS.AdapterHold): s.call("read_target", {"function": "m.f"})     # terminal
    def test_host_view_base_drift_holds_slot(self):
        s = svc(A)
        self.assertIn("base", s.call("read_target", {"function": "m.f"}))
        s.host.view["base_revision"] = B
        with self.assertRaises(TS.AdapterHold) as c: s.call("read_type", {"name": "m.T"})
        self.assertIn("EXPLORATION_BASE_MISMATCH", str(c.exception.__cause__))

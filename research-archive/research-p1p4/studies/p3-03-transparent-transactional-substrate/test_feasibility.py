import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("transparent",HERE/"prototype.py");P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
spec=importlib.util.spec_from_file_location("drain",HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py");D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)

def fixture(root):
    root.mkdir();(root/"a.py").write_text("VALUE = 1\ndef f(x):\n    return x + VALUE\n",encoding="utf-8",newline="\n");(root/"b.py").write_text("FLAG = 'old'\n",encoding="utf-8",newline="\n")
def call(cid,name,args):return {"type":"function_call","call_id":cid,"name":name,"arguments":json.dumps(args)}

class Feasibility(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.base=self.root/"base";fixture(self.base)
    def tearDown(self):self.temp.cleanup()
    def host(self,arm,name):return P.Host(arm,self.base,self.root/name)
    def edit(self,h,path,old,new):return h.dispatch("edit_exact",{"revision":h.revision,"path":path,"old":old,"new":new})
    def test_single_multi_file_and_check_publication(self):
        h=self.host("S1","multi");self.assertEqual(self.edit(h,"a.py","VALUE = 1","VALUE = 2")["post_edit_check"]["status"],"PASS");self.edit(h,"b.py","'old'","'new'");self.assertNotEqual(h.revision,h.authoritative_revision);r=h.dispatch("check",{"revision":h.revision});self.assertEqual(r["result"]["status"],"PASS");self.assertEqual(h.revision,h.authoritative_revision);self.assertIn("VALUE = 2",(h.store.source/"a.py").read_text());self.assertIn("'new'",(h.store.source/"b.py").read_text())
    def test_invalid_intermediate_repairable(self):
        h=self.host("S1","repair");bad=self.edit(h,"a.py","def f(x):","def f(x)");self.assertEqual(bad["post_edit_check"]["status"],"FAIL");good=self.edit(h,"a.py","def f(x)","def f(x):");self.assertEqual(good["post_edit_check"]["status"],"PASS");self.assertTrue(h.dispatch("check",{"revision":h.revision})["ok"])
    def test_diff_too_broad(self):
        h=self.host("S1","diff");self.edit(h,"a.py","VALUE = 1","VALUE = 200");r=h.dispatch("diff_bounded",{"revision":h.revision,"max_utf8_bytes":1});self.assertEqual(r["error"],"TOO_BROAD");self.assertNotIn("diff",r)
    def test_test_and_finish_trigger_publication(self):
        for name in ["test","finish"]:
            h=self.host("S1",name);self.edit(h,"a.py","VALUE = 1","VALUE = 3");args={"revision":h.revision} if name=="test" else {"revision":h.revision,"text":"done"};self.assertTrue(h.dispatch(name,args)["ok"]);self.assertEqual(h.revision,h.authoritative_revision)
    def test_stale_nonconflicting_exact_replay(self):
        h=self.host("S1","replay");self.edit(h,"a.py","VALUE = 1","VALUE = 4");h.external_exact_edit("b.py","'old'","'concurrent'");r=h.dispatch("check",{"revision":h.revision});self.assertTrue(r["ok"]);self.assertIn("VALUE = 4",(h.store.source/"a.py").read_text());self.assertIn("'concurrent'",(h.store.source/"b.py").read_text())
    def test_stale_conflict_zero_publication(self):
        h=self.host("S1","conflict");self.edit(h,"a.py","VALUE = 1","VALUE = 4");h.external_exact_edit("a.py","VALUE = 1","VALUE = 9");before=h.authoritative_revision;r=h.dispatch("check",{"revision":h.revision});self.assertEqual(r["error"],"STALE_CONFLICT");self.assertEqual(h.authoritative_revision,before);self.assertIn("VALUE = 9",(h.store.source/"a.py").read_text())
    def test_tampered_stage_rejected(self):
        h=self.host("S1","tamper");self.edit(h,"a.py","VALUE = 1","VALUE = 4");(h.staging/"a.py").write_text("VALUE = 999\n",encoding="utf-8");before=h.authoritative_revision;r=h.dispatch("check",{"revision":h.revision});self.assertEqual(r["error"],"STAGED_INTEGRITY_ERROR");self.assertEqual(h.authoritative_revision,before)
    def test_s0_s1_surface_byte_identical_and_shared_feedback(self):
        s0=self.host("S0","s0");s1=self.host("S1","s1");self.assertEqual(P.canonical(s0.tools()),P.canonical(s1.tools()));r0=self.edit(s0,"a.py","VALUE = 1","VALUE = 2");r1=self.edit(s1,"a.py","VALUE = 1","VALUE = 2");self.assertEqual(set(r0),set(r1));self.assertEqual(r0["post_edit_check"],r1["post_edit_check"])
    def test_action_delivery_malformed_duplicate_incomplete_and_tail(self):
        h=self.host("S1","drain");schemas={x["name"]:x["parameters"] for x in h.tools()};seen=set()
        def dispatch(name,args):return h.dispatch(name,args),None
        incomplete=D.drain_completed_response({"status":"incomplete","output":[call("x","revision",{})]},dispatch,seen,schemas);self.assertEqual(incomplete["stop"],"MODEL_RESPONSE_INCOMPLETE")
        malformed=D.drain_completed_response({"status":"completed","output":[call("m","edit_exact",{"revision":h.revision})]},dispatch,seen,schemas);self.assertEqual(malformed["records"][0]["response"]["result"]["error"],"MISSING_REQUIRED_ARGUMENT")
        first=D.drain_completed_response({"status":"completed","output":[call("d","revision",{})]},dispatch,seen,schemas);self.assertIsNone(first["stop"])
        duplicate=D.drain_completed_response({"status":"completed","output":[call("d","revision",{})]},dispatch,seen,schemas);self.assertEqual(duplicate["stop"],"DUPLICATE_OR_MISSING_CALL_ID_HOLD")
        gated=D.drain_completed_response({"status":"completed","output":[call("g1","revision",{}),call("g2","revision",{})]},dispatch,set(),schemas,lambda:"ACTION_TAIL_GATE");self.assertEqual(gated["stop"],"ACTION_TAIL_GATE");self.assertEqual(gated["records"],[])
    def test_stale_conflict_stops_old_action_tail(self):
        h=self.host("S1","conflict-tail");self.edit(h,"a.py","VALUE = 1","VALUE = 4");h.external_exact_edit("a.py","VALUE = 1","VALUE = 9")
        schemas={x["name"]:x["parameters"] for x in h.tools()};before=h.authoritative_revision
        def dispatch(name,args):
            answer=h.dispatch(name,args);return answer,"STALE_CONFLICT_ACTION_TAIL_STOP" if answer.get("error")=="STALE_CONFLICT" else None
        value={"status":"completed","output":[call("c1","check",{"revision":h.revision}),call("c2","revision",{})]}
        drained=D.drain_completed_response(value,dispatch,set(),schemas);self.assertEqual(drained["stop"],"STALE_CONFLICT_ACTION_TAIL_STOP");self.assertEqual(len(drained["records"]),1);self.assertEqual(h.authoritative_revision,before)

if __name__=="__main__":unittest.main()

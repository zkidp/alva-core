import copy, json, tempfile, unittest
from pathlib import Path
from p2_02_external_ledger.audit import boundary_audit
from p2_02_external_ledger.invalidation import classify
from p2_02_external_ledger.ledger import Ledger
from p2_02_external_ledger.model import Lifecycle,Obligation,SourceBinding
from p2_02_external_ledger.source_index import SourceIndex
from p2_02_external_ledger.source_revision import SourceAuthority,source_authority

def project(root, functions, extra=""):
    root.mkdir(parents=True,exist_ok=True); (root/"alva.toml").write_text('[project]\nname="t"\n[modules]\n"t.m"="src/m.alva"\n',encoding="utf-8")
    (root/"src").mkdir(); (root/"src/m.alva").write_text('(module (name "t.m") (version "0.1.0") (export '+" ".join(n for n,_ in functions)+')\n'+"\n".join(b for _,b in functions)+extra+'\n)',encoding="utf-8")
def fn(name,body='(string "ok")',extra_param=""):
    return name,f'(fn {name} (params (param x (prim string)) {extra_param}) (returns (prim string)) (pure) (body {body}))'
def obligation(rev,q="t.m::f"):
    return Obligation("O1","B","frozen task","behavior", "E1",rev,Lifecycle.ACTIVE_UNVERIFIED.value,"v","vh",SourceBinding("src/m.alva",q,'["(prim string)"]'),[q])

class LedgerTests(unittest.TestCase):
  def test_rename_unchanged_behavior(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; b=Path(d)/"b"; project(a,[fn("f")]); project(b,[fn("g")]); old=SourceIndex(a).get("t.m::f"); got,status,basis=SourceIndex(a).map_symbol(old,SourceIndex(b)); self.assertEqual((got.name,status),("g","RESOLVED"))
  def test_rename_plus_signature_change(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; b=Path(d)/"b"; project(a,[fn("f")]); project(b,[fn("g",extra_param='(param mode (prim bool))')]); got,status,_=SourceIndex(a).map_symbol(SourceIndex(a).get("t.m::f"),SourceIndex(b)); self.assertEqual((got.name,status),("g","RESOLVED"))
  def test_ambiguous_same_name_candidate_fails_closed(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; b=Path(d)/"b"; project(a,[fn("f")]); project(b,[fn("g"),fn("h")]); got,status,_=SourceIndex(a).map_symbol(SourceIndex(a).get("t.m::f"),SourceIndex(b)); self.assertIsNone(got); self.assertEqual(status,"AMBIGUOUS")
  def test_deleted_binding_is_missing(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; b=Path(d)/"b"; project(a,[fn("f")]); project(b,[fn("unrelated",'(string "different")')]); got,status,_=SourceIndex(a).map_symbol(SourceIndex(a).get("t.m::f"),SourceIndex(b)); self.assertIsNone(got); self.assertEqual(status,"MISSING")
  def test_dependency_and_irrelevant_edit_invalidation(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); rev,_=source_authority(a); idx=SourceIndex(a); l=Ledger(); ob=obligation(rev); l.authority_port().introduce(ob); l.verifier_port().record("O1","v","vh",rev,idx,"PASS",b"pass")
      (a/"alva.toml").write_text((a/"alva.toml").read_text()+"# comment\n"); self.assertEqual(classify(ob,SourceIndex(a),"vh"),"REUSABLE")
      p=a/"src/m.alva"; p.write_text(p.read_text().replace('"ok"','"changed"')); self.assertEqual(classify(ob,SourceIndex(a),"vh"),"STALE_REVERIFY")
  def test_verifier_version_change(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); rev,_=source_authority(a); idx=SourceIndex(a); l=Ledger(); ob=obligation(rev); l.authority_port().introduce(ob); l.verifier_port().record("O1","v","vh",rev,idx,"PASS",b"pass"); self.assertEqual(classify(ob,idx,"vh2"),"STALE_REVERIFY")
  def test_authorized_retirement_and_read_only_surface(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); rev,_=source_authority(a); l=Ledger(); l.authority_port().introduce(obligation(rev)); q=l.query(); self.assertFalse(hasattr(q,"retire")); l.authority_port().retire("O1","E2","authorized"); self.assertEqual(q.inspect_obligation("O1")["lifecycle_state"],"RETIRED")
  def test_stale_pass_not_presented_as_current(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); rev,_=source_authority(a); idx=SourceIndex(a); l=Ledger(); ob=obligation(rev); l.authority_port().introduce(ob); l.verifier_port().record("O1","v","vh",rev,idx,"PASS",b"pass"); p=a/"src/m.alva"; p.write_text(p.read_text().replace('"ok"','"new"')); l.verifier_port().classify_all(SourceIndex(a),"vh"); self.assertEqual(l.query().list_stale_or_unknown_evidence(),["O1"])
  def test_historical_failure_cannot_be_erased_through_query(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); rev,_=source_authority(a); idx=SourceIndex(a); l=Ledger(); ob=obligation(rev); l.authority_port().introduce(ob); l.verifier_port().record("O1","v","vh",rev,idx,"FAIL",b"fail"); view=l.query().inspect_obligation("O1"); view["evidence_records"].clear(); self.assertEqual(len(l.query().inspect_obligation("O1")["evidence_records"]),1)
  def test_source_rollback_rejected(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); sa=SourceAuthority(a); old=sa.current_revision; p=a/"src/m.alva"; original=p.read_text(); p.write_text(original.replace('"ok"','"new"')); sa.advance(a,old); current=sa.current_revision; p.write_text(original); self.assertRaisesRegex(ValueError,"ROLLBACK",sa.advance,a,current)
  def test_ledger_tampering_detected(self):
    with tempfile.TemporaryDirectory() as d:
      a=Path(d)/"a"; project(a,[fn("f")]); rev,_=source_authority(a); l=Ledger(); l.authority_port().introduce(obligation(rev)); self.assertTrue(l.validate_chain()); l._events[0]["payload"]["step"]="tampered"; self.assertFalse(l.validate_chain())
  def test_shadow_audit_is_non_mutating(self):
    l=Ledger(); before=copy.deepcopy(l.snapshot()); self.assertEqual(boundary_audit(l.snapshot())["status"],"PASS"); self.assertEqual(before,l.snapshot())

if __name__=='__main__': unittest.main()

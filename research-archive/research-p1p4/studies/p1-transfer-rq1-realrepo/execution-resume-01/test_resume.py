import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import resume

class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.settings = {'nas_root':str(self.root/'nas'), 'local_root':str(self.root/'local'), 'docker_root':str(self.root)}
        self.schedule = [{'slot_id':f'formal-{i:03d}'} for i in range(1,97)]
        for slot in self.schedule[:13]: self.make(slot)

    def make(self, slot, status='TERMINAL'):
        value = {'slot':slot, 'status':status}
        if slot['slot_id']=='formal-013': value.update(status='INFRA_INVALID',reason='FROZEN_IMAGE_UNAVAILABLE')
        for key in ('nas_root','local_root'):
            tree = Path(self.settings[key])/slot['slot_id']; tree.mkdir(parents=True)
            (tree/'RESULT.json').write_text(json.dumps(value))
            for name in ('disk-samples.json','image-pull.txt','slot.json'): (tree/name).write_text('{}')
            rows = [{'path':p.name,'bytes':p.stat().st_size,'sha256':resume.sha(p)} for p in sorted(tree.iterdir())]
            (tree/'ARCHIVE-MANIFEST.json').write_text(json.dumps(rows))
        if slot['slot_id']=='formal-013': self.reviewed = resume.sha(tree/'ARCHIVE-MANIFEST.json')

    def check(self, slot, settings): return resume.archived(slot, settings, self.reviewed)

    def test_reviewed_prefix_and_remaining_order(self):
        calls=[]; original=resume.archived
        with patch.object(resume,'archived',lambda s,c: original(s,c,self.reviewed)), patch.object(resume.shutil,'disk_usage',return_value=type('Disk',(),{'free':30*1024**3})()), contextlib.redirect_stdout(io.StringIO()):
            code=resume.execute(self.schedule,self.settings,lambda:None,lambda s,c: calls.append(s['slot_id']) or {'status':'TERMINAL'})
        self.assertEqual(code,0); self.assertEqual(calls,[s['slot_id'] for s in self.schedule[13:]])

    def test_corrupt_archive(self):
        (Path(self.settings['nas_root'])/'formal-001/RESULT.json').write_text('tampered')
        with self.assertRaisesRegex(RuntimeError,'INTEGRITY'): self.check(self.schedule[0],self.settings)

    def test_unknown_infra(self):
        self.make(self.schedule[13], 'INFRA_INVALID')
        with self.assertRaisesRegex(RuntimeError,'ADDITIVE_REVIEW'): self.check(self.schedule[13],self.settings)

    def test_unarchived_local(self):
        (Path(self.settings['local_root'])/'formal-014').mkdir()
        with self.assertRaisesRegex(RuntimeError,'NO_BLIND_RETRY'): self.check(self.schedule[13],self.settings)

    def test_extra_trajectory(self):
        (Path(self.settings['local_root'])/'formal-013/provider-request.json').write_text('{}')
        with self.assertRaisesRegex(RuntimeError,'TRAJECTORY'): self.check(self.schedule[12],self.settings)

    def test_review_hash(self):
        with self.assertRaisesRegex(RuntimeError,'BINDING'): resume.archived(self.schedule[12],self.settings,'wrong')

    def test_new_infra_stops(self):
        calls=[]; original=resume.archived
        with patch.object(resume,'archived',lambda s,c: original(s,c,self.reviewed)), patch.object(resume.shutil,'disk_usage',return_value=type('Disk',(),{'free':30*1024**3})()), contextlib.redirect_stdout(io.StringIO()):
            code=resume.execute(self.schedule,self.settings,lambda:None,lambda s,c: calls.append(s['slot_id']) or {'status':'INFRA_INVALID'})
        self.assertEqual(code,2); self.assertEqual(calls,['formal-014'])

if __name__=='__main__': unittest.main()

import json
import tempfile
import unittest
from pathlib import Path
from harness import SnapshotReader, digest, encoded, save


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'snapshot.json'
        self.value = {'schema':'alva.recovery-boundary-snapshot.v1', 'kind':'historical_native_snapshot',
                      'boundary_id':'unit-only', 'revision':'r', 'native_response':{'ok':True, 'result':{
                      'current_revision':'r','validation_state':'unknown','original_obligations':['public'],
                      'preserved_obligations':['public']}}}

    def reader(self, arm='M+Csnap', value=None, expected=None):
        save(self.path, self.value if value is None else value)
        return SnapshotReader(self.path, expected or digest(self.path.read_bytes()), arm)

    def test_m_not_exposed(self):
        self.assertEqual(self.reader('M').inspect('r')['error_code'],'HOST_SNAPSHOT_NOT_EXPOSED')

    def test_revision_mismatch(self):
        self.assertEqual(self.reader().inspect('different')['error_code'],'HOST_SNAPSHOT_REVISION_MISMATCH')

    def test_bad_hash(self):
        self.assertEqual(self.reader(expected='0'*64).inspect('r')['error_code'],'HOST_SNAPSHOT_INTEGRITY')

    def test_extra_payload_rejected(self):
        self.value['extra']='forbidden'
        self.assertEqual(self.reader().inspect('r')['error_code'],'HOST_SNAPSHOT_MALFORMED')

    def test_unknown_verification_required(self):
        self.value['native_response']['result']['validation_state']='passed'
        self.assertEqual(self.reader().inspect('r')['error_code'],'HOST_SNAPSHOT_MALFORMED')

    def test_read_cannot_mutate_snapshot(self):
        reader=self.reader(); before=self.path.read_bytes()
        result=reader.inspect('r');result['historical_context']['original_obligations'][0]='modified'
        self.assertEqual(reader.inspect('r')['historical_context']['original_obligations'],['public'])
        self.assertEqual(before,self.path.read_bytes())

    def test_exclusive_capture_no_overwrite(self):
        self.reader()
        with self.assertRaises(FileExistsError):
            save(self.path,self.value)

    def test_missing_snapshot_fails_closed(self):
        reader=SnapshotReader(self.path,'0'*64,'M+Csnap')
        self.assertEqual(reader.inspect('r')['error_code'],'HOST_SNAPSHOT_INTEGRITY')


if __name__ == '__main__':
    unittest.main()

"""Read exactly the retained provider error member; no V4 trajectory inspection."""
import hashlib
import json
import zipfile
from pathlib import Path

ARCHIVE = Path('/srv/alva/execution/conf-02r4-attempt-01/CONF-02R4-ATTEMPT-01-RAW.zip')
ARCHIVE_SHA = '6dbd7fc1d798e991417e855f709142a6927290e806773defea39370cb652e9bc'
MEMBER = 'raw/002/requests/002.response.raw.json'
RAW_SHA = '71ee8fa0c678db911dc5bcd0c07c55c035098185e8003587b161154a9ec8e4a9'
DEST = Path('/srv/alva/execution/conf-02r4-ir08-v5/fixture')

if __name__ == '__main__':
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == ARCHIVE_SHA
    with zipfile.ZipFile(ARCHIVE) as z:
        raw = z.read(MEMBER)
    assert hashlib.sha256(raw).hexdigest() == RAW_SHA
    error = json.loads(raw)['error']
    assert error['type'] == 'invalid_request_error' and error['code'] == 'invalid_prompt'
    DEST.mkdir(exist_ok=False)
    with (DEST/'invalid-prompt.raw.json').open('xb') as f:
        f.write(raw)
    binding = {'source_archive_sha256':ARCHIVE_SHA,'member':MEMBER,'raw_sha256':RAW_SHA,
               'source_use':'PROVIDER_CONTRACT_FIXTURE_ONLY','v4_task_or_trajectory_accessed':False,
               'slot001_scientific_result_inspected':False,'slot002_support_inspected':False}
    with (DEST/'BINDING.json').open('x') as f:
        json.dump(binding,f,sort_keys=True,indent=2)
        f.write('\n')
    print(json.dumps(binding))

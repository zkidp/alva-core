"""Hash only the explicitly selected prior-study documents, never credentials."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = [
    'alva-paper/saner/experiment3-preregistration.md',
    *['alva-paper/saner/e3-feasibility/' + n for n in (
        'D-ANALYSIS-PLAN.md', 'HIGH-IMPLEMENTATION-DECLARATION.md',
        'FINAL-PREREGISTRATION-FREEZE.md', 'D-RESULTS-SUMMARY.md',
        'analysis/README.md', 'analysis/PRIMARY-RESULTS.json',
        'analysis/E3-INTERPRETATION.md')],
]

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--private', type=Path, required=True)
    root = p.parse_args().private
    result = {
        'private_base': '18b3df30f9d74cc99847d7a43d283bb4ac99205f',
        'scope': 'Selected E3 design, operation, stopping and result records; no exhaustive historical absence claim',
        'files': {n: hashlib.sha256((root/n).read_bytes()).hexdigest() for n in FILES},
        'raw_private_content_copied': False,
    }
    (HERE/'PRIOR-STUDY-BINDINGS.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')

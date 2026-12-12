"""Executable form of the public reproduction in google/diff-match-patch#157."""

from __future__ import annotations

from pathlib import Path
import sys


repo = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(repo / "python3"))
from diff_match_patch import diff_match_patch


original_json = """{
  "type": "module",
  "dependencies": {
    "ejs": "^3.1.9",
    "express": "^4.18.2",
    "puppeteer": "^21.7.0"
  }
}"""

expected_json = """{
  "type": "module",
  "dependencies": {
    "ejs": "^3.1.9",
    "express": "^4.18.2",
    "lodash": "^4.17.21",
    "puppeteer": "^21.7.0"
  }
}"""

diff_text = """@@ -82,16 +82,42 @@
 .18.2%22,
+    %22lodash%22: %22%5E4.17.21%22,
     %22pup
"""

dmp = diff_match_patch()
patched, applied = dmp.patch_apply(dmp.patch_fromText(diff_text), original_json)
if applied != [True] or patched != expected_json:
    print({"applied": applied, "matches_expected": patched == expected_json})
    raise SystemExit(1)
print({"applied": applied, "matches_expected": True})

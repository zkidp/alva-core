"""Deadline-bound regex execution in a disposable subprocess."""
import json
from pathlib import Path
import re
import subprocess
import sys

if __name__ == "__main__":
    # -I omits this directory from sys.path. Add only this trusted code path.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from plain_reply import Page


def search(files, pattern, offset, wall_seconds):
    if wall_seconds <= 0:
        raise ValueError("Positive search timeout required")
    try:
        result = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve())],
                                input=json.dumps({"files": files, "pattern": pattern, "offset": offset}),
                                capture_output=True, text=True, encoding="utf-8", timeout=wall_seconds)
    except subprocess.TimeoutExpired:
        raise TimeoutError("REGEX_SEARCH_TIMEOUT") from None
    if result.returncode:
        raise RuntimeError("REGEX_SEARCH_WORKER_FAILED")
    answer = json.loads(result.stdout)
    if "pattern_error" in answer:
        raise re.error(answer["pattern_error"])
    return Page(**answer)


if __name__ == "__main__":
    from dataclasses import asdict
    from text_sources import TextSources

    request = json.load(sys.stdin)
    sources = TextSources({name: data.encode() for name, data in request["files"].items()})
    try:
        answer = asdict(sources._search(request["pattern"], request["offset"]))
    except re.error as error:
        answer = {"pattern_error": str(error)}
    json.dump(answer, sys.stdout, ensure_ascii=True)

"""Count the exact system text and canonical schema serialization, without requests."""
import argparse
import hashlib
import json
from pathlib import Path

from tool_schema import schemas
from local_tool_service import canonical


def count(path):
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(path))
    root = Path(__file__).with_name("prompts")
    common = (root / "common.txt").read_text(encoding="utf-8")
    rows = {}
    for arm in ("T0", "T1", "N"):
        prompt = common + "\n" + (root / (arm + ".txt")).read_text(encoding="utf-8")
        schema = canonical(schemas(arm))
        entries = {"system": prompt.encode(), "schema": schema}
        rows[arm] = {name: {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                            "tokens": len(tokenizer.encode(data.decode(), add_special_tokens=False).ids)}
                     for name, data in entries.items()}
        rows[arm]["total_tokens"] = sum(e["tokens"] for e in rows[arm].values())
    language = (Path(__file__).resolve().parents[2] / "syntax-01/GRAMMAR.md").read_bytes().replace(b"\r\n", b"\n")
    return {"tokenizer_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "arms": rows,
            "language": {"sha256": hashlib.sha256(language).hexdigest(), "bytes": len(language),
                         "tokens": len(tokenizer.encode(language.decode(), add_special_tokens=False).ids)},
            "scope": "Local tokenizer estimates for the exact system text and canonical tool JSON. Provider chat framing is not inferred; actual usage is recorded separately by the scheduler."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tokenizer", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(count(args.tokenizer), stream, indent=2)
        stream.write("\n")

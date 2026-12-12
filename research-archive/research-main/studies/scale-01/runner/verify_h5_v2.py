"""Verify the amended public batch against its exact replies and input pins."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from score_wp5 import ARMS, SIZES, score
from wp5_constructor_v2 import TOKEN_LIMIT


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def verify(folder, prompts, tokenizer_path):
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    pins = read(folder / "input-pins.json")
    assert pins["tokenizer_sha256"] == sha(tokenizer_path.read_bytes())
    rows = read(folder / "results.json")
    tasks = {task["id"]: task for task in read(folder / "public-tasks.json")}
    expected = {(task, size, arm) for task in tasks for size in SIZES for arm in ARMS}
    assert len(rows) == len(expected) == 72
    assert {(r["task"], r["size"], r["arm"]) for r in rows} == expected
    counts = {arm: Counter() for arm in ARMS}
    crossing_tools = Counter()
    for row in rows:
        task, size, arm = (row[key] for key in ("task", "size", "arm"))
        cell = folder / f"{task}-{size}-{arm}"
        assert read(cell / "result.json") == row
        counts[arm][row["status"]] += 1
        if row["status"] in ("INFRASTRUCTURE_HOLD", "NOT_RUN"):
            continue
        calls = read(cell / "calls.json")
        nav_bytes = (cell / "navigation.json").read_bytes()
        assert sha(nav_bytes) == row["navigation_sha256"]
        nav = json.loads(nav_bytes)
        assert calls[:len(nav["calls"])] == nav["calls"]
        assert len(calls) == row["tool_calls"]
        assert row["source_unchanged"] and row["navigation_file_unchanged"]
        assert sha(json.dumps(calls, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":")).encode()) == row["call_sequence_sha256"]
        parts = {
            "system": (prompts / f"{arm}-system.txt").read_bytes(),
            "schema": (prompts / f"{arm}-schema.json").read_bytes(),
            "task": tasks[task]["text"].encode(),
        }
        parts.update({f"reply_{index}": call["reply"].encode() for index, call in enumerate(calls)})
        assert parts.keys() == row["components"].keys()
        total = 0
        for name, data in parts.items():
            tokens = len(tokenizer.encode(data.decode(), add_special_tokens=False).ids)
            assert row["components"][name] == {"tokens": tokens, "bytes": len(data), "sha256": sha(data)}
            total += tokens
            if total > TOKEN_LIMIT:
                assert name == f"reply_{len(calls) - 1}"
        assert total == row["context_tokens"]
        assert sum(map(len, parts.values())) == row["context_bytes"]
        assert (total > TOKEN_LIMIT) == (row["status"] == "EXCEEDED")
        if row["status"] == "EXCEEDED":
            crossing_tools[f"{arm}:{calls[-1]['name']}"] += 1
        if row["status"] == "PASS":
            assert row["publication"]["fresh_authority_matches"]
            assert row["independent_acceptance"] == "PASS"
            assert not row["missing_public_evidence"]
        covered = set(row["covered_targets"])
        missing = set(row["missing_public_evidence"])
        assert not covered & missing
        assert covered | missing == {edit[0] for edit in tasks[task]["changes"]}
    draw = {cat: {"formal": [t for t in tasks if tasks[t]["category"] == cat]}
            for cat in ("L", "X", "D")}
    result = json.loads(json.dumps(score(rows, draw, synthetic=True), default=str))
    assert result == read(folder / "score.json")
    assert read(folder / "arithmetic-check.json")["passed"]
    return {"batch": pins["batch"], "status_by_arm": counts,
            "crossing_tools": crossing_tools, "score": result["status"],
            "results_sha256": sha((folder / "results.json").read_bytes())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("folder", "prompts", "tokenizer"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.folder, args.prompts, args.tokenizer), indent=2))

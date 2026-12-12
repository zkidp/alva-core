"""Compute O3 eligibility from the exact registered WP6 receipts."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path


ARMS = ("T0", "T1", "N")
O3_SHA256 = "6a0c049244d1571ecc1f63ce66fb4ada209df6e33eb2511c26c9890a9cb2d98e"


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def evaluate(schedule, rows, freeze_sha256):
    def cell(entry):
        return entry["task"], entry["size"], entry["arm"], entry["repeat"]

    tasks = {entry["task"] for entry in schedule}
    expected = list(map(cell, schedule))
    if len(tasks) != 3 or len(expected) != 36 or set(expected) != set(
        itertools.product(tasks, ("S1", "S4"), ARMS, (1, 2))
    ):
        raise ValueError("O3_REQUIRES_EXACT_WP6_DESIGN")
    summaries = {size: {arm: {"tokens": 0, "correct": 0, "slots": 0, "observation_stops": 0}
                       for arm in ARMS} for size in ("S1", "S4")}
    if list(map(lambda row: cell(row["entry"]), rows)) != expected:
        return {"status": "INELIGIBLE", "reason": "INCOMPLETE_OR_NONMATCHING_SCHEDULE", "rows": len(rows)}
    for row in rows:
        if row["freeze_sha256"] != freeze_sha256:
            return {"status": "INELIGIBLE", "reason": "RECEIPT_FREEZE_MISMATCH"}
        if row["status"] not in ("PASS", "FAIL") or row.get("fault") is not None:
            return {"status": "INELIGIBLE", "reason": "UNRESOLVED_SLOT"}
        totals = [usage["total"] for usage in row["usage"]]
        total = row["reported_token_total"]
        requests = row["http_requests"]
        if (type(total) is not int or type(requests) is not int or requests < 1 or
                len(totals) != requests or any(type(n) is not int or n < 0 for n in totals) or
                sum(totals) != total):
            return {"status": "INELIGIBLE", "reason": "UNKNOWN_OR_INCONSISTENT_USAGE"}
        correct = row["status"] == "PASS"
        if correct:
            verifier = row.get("service", {}).get("verification_receipt") or {}
            if (row["stop_reason"] != "PUBLISHED_AND_REOPENED" or verifier.get("status") != "PASS" or
                    not verifier.get("project_revision") or
                    any(verifier.get("checks", {}).get(key) != "PASS" for key in ("check", "build", "test"))):
                return {"status": "INELIGIBLE", "reason": "INDEPENDENT_CORRECTNESS_NOT_VERIFIED"}
        stats = summaries[row["entry"]["size"]][row["entry"]["arm"]]
        stats["tokens"] += total
        stats["correct"] += int(correct)
        stats["slots"] += 1
        stats["observation_stops"] += int(row.get("stop_reason") == "OBSERVATION_LIMIT")
    for arms in summaries.values():
        for stats in arms.values():
            stats["tokens_per_correct"] = stats["tokens"] / stats["correct"] if stats["correct"] else None
    s4 = summaries["S4"]
    native = s4["N"]
    comparisons = {}
    for arm in ("T0", "T1"):
        comparator = s4[arm]
        left = native["tokens"] * comparator["correct"]
        right = comparator["tokens"] * native["correct"]
        comparisons[arm] = {"left": left, "right": right,
                            "strictly_lower": left < right if native["correct"] and comparator["correct"] else None}
    if native["correct"] == 0:
        status, reason = "STOP", "N_ZERO_CORRECT"
    elif any(s4[arm]["correct"] == 0 for arm in ("T0", "T1")):
        status, reason = "INELIGIBLE", "COMPARATOR_ZERO_CORRECT"
    elif all(entry["strictly_lower"] for entry in comparisons.values()):
        status, reason = "PASS", "N_STRICTLY_LOWER_THAN_T0_AND_T1"
    else:
        status, reason = "STOP", "N_NOT_STRICTLY_LOWER_THAN_BOTH"
    return {"status": status, "reason": reason, "by_size": summaries, "comparisons": comparisons}


def evaluate_files(freeze_path, schedule_path, receipts_path):
    freeze = freeze_path.read_bytes()
    registration = json.loads(freeze)
    schedule = schedule_path.read_bytes()
    receipts = receipts_path.read_bytes()
    if (registration.get("study") != "SCALE-01" or registration.get("stage") != "WP6" or
            registration.get("status") != "FROZEN" or
            registration["files"][registration["o3"]]["sha256"] != O3_SHA256 or
            registration["files"][registration["schedule"]]["sha256"] != digest(schedule)):
        raise ValueError("O3_REQUIRES_BOUND_WP6_REGISTRATION_AND_SCHEDULE")
    return {"wp6_freeze_sha256": digest(freeze), "wp6_receipts_sha256": digest(receipts),
            "o3_sha256": O3_SHA256,
            **evaluate(json.loads(schedule), [json.loads(line) for line in receipts.splitlines()], digest(freeze))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("freeze", "schedule", "receipts", "output"):
        parser.add_argument("--" + argument, type=Path, required=True)
    args = parser.parse_args()
    result = evaluate_files(args.freeze, args.schedule, args.receipts)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2)
        out.write("\n")

"""Evaluate the prospectively registered O4a bounds without a model call."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path


ARMS = ("T0", "T1", "N")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def endpoints(totals, correct, missing, slot_upper):
    choices = [
        [(totals[arm] + delta, correct[arm] + successes)
         for delta in sorted({0, missing[arm] * slot_upper})
         for successes in range(missing[arm] + 1)]
        for arm in ARMS
    ]
    counts = Counter()
    witnesses = {}
    for t0, t1, native in itertools.product(*choices):
        tokens_n, correct_n = native
        if not correct_n:
            outcome = "STOP"
        elif not t0[1] or not t1[1]:
            outcome = "INELIGIBLE"
        elif all(tokens_n * successes < tokens * correct_n for tokens, successes in (t0, t1)):
            outcome = "PASS"
        else:
            outcome = "STOP"
        counts[outcome] += 1
        witnesses.setdefault(outcome, {
            arm: {"tokens": tokens, "correct": successes}
            for arm, (tokens, successes) in zip(ARMS, (t0, t1, native))
        })
    decision = "BOUND_UNDETERMINED"
    if not counts["PASS"]:
        decision = "BOUND_STOP"
    elif not counts["STOP"] and not counts["INELIGIBLE"]:
        decision = "BOUND_PASS"
    return decision, dict(counts), witnesses


def checked_prefix(rows, schedule, first_requests, freeze_hash):
    if len(rows) != 27 or [row["entry"] for row in rows] != schedule[:27]:
        raise ValueError("ORIGINAL_RECEIPT_ORDER_MISMATCH")
    interrupted = rows[26]
    if not (interrupted["status"] == "UNKNOWN" and
            interrupted["stop_reason"] == "FIRST_INFRASTRUCTURE_FAULT_STOP" and
            interrupted["http_receipts"][-1]["http_status"] == 402):
        raise ValueError("ORIGINAL_INTERRUPTION_NOT_BOUND")
    for index, row in enumerate(rows[:26]):
        requests = row["requests"]
        totals = [usage["total"] for usage in row["usage"]]
        if not (row["freeze_sha256"] == freeze_hash and row["status"] in ("PASS", "FAIL") and
                row["fault"] is None and requests and
                requests[0]["sha256"] == first_requests[index]["request_sha256"] and
                len(totals) == len(requests) == row["http_requests"] and
                all(type(total) is int and total >= 0 for total in totals) and
                sum(totals) == row["reported_token_total"] and
                all(request["usage"]["total"] == total for request, total in zip(requests, totals))):
            raise ValueError(f"INVALID_OPERATIVE_RECEIPT:{index + 1}")
        if row["status"] == "PASS":
            verification = row["service"]["verification_receipt"]
            if not (row["stop_reason"] == "PUBLISHED_AND_REOPENED" and
                    verification["status"] == "PASS" and verification["project_revision"] and
                    all(verification["checks"][name] == "PASS" for name in ("check", "build", "test"))):
                raise ValueError(f"INDEPENDENT_CORRECTNESS_UNVERIFIED:{index + 1}")
    return rows[:26]


def evaluate(study, receipts):
    registration_bytes = (study / "WP6-REGISTRATION.json").read_bytes()
    schedule_bytes = (study / "WP6-SCHEDULE.json").read_bytes()
    requests_bytes = (study / "WP6-FIRST-REQUEST-HASHES.json").read_bytes()
    original_bytes = (study / "WP6-RESULTS.json").read_bytes()
    o4 = (study / "O4-WP6-CONTINUATION-DECISION.md").read_text(encoding="utf-8")
    if any(digest(value) not in o4 for value in
           (registration_bytes, schedule_bytes, requests_bytes, original_bytes)):
        raise ValueError("O4_INPUT_NOT_BOUND")
    registration, schedule, requests, original = map(
        json.loads, (registration_bytes, schedule_bytes, requests_bytes, original_bytes))
    freeze_hash = digest(registration_bytes)
    raw_hash = digest(receipts)
    if not (original["freeze_sha256"] == requests["freeze_sha256"] == freeze_hash and
            original["o3"]["wp6_receipts_sha256"] == raw_hash and raw_hash in o4 and
            len(schedule) == 36 and [row["entry"] for row in requests["requests"]] == schedule):
        raise ValueError("WP6_EVIDENCE_NOT_BOUND")
    rows = checked_prefix([json.loads(line) for line in receipts.splitlines()],
                          schedule, requests["requests"], freeze_hash)
    totals, correct, observed = Counter(), Counter(), Counter()
    for row in rows:
        if row["entry"]["size"] == "S4":
            arm = row["entry"]["arm"]
            totals[arm] += row["reported_token_total"]
            correct[arm] += int(row["status"] == "PASS")
            observed[arm] += 1
    missing = Counter(entry["arm"] for entry in schedule[26:] if entry["size"] == "S4")
    if missing != {"T0": 1, "T1": 1, "N": 2} or any(observed[arm] + missing[arm] != 6 for arm in ARMS):
        raise ValueError("S4_SLOT_COUNTS_MISMATCH")
    upper = (registration["limits"]["reported_tokens"] - 1 + registration["reservation_input_tokens"] +
             registration["api_parameters"]["max_tokens"])
    if upper != 3_114_111:
        raise ValueError("O4A_SLOT_BOUND_CHANGED")
    decision, counts, witnesses = endpoints(totals, correct, missing, upper)
    return {"decision": decision, "generation_calls": 0, "operative_rows": len(rows),
            "freeze_sha256": freeze_hash, "original_receipts_sha256": raw_hash,
            "missing_slot_tokens": {"lower": 0, "upper": upper},
            "s4_observed": {arm: {"slots": observed[arm], "tokens": totals[arm],
                                  "correct": correct[arm], "missing": missing[arm]} for arm in ARMS},
            "endpoint_counts": counts, "endpoint_witnesses": witnesses,
            "realized_o3": "INELIGIBLE_INCOMPLETE"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(Path(__file__).resolve().parents[1], args.receipts.read_bytes())
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, indent=2)
        output.write("\n")

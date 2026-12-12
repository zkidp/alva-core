"""O4a adapter for the immutable WP6 runtime and a single ten-slot suffix."""
import argparse
from contextlib import closing
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch
from urllib.request import HTTPRedirectHandler, Request, build_opener


FREEZE = "1d9e8ab1a2afb2c6f174742ede64ace31359daf6793d041d5806dd6a8a83750a"
ORIGINAL = "621a3b39dc3cc158a25debfed1a2a07da9eb3d68b3fe7bacb5605a8bac49ea9d"
FIRST = "6c7fce529cec40d82728ae9c8f9e755fd7f93292b68f8d2b4f2bed2de7d52d0e"
INTERRUPTED = (412, "WP6", FREEZE,
               "021f5302c6c801c18a5838b0fde46370e52a7ad9da6c7f77e0c2d3303b52e9b0",
               1_114_112, "unknown",
               "b6af69076b27c8c5dd2415d8652e428b6df26a6e79b379876b0e662ed94dd044", None)
INPUT_LIMIT, OUTPUT_LIMIT = 1_048_576, 65_536
# One CNY is 100 million units. Peak tariffs, including cache-hit input.
MISS, HIT, OUTPUT = 200, 4, 800
RESERVATION = INPUT_LIMIT * MISS + OUTPUT_LIMIT * OUTPUT
MAX_SPEND = 10 * 100_000_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked_json(path, expected):
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError(f"INPUT_HASH_MISMATCH:{path.name}")
    return json.loads(data)


def write(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())


def charge(usage):
    data = usage or {}
    values = [data.get(name) for name in ("input", "cached_input", "output", "total")]
    input_, cached, output, total = values
    if ((type(input_) is int and not 0 <= input_ <= INPUT_LIMIT) or
            (type(output) is int and not 0 <= output <= OUTPUT_LIMIT)):
        return RESERVATION, True
    if any(type(value) is not int for value in values):
        return RESERVATION, False
    if not (0 <= cached <= input_ and total == input_ + output):
        return RESERVATION, True
    return (input_ - cached) * MISS + cached * HIT + output * OUTPUT, False


def ledger_adapter(original, budget_exhausted, ledger_hold):
    class O4aLedger(original):
        @staticmethod
        def _remaining(db):
            allowed = db.execute("SELECT attempt, token_debit FROM o4a_debit").fetchall()
            if allowed != [(412, INTERRUPTED[4])]:
                raise ledger_hold("O4A_PRIOR_DEBIT_NOT_BOUND")
            blocking = db.execute("SELECT id FROM attempts WHERE status != 'settled' AND id != 412").fetchone()
            if blocking:
                raise ledger_hold("UNRESOLVED_PROVIDER_ATTEMPT")
            spent = db.execute("SELECT COALESCE(SUM(total),0) FROM attempts").fetchone()[0]
            return 250_000_000 - spent - allowed[0][1]

        def reserve(self, stage, registration, request_hash, bound):
            if (stage, registration, bound) != ("WP6", FREEZE, INTERRUPTED[4]):
                raise ledger_hold("O4A_REQUEST_NOT_BOUND")
            with self._write() as db:
                if self._remaining(db) < bound:
                    raise budget_exhausted("STUDY_BUDGET_INSUFFICIENT")
                ceiling = db.execute("SELECT ceiling FROM o4a_debit").fetchone()[0]
                active, spent = db.execute(
                    "SELECT COUNT(*)-COUNT(settled), COALESCE(SUM(settled),0) FROM o4a_money").fetchone()
                if active:
                    raise ledger_hold("O4A_MONEY_RESERVATION_OUTSTANDING")
                if ceiling - spent < RESERVATION:
                    raise budget_exhausted("O4A_CNY_CAP_INSUFFICIENT")
                attempt = db.execute(
                    """INSERT INTO attempts (stage,registration,request_hash,reserved,status)
                       VALUES (?,?,?,?,'reserved')""", (stage, registration, request_hash, bound)).lastrowid
                db.execute("INSERT INTO o4a_money (attempt,reserved) VALUES (?,?)", (attempt, RESERVATION))
                return attempt

        def settle(self, attempt, response_hash, usage):
            cost, invalid = charge(usage)
            try:
                super().settle(attempt, response_hash, usage)
            finally:
                with self._write() as db:
                    changed = db.execute("UPDATE o4a_money SET settled=? WHERE attempt=? AND settled IS NULL",
                                         (cost, attempt))
                    if changed.rowcount != 1:
                        raise ledger_hold("O4A_MONEY_RESERVATION_NOT_BOUND")
            if invalid:
                raise ledger_hold("O4A_BILLING_USAGE_CONTRACT_VIOLATION")

    return O4aLedger


def admit(ledger, ledger_id, previous, original_receipts, ceiling):
    if not 0 < ceiling <= MAX_SPEND:
        raise ValueError("O4A_INVALID_OPENING_BALANCE")
    query = "SELECT id,stage,registration,request_hash,reserved,status,response_hash,total FROM attempts"
    with closing(sqlite3.connect(previous.as_uri() + "?mode=ro", uri=True)) as snapshot:
        original_rows = snapshot.execute(query + " ORDER BY id").fetchall()
        if snapshot.execute("SELECT id,cap FROM study").fetchall() != [(ledger_id, 250_000_000)]:
            raise ValueError("O4A_ORIGINAL_LEDGER_IDENTITY")
    interrupted = original_receipts[26]
    last = interrupted["requests"][-1]
    if not (len(original_rows) == 412 and original_rows[-1] == INTERRUPTED and
            all(row[5] == "settled" for row in original_rows[:-1]) and
            sum(row[-1] for row in original_rows[:-1]) == 10_632_599 and
            interrupted["http_receipts"][-1]["http_status"] == 402 and
            (last["ledger_attempt"], last["sha256"], last["response_sha256"]) ==
            (412, INTERRUPTED[3], INTERRUPTED[6])):
        raise ValueError("O4A_402_ATTRIBUTION_NOT_BOUND")
    before = sha(ledger.read_bytes())
    with closing(sqlite3.connect(ledger.as_uri() + "?mode=rw", uri=True)) as db, db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN EXCLUSIVE")
        if (db.execute("SELECT id,cap FROM study").fetchall() != [(ledger_id, 250_000_000)] or
                db.execute(query + " ORDER BY id").fetchall() != original_rows):
            raise ValueError("O4A_LIVE_LEDGER_HISTORY_CHANGED")
        db.execute("""CREATE TABLE o4a_debit
                   (attempt INTEGER PRIMARY KEY, token_debit INTEGER NOT NULL, ceiling INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE o4a_money
                   (attempt INTEGER PRIMARY KEY, reserved INTEGER NOT NULL, settled INTEGER)""")
        db.execute("INSERT INTO o4a_debit VALUES (?,?,?)", (412, INTERRUPTED[4], ceiling))
    return {"attempt": 412, "actual_tokens": None, "maximum_budget_debit_tokens": INTERRUPTED[4],
            "opening_ceiling_cny_units": ceiling, "cny_units_per_yuan": 100_000_000,
            "before_sha256": before, "after_sha256": sha(ledger.read_bytes()),
            "original_snapshot_sha256": sha(previous.read_bytes()), "original_receipts_sha256": ORIGINAL}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get_provider(key, resource):
    request = Request("https://api.deepseek.com" + resource, headers={"Authorization": "Bearer " + key})
    with build_opener(NoRedirect).open(request, timeout=15) as response:
        return json.load(response)


def opening_balance(key):
    models = get_provider(key, "/models")
    rows = [row for row in models["data"] if row["id"] == "deepseek-flash"]
    if len(rows) != 1 or rows[0].get("name") not in ("DeepSeek-V4.1-Flash", "DeepSeek-V4.1-Flash-1017"):
        raise ValueError("O4A_MODEL_OFFERING_MISMATCH")
    balance = get_provider(key, "/user/balance")
    cny = [row for row in balance["balance_infos"] if row["currency"] == "CNY"]
    if len(cny) != 1 or balance["is_available"] is not True:
        raise ValueError("O4A_API_BALANCE_UNAVAILABLE")
    try:
        usable = int(Decimal(cny[0]["total_balance"]) * 100_000_000)
    except (ValueError, InvalidOperation):
        raise ValueError("O4A_API_BALANCE_UNAVAILABLE") from None
    ceiling = min(MAX_SPEND, usable)
    if ceiling < RESERVATION:
        raise ValueError("O4A_INSUFFICIENT_INITIAL_RESERVATION")
    return ceiling, cny[0], rows[0]


class PinnedTransport:
    requires_ledger = True

    def __init__(self, inner, canonical, first_hashes, log):
        self.inner, self.canonical, self.first_hashes, self.log = inner, canonical, iter(first_hashes), log
        self.receipts = inner.receipts

    def __call__(self, payload, timeout):
        if len(payload["messages"]) == 2:
            if sha(self.canonical(payload)) != next(self.first_hashes, None):
                raise ValueError("O4A_FIRST_REQUEST_MISMATCH")
        response = self.inner(payload, timeout)
        model = {name: response[name] for name in ("id", "model", "model_version", "system_fingerprint")
                 if name in response}
        self.log.write(json.dumps(model) + "\n")
        self.log.flush()
        os.fsync(self.log.fileno())
        if response.get("model_version") not in (None, "DeepSeek-V4.1-Flash-1017"):
            from local_scheduler import provider_usage
            from local_tool_service import InfrastructureFault
            error = InfrastructureFault("O4A_VERSION_MISMATCH")
            error.usage = provider_usage(response.get("usage"))
            error.response_sha256 = sha(self.canonical(response))
            raise error
        return response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runner", "run-dir", "terminal-copy", "ledger", "version-evidence"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.runner))
    import run_registered as runner
    from local_tool_service import canonical
    from provider_transport import HTTPTransport
    from study_ledger import BudgetExhausted, LedgerHold
    from wp6_o3 import evaluate

    source = args.terminal_copy
    raw = (source / "WP6-RECEIPTS.jsonl").read_bytes()
    if sha(raw) != ORIGINAL:
        raise ValueError("O4A_ORIGINAL_RECEIPT_HASH")
    prefix = [json.loads(line) for line in raw.splitlines()]
    first = checked_json(source / "WP6-FIRST-REQUEST-HASHES.json", FIRST)
    validated = runner.validate_run(source / "WP6-REGISTRATION.json", FREEZE, runner.CURRENT_GATE)
    schedule = validated["schedule"]
    if ([item["entry"] for item in first["requests"]] != schedule or len(schedule) != 36 or
            [row["entry"] for row in prefix] != schedule[:27]):
        raise ValueError("O4A_SCHEDULE_MISMATCH")
    for item in first["requests"][26:]:
        entry = item["entry"]
        body = dict(validated["frozen"]["api_parameters"], tools=runner.schemas(entry["arm"]), messages=[
            {"role": "system", "content": validated["prompts"][entry["arm"]]},
            {"role": "user", "content": validated["public_tasks"][entry["task"]]}])
        if sha(canonical(body)) != item["request_sha256"]:
            raise ValueError("O4A_FIRST_REQUEST_MISMATCH")
    args.run_dir.mkdir(parents=False, exist_ok=True)
    if args.dry_run:
        write(args.run_dir / "DRY-RUN.json", {"slots": 10, "request_hashes_match": 10, "http_requests": 0,
                                             "freeze_sha256": FREEZE, "adapter_sha256": sha(Path(__file__).read_bytes())})
        return
    key = os.environ.pop("DEEPSEEK_API_KEY", None)
    if not key:
        raise ValueError("CREDENTIAL_ENV_MISSING")
    evidence = args.version_evidence.read_bytes()
    if b"DeepSeek-V4.1-Flash-1017" not in evidence or b"deepseek-flash" not in evidence:
        raise ValueError("O4A_VERSION_EVIDENCE_NOT_BOUND")
    ceiling, balance, model = opening_balance(key)
    ledger_id = runner.read_gates(runner.CURRENT_GATE)["H7"]["ledger_id"]
    if sha(str(args.ledger).encode()) != runner.read_gates(runner.CURRENT_GATE)["H7"]["ledger_path_sha256"]:
        raise ValueError("O4A_LEDGER_PATH_NOT_BOUND")
    write(args.run_dir / "START.json", {"freeze_sha256": FREEZE, "balance": balance, "model": model,
                                        "version_evidence_sha256": sha(evidence)})
    debit = admit(args.ledger, ledger_id, source / "study-ledger.sqlite3", prefix, ceiling)
    write(args.run_dir / "ACCOUNTING-DEBIT.json", debit)
    validated["schedule"] = schedule[26:]
    adapter = ledger_adapter(runner.StudyLedger, BudgetExhausted, LedgerHold)
    with (args.run_dir / "MODELS.jsonl").open("x", encoding="utf-8") as log:
        transport = PinnedTransport(HTTPTransport(validated["frozen"]["endpoint"], key), canonical,
                                    (entry["request_sha256"] for entry in first["requests"][26:]), log)
        with patch.object(runner, "StudyLedger", adapter):
            suffix = runner.execute_registered(validated, args.run_dir / "SUFFIX.jsonl", args.ledger,
                                               transport=transport)
    complete = len(suffix) == 10 and all(row["status"] in ("PASS", "FAIL") and
                                           row["stop_reason"] != "STUDY_BUDGET_INSUFFICIENT" for row in suffix)
    if complete:
        merged = prefix[:26] + suffix
        result = evaluate(schedule, merged, FREEZE)
        write(args.run_dir / "MERGED.json", merged)
    else:
        result = {"status": "INELIGIBLE", "reason": "O4A_SUFFIX_INCOMPLETE"}
    with closing(sqlite3.connect(args.ledger.as_uri() + "?mode=ro", uri=True)) as db:
        spending = db.execute("SELECT COALESCE(SUM(COALESCE(settled,reserved)),0), COUNT(*) FROM o4a_money").fetchone()
    write(args.run_dir / "TERMINAL.json", {
        "slots_recorded": len(suffix), "provider_attempts": spending[1],
        "peak_priced_new_charge_upper_bound_cny_units": spending[0], "o3": result,
        "disposition": "SUFFIX_COMPLETE" if complete and "by_size" in result else "CLOSED_INCOMPLETE",
        "wp7": "NOT_STARTED",
    })


if __name__ == "__main__":
    os.umask(0o077)
    main()

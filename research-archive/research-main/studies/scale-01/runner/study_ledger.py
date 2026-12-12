"""Durable SCALE-01 admission and provider-usage accounting."""
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import sqlite3


CAP = 250_000_000
FLASH_INPUT_BOUND = 1_048_576


class BudgetExhausted(RuntimeError):
    pass


class LedgerHold(RuntimeError):
    pass


class StudyLedger:
    @classmethod
    def initialize(cls, path, identity):
        # Initialization is operator-only. Execution cannot silently start
        # another ledger when the existing one is missing.
        if not isinstance(identity, str) or not identity:
            raise ValueError("LEDGER_ID_REQUIRED")
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
                CREATE TABLE study (id TEXT NOT NULL, cap INTEGER NOT NULL);
                CREATE TABLE attempts (
                    id INTEGER PRIMARY KEY, stage TEXT NOT NULL,
                    registration TEXT NOT NULL, request_hash TEXT NOT NULL,
                    reserved INTEGER NOT NULL, status TEXT NOT NULL,
                    response_hash TEXT, total INTEGER, usage_json TEXT
                );
            """)
            db.execute("INSERT INTO study VALUES (?, ?)", (identity, CAP))
        return cls(path, identity)

    def __init__(self, path, identity):
        self.path = Path(path).resolve()
        self.identity = identity
        self.available()

    @contextmanager
    def _write(self):
        try:
            with closing(sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True)) as db:
                db.execute("PRAGMA synchronous=FULL")
                db.execute("BEGIN IMMEDIATE")
                if db.execute("SELECT id, cap FROM study").fetchall() != [(self.identity, CAP)]:
                    raise LedgerHold("STUDY_LEDGER_IDENTITY_MISMATCH")
                yield db
                db.commit()
        except sqlite3.Error:
            raise LedgerHold("STUDY_LEDGER_DATABASE_UNAVAILABLE") from None

    @staticmethod
    def _remaining(db):
        if db.execute("SELECT 1 FROM attempts WHERE status != 'settled' LIMIT 1").fetchone():
            raise LedgerHold("UNRESOLVED_PROVIDER_ATTEMPT")
        spent = db.execute("SELECT COALESCE(SUM(total),0) FROM attempts").fetchone()[0]
        return CAP - spent

    def available(self):
        with self._write() as db:
            return self._remaining(db)

    def reserve(self, stage, registration, request_hash, bound):
        if type(bound) is not int or not 0 < bound <= CAP:
            raise LedgerHold("UNKNOWN_REQUEST_TOKEN_BOUND")
        with self._write() as db:
            if self._remaining(db) < bound:
                raise BudgetExhausted("STUDY_BUDGET_INSUFFICIENT")
            return db.execute("INSERT INTO attempts (stage,registration,request_hash,reserved,status) "
                              "VALUES (?,?,?,?,'reserved')",
                              (stage, registration, request_hash, bound)).lastrowid

    def settle(self, attempt, response_hash, usage):
        total = usage.get("total") if usage else None
        if type(total) is not int or total < 0:
            total = None
        with self._write() as db:
            row = db.execute("SELECT reserved FROM attempts WHERE id=? AND status='reserved'",
                             (attempt,)).fetchone()
            if row is None:
                raise LedgerHold("RESERVATION_NOT_OUTSTANDING")
            status = "unknown" if total is None else "overrun" if total > row[0] else "settled"
            db.execute("UPDATE attempts SET response_hash=?,total=?,usage_json=?,status=? WHERE id=?",
                       (response_hash, total, json.dumps(usage), status, attempt))
        if status != "settled":
            raise LedgerHold("PROVIDER_USAGE_" + status.upper())

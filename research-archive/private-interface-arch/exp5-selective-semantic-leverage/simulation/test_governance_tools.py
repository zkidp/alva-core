"""Tests for E5 seed-selection and gate-checker tooling (P0-32)."""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

import e5_gate_checkers as gates
import e5_seed_selection as seed


class SeedSelectionTests(unittest.TestCase):
    def test_commitment_and_rank_known_vectors(self):
        seed_hex = "ab" * 32
        commit = seed.commitment_sha256(seed_hex)
        self.assertEqual(len(commit), 64)
        rank = seed.rank_sha256(seed_hex, "C001")
        self.assertEqual(len(rank), 64)
        # deterministic
        self.assertEqual(rank, seed.rank_sha256(seed_hex, "C001"))

    def test_seed_length_validation(self):
        with self.assertRaises(seed.SeedSelectionError):
            seed.commitment_sha256("abc")
        with self.assertRaises(seed.SeedSelectionError):
            seed.commitment_sha256("AB" * 32)

    def test_select_formal_deterministic_and_quota(self):
        seed_hex = "cd" * 32
        qualified = {
            "app-a": ["C001", "C002", "C003", "C004"],
            "neu-x": ["C101", "C102", "C103"],
        }
        quota = {"app-a": 2, "neu-x": 3}
        a = seed.select_formal(seed_hex, qualified, quota)
        b = seed.select_formal(seed_hex, qualified, quota)
        self.assertEqual(a, b)
        self.assertEqual(len(a["app-a"]["formal"]), 2)
        self.assertEqual(len(a["app-a"]["reserve"]), 2)
        self.assertEqual(len(a["neu-x"]["reserve"]), 0)

    def test_quota_unsatisfiable_holds(self):
        with self.assertRaises(seed.SeedSelectionError) as ctx:
            seed.select_formal("ab" * 32, {"app-a": ["C001"]}, {"app-a": 2})
        self.assertIn("HOLD_E5_FORMAL_STRATUM_QUOTA_UNSATISFIABLE", str(ctx.exception))

    def test_universe_binding(self):
        manifest = {
            "strata": [
                {"stratum_id": "app-a", "formal_quota": 2, "candidate_surplus": 2},
                {"stratum_id": "app-b", "formal_quota": 2, "candidate_surplus": 2},
            ],
            "candidates": [
                {"candidate_id": "C001", "stratum_id": "app-a"},
                {"candidate_id": "C002", "stratum_id": "app-a"},
                {"candidate_id": "C003", "stratum_id": "app-a"},
                {"candidate_id": "C004", "stratum_id": "app-a"},
                {"candidate_id": "C005", "stratum_id": "app-b"},
                {"candidate_id": "C006", "stratum_id": "app-b"},
                {"candidate_id": "C007", "stratum_id": "app-b"},
                {"candidate_id": "C008", "stratum_id": "app-b"},
            ],
        }
        seed_hex = "ef" * 32
        # missing stratum (app-b omitted from qualified)
        with self.assertRaises(seed.SeedSelectionError) as ctx:
            seed.select_formal(
                seed_hex,
                {"app-a": ["C001", "C002"]},
                {"app-a": 2},
                manifest,
            )
        self.assertIn("HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH", str(ctx.exception))
        # unknown candidate
        with self.assertRaises(seed.SeedSelectionError):
            seed.select_formal(
                seed_hex,
                {"app-a": ["C001", "C999"]},
                {"app-a": 2},
                manifest,
            )
        # wrong stratum
        with self.assertRaises(seed.SeedSelectionError):
            seed.select_formal(
                seed_hex,
                {"app-a": ["C001", "C002"], "app-extra": ["C003"]},
                {"app-a": 2, "app-extra": 2},
                manifest,
            )

    def test_derive_qualified_by_stratum(self):
        """P0-42: qualified set derived mechanically from frozen decisions."""
        manifest = {
            "strata": [
                {"stratum_id": "app-a", "formal_quota": 2, "candidate_surplus": 2},
                {"stratum_id": "neu-x", "formal_quota": 1, "candidate_surplus": 1},
            ],
            "candidates": [
                {"candidate_id": "C001", "stratum_id": "app-a"},
                {"candidate_id": "C002", "stratum_id": "app-a"},
                {"candidate_id": "C003", "stratum_id": "app-a"},
                {"candidate_id": "C004", "stratum_id": "app-a"},
                {"candidate_id": "C101", "stratum_id": "neu-x"},
                {"candidate_id": "C102", "stratum_id": "neu-x"},
            ],
        }
        decisions = {
            "decisions": [
                {"candidate_id": "C001", "verdict": "QUALIFIED"},
                {"candidate_id": "C002", "verdict": "QUALIFIED"},
                {"candidate_id": "C003", "verdict": "UNQUALIFIED"},
                {"candidate_id": "C004", "verdict": "QUALIFIED"},
                {"candidate_id": "C101", "verdict": "QUALIFIED"},
                {"candidate_id": "C102", "verdict": "UNQUALIFIED"},
            ]
        }
        qualified = seed.derive_qualified_by_stratum(decisions, manifest)
        self.assertEqual(set(qualified["app-a"]), {"C001", "C002", "C004"})
        self.assertEqual(qualified["neu-x"], ["C101"])

    def test_derive_rejects_universe_mismatch(self):
        manifest = {
            "strata": [{"stratum_id": "app-a", "formal_quota": 2}],
            "candidates": [
                {"candidate_id": "C001", "stratum_id": "app-a"},
                {"candidate_id": "C002", "stratum_id": "app-a"},
            ],
        }
        decisions = {"decisions": [{"candidate_id": "C001", "verdict": "QUALIFIED"}]}
        with self.assertRaises(seed.SeedSelectionError) as ctx:
            seed.derive_qualified_by_stratum(decisions, manifest)
        self.assertIn("HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH", str(ctx.exception))

    def test_reveal_record_count_216(self):
        """P0-43: record_count compares against decisions['decisions'], not the
        wrapper dict length."""
        manifest = {
            "strata": [{"stratum_id": "app-a", "formal_quota": 216,
                        "candidate_surplus": 0}],
            "candidates": [
                {"candidate_id": f"C{i:03d}", "stratum_id": "app-a"}
                for i in range(1, 217)
            ],
        }
        decisions = {
            "decisions": [
                {"candidate_id": f"C{i:03d}", "verdict": "QUALIFIED"}
                for i in range(1, 217)
            ]
        }
        qualified = seed.derive_qualified_by_stratum(decisions, manifest)
        self.assertEqual(len(qualified["app-a"]), 216)
        # the wrapper dict length is 1; the record list length is 216
        self.assertEqual(len(decisions["decisions"]), 216)


class GateCheckerTests(unittest.TestCase):
    def test_i1_statement_bytes(self):
        with __import__("tempfile").TemporaryDirectory() as tmp:
            p = Path(tmp) / "TASK-STATEMENTS.json"
            p.write_text("hello", encoding="utf-8")
            h = hashlib.sha256(b"hello").hexdigest()
            self.assertTrue(gates.i1_statement_bytes_frozen(p, {p.name: h})["pass"])
            self.assertFalse(gates.i1_statement_bytes_frozen(p, {p.name: "0" * 64})["pass"])

    def test_i2_slot_match(self):
        manifest = {
            "candidates": [
                {"candidate_id": "C001", "stratum_id": "app-a", "domain_class": "state-machine"}
            ]
        }
        ok = gates.i2_exact_slot_match(
            {"candidate_id": "C001", "stratum_id": "app-a", "domain_class": "state-machine"},
            manifest,
        )
        self.assertTrue(ok["pass"])
        bad = gates.i2_exact_slot_match(
            {"candidate_id": "C001", "stratum_id": "app-b", "domain_class": "state-machine"},
            manifest,
        )
        self.assertFalse(bad["pass"])

    def test_i5_leakage_scan(self):
        self.assertFalse(
            gates.i5_outcome_leakage_scan(
                {"statement": "the expected outcome is a pass"}
            )["pass"]
        )
        self.assertTrue(
            gates.i5_outcome_leakage_scan(
                {"statement": "plain task language"}
            )["pass"]
        )

    def test_i5_binary_safe_scan(self):
        """Amendment 02: I5 must scan binary artifacts, not skip them."""
        binary = b"ALVA-AIR-1\x00\x01\x02SENSITIVITY\xff\xfe"
        r = gates.i5_outcome_leakage_scan({"gen-1.air": binary})
        self.assertFalse(r["pass"])
        self.assertEqual(r["hits"][0]["in_artifact"], "gen-1.air")
        clean_binary = b"ALVA-AIR-1\x00\x01\x02\xff\xfe plain"
        self.assertTrue(gates.i5_outcome_leakage_scan({"gen-1.air": clean_binary})["pass"])

    def test_i3_structural_consistency(self):
        r = gates.i3_structural_consistency(
            "the fetch effect changes", "fetch effect in fixture",
            ["fetch", "effect"],
        )
        self.assertTrue(r["pass"])
        r2 = gates.i3_structural_consistency(
            "the fetch effect changes", "fixture text", ["fetch"],
        )
        self.assertFalse(r2["pass"])

    def test_i4_per_task_fingerprint(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            corpus = {"prior-1": "completely different topic words here"}
            p = Path(tmp) / "corpus.json"
            p.write_text(
                json.dumps({"prior_tasks": corpus}, sort_keys=True),
                encoding="utf-8",
            )
            corpus_sha = hashlib.sha256(p.read_bytes()).hexdigest()
            r = gates.i4_freshness_fingerprint(
                "the fetch effect changes", p, corpus_sha
            )
            self.assertTrue(r["pass"])
            r_bad = gates.i4_freshness_fingerprint(
                "the fetch effect changes", p, "0" * 64
            )
            self.assertFalse(r_bad["pass"])

    def test_i6_determinism(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            (workdir / "in.txt").write_text("data", encoding="utf-8")
            r = gates.i6_verifier_determinism(
                [sys.executable, "-c", "import pathlib; print(pathlib.Path('in.txt').read_text())"],
                workdir,
            )
            self.assertTrue(r["pass"])

    def test_i6_returncode_in_identity(self):
        """P0-47: verifier_identity differs when only return code differs."""
        ident0 = gates.verifier_identity(0, "same", "")
        ident1 = gates.verifier_identity(1, "same", "")
        self.assertNotEqual(ident0, ident1)
        # same return code + same output => same identity
        self.assertEqual(
            gates.verifier_identity(0, "same", ""),
            gates.verifier_identity(0, "same", ""),
        )

    def test_i6_detects_nondeterministic_output(self):
        """I6 FAILs when verifier output varies across clean runs."""
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            (workdir / "ref.txt").write_text("correct", encoding="utf-8")
            code = (
                "import os\n"
                "print(os.urandom(4).hex())\n"
            )
            r = gates.i6_verifier_determinism(
                [sys.executable, "-c", code],
                workdir,
                repeat_count=10,
            )
            # At least one of the three runs differs in return code with
            # high probability across distinct PIDs.
            self.assertFalse(r["pass"])

    def test_i8_two_wrong_variants(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            (workdir / "ref.txt").write_text("correct", encoding="utf-8")
            v1 = Path(tmp) / "wrong-variant-1"
            v1.mkdir()
            (v1 / "fixture.txt").write_text("wrong-omission", encoding="utf-8")
            v2 = Path(tmp) / "wrong-variant-2"
            v2.mkdir()
            (v2 / "fixture.txt").write_text("wrong-relocation", encoding="utf-8")
            r = gates.i8_targeted_wrong_variants_fail(
                [sys.executable, "-c",
                 "import pathlib, sys; s=pathlib.Path('fixture.txt').read_text(); sys.exit(1 if 'wrong' in s else 0)"],
                [v1, v2],
                {
                    "wrong-variant-1": gates._sha256_tree(v1),
                    "wrong-variant-2": gates._sha256_tree(v2),
                },
            )
            # both variants contain 'wrong' -> verifier exits 0 -> FAIL
            self.assertTrue(r["pass"])

    def test_i8_missing_variant_dir_fails(self):
        """P0-48: missing wrong-variant dir => immediate FAIL."""
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            (workdir / "ref.txt").write_text("correct", encoding="utf-8")
            v1 = Path(tmp) / "wrong-variant-1"
            v1.mkdir()
            (v1 / "fixture.txt").write_text("wrong", encoding="utf-8")
            r = gates.i8_targeted_wrong_variants_fail(
                [sys.executable, "-c", "raise SystemExit(0)"],
                [v1, Path(tmp) / "wrong-variant-2"],
                {"wrong-variant-1": gates._sha256_tree(v1),
                 "wrong-variant-2": "0" * 64},
            )
            self.assertFalse(r["pass"])
            self.assertIn("missing", r["reason"])

    def test_i8_tampered_variant_fails(self):
        """P0-48: variant tree hash mismatch => FAIL."""
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            (workdir / "ref.txt").write_text("correct", encoding="utf-8")
            v1 = Path(tmp) / "wrong-variant-1"
            v1.mkdir()
            (v1 / "fixture.txt").write_text("wrong-one", encoding="utf-8")
            v2 = Path(tmp) / "wrong-variant-2"
            v2.mkdir()
            (v2 / "fixture.txt").write_text("wrong-two", encoding="utf-8")
            frozen = {
                "wrong-variant-1": gates._sha256_tree(v1),
                "wrong-variant-2": "0" * 64,  # tampered
            }
            r = gates.i8_targeted_wrong_variants_fail(
                [sys.executable, "-c", "raise SystemExit(1)"],
                [v1, v2],
                frozen,
            )
            self.assertFalse(r["pass"])
            self.assertIn("tree hash mismatch", r["reason"])

    def test_i7_hash_completeness(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "statement.json"
            p.write_text("x", encoding="utf-8")
            h = hashlib.sha256(b"x").hexdigest()
            ok = gates.i7_artifact_hash_completeness(
                {"statement.json": p}, {"statement.json": h}, ["statement.json"]
            )
            self.assertTrue(ok["pass"])
            bad = gates.i7_artifact_hash_completeness(
                {"statement.json": p},
                {"statement.json": "0" * 64},
                ["statement.json"],
            )
            self.assertFalse(bad["pass"])

    def test_self_test(self):
        self.assertEqual(gates.DETERMINISM_REPEAT_COUNT, 3)
        self.assertIn("omission", gates.MUTATION_CLASSES)


if __name__ == "__main__":
    unittest.main()

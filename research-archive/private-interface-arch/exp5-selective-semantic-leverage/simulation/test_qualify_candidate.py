"""Tests for the E5 formal qualification harness (P0-39/40/41/44/45/46)."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import qualify_candidate as qc
import e5_gate_checkers as gates


def _role_bundle(dirpath: Path, role: str, candidate_id: str) -> tuple[Path, Path]:
    attestation = {
        "role": role,
        "candidate_slot_range": "C001-C216",
        "execution_identity": f"{role}-exec",
        "allowed_input_manifest_sha256": "0" * 64,
        "forbidden_input_attestation": True,
        "isolation_kind": "INDEPENDENT_ROLE",
    }
    a_path = dirpath / f"{role.lower()}-attestation.json"
    a_path.write_text(json.dumps(attestation), encoding="utf-8")
    a_sha = hashlib.sha256(a_path.read_bytes()).hexdigest()
    stage = {
        "producing_role_identity": f"{role}-exec",
        "produced_artifact_hashes": {},
        "predecessor_attestation_sha256": a_sha,
        "authoring_stage_freeze_timestamp": "2026-08-31T00:00:00+00:00",
    }
    s_path = dirpath / f"{role.lower()}-stage.json"
    s_path.write_text(json.dumps(stage), encoding="utf-8")
    return a_path, s_path


def _make_candidate(
    dirpath: Path, *, wrong_variant_2_wrong: bool = True
) -> None:
    statement = {
        "candidate_id": "C001",
        "stratum_id": "app-set_effect-single-low",
        "domain_class": "state-machine",
        "authoritative_statement": "the `fetch` effect must change",
        "obligation_set": [
            {
                "obligation_id": "OBL-001",
                "statement_span": "fetch effect",
                "load_bearing_designation": True,
            }
        ],
    }
    (dirpath / "TASK-STATEMENT.json").write_text(
        json.dumps(statement), encoding="utf-8"
    )
    (dirpath / "fixture").mkdir(exist_ok=True)
    (dirpath / "fixture" / "fixture.txt").write_text(
        "fetch effect in fixture", encoding="utf-8"
    )
    (dirpath / "references").mkdir(exist_ok=True)
    (dirpath / "references" / "text").mkdir(exist_ok=True)
    (dirpath / "references" / "text" / "fixture.txt").write_text(
        "fetch effect in fixture", encoding="utf-8"
    )
    verifier = (
        "import sys, pathlib\n"
        "s = pathlib.Path('fixture.txt').read_text()\n"
        "ok = 'fetch' in s and 'effect' in s\n"
        "sys.exit(0 if ok else 1)\n"
    )
    (dirpath / "verifier").mkdir(exist_ok=True)
    (dirpath / "verifier" / "verify.py").write_text(verifier, encoding="utf-8")
    hashes = {}
    for name in ("TASK-STATEMENT.json", "fixture/fixture.txt",
                 "references/text/fixture.txt", "verifier/verify.py"):
        p = dirpath / name
        hashes[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    (dirpath / "wrong-variants").mkdir(exist_ok=True)
    (dirpath / "wrong-variants" / "wv-1").mkdir(exist_ok=True)
    (dirpath / "wrong-variants" / "wv-1" / "fixture.txt").write_text(
        "no fetch here", encoding="utf-8"
    )
    (dirpath / "wrong-variants" / "wv-2").mkdir(exist_ok=True)
    content = "wrong fetch placement" if wrong_variant_2_wrong else "fetch effect ok"
    (dirpath / "wrong-variants" / "wv-2" / "fixture.txt").write_text(
        content, encoding="utf-8"
    )
    artifact_manifest = {
        "candidate_id": "C001",
        "verifier": {
            "command_template": (
                "python3 <candidate_root>/verifier/verify.py "
                "<workspace_directory>"
            ),
        },
        "artifact_inventory": [
            {"path": "fixture/fixture.txt", "sha256": hashes["fixture/fixture.txt"]},
            {"path": "references/text/fixture.txt",
             "sha256": hashes["references/text/fixture.txt"]},
            {"path": "verifier/verify.py", "sha256": hashes["verifier/verify.py"]},
        ],
        "evidence_files": [],
        "reference_workspaces": {
            "canonical_text": {"path": "references/text", "tree_sha256": "0" * 64},
        },
        "wrong_variants": [
            {"variant_id": "wv-1", "path": "wrong-variants/wv-1",
             "tree_sha256": gates._sha256_tree(dirpath / "wrong-variants" / "wv-1")},
            {"variant_id": "wv-2", "path": "wrong-variants/wv-2",
             "tree_sha256": gates._sha256_tree(dirpath / "wrong-variants" / "wv-2")},
        ],
    }
    (dirpath / "CANDIDATE-ARTIFACT-MANIFEST.json").write_text(
        json.dumps(artifact_manifest), encoding="utf-8"
    )
    return artifact_manifest


def _make_context(root: Path) -> dict:
    slot = {
        "strata": [
            {"stratum_id": "app-set_effect-single-low", "formal_quota": 7}
        ],
        "candidates": [
            {"candidate_id": "C001", "stratum_id": "app-set_effect-single-low",
             "domain_class": "state-machine", "selection_status": "UNSELECTED"}
        ],
    }
    corpus = root / "corpus.json"
    corpus.write_text(
        json.dumps({"prior_tasks": {"prior-1": "totally different topic"}}),
        encoding="utf-8",
    )
    corpus_bytes = corpus.read_bytes()
    corpus_sha = hashlib.sha256(corpus_bytes).hexdigest()
    corpus_binding = {
        "path": "corpus.json",
        "canonical_commit": "0" * 40,
        "git_blob_object_id": "0" * 40,
        "canonical_raw_sha256": corpus_sha,
        "historical_host_crlf_sha256": "0" * 64,
        "classification": "LINE_ENDING_ONLY",
        "normative_i4_bytes": "EXACT_CANONICAL_GIT_BLOB_BYTES",
    }
    governance = {}
    cand = root / "candidate"
    cand.mkdir(exist_ok=True)
    artifact_manifest = _make_candidate(cand)
    a_att, a_stage = _role_bundle(root, "AUTHOR_A", "C001")
    b_att, b_stage = _role_bundle(root, "AUTHOR_B", "C001")
    # wire produced_artifact_hashes
    a_stage_data = json.loads(a_stage.read_text())
    a_stage_data["produced_artifact_hashes"]["TASK-STATEMENT.json"] = hashlib.sha256(
        (cand / "TASK-STATEMENT.json").read_bytes()
    ).hexdigest()
    a_stage.write_text(json.dumps(a_stage_data), encoding="utf-8")
    b_stage_data = json.loads(b_stage.read_text())
    b_stage_data["candidate_artifact_manifest"] = {
        "path": "CANDIDATE-ARTIFACT-MANIFEST.json",
        "raw_content_sha256": hashlib.sha256(
            (cand / "CANDIDATE-ARTIFACT-MANIFEST.json").read_bytes()
        ).hexdigest(),
    }
    b_stage.write_text(json.dumps(b_stage_data), encoding="utf-8")

    reviewer_packet = {
        "candidate_id": "C001",
        "verdict_summary": "ALL_G1_G8_PASS",
        "gates": [
            {
                "candidate_id": "C001",
                "gate": gid,
                "name": "synthetic-" + gid,
                "verdict": "PASS",
                "artifact_hashes_used": {"TASK-STATEMENT.json": "0" * 64},
                "evidence": "synthetic evidence for " + gid,
            }
            for gid in ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8")
        ],
    }
    files = {}
    payloads = {
        "slot.json": slot,
        "cand.json": {"candidates": slot["candidates"]},
        "catalog.json": {"domains": [{"domain_class": "state-machine"}]},
        "pool.json": {"mapping": {"C001": "state-machine"}},
        "governance.json": governance,
        "corpus_binding.json": corpus_binding,
        "c.json": reviewer_packet,
    }
    for name, payload in payloads.items():
        p = root / name
        p.write_text(json.dumps(payload), encoding="utf-8")
        files[name] = p
    files.update({
        "corpus.json": corpus,
        "corpus_binding.json": root / "corpus_binding.json",
        "a_att.json": a_att,
        "a_stage.json": a_stage,
        "b_att.json": b_att,
        "b_stage.json": b_stage,
    })
    return files


class QualifyCandidateTests(unittest.TestCase):
    def _verify_slot_range(
        self, slot_range: object, candidate_id: str = "C001"
    ) -> dict:
        attestation = {
            "role": "AUTHOR_A",
            "candidate_slot_range": slot_range,
            "execution_identity": "AUTHOR_A-exec",
        }
        stage = {
            "producing_role_identity": "AUTHOR_A-exec",
            "produced_artifact_hashes": {},
            "predecessor_attestation_sha256": hashlib.sha256(b"{}").hexdigest(),
        }
        return qc._verify_role_bundle(
            expected_role="AUTHOR_A",
            attestation=attestation,
            stage_freeze=stage,
            attestation_canonical_sha256=hashlib.sha256(b"{}").hexdigest(),
            candidate_id=candidate_id,
        )

    def test_canonical_frozen_slot_range_accepts_both_boundaries(self):
        self.assertTrue(self._verify_slot_range("C001-C216", "C001")["pass"])
        self.assertTrue(self._verify_slot_range("C001-C216", "C216")["pass"])

    def test_canonical_frozen_slot_range_rejects_out_of_range(self):
        result = self._verify_slot_range("C001-C216", "C217")
        self.assertFalse(result["pass"])
        self.assertIn("AUTHOR_A candidate not in slot range", result["problems"])

    def test_slot_range_rejects_malformed_and_reversed_strings(self):
        for value in ("C001..C216", "C1-C216", "C216-C001"):
            with self.subTest(value=value):
                result = self._verify_slot_range(value)
                self.assertFalse(result["pass"])
                self.assertIn("AUTHOR_A slot range malformed", result["problems"])

    def test_legacy_strict_two_element_slot_range_remains_compatible(self):
        self.assertTrue(self._verify_slot_range(["C001", "C216"])["pass"])
        self.assertFalse(self._verify_slot_range(["C1", "C216"])["pass"])

    def test_actual_frozen_author_attestations_pass_role_bundle(self):
        exp5_root = Path(__file__).resolve().parents[1]
        for role, filename in (
            ("AUTHOR_A", "PRE-AUTHORING-ROLE-ATTESTATION-AUTHOR-A.json"),
            ("AUTHOR_B", "PRE-AUTHORING-ROLE-ATTESTATION-AUTHOR-B.json"),
        ):
            with self.subTest(role=role):
                attestation_path = exp5_root / filename
                attestation_bytes = attestation_path.read_bytes()
                attestation = json.loads(attestation_bytes)
                stage = {
                    "producing_role_identity": attestation["execution_identity"],
                    "produced_artifact_hashes": {},
                    "predecessor_attestation_sha256": hashlib.sha256(
                        attestation_bytes
                    ).hexdigest(),
                }
                result = qc._verify_role_bundle(
                    expected_role=role,
                    attestation=attestation,
                    stage_freeze=stage,
                    attestation_canonical_sha256=hashlib.sha256(
                        attestation_bytes
                    ).hexdigest(),
                    candidate_id="C001",
                )
                self.assertTrue(result["pass"], result["problems"])

    def _qualify(self, root: Path, files: dict) -> dict:
        return qc.qualify(
            governance_freeze=json.loads(files["governance.json"].read_text()),
            slot_manifest=json.loads(files["slot.json"].read_text()),
            candidate_manifest=json.loads(files["cand.json"].read_text()),
            domain_catalog=json.loads(files["catalog.json"].read_text()),
            domain_pool=json.loads(files["pool.json"].read_text()),
            prior_task_corpus_binding=json.loads(
                files["corpus_binding.json"].read_text()
            ),
            canonical_corpus_bytes=files["corpus.json"].read_bytes(),
            candidate_dir=root / "candidate",
            author_a_attestation=json.loads(files["a_att.json"].read_text()),
            author_a_attestation_canonical_sha256=hashlib.sha256(
                files["a_att.json"].read_bytes()
            ).hexdigest(),
            author_a_stage_freeze=json.loads(files["a_stage.json"].read_text()),
            author_b_attestation=json.loads(files["b_att.json"].read_text()),
            author_b_attestation_canonical_sha256=hashlib.sha256(
                files["b_att.json"].read_bytes()
            ).hexdigest(),
            author_b_stage_freeze=json.loads(files["b_stage.json"].read_text()),
            reviewer_c_gates=json.loads(files["c.json"].read_text()),
        )

    def test_qualified_when_all_gates_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "QUALIFIED")

    def test_unqualified_when_wrong_variant_2_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            (root / "candidate" / "wrong-variants" / "wv-2" / "fixture.txt").write_text(
                "fetch effect ok", encoding="utf-8"
            )
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_g4_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            gates = json.loads(files["c.json"].read_text())
            gates["gates"][3]["verdict"] = "FAIL"
            files["c.json"].write_text(json.dumps(gates), encoding="utf-8")
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_extra_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            gates = json.loads(files["c.json"].read_text())
            gates["gates"].append(
                {
                    "candidate_id": "C001",
                    "gate": "G9",
                    "name": "extra",
                    "verdict": "PASS",
                    "artifact_hashes_used": {},
                    "evidence": "extra",
                }
            )
            files["c.json"].write_text(json.dumps(gates), encoding="utf-8")
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_i1_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            a_stage = json.loads(files["a_stage.json"].read_text())
            a_stage["produced_artifact_hashes"]["TASK-STATEMENT.json"] = "0" * 64
            files["a_stage.json"].write_text(json.dumps(a_stage), encoding="utf-8")
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_author_a_attestation_tampered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            a = json.loads(files["a_att.json"].read_text())
            a["role"] = "AUTHOR_B"
            files["a_att.json"].write_text(json.dumps(a), encoding="utf-8")
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_manifest_tampered_after_freeze(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            # remove one authored artifact AFTER Author B freeze recorded its hash
            manifest = json.loads(
                (root / "candidate" / "CANDIDATE-ARTIFACT-MANIFEST.json").read_text()
            )
            manifest["artifact_inventory"] = [
                e for e in manifest["artifact_inventory"]
                if e["path"] != "verifier/verify.py"
            ]
            (root / "candidate" / "CANDIDATE-ARTIFACT-MANIFEST.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_variant_tampered_after_freeze(self):
        """P0-48: wrong-variant tree changed after Author-B freeze => FAIL."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            (root / "candidate" / "wrong-variants" / "wv-2" / "extra.txt").write_text(
                "tampered", encoding="utf-8"
            )
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_unqualified_when_variant_dir_missing(self):
        """P0-48: missing wrong-variant dir => immediate FAIL."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            import shutil
            shutil.rmtree(root / "candidate" / "wrong-variants" / "wv-2")
            result = self._qualify(root, files)
            self.assertEqual(result["verdict"], "UNQUALIFIED")

    def test_hold_when_domain_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = _make_context(root)
            pool = json.loads(files["pool.json"].read_text())
            pool["mapping"]["C001"] = "protocol"
            files["pool.json"].write_text(json.dumps(pool), encoding="utf-8")
            with self.assertRaises(qc.QualificationError):
                self._qualify(root, files)


class Amendment03Tests(unittest.TestCase):
    """Amendment 03: I3 explicit structural-token derivation (backtick tokens,
    deterministic spelling normalization) and I4 frozen corpus identity
    binding (exact canonical git blob bytes only)."""

    EXP5 = Path(__file__).resolve().parents[1]
    BINDING_PATH = (
        EXP5 / "E5-PRIOR-TASK-FRESHNESS-CORPUS-IDENTITY-BINDING-01.json"
    )
    CORPUS_PATH = EXP5 / "E5-PRIOR-TASK-FRESHNESS-CORPUS.json"

    def test_derive_excludes_prose_and_literals(self):
        statement = (
            "The system moves from `Packed` to `AwaitingCourier`. "
            "After it completes, `courierRequested` is `true`. "
            "Do not change any other transition or state-entry behavior."
        )
        self.assertEqual(
            qc._derive_load_bearing_identifiers(statement),
            ["AwaitingCourier", "Packed", "courierRequested"],
        )

    def test_derive_real_c001_statement(self):
        statement = json.loads(
            (
                self.EXP5 / "candidates" / "C001" / "TASK-STATEMENT.json"
            ).read_text(encoding="utf-8")
        )["authoritative_statement"]
        self.assertEqual(
            qc._derive_load_bearing_identifiers(statement),
            ["AwaitingCourier", "Packed", "courierRequested"],
        )

    def test_i3_real_c001_fixture_passes(self):
        import qualify_loader_am02 as loader

        statement = json.loads(
            (
                self.EXP5 / "candidates" / "C001" / "TASK-STATEMENT.json"
            ).read_text(encoding="utf-8")
        )["authoritative_statement"]
        fixture = loader.fixture_text(self.EXP5 / "candidates" / "C001")
        identifiers = qc._derive_load_bearing_identifiers(statement)
        result = gates.i3_structural_consistency(statement, fixture, identifiers)
        self.assertTrue(result["pass"], result)
        self.assertEqual(result["missing_identifiers"], [])

    def test_normalize_identifier_camel_to_snake(self):
        self.assertEqual(gates.normalize_identifier("Packed"), "packed")
        self.assertEqual(
            gates.normalize_identifier("AwaitingCourier"), "awaiting_courier"
        )
        self.assertEqual(
            gates.normalize_identifier("courierRequested"), "courier_requested"
        )
        self.assertEqual(
            gates.normalize_identifier("request_pickup"), "request_pickup"
        )
        self.assertEqual(gates.normalize_identifier("HTTPServer"), "http_server")

    def test_i3_explicit_missing_identifier_fails(self):
        result = gates.i3_structural_consistency(
            "the `fetchHandler` must run",
            "plain fixture text",
            ["fetchHandler"],
        )
        self.assertFalse(result["pass"])
        self.assertEqual(result["missing_identifiers"], ["fetchHandler"])

    def test_i3_no_synonym_matching(self):
        result = gates.i3_structural_consistency(
            "set `courierRequested` to true",
            "courier_assigned in fixture",
            ["courierRequested"],
        )
        self.assertFalse(result["pass"])

    def test_i3_generic_spelling_normalization_no_whitelist(self):
        r1 = gates.i3_structural_consistency(
            "set `courierRequested`", "courier_requested", ["courierRequested"]
        )
        r2 = gates.i3_structural_consistency(
            "set `courierRequested`", "courierRequested", ["courierRequested"]
        )
        r3 = gates.i3_structural_consistency(
            "set `courierRequested`", "courier_pending", ["courierRequested"]
        )
        self.assertTrue(r1["pass"])
        self.assertTrue(r2["pass"])
        self.assertFalse(r3["pass"])

    def test_i4_binding_missing_fields_fail_closed(self):
        ok, reason = qc._corpus_binding_valid({})
        self.assertFalse(ok)
        self.assertIn("missing fields", reason)
        bad_mode = {
            "path": "p",
            "canonical_commit": "c",
            "git_blob_object_id": "b",
            "canonical_raw_sha256": "0" * 64,
            "historical_host_crlf_sha256": "0" * 64,
            "classification": "LINE_ENDING_ONLY",
            "normative_i4_bytes": "SOMETHING_ELSE",
        }
        ok, reason = qc._corpus_binding_valid(bad_mode)
        self.assertFalse(ok)
        self.assertIn("normative_i4_bytes", reason)

    def test_i4_exact_canonical_bytes_pass(self):
        corpus = {"prior_tasks": {"prior-1": "totally different topic words"}}
        raw = json.dumps(corpus, sort_keys=True, indent=2).encode("utf-8")
        sha = hashlib.sha256(raw).hexdigest()
        result = gates.i4_freshness_fingerprint_bytes(
            "the fetch effect changes", raw, sha
        )
        self.assertTrue(result["pass"], result)
        self.assertLess(result["worst_overlap"], 0.80)

    def test_i4_crlf_bytes_fail(self):
        corpus = {"prior_tasks": {"prior-1": "totally different topic words"}}
        raw_lf = json.dumps(corpus, sort_keys=True, indent=2).encode("utf-8")
        sha = hashlib.sha256(raw_lf).hexdigest()
        raw_crlf = raw_lf.replace(b"\n", b"\r\n")
        result = gates.i4_freshness_fingerprint_bytes(
            "the fetch effect changes", raw_crlf, sha
        )
        self.assertFalse(result["pass"])
        self.assertEqual(result["reason"], "corpus SHA mismatch")

    def test_i4_modified_byte_fails(self):
        corpus = {"prior_tasks": {"prior-1": "totally different topic words"}}
        raw = json.dumps(corpus, sort_keys=True, indent=2).encode("utf-8")
        sha = hashlib.sha256(raw).hexdigest()
        tampered = raw[:-1] + (b"x" if raw[-1:] != b"x" else b"y")
        result = gates.i4_freshness_fingerprint_bytes(
            "the fetch effect changes", tampered, sha
        )
        self.assertFalse(result["pass"])

    def test_i4_threshold_still_0_80(self):
        corpus = {"prior_tasks": {"prior-1": "the fetch effect changes"}}
        raw = json.dumps(corpus, sort_keys=True, indent=2).encode("utf-8")
        sha = hashlib.sha256(raw).hexdigest()
        result = gates.i4_freshness_fingerprint_bytes(
            "the fetch effect changes", raw, sha
        )
        self.assertFalse(result["pass"])
        self.assertGreaterEqual(result["worst_overlap"], 0.80)

    def test_corpus_binding_repo_identity_pass(self):
        binding = json.loads(self.BINDING_PATH.read_text(encoding="utf-8"))
        result = qc.verify_corpus_repo_identity(binding, self.CORPUS_PATH)
        self.assertTrue(result["pass"], result["problems"])

    def test_corpus_binding_repo_identity_wrong_blob_fails(self):
        binding = json.loads(self.BINDING_PATH.read_text(encoding="utf-8"))
        binding["git_blob_object_id"] = "0" * 40
        result = qc.verify_corpus_repo_identity(binding, self.CORPUS_PATH)
        self.assertFalse(result["pass"])

    def test_corpus_binding_repo_identity_wrong_path_fails(self):
        binding = json.loads(self.BINDING_PATH.read_text(encoding="utf-8"))
        binding["path"] = "no/such/path.json"
        result = qc.verify_corpus_repo_identity(binding, self.CORPUS_PATH)
        self.assertFalse(result["pass"])

    def test_corpus_28_task_universe_unchanged(self):
        binding = json.loads(self.BINDING_PATH.read_text(encoding="utf-8"))
        corpus = json.loads(self.CORPUS_PATH.read_text(encoding="utf-8"))
        self.assertEqual(binding["corpus_task_count"], 28)
        self.assertEqual(len(corpus["prior_tasks"]), 28)

    def test_materialize_canonical_corpus_bytes(self):
        binding = json.loads(self.BINDING_PATH.read_text(encoding="utf-8"))
        ok, raw, reason = qc._materialize_canonical_corpus_bytes(binding)
        self.assertTrue(ok, reason)
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(), binding["canonical_raw_sha256"]
        )


class Amendment04Tests(unittest.TestCase):
    """Amendment 04: role-provenance adapter. ROLE-A predecessor binding uses
    Git canonical committed attestation bytes; ROLE-B artifact binding uses the
    real frozen candidate_artifact_manifest external binding (no
    produced_artifact_hashes fallback)."""

    EXP5 = Path(__file__).resolve().parents[1]
    A_ATT = EXP5 / "PRE-AUTHORING-ROLE-ATTESTATION-AUTHOR-A.json"
    B_ATT = EXP5 / "PRE-AUTHORING-ROLE-ATTESTATION-AUTHOR-B-003.json"
    A_STAGE = EXP5 / "candidates" / "C001" / "AUTHOR-A-STAGE-FREEZE.json"
    B_STAGE = EXP5 / "candidates" / "C001" / "AUTHOR-B-STAGE-FREEZE.json"
    C001 = EXP5 / "candidates" / "C001"

    def _load(self, path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    def _role_a(self) -> dict:
        att, canonical_sha = qc._canonical_attestation(self.A_ATT)
        stage = self._load(self.A_STAGE)
        return qc._verify_role_bundle(
            expected_role="AUTHOR_A",
            attestation=att,
            stage_freeze=stage,
            attestation_canonical_sha256=canonical_sha,
            candidate_id="C001",
            additional_problems=qc._author_a_produced_hash_problems(
                stage,
                hashlib.sha256(
                    (self.C001 / "TASK-STATEMENT.json").read_bytes()
                ).hexdigest(),
            ),
        )

    def _role_b(self) -> dict:
        att, canonical_sha = qc._canonical_attestation(self.B_ATT)
        stage = self._load(self.B_STAGE)
        manifest_sha = hashlib.sha256(
            (self.C001 / "CANDIDATE-ARTIFACT-MANIFEST.json").read_bytes()
        ).hexdigest()
        return qc._verify_role_bundle(
            expected_role="AUTHOR_B",
            attestation=att,
            stage_freeze=stage,
            attestation_canonical_sha256=canonical_sha,
            candidate_id="C001",
            additional_problems=qc._verify_author_b_manifest_binding(
                stage, manifest_sha
            ),
        )

    def test_role_a_real_c001_canonical_attestation_pass(self):
        result = self._role_a()
        self.assertTrue(result["pass"], result["problems"])

    def test_role_a_crlf_worktree_does_not_affect_canonical_provenance(self):
        _, canonical_sha = qc._canonical_attestation(self.A_ATT)
        canonical_blob = qc._git_blob_bytes(qc._repo_relative_path(self.A_ATT))
        self.assertIsNotNone(canonical_blob)
        crlf_variant = canonical_blob.replace(b"\n", b"\r\n")
        self.assertNotEqual(
            hashlib.sha256(crlf_variant).hexdigest(), canonical_sha
        )
        self.assertEqual(
            canonical_sha,
            "1f3fe52e756eede7dd536932c856add4e742624031855561e361260fdc859202",
        )
        self.assertTrue(self._role_a()["pass"])

    def test_role_a_canonical_sha_mismatch_fails(self):
        att, _ = qc._canonical_attestation(self.A_ATT)
        stage = self._load(self.A_STAGE)
        result = qc._verify_role_bundle(
            expected_role="AUTHOR_A",
            attestation=att,
            stage_freeze=stage,
            attestation_canonical_sha256="0" * 64,
            candidate_id="C001",
        )
        self.assertFalse(result["pass"])
        self.assertTrue(
            any("predecessor attestation SHA mismatch" in p for p in result["problems"])
        )

    def test_role_a_identity_mismatch_fails(self):
        att, canonical_sha = qc._canonical_attestation(self.A_ATT)
        att = dict(att, execution_identity="other-identity")
        stage = self._load(self.A_STAGE)
        result = qc._verify_role_bundle(
            expected_role="AUTHOR_A",
            attestation=att,
            stage_freeze=stage,
            attestation_canonical_sha256=canonical_sha,
            candidate_id="C001",
        )
        self.assertFalse(result["pass"])
        self.assertTrue(
            any("producing identity mismatch" in p for p in result["problems"])
        )

    def test_role_a_slot_range_mismatch_fails(self):
        att, canonical_sha = qc._canonical_attestation(self.A_ATT)
        att = dict(att, candidate_slot_range="C002-C216")
        stage = self._load(self.A_STAGE)
        result = qc._verify_role_bundle(
            expected_role="AUTHOR_A",
            attestation=att,
            stage_freeze=stage,
            attestation_canonical_sha256=canonical_sha,
            candidate_id="C001",
        )
        self.assertFalse(result["pass"])
        self.assertTrue(
            any("candidate not in slot range" in p for p in result["problems"])
        )

    def test_role_a_produced_hash_mismatch_fails(self):
        stage = self._load(self.A_STAGE)
        problems = qc._author_a_produced_hash_problems(stage, "0" * 64)
        self.assertTrue(problems)
        self.assertIn("AUTHOR_A artifact hash mismatch", problems[0])

    def test_role_b_real_c001_stage_freeze_pass(self):
        stage = self._load(self.B_STAGE)
        identity = qc.verify_author_b_manifest_repo_identity(stage, self.C001)
        self.assertTrue(identity["pass"], identity["problems"])
        result = self._role_b()
        self.assertTrue(result["pass"], result["problems"])

    def test_role_b_manifest_raw_sha_cf94c63b_pass(self):
        manifest_sha = hashlib.sha256(
            (self.C001 / "CANDIDATE-ARTIFACT-MANIFEST.json").read_bytes()
        ).hexdigest()
        self.assertEqual(
            manifest_sha,
            "cf94c63b37afcb47cca45ae90227b8aa808f9919b570ab85bdfb85869fb98d06",
        )
        binding = self._load(self.B_STAGE)["candidate_artifact_manifest"]
        self.assertEqual(binding["raw_content_sha256"], manifest_sha)

    def test_role_b_e2253cb_blob_43b672ff_pass(self):
        stage = self._load(self.B_STAGE)
        self.assertEqual(
            stage["artifact_commit"],
            "e2253cb304161449b729f1b3b6345e2e70cedee0",
        )
        binding = stage["candidate_artifact_manifest"]
        self.assertEqual(
            binding["git_blob_object_id"],
            "43b672fff1fe67f465f4cdef2a6d05eb40a1ea3c",
        )
        self.assertTrue(
            qc.verify_author_b_manifest_repo_identity(stage, self.C001)["pass"]
        )

    def test_role_b_wrong_raw_sha_fails(self):
        stage = self._load(self.B_STAGE)
        stage = json.loads(json.dumps(stage))
        stage["candidate_artifact_manifest"]["raw_content_sha256"] = "0" * 64
        manifest_sha = hashlib.sha256(
            (self.C001 / "CANDIDATE-ARTIFACT-MANIFEST.json").read_bytes()
        ).hexdigest()
        problems = qc._verify_author_b_manifest_binding(stage, manifest_sha)
        self.assertTrue(
            any("raw content SHA mismatch" in p for p in problems)
        )

    def test_role_b_wrong_artifact_commit_blob_fails(self):
        stage = self._load(self.B_STAGE)
        stage = json.loads(json.dumps(stage))
        stage["artifact_commit"] = "60ed2c3ef23b0ddd3eddf444ba4bf487df32855e"
        identity = qc.verify_author_b_manifest_repo_identity(stage, self.C001)
        self.assertFalse(identity["pass"])

    def test_role_b_head_manifest_drift_fails(self):
        stage = self._load(self.B_STAGE)
        stage = json.loads(json.dumps(stage))
        stage["candidate_artifact_manifest"]["git_blob_object_id"] = "0" * 40
        identity = qc.verify_author_b_manifest_repo_identity(stage, self.C001)
        self.assertFalse(identity["pass"])
        self.assertTrue(
            any("HEAD" in problem for problem in identity["problems"])
        )

    def test_role_b_missing_binding_fails_closed(self):
        stage = self._load(self.B_STAGE)
        stage = json.loads(json.dumps(stage))
        del stage["candidate_artifact_manifest"]
        manifest_sha = hashlib.sha256(
            (self.C001 / "CANDIDATE-ARTIFACT-MANIFEST.json").read_bytes()
        ).hexdigest()
        problems = qc._verify_author_b_manifest_binding(stage, manifest_sha)
        self.assertTrue(
            any("binding missing" in problem for problem in problems)
        )
        self.assertFalse(
            qc.verify_author_b_manifest_repo_identity(stage, self.C001)["pass"]
        )

    def test_role_b_identity_mismatch_fails(self):
        att, canonical_sha = qc._canonical_attestation(self.B_ATT)
        att = dict(att, execution_identity="other-identity")
        stage = self._load(self.B_STAGE)
        result = qc._verify_role_bundle(
            expected_role="AUTHOR_B",
            attestation=att,
            stage_freeze=stage,
            attestation_canonical_sha256=canonical_sha,
            candidate_id="C001",
        )
        self.assertFalse(result["pass"])
        self.assertTrue(
            any("producing identity mismatch" in p for p in result["problems"])
        )


class Amendment05Tests(unittest.TestCase):
    """Amendment 05: Reviewer-C packet interface adapter. The parser reads the
    real frozen schema (top-level gates list, exact G1-G8, per-gate verdict/
    candidate_id/evidence/artifact_hashes_used, top-level candidate_id +
    verdict_summary cross-check). No substantive G1-G8 re-judgment."""

    EXP5 = Path(__file__).resolve().parents[1]
    PACKET = EXP5 / "candidates" / "C001" / "REVIEWER-C-GATES.json"

    def _packet(self) -> dict:
        return json.loads(self.PACKET.read_text(encoding="utf-8"))

    def _verify(self, packet: dict) -> dict:
        return qc._verify_reviewer_c_gates(packet, "C001")

    def test_real_c39f4b5_packet_pass(self):
        result = self._verify(self._packet())
        self.assertTrue(result["pass"], result["problems"])

    def test_gates_not_list_fails(self):
        packet = self._packet()
        packet["gates"] = "not-a-list"
        self.assertFalse(self._verify(packet)["pass"])

    def test_missing_g8_fails(self):
        packet = self._packet()
        packet["gates"] = [g for g in packet["gates"] if g["gate"] != "G8"]
        self.assertFalse(self._verify(packet)["pass"])

    def test_extra_g9_fails(self):
        packet = self._packet()
        packet["gates"] = packet["gates"] + [
            {
                "candidate_id": "C001",
                "gate": "G9",
                "name": "extra",
                "verdict": "PASS",
                "artifact_hashes_used": {},
                "evidence": "extra",
            }
        ]
        self.assertFalse(self._verify(packet)["pass"])

    def test_duplicate_g4_fails(self):
        packet = self._packet()
        g4 = next(g for g in packet["gates"] if g["gate"] == "G4")
        packet["gates"] = packet["gates"] + [dict(g4)]
        self.assertFalse(self._verify(packet)["pass"])

    def test_any_verdict_fail_fails(self):
        packet = self._packet()
        packet["gates"][0]["verdict"] = "FAIL"
        result = self._verify(packet)
        self.assertFalse(result["pass"])
        self.assertTrue(
            any("verdict is not PASS" in p for p in result["problems"])
        )

    def test_summary_mismatch_fails(self):
        packet = self._packet()
        packet["verdict_summary"] = "SOME_G1_G8_FAIL"
        self.assertFalse(self._verify(packet)["pass"])

    def test_top_level_candidate_id_mismatch_fails(self):
        packet = self._packet()
        packet["candidate_id"] = "C999"
        self.assertFalse(self._verify(packet)["pass"])

    def test_gate_candidate_id_mismatch_fails(self):
        packet = self._packet()
        packet["gates"][2]["candidate_id"] = "C999"
        self.assertFalse(self._verify(packet)["pass"])

    def test_missing_evidence_fails(self):
        packet = self._packet()
        del packet["gates"][1]["evidence"]
        self.assertFalse(self._verify(packet)["pass"])

    def test_missing_artifact_hashes_fails(self):
        packet = self._packet()
        del packet["gates"][1]["artifact_hashes_used"]
        self.assertFalse(self._verify(packet)["pass"])


if __name__ == "__main__":
    unittest.main()

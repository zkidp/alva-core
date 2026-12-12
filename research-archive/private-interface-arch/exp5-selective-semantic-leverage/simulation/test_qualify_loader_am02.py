"""Tests for the qualification package-interface loader (amendment 02)."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import qualify_loader_am02 as loader


def _make_package(root: Path) -> None:
    """Build a minimal directory-based package mirroring the C001 shape."""
    manifest = {
        "candidate_id": "C001",
        "verifier": {
            "command_template": (
                "python3 <candidate_root>/verifier/verify.py "
                "<workspace_directory>"
            ),
        },
        "artifact_inventory": [
            {"path": "fixture/alva.toml", "sha256": "0" * 64},
            {"path": "fixture/src/mod.alva", "sha256": "1" * 64},
            {"path": "references/text/alva.toml", "sha256": "2" * 64},
            {"path": "references/text/src/mod.alva", "sha256": "3" * 64},
            {"path": "verifier/verify.py", "sha256": "4" * 64},
        ],
        "evidence_files": [
            {"path": "evidence/run.txt", "sha256": "5" * 64, "purpose": "run"},
        ],
        "reference_workspaces": {
            "canonical_text": {"path": "references/text", "tree_sha256": "a" * 64},
        },
        "wrong_variants": [
            {
                "variant_id": "wv-1",
                "path": "wrong-variants/wv-1",
                "tree_sha256": "b" * 64,
            },
            {
                "variant_id": "wv-2",
                "path": "wrong-variants/wv-2",
                "tree_sha256": "c" * 64,
            },
        ],
    }
    (root / "CANDIDATE-ARTIFACT-MANIFEST.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    (root / "fixture").mkdir()
    (root / "fixture" / "alva.toml").write_text("fixture toml", encoding="utf-8")
    (root / "fixture" / "src").mkdir()
    (root / "fixture" / "src" / "mod.alva").write_text("module", encoding="utf-8")
    (root / "references").mkdir()
    (root / "references" / "text").mkdir()
    (root / "references" / "text" / "alva.toml").write_text("text toml", encoding="utf-8")
    (root / "references" / "text" / "src").mkdir()
    (root / "references" / "text" / "src" / "mod.alva").write_text(
        "module", encoding="utf-8"
    )
    (root / "verifier").mkdir()
    (root / "verifier" / "verify.py").write_text("print('v')", encoding="utf-8")
    (root / "evidence").mkdir()
    (root / "evidence" / "run.txt").write_text("ok", encoding="utf-8")
    (root / "wrong-variants").mkdir()
    (root / "wrong-variants" / "wv-1").mkdir()
    (root / "wrong-variants" / "wv-1" / "x.txt").write_text("x1", encoding="utf-8")
    (root / "wrong-variants" / "wv-2").mkdir()
    (root / "wrong-variants" / "wv-2" / "x.txt").write_text("x2", encoding="utf-8")
    return manifest


class LoaderTests(unittest.TestCase):
    def test_derive_binding_from_directory_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_package(root)
            manifest = loader.load_manifest(root)
            binding = loader.derive_binding(manifest)
            self.assertEqual(binding["candidate_id"], "C001")
            self.assertEqual(len(binding["required_files"]), 5)
            self.assertEqual(len(binding["authored_artifacts"]), 6)
            self.assertEqual(
                binding["wrong_variant_dirs"],
                ["wrong-variants/wv-1", "wrong-variants/wv-2"],
            )
            self.assertIn("wrong-variants/wv-1", binding["wrong_variant_tree_hashes"])

    def test_to_wsl_path(self):
        p = Path(r"C:\Users\B\repo\cand")
        self.assertEqual(
            loader.to_wsl_path(p), "/mnt/c/Users/B/repo/cand"
        )

    def test_resolve_verifier_command_wsl(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_package(root)
            manifest = loader.load_manifest(root)
            binding = loader.derive_binding(manifest)
            canon = loader.canonical_text_workspace(manifest)
            cmd = loader.resolve_verifier_command(
                binding["verifier_command"], root, root / canon,
                include_workspace=False,
            )
            self.assertEqual(cmd[0], "wsl")
            self.assertTrue(any("verify.py" in c for c in cmd))
            self.assertNotIn("<workspace_directory>", cmd)

    def test_fixture_text_concatenated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_package(root)
            text = loader.fixture_text(root)
            self.assertIn("fixture toml", text)
            self.assertIn("module", text)

    def test_dry_validate_real_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_package(root)
            result = loader.dry_validate(root)
            self.assertEqual(result["status"], "INTERFACE_VALID")
            self.assertEqual(result["candidate_id"], "C001")
            self.assertEqual(len(result["derived_wrong_variant_dirs"]), 2)

    def test_wrong_variant_count_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = _make_package(root)
            manifest["wrong_variants"] = manifest["wrong_variants"][:1]
            (root / "CANDIDATE-ARTIFACT-MANIFEST.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )
            with self.assertRaises(loader.PackageInterfaceError):
                loader.derive_binding(loader.load_manifest(root))

    def test_self_entry_excluded_from_required_files(self):
        """Amendment 02: manifest self-entry (self:...) must not enter I7."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_package(root)
            manifest = loader.load_manifest(root)
            manifest["artifact_inventory"].append(
                {
                    "path": "CANDIDATE-ARTIFACT-MANIFEST.json",
                    "sha256": "self: bound externally at stage freeze",
                }
            )
            binding = loader.derive_binding(manifest)
            self.assertNotIn(
                "CANDIDATE-ARTIFACT-MANIFEST.json", binding["required_files"]
            )
            self.assertNotIn(
                "CANDIDATE-ARTIFACT-MANIFEST.json", binding["artifact_hashes"]
            )

    def test_resolve_uses_workspace_placeholder(self):
        """Amendment 02: WSL command cds to {WORKSPACE} replaced per run."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_package(root)
            manifest = loader.load_manifest(root)
            binding = loader.derive_binding(manifest)
            canon = loader.canonical_text_workspace(manifest)
            cmd = loader.resolve_verifier_command(
                binding["verifier_command"], root, root / canon,
                include_workspace=False,
            )
            joined = " ".join(cmd)
            self.assertEqual(cmd[0], "wsl")
            self.assertIn("bash", cmd)
            self.assertIn("{WORKSPACE}", joined)
            self.assertIn("verify.py", joined)

    def test_tree_hash_trailing_newline(self):
        """Amendment 02: tree hash uses trailing newline (matches C001)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            v = root / "variant"
            v.mkdir()
            (v / "a.txt").write_text("a", encoding="utf-8")
            import hashlib
            line = f"a.txt:{hashlib.sha256(b'a').hexdigest()}"
            expected = hashlib.sha256((line + "\n").encode()).hexdigest()
            import e5_gate_checkers as gates
            self.assertEqual(gates._sha256_tree(v), expected)


if __name__ == "__main__":
    unittest.main()

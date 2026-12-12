import ast
import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cl00_audit", HERE / "audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class AuditTests(unittest.TestCase):
    def test_no_generation_endpoint_or_generation_request(self):
        source = (HERE / "audit.py").read_text(encoding="utf-8")
        self.assertNotIn("/v1/responses\"", source)
        self.assertIn("/v1/responses/input_tokens", (HERE / "CONFIG.json").read_text())
        tree = ast.parse(source)
        urls = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
        self.assertFalse(any(value.rstrip("/").endswith("/responses") for value in urls))

    def test_five_frozen_count_payloads(self):
        source = (HERE / "audit.py").read_text(encoding="utf-8")
        for label in ("ALVA_FULL", "ALVA_SLICE", "DEV04_MAP", "PYTHON_FULL", "PYTHON_SLICE"):
            self.assertIn(label, source)

    def test_slice_is_analysis_only(self):
        config = json.loads((HERE / "CONFIG.json").read_text())
        self.assertTrue(config["reference_dependency_slice"]["analysis_only_never_model_visible"])


if __name__ == "__main__":
    unittest.main()

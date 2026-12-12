"""Synthetic tests for the P0-22 sensitivity config generator and harness."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import generate_sensitivity_config_am01 as gen
import run_sensitivity_am01 as runner
from power_simulation import Scenario, family_scenario


class SensitivityGeneratorTests(unittest.TestCase):
    def test_grid_size_and_layers(self):
        scenarios = gen.sensitivity_scenarios()
        gen.validate_grid(scenarios)
        self.assertEqual(len(scenarios), 216)
        ids = [s.scenario_id for s in scenarios]
        self.assertEqual(len(ids), len(set(ids)))
        kinds = {}
        for s in scenarios:
            kinds[s.kind] = kinds.get(s.kind, 0) + 1
        self.assertEqual(kinds, {"applicable": 204, "neutral": 12})

    def test_layer_counts(self):
        scenarios = gen.sensitivity_scenarios()
        counts = {"high": 0, "rot": 0, "icc": 0, "harm": 0, "asym": 0, "ceil": 0}
        for s in scenarios:
            sid = s.scenario_id
            if "-icc" in sid:
                counts["icc"] += 1
            elif "harm" in sid:
                counts["harm"] += 1
            elif "asym" in sid:
                counts["asym"] += 1
            elif "-offsetrot" in sid:
                counts["rot"] += 1
            elif "ceil" in sid:
                counts["ceil"] += 1
            elif s.heterogeneity == "high":
                counts["high"] += 1
        self.assertEqual(counts, {"high": 72, "rot": 48, "icc": 24,
                                  "harm": 18, "asym": 18, "ceil": 36})

    def test_selected_n_in_ids(self):
        scenarios = gen.sensitivity_scenarios()
        for s in scenarios:
            if s.kind == "applicable":
                self.assertEqual(sum(g.count for g in s.groups), 120)
            else:
                self.assertEqual(sum(g.count for g in s.groups), 48)

    def test_icc_rho_applied(self):
        scenarios = gen.sensitivity_scenarios()
        icc = [s for s in scenarios if "-icc" in s.scenario_id]
        self.assertEqual(len(icc), 24)
        self.assertTrue(all(s.rho in (0.05, 0.15) for s in icc))


class SensitivityRunnerTests(unittest.TestCase):
    def _freeze(self) -> dict:
        return {
            "status": "FROZEN",
            "applicable_selected_n": 120,
            "neutral_selected_n": 48,
        }

    def _size_record(self) -> dict:
        return {"status": "PASS", "observed_scenario_count": 594}

    def test_rotation_parsed(self):
        self.assertEqual(runner._rotation_from_id("x-offsetrot0"), 0)
        self.assertEqual(runner._rotation_from_id("x-offsetrot2"), 2)
        self.assertIsNone(runner._rotation_from_id("x-distributed"))

    def test_offset_rotation_dispatch(self):
        """P0-23: only -offsetrotN dispatches family_offset_rotation."""
        self.assertEqual(runner._rotation_from_id("power-...-offsetrot1"), 1)
        self.assertIsNone(runner._rotation_from_id("power-...-asym-rot1"))
        self.assertIsNone(runner._rotation_from_id("power-...-asym-rot2"))

    def test_bindings_reject_wrong_n(self):
        freeze = self._freeze()
        freeze["applicable_selected_n"] = 90
        with self.assertRaises(runner.SensitivityError):
            runner._verify_bindings(freeze, self._size_record())

    def test_smoke_run_small(self):
        # Verify the harness's scenario construction + rotation dispatch by
        # running the frozen simulator directly on one rotated scenario.
        scenario = family_scenario(
            "sens-test-offsetrot1",
            baseline=0.6,
            heterogeneity="low",
            n_per_family=4,
            pattern="distributed",
            overall_delta=0.15,
            studies=50,
            classification="sensitivity",
        )
        self.assertEqual(runner._rotation_from_id(scenario.scenario_id), 1)
        from power_simulation import run_scenario
        result = run_scenario(scenario, calibration_size=20000, family_offset_rotation=1)
        self.assertEqual(result["status"], "OK")
        # asym-rot must NOT dispatch family offset rotation
        asym = family_scenario(
            "sens-test-asym-rot2",
            baseline=0.6,
            heterogeneity="low",
            n_per_family=4,
            pattern="distributed",
            overall_delta=0.15,
            studies=50,
            classification="sensitivity",
        )
        self.assertIsNone(runner._rotation_from_id(asym.scenario_id))

    def test_authorization_verifier(self):
        """P0-24: authorization must match recomputed binding or HOLD."""
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            envlock = d / "envlock.json"
            envlock.write_text(
                json.dumps(runner._current_environment(), indent=2), encoding="utf-8"
            )
            paths = {}
            for name in (
                "harness", "simulator", "generator", "design", "config",
                "freeze", "size", "spec", "prereg",
            ):
                p = d / f"{name}.bin"
                p.write_bytes(b"test-bytes-" + name.encode())
                paths[name] = p
            paths["envlock"] = envlock
            binding = runner.build_run_binding(
                harness_path=paths["harness"],
                simulator_path=paths["simulator"],
                generator_path=paths["generator"],
                sensitivity_design_path=paths["design"],
                config_path=paths["config"],
                task_count_freeze_path=paths["freeze"],
                size_record_path=paths["size"],
                power_spec_path=paths["spec"],
                preregistration_path=paths["prereg"],
                environment_lock_path=paths["envlock"],
            )
            self.assertEqual(binding["phase"], "sensitivity")
            self.assertEqual(binding["expected_scenario_count"], 216)
            self.assertEqual(binding["selected_applicable_n"], 120)
            # valid authorization passes
            auth = dict(binding)
            auth["authorization"] = "E5_SENSITIVITY_AM01_AUTHORIZED"
            auth["status"] = "AUTHORIZED"
            auth_path = d / "auth.json"
            auth_path.write_text(json.dumps(auth), encoding="utf-8")
            runner._verify_authorization(auth_path, binding)
            # tampered config SHA must HOLD
            bad = dict(auth)
            bad["config_sha256"] = "0" * 64
            bad_path = d / "auth-bad.json"
            bad_path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(runner.SensitivityError) as ctx:
                runner._verify_authorization(bad_path, binding)
            self.assertIn("HOLD_E5_SENSITIVITY_AUTHORIZATION_BINDING_MISMATCH", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()

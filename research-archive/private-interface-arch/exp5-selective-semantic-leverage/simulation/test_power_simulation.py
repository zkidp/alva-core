from __future__ import annotations

import itertools
import json
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import power_simulation as ps


class ExactSignFlipTests(unittest.TestCase):
    def test_dynamic_program_matches_brute_force_exhaustively_to_four(self) -> None:
        for length in range(1, 5):
            for values in itertools.product((-3, -2, -1, 0, 1, 2, 3), repeat=length):
                self.assertEqual(
                    ps.exact_sign_flip_pvalue(values),
                    ps.brute_force_sign_flip_pvalue(values),
                    values,
                )

    def test_dynamic_program_matches_brute_force_for_each_count_to_twenty(self) -> None:
        rng = np.random.default_rng(20260830)
        for length in range(1, 21):
            values = rng.choice((-3, -2, -1, 1, 2, 3), size=length).tolist()
            self.assertEqual(sum(value != 0 for value in values), length)
            self.assertEqual(
                ps.exact_sign_flip_pvalue(values),
                ps.brute_force_sign_flip_pvalue(values),
                length,
            )

    def test_large_count_reference_convolution(self) -> None:
        rng = np.random.default_rng(20260831)
        for length in (21, 30, 72):
            values = rng.integers(-3, 4, size=length).tolist()
            observed = sum(values)
            magnitudes = [abs(value) for value in values if value]
            offset = sum(magnitudes)
            distribution = np.array([1], dtype=object)
            current_offset = 0
            for magnitude in magnitudes:
                nxt = np.zeros(len(distribution) + 2 * magnitude, dtype=object)
                nxt[: len(distribution)] += distribution
                nxt[2 * magnitude : 2 * magnitude + len(distribution)] += distribution
                distribution = nxt
                current_offset += magnitude
            upper = sum(
                count
                for index, count in enumerate(distribution)
                if index - current_offset >= observed
            )
            expected = upper / (2 ** len(magnitudes))
            self.assertEqual(ps.exact_sign_flip_pvalue(values), expected)

    def test_batch_matches_scalar(self) -> None:
        rng = np.random.default_rng(44)
        matrix = rng.integers(-3, 4, size=(200, 72), dtype=np.int16)
        batch = ps.exact_sign_flip_pvalues(matrix)
        scalar = np.array(
            [ps.exact_sign_flip_pvalue(row.tolist()) for row in matrix]
        )
        np.testing.assert_array_equal(batch, scalar)

    def test_all_zero_is_one(self) -> None:
        self.assertEqual(ps.exact_sign_flip_pvalue([0, 0, 0]), 1.0)


class CalibrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rng = np.random.default_rng(12345)

    def test_baseline_calibration(self) -> None:
        noise = self.rng.normal(0, 0.9, size=100_000)
        offsets = np.resize(np.array([-0.35, 0.0, 0.35]), noise.size)
        alpha = ps.calibrate_baseline(noise, offsets, 0.6)
        realized = np.mean(ps.logistic(alpha + offsets + noise))
        self.assertLess(abs(realized - 0.6), 1e-6)

    def test_zero_group_is_zero_on_probability_scale(self) -> None:
        p_text = ps.logistic(self.rng.normal(0.5, 1.0, size=100_000))
        treatment_noise = self.rng.normal(0, 0.9, size=100_000)
        calibration = ps.calibrate_effect_shift(
            "inactive", p_text, treatment_noise, 0.0
        )
        self.assertLess(abs(calibration.realized_delta), 1e-6)
        self.assertNotAlmostEqual(calibration.shift, 0.0, places=3)

    def test_positive_and_negative_groups_calibrate_separately(self) -> None:
        p_text = ps.logistic(self.rng.normal(-0.2, 0.8, size=100_000))
        treatment_noise = self.rng.normal(0, 0.5, size=100_000)
        positive = ps.calibrate_effect_shift("positive", p_text, treatment_noise, 0.15)
        negative = ps.calibrate_effect_shift("negative", p_text, treatment_noise, -0.15)
        self.assertLess(abs(positive.realized_delta - 0.15), 1e-6)
        self.assertLess(abs(negative.realized_delta + 0.15), 1e-6)

    def test_infeasible_target_reports_support(self) -> None:
        p_text = np.full(10_000, 0.95)
        treatment_noise = np.zeros(10_000)
        with self.assertRaises(ps.InfeasibleCalibration) as caught:
            ps.calibrate_effect_shift("too-high", p_text, treatment_noise, 0.10)
        self.assertLess(caught.exception.attainable_max, 0.051)


class GeneratorTests(unittest.TestCase):
    def test_family_targets(self) -> None:
        self.assertEqual(
            ps.family_targets("distributed", 0.15),
            {family: 0.15 for family in ps.FAMILIES},
        )
        two_family = ps.family_targets("two_family", 0.15, "migrate_signature")
        self.assertAlmostEqual(two_family["set_effect"], 0.225)
        self.assertAlmostEqual(two_family["rename_entity"], 0.225)
        self.assertEqual(two_family["migrate_signature"], 0.0)
        set_only = ps.family_targets("set_effect_only", 0.15)
        self.assertAlmostEqual(set_only["set_effect"], 0.45)
        self.assertEqual(set_only["rename_entity"], 0.0)
        self.assertEqual(set_only["migrate_signature"], 0.0)

    def test_serial_parallel_reproducibility(self) -> None:
        scenarios = ps.smoke_scenarios(studies=30)[:3]
        serial = ps.run_scenarios(scenarios, calibration_size=5_000, workers=1)
        parallel = ps.run_scenarios(scenarios, calibration_size=5_000, workers=2)
        self.assertEqual(serial, parallel)

    def test_weak_null_group_truth_is_zero_overall(self) -> None:
        scenario = ps.smoke_scenarios(studies=20)[1]
        result = ps.run_scenario(scenario, calibration_size=20_000)
        self.assertEqual(result["status"], "OK")
        self.assertLess(abs(result["realized_overall_delta"]), 0.001)
        self.assertLess(abs(result["realized_group_delta"]["rename-zero"]), 0.001)

    def test_sharp_null_uses_identical_task_probabilities(self) -> None:
        scenario = ps.smoke_scenarios(studies=20)[0]
        result = ps.run_scenario(scenario, calibration_size=5_000)
        self.assertEqual(result["status"], "OK")
        self.assertTrue(all(value == 0.0 for value in result["realized_group_delta"].values()))

    def test_beta_binomial_count_variance_matches_icc(self) -> None:
        rng = np.random.default_rng(998)
        p = np.full(200_000, 0.6)
        counts = ps.beta_binomial_counts(rng, p, replicates=3, rho=0.15)
        expected = 3 * 0.6 * 0.4 * (1 + 2 * 0.15)
        self.assertLess(abs(np.var(counts) - expected), 0.02)

    def test_duplicate_effect_group_names_fail(self) -> None:
        scenario = ps.Scenario(
            "duplicate",
            "size",
            0.6,
            "low",
            (
                ps.EffectGroup("same", "set_effect", 2, 0.0),
                ps.EffectGroup("same", "rename_entity", 2, 0.0),
            ),
            10,
        )
        with self.assertRaises(ValueError):
            scenario.validate()


class SizeGateTests(unittest.TestCase):
    @staticmethod
    def _binding() -> dict:
        return {
            "script_sha256": "script",
            "config_sha256": "config",
            "power_spec_sha256": "spec",
            "preregistration_sha256": "prereg",
            "environment_lock_sha256": "environment-lock",
            "expected_scenario_count": 1,
            "expected_studies_per_scenario": 100_000,
            "expected_calibration_size": 1_000_000,
            "environment": {"python": "frozen"},
        }

    @staticmethod
    def _result(estimate: float, low: float, high: float) -> dict:
        return {
            "scenario_id": "size",
            "status": "OK",
            "metrics": {
                "p_detection": {
                    "estimate": estimate,
                    "wilson_95": [low, high],
                }
            },
        }

    def test_size_gate_passes_nominal_result(self) -> None:
        result = ps._size_validation_summary(
            [self._result(0.049, 0.047, 0.051)], self._binding(), "results"
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["size_config_sha256"], "config")
        self.assertEqual(result["size_results_sha256"], "results")

    def test_size_gate_holds_inflated_result(self) -> None:
        result = ps._size_validation_summary(
            [self._result(0.060, 0.058, 0.062)], self._binding(), "results"
        )
        self.assertEqual(result["status"], "HOLD_E5_PRIMARY_TEST_WEAK_NULL_SIZE")


class AuthorizationTests(unittest.TestCase):
    @staticmethod
    def _binding() -> dict:
        return {field: f"value-{field}" for field in ps.BINDING_FIELDS}

    def test_full_mode_rejects_missing_authorization(self) -> None:
        missing = Path(__file__).parent / "fixtures" / "missing-authorization.json"
        self.assertFalse(missing.exists())
        with self.assertRaises(ps.SimulationError):
            ps._verify_full_authorization(missing)

    def test_full_mode_rejects_wrong_authorization(self) -> None:
        record = Path(__file__).parent / "fixtures" / "invalid-authorization.json"
        with self.assertRaises(ps.SimulationError):
            ps._verify_full_authorization(record, self._binding())

    def test_exact_authorization_binding_has_no_mismatch(self) -> None:
        binding = self._binding()
        self.assertEqual(ps._authorization_binding_mismatches(binding, binding), [])

    def test_exact_active_authorization_is_accepted(self) -> None:
        binding = self._binding()
        payload = {
            "authorization": ps.FULL_AUTHORIZATION,
            "status": "AUTHORIZED",
            **binding,
        }
        virtual_record = Path("virtual-authorization.json")
        with mock.patch.object(Path, "is_file", return_value=True), mock.patch.object(
            Path, "read_text", return_value=json.dumps(payload)
        ):
            self.assertEqual(
                ps._verify_full_authorization(virtual_record, binding), payload
            )

    def test_every_binding_field_is_enforced(self) -> None:
        binding = self._binding()
        for field in ps.BINDING_FIELDS:
            changed = dict(binding)
            changed[field] = f"different-{field}"
            self.assertEqual(
                ps._authorization_binding_mismatches(changed, binding), [field]
            )

    def test_environment_lock_matches_current_runtime(self) -> None:
        self.assertEqual(ps._load_environment_lock(), ps._current_environment())


if __name__ == "__main__":
    unittest.main()

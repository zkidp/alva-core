"""Synthetic fixtures for the P0-13 deterministic design selector.

These tests never use real OC outcomes; they construct synthetic result rows
that exercise every decision boundary in the frozen selection rules.
"""

from __future__ import annotations

import math
import unittest

import select_design as sd


Z = 1.959963984540054


def _metric(estimate: float, total: int = 20000, low=None, high=None) -> dict:
    if low is None or high is None:
        phat = estimate
        denom = 1.0 + Z * Z / total
        centre = (phat + Z * Z / (2.0 * total)) / denom
        radius = (
            Z
            * math.sqrt(phat * (1.0 - phat) / total + Z * Z / (4.0 * total * total))
            / denom
        )
        low = max(0.0, centre - radius)
        high = min(1.0, centre + radius)
    return {
        "successes": int(round(estimate * total)),
        "total": total,
        "estimate": estimate,
        "wilson_95": [low, high],
    }


def _power_row(
    per_family: int,
    baseline: int,
    het: str,
    delta: float,
    pattern: str,
    *,
    detection: float = 0.95,
    h1: float = 0.95,
    breadth: float = 0.95,
    status: str = "OK",
    realized_family_delta: dict | None = None,
    scenario_canonical: dict | None = None,
) -> dict:
    sign = "p" if delta >= 0 else "m"
    mag = f"{abs(delta):.2f}".replace(".", "")
    scenario_id = (
        f"power-n{per_family}-b{baseline}-{het}-d{sign}{mag}-{pattern}"
    )
    row: dict = {
        "scenario_id": scenario_id,
        "status": status,
        "metrics": {
            "p_detection": _metric(detection),
            "p_h1_pass": _metric(h1),
            "p_breadth_pass": _metric(breadth),
        },
    }
    if realized_family_delta is not None:
        row["realized_family_delta"] = realized_family_delta
    if scenario_canonical is not None:
        row["scenario"] = scenario_canonical
    return row


def _neutral_row(
    n_neutral: int,
    baseline: int,
    het: str,
    delta: float,
    *,
    safety_pass: float = 0.95,
    safety_fail: float = 0.05,
    status: str = "OK",
    scenario_canonical: dict | None = None,
) -> dict:
    sign = "p" if delta >= 0 else "m"
    mag = f"{abs(delta):.2f}".replace(".", "")
    scenario_id = (
        f"neutral-n{n_neutral}-b{baseline}-{het}-d{sign}{mag}"
    )
    row: dict = {
        "scenario_id": scenario_id,
        "status": status,
        "metrics": {
            "p_neutral_safety_pass": _metric(safety_pass),
            "p_neutral_safety_fail": _metric(safety_fail),
        },
    }
    if scenario_canonical is not None:
        row["scenario"] = scenario_canonical
    return row


def _canonical_for(row: dict) -> dict:
    parsed = sd.parse_scenario_id(row["scenario_id"])
    if parsed.kind == "applicable":
        per_family = parsed.total_n // 3
        baseline = int(round(parsed.baseline * 100))
        sign = "p" if parsed.delta >= 0 else "m"
        mag = f"{abs(parsed.delta):.2f}".replace(".", "")
        return {
            "scenario_id": row["scenario_id"],
            "kind": "applicable",
            "baseline": parsed.baseline,
            "heterogeneity": parsed.heterogeneity,
            "groups": [],
            "studies": 20_000,
            "replicates": 3,
            "rho": 0.0,
            "sharp_null": False,
            "classification": "core",
        }
    return {
        "scenario_id": row["scenario_id"],
        "kind": "neutral",
        "baseline": parsed.baseline,
        "heterogeneity": parsed.heterogeneity,
        "groups": [],
        "studies": 20_000,
        "replicates": 3,
        "rho": 0.0,
        "sharp_null": False,
        "classification": "core",
    }


def _core_power_rows(
    per_family: int,
    delta: float,
    *,
    detection: float = 0.95,
    h1: float = 0.95,
    breadth: float = 0.95,
) -> list[dict]:
    rows = []
    patterns = (
        "distributed",
        "two-inactive-set_effect",
        "two-inactive-rename_entity",
        "two-inactive-migrate_signature",
    )
    two_family_deltas = {
        "two-inactive-set_effect": {
            "rename_entity": 0.225,
            "migrate_signature": 0.225,
            "set_effect": 0.0,
        },
        "two-inactive-rename_entity": {
            "set_effect": 0.225,
            "migrate_signature": 0.225,
            "rename_entity": 0.0,
        },
        "two-inactive-migrate_signature": {
            "set_effect": 0.225,
            "rename_entity": 0.225,
            "migrate_signature": 0.0,
        },
    }
    for baseline in (40, 60, 80):
        for het in ("low", "e4_like"):
            for pattern in patterns:
                if pattern == "distributed":
                    realized = {
                        "set_effect": 0.15,
                        "rename_entity": 0.15,
                        "migrate_signature": 0.15,
                    }
                else:
                    realized = two_family_deltas[pattern]
                rows.append(
                    _power_row(
                        per_family,
                        baseline,
                        het,
                        delta,
                        pattern,
                        detection=detection,
                        h1=h1,
                        breadth=breadth,
                        realized_family_delta=realized,
                    )
                )
    return rows


def _set_only_rows(
    per_family: int,
    delta: float,
    *,
    breadth: float,
) -> list[dict]:
    rows = []
    for baseline in (40, 60, 80):
        for het in ("low", "e4_like"):
            rows.append(
                _power_row(
                    per_family,
                    baseline,
                    het,
                    delta,
                    "set-only",
                    breadth=breadth,
                    realized_family_delta={
                        "set_effect": 0.45,
                        "rename_entity": 0.0,
                        "migrate_signature": 0.0,
                    },
                )
            )
    return rows


def _all_pass_power(per_family: int) -> list[dict]:
    rows = _core_power_rows(per_family, 0.15)
    rows += _core_power_rows(per_family, 0.20, detection=0.9)
    rows += _set_only_rows(per_family, 0.15, breadth=0.05)
    return rows


def _all_pass_neutral(n_neutral: int) -> list[dict]:
    rows = []
    for baseline in (40, 60, 80):
        for het in ("low", "e4_like"):
            rows.append(_neutral_row(n_neutral, baseline, het, 0.00))
            rows.append(_neutral_row(n_neutral, baseline, het, -0.05))
            rows.append(_neutral_row(n_neutral, baseline, het, -0.15, safety_fail=0.95))
    return rows


def _with_canonical_100k(rows: list[dict], studies: int = 100_000) -> list[dict]:
    """Attach canonical scenario bytes (studies=100000) to result rows."""
    out = []
    for row in rows:
        canonical = _canonical_for(row)
        canonical = dict(canonical)
        canonical["studies"] = studies
        copied = dict(row)
        copied["scenario"] = canonical
        out.append(copied)
    return out


def _size_record() -> dict:
    return {
        "status": "PASS",
        "phase": "size_validation",
        "expected_scenario_count": 594,
        "observed_scenario_count": 594,
    }


def _make_config(rows: list[dict]) -> dict:
    return {
        "phase": "operating_characteristics",
        "calibration_size": 1_000_000,
        "scenarios": [_canonical_for(row) for row in rows],
    }


class ScenarioParsingTests(unittest.TestCase):
    def test_parse_applicable(self):
        parsed = sd.parse_scenario_id("power-n10-b40-low-dp015-distributed")
        self.assertEqual(parsed.kind, "applicable")
        self.assertEqual(parsed.total_n, 30)
        self.assertEqual(parsed.baseline, 0.4)
        self.assertEqual(parsed.heterogeneity, "low")
        self.assertEqual(parsed.delta, 0.15)
        self.assertEqual(parsed.pattern, "distributed")

    def test_parse_two_family_and_set_only(self):
        parsed = sd.parse_scenario_id(
            "power-n15-b80-e4_like-dm020-two-inactive-rename_entity"
        )
        self.assertEqual(parsed.total_n, 45)
        self.assertEqual(parsed.delta, -0.20)
        self.assertEqual(parsed.pattern, "two-inactive-rename_entity")
        parsed = sd.parse_scenario_id("power-n12-b60-high-dp025-set-only")
        self.assertEqual(parsed.pattern, "set-only")
        self.assertEqual(parsed.total_n, 36)

    def test_parse_neutral(self):
        parsed = sd.parse_scenario_id("neutral-n18-b40-low-dp000")
        self.assertEqual(parsed.kind, "neutral")
        self.assertEqual(parsed.total_n, 18)
        self.assertEqual(parsed.delta, 0.0)
        parsed = sd.parse_scenario_id("neutral-n36-b80-e4_like-dm015")
        self.assertEqual(parsed.delta, -0.15)

    def test_unknown_id_fails_closed(self):
        with self.assertRaises(sd.SelectorError):
            sd.parse_scenario_id("bogus-id")


class CriterionBoundaryTests(unittest.TestCase):
    def test_wilson_lower_exactly_at_bound_passes(self):
        metric = _metric(0.80, low=0.80, high=0.80)
        self.assertTrue(sd._lower_at_least(metric, 0.80))

    def test_wilson_lower_just_below_bound_fails(self):
        metric = _metric(0.80, low=0.7999, high=0.8001)
        self.assertFalse(sd._lower_at_least(metric, 0.80))

    def test_false_breadth_upper_just_above_fails(self):
        metric = _metric(0.10, low=0.0999, high=0.1001)
        self.assertFalse(sd._upper_at_most(metric, 0.10))

    def test_false_breadth_upper_exactly_at_bound_passes(self):
        metric = _metric(0.10, low=0.10, high=0.10)
        self.assertTrue(sd._upper_at_most(metric, 0.10))


class SearchTests(unittest.TestCase):
    def test_smallest_passing_applicable_is_selected(self):
        rows = _all_pass_power(10)  # n=30
        rows += _all_pass_power(12)  # n=36
        decision = sd.search(rows, _size_record(), None)
        self.assertFalse(decision["applicable"]["hold"])
        self.assertEqual(decision["applicable"]["provisional_n"], 30)
        self.assertIsNone(decision["applicable"]["immediately_smaller_n"])

    def test_first_pass_after_failure_picks_correct_provisional(self):
        rows = _all_pass_power(10)
        for row in rows:
            if row["scenario_id"].startswith("power-n10-") and "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
        rows += _all_pass_power(12)
        decision = sd.search(rows, _size_record(), None)
        self.assertEqual(decision["applicable"]["provisional_n"], 36)
        self.assertEqual(decision["applicable"]["immediately_smaller_n"], 30)

    def test_all_applicable_fail_holds(self):
        rows = _all_pass_power(10)
        for row in rows:
            if "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
                row["metrics"]["p_h1_pass"] = _metric(0.40)
        decision = sd.search(rows, _size_record(), None)
        self.assertTrue(decision["applicable"]["hold"])
        self.assertIsNone(decision["applicable"]["provisional_n"])

    def test_false_breadth_point_below_but_upper_above_fails(self):
        rows = _all_pass_power(10)
        for row in rows:
            if row["scenario_id"].endswith("-set-only"):
                row["metrics"]["p_breadth_pass"] = _metric(
                    0.099, low=0.0985, high=0.1005
                )
        decision = sd.search(rows, _size_record(), None)
        c5 = decision["applicable"]["candidates"][0]["criteria"]["C5"]
        self.assertFalse(c5["pass"])

    def test_neutral_selection_and_hold(self):
        rows = _all_pass_neutral(18)
        decision = sd.search(rows, _size_record(), None)
        self.assertEqual(decision["neutral"]["provisional_n"], 18)

        bad_rows = [
            _neutral_row(18, 40, "low", 0.00, safety_pass=0.30),
            _neutral_row(18, 40, "low", -0.05, safety_pass=0.30),
            _neutral_row(18, 40, "low", -0.15, safety_fail=0.30),
        ]
        decision = sd.search(bad_rows, _size_record(), None)
        self.assertTrue(decision["neutral"]["hold"])


class InfeasibleSemanticsTests(unittest.TestCase):
    """P0-15: INFEASIBLE is excluded and reported, never auto-FAIL."""

    def test_infeasible_core_excluded_not_fail(self):
        rows = _all_pass_power(10)
        for row in rows:
            if row["scenario_id"].startswith("power-n10-b40-low-dp015-distributed"):
                row.clear()
                row.update(
                    _power_row(
                        10, 40, "low", 0.15, "distributed", status="INFEASIBLE"
                    )
                )
                row["reason"] = "probability_support"
                row["group"] = "rename_entity"
                row["requested_target"] = 0.225
                row["attainable_range"] = [0.0, 0.10]
        decision = sd.search(rows, _size_record(), None)
        c2 = decision["applicable"]["candidates"][0]["criteria"]["C2"]
        self.assertTrue(c2["pass"])
        self.assertEqual(len(c2["infeasible"]), 1)
        self.assertEqual(decision["applicable"]["provisional_n"], 30)

    def test_all_core_infeasible_yields_empty_set_fail(self):
        rows = []
        for per_family, delta in ((10, 0.15), (10, 0.20)):
            for baseline in (40, 60, 80):
                for het in ("low", "e4_like"):
                    for pattern in (
                        "distributed",
                        "two-inactive-set_effect",
                        "two-inactive-rename_entity",
                        "two-inactive-migrate_signature",
                    ):
                        row = _power_row(
                            per_family, baseline, het, delta, pattern, status="INFEASIBLE"
                        )
                        row["reason"] = "probability_support"
                        rows.append(row)
        decision = sd.search(rows, _size_record(), None)
        c2 = decision["applicable"]["candidates"][0]["criteria"]["C2"]
        self.assertFalse(c2["pass"])
        self.assertIn("empty feasible", c2["reason"])

    def test_set_only_infeasible_excluded_not_fail(self):
        rows = _all_pass_power(10)
        for row in rows:
            if row["scenario_id"].endswith("-set-only"):
                row.clear()
                row.update(
                    _power_row(10, 40, "low", 0.15, "set-only", status="INFEASIBLE")
                )
                row["reason"] = "probability_support"
                break
        decision = sd.search(rows, _size_record(), None)
        c5 = decision["applicable"]["candidates"][0]["criteria"]["C5"]
        self.assertTrue(c5["pass"])
        self.assertEqual(len(c5["infeasible"]), 1)

    def test_neutral_infeasible_fails_closed(self):
        rows = _all_pass_neutral(18)
        for row in rows:
            if row["scenario_id"].startswith("neutral-n18-b40-low-dp000"):
                row.clear()
                row.update(
                    _neutral_row(18, 40, "low", 0.00, status="INFEASIBLE")
                )
                row["reason"] = "probability_support"
        decision = sd.search(rows, _size_record(), None)
        criterion = decision["neutral"]["candidates"][0]["criteria"]["d+0.00"]
        self.assertFalse(criterion["pass"])
        self.assertIn("INFEASIBLE", criterion["reason"])
        self.assertTrue(decision["neutral"]["hold"])

    def test_c4_distributed_set_empty_fails(self):
        rows = _all_pass_power(10)
        # Make every feasible distributed breadth row INFEASIBLE so the
        # feasible distributed set is empty while two-family remains feasible.
        rebuilt = []
        for row in rows:
            parsed = sd.parse_scenario_id(row["scenario_id"])
            if (
                parsed.kind == "applicable"
                and parsed.pattern == "distributed"
                and abs(parsed.delta - 0.15) < 1e-12
                and row["status"] == "OK"
            ):
                row["status"] = "INFEASIBLE"
                row["reason"] = "probability_support"
                row["group"] = "rename_entity"
                row["requested_target"] = 0.225
                row["attainable_range"] = [0.0, 0.20]
            rebuilt.append(row)
        decision = sd.search(rebuilt, _size_record(), None)
        c4 = decision["applicable"]["candidates"][0]["criteria"]["C4"]
        self.assertFalse(c4["pass"])
        self.assertIn("empty feasible distributed", c4["reason"])

    def test_c4_breadth_true_two_family_set_empty_fails(self):
        rows = _all_pass_power(10)
        for row in rows:
            parsed = sd.parse_scenario_id(row["scenario_id"])
            if (
                parsed.kind == "applicable"
                and parsed.pattern is not None
                and parsed.pattern.startswith("two-inactive-")
                and abs(parsed.delta - 0.15) < 1e-12
                and row["status"] == "OK"
            ):
                row["realized_family_delta"] = {
                    "set_effect": 0.05,
                    "rename_entity": 0.05,
                    "migrate_signature": 0.05,
                }
        decision = sd.search(rows, _size_record(), None)
        c4 = decision["applicable"]["candidates"][0]["criteria"]["C4"]
        self.assertFalse(c4["pass"])
        self.assertIn("empty breadth-true two-family", c4["reason"])


def _restore_id(row: dict) -> str:
    return row["scenario_id"]


class SearchDecisionBindingTests(unittest.TestCase):
    """P0-17: confirm recomputes search from 20k results."""

    def _search_decision_from(self, rows) -> dict:
        return sd.search(rows, _size_record(), None)

    def test_confirm_rejects_tampered_search_decision(self):
        rows = _all_pass_power(10)
        rows += _all_pass_power(12)
        rows100 = _all_pass_power(12)
        prev = self._search_decision_from(rows)
        tampered = json_tamper(prev, "applicable", "provisional_n", 45)
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.confirm(rows, rows100, _size_record(), tampered, None)
        self.assertIn("HOLD_E5_SEARCH_DECISION_BINDING_MISMATCH", str(ctx.exception))

    def test_confirm_accepts_matching_search_decision(self):
        rows = _all_pass_power(10)
        rows += _all_pass_power(12)
        rows100 = _all_pass_power(10)
        prev = self._search_decision_from(rows)
        outcome = sd.confirm(rows, rows100, _size_record(), prev, None)
        self.assertEqual(outcome["applicable"]["decision"], "SELECT_PROVISIONAL")
        self.assertEqual(outcome["applicable"]["selected_n"], 30)


def json_tamper(payload: dict, section: str, key: str, value) -> dict:
    import copy
    out = copy.deepcopy(payload)
    out[section][key] = value
    return out


class ConfirmStateMachineTests(unittest.TestCase):
    """P0-16: multi-round NEEDS_NEXT_CONFIRMATION state machine."""

    def test_two_round_selection(self):
        # 20k: n=30 fails, n=36 passes (provisional), n=45 passes
        rows20 = _all_pass_power(10)
        for row in rows20:
            if row["scenario_id"].startswith("power-n10-") and "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
                row["metrics"]["p_h1_pass"] = _metric(0.40)
        rows20 += _all_pass_power(12)
        rows20 += _all_pass_power(15)
        search_dec = sd.search(rows20, _size_record(), None)
        self.assertEqual(search_dec["applicable"]["provisional_n"], 36)
        self.assertEqual(search_dec["applicable"]["immediately_smaller_n"], 30)

        # round 1: 100k has 30 FAIL and 36 FAIL -> NEEDS_NEXT 45/36
        rows100_r1 = _all_pass_power(10) + _all_pass_power(12)
        for row in rows100_r1:
            if row["scenario_id"].startswith(("power-n10-", "power-n12-")):
                if "set-only" not in row["scenario_id"]:
                    row["metrics"]["p_detection"] = _metric(0.30)
                    row["metrics"]["p_h1_pass"] = _metric(0.30)
        r1 = sd.confirm(rows20, rows100_r1, _size_record(), search_dec, None)
        self.assertEqual(r1["applicable"]["decision"], "NEEDS_NEXT_CONFIRMATION")
        self.assertEqual(r1["applicable"]["next_provisional_n"], 45)
        self.assertEqual(r1["applicable"]["next_smaller_n"], 36)

        # round 2: 100k has 36 FAIL and 45 PASS -> SELECT 45
        rows100_r2 = _all_pass_power(12) + _all_pass_power(15)
        for row in rows100_r2:
            if row["scenario_id"].startswith("power-n12-"):
                if "set-only" not in row["scenario_id"]:
                    row["metrics"]["p_detection"] = _metric(0.30)
                    row["metrics"]["p_h1_pass"] = _metric(0.30)
        r2 = sd.confirm(
            rows20, rows100_r2, _size_record(), search_dec, None, previous_confirm=r1
        )
        self.assertEqual(r2["applicable"]["decision"], "SELECT_PROVISIONAL")
        self.assertEqual(r2["applicable"]["selected_n"], 45)

    def test_three_round_final_hold(self):
        rows20 = _all_pass_power(10)
        for row in rows20:
            if row["scenario_id"].startswith("power-n10-") and "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
                row["metrics"]["p_h1_pass"] = _metric(0.40)
        rows20 += _all_pass_power(12)
        rows20 += _all_pass_power(15)
        rows20 += _all_pass_power(18)
        search_dec = sd.search(rows20, _size_record(), None)

        def fail_100k(ns):
            rows = []
            for n in ns:
                rows += _all_pass_power(n)
            for row in rows:
                if "set-only" not in row["scenario_id"]:
                    row["metrics"]["p_detection"] = _metric(0.30)
                    row["metrics"]["p_h1_pass"] = _metric(0.30)
            return rows

        r1 = sd.confirm(
            rows20, fail_100k((10, 12)), _size_record(), search_dec, None
        )
        self.assertEqual(r1["applicable"]["decision"], "NEEDS_NEXT_CONFIRMATION")
        self.assertEqual(r1["applicable"]["next_provisional_n"], 45)

        r2 = sd.confirm(
            rows20, fail_100k((12, 15)), _size_record(), search_dec, None,
            previous_confirm=r1,
        )
        self.assertEqual(r2["applicable"]["decision"], "NEEDS_NEXT_CONFIRMATION")
        self.assertEqual(r2["applicable"]["next_provisional_n"], 54)

        r3 = sd.confirm(
            rows20, fail_100k((15, 18)), _size_record(), search_dec, None,
            previous_confirm=r2,
        )
        self.assertEqual(r3["applicable"]["decision"], "HOLD")
        self.assertEqual(r3["applicable"]["hold"], "HOLD_E5_POWER_GRID_INADEQUATE")

    def test_next_pair_verification_rejects_tampered_state(self):
        rows20 = _all_pass_power(10)
        for row in rows20:
            if row["scenario_id"].startswith("power-n10-") and "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
                row["metrics"]["p_h1_pass"] = _metric(0.40)
        rows20 += _all_pass_power(12)
        rows20 += _all_pass_power(15)
        search_dec = sd.search(rows20, _size_record(), None)
        rows100_r1 = _all_pass_power(10) + _all_pass_power(12)
        for row in rows100_r1:
            if row["scenario_id"].startswith(("power-n10-", "power-n12-")):
                if "set-only" not in row["scenario_id"]:
                    row["metrics"]["p_detection"] = _metric(0.30)
                    row["metrics"]["p_h1_pass"] = _metric(0.30)
        r1 = sd.confirm(
            rows20, rows100_r1, _size_record(),
            search_dec, None,
        )
        # tamper: change next provisional to a non-passing candidate (60)
        tampered = json_tamper(r1, "applicable", "next_provisional_n", 60)
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.confirm(
                rows20, _all_pass_power(12) + _all_pass_power(15), _size_record(),
                search_dec, None, previous_confirm=tampered,
            )
        self.assertIn("HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH", str(ctx.exception))


class ConfirmationConfigTests(unittest.TestCase):
    def test_rewrite_config_filters_kind_and_sets_studies(self):
        rows = _all_pass_power(10) + _all_pass_neutral(18)
        config = _make_config(rows)
        applicable = {"provisional_n": 30, "immediately_smaller_n": None, "hold": False}
        neutral = {"provisional_n": 18, "immediately_smaller_n": None, "hold": False}
        conf = sd.confirmation_configs(config, applicable, neutral)
        for kind in ("applicable", "neutral"):
            ids = [s["scenario_id"] for s in conf[kind]["scenarios"]]
            self.assertTrue(ids)
            for sid in ids:
                parsed = sd.parse_scenario_id(sid)
                self.assertEqual(parsed.kind, kind)
                self.assertEqual(parsed.total_n, 30 if kind == "applicable" else 18)
            self.assertTrue(all(s["studies"] == 100_000 for s in conf[kind]["scenarios"]))

    def test_merged_next_confirmation_config_kind_filtered(self):
        rows20 = _all_pass_power(10)
        for row in rows20:
            if row["scenario_id"].startswith("power-n10-") and "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
                row["metrics"]["p_h1_pass"] = _metric(0.40)
        rows20 += _all_pass_power(12)
        rows20 += _all_pass_power(15)
        rows20 += _all_pass_neutral(18)
        config = _make_config(rows20)
        search_dec = sd.search(rows20, _size_record(), config)
        rows100_r1 = _with_canonical_100k(
            _all_pass_power(10) + _all_pass_power(12) + _all_pass_neutral(18)
        )
        for row in rows100_r1:
            if row["scenario_id"].startswith(("power-n10-", "power-n12-")):
                if "set-only" not in row["scenario_id"]:
                    row["metrics"]["p_detection"] = _metric(0.30)
                    row["metrics"]["p_h1_pass"] = _metric(0.30)
        r1 = sd.confirm(
            rows20, rows100_r1, _size_record(),
            search_dec, config,
        )
        conf = r1["next_confirmation_config"]
        for sid in [s["scenario_id"] for s in conf["scenarios"]]:
            parsed = sd.parse_scenario_id(sid)
            self.assertEqual(parsed.kind, "applicable")
            self.assertIn(parsed.total_n, {45, 36})
        self.assertTrue(all(s["studies"] == 100_000 for s in conf["scenarios"]))


class ConfigCompletenessTests(unittest.TestCase):
    """P0-17: formal mode requires exact scenario-ID set/sequence."""

    def test_missing_required_feasible_scenario_holds(self):
        rows = _all_pass_power(10) + _all_pass_power(12)
        config = _make_config(rows)
        # delete one feasible core scenario from the results
        missing = rows.pop(0)
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.search(rows, _size_record(), config)
        self.assertIn("HOLD_E5_SCENARIO_SET_MISMATCH", str(ctx.exception))

    def test_reordered_scenarios_hold(self):
        rows = _all_pass_power(10) + _all_pass_power(12)
        config = _make_config(rows)
        reordered = rows[1:] + rows[:1]
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.search(reordered, _size_record(), config)
        self.assertIn("HOLD_E5_SCENARIO_SET_MISMATCH", str(ctx.exception))

    def test_complete_set_passes(self):
        rows = _all_pass_power(10) + _all_pass_power(12)
        config = _make_config(rows)
        decision = sd.search(rows, _size_record(), config)
        self.assertEqual(decision["applicable"]["provisional_n"], 30)

    def test_canonical_bytes_mismatch_holds(self):
        rows = _all_pass_power(10) + _all_pass_power(12)
        config = _make_config(rows)
        canonical = _canonical_for(rows[0])
        canonical = dict(canonical)
        canonical["studies"] = 99_999
        rows[0] = dict(rows[0])
        rows[0]["scenario"] = canonical
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.search(rows, _size_record(), config)
        self.assertIn("HOLD_E5_SCENARIO_SET_MISMATCH", str(ctx.exception))


class ConfirmationSetBindingTests(unittest.TestCase):
    """P0-18: 100k confirmation results must exact-bind to the generated config."""

    def _setup(self):
        rows20 = _all_pass_power(10)
        for row in rows20:
            if row["scenario_id"].startswith("power-n10-") and "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.40)
                row["metrics"]["p_h1_pass"] = _metric(0.40)
        rows20 += _all_pass_power(12)
        rows20 += _all_pass_power(15)
        config = _make_config(rows20)
        search_dec = sd.search(rows20, _size_record(), config)
        self.assertEqual(search_dec["applicable"]["provisional_n"], 36)
        self.assertEqual(search_dec["applicable"]["immediately_smaller_n"], 30)
        return rows20, config, search_dec

    def test_missing_100k_row_holds(self):
        rows20, config, search_dec = self._setup()
        rows100 = _with_canonical_100k(
            _all_pass_power(10) + _all_pass_power(12)
        )
        rows100.pop(0)
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.confirm(rows20, rows100, _size_record(), search_dec, config)
        self.assertIn("HOLD_E5_CONFIRMATION_SET_MISMATCH", str(ctx.exception))

    def test_wrong_100k_order_holds(self):
        rows20, config, search_dec = self._setup()
        rows100 = _with_canonical_100k(
            _all_pass_power(10) + _all_pass_power(12)
        )
        rows100 = rows100[1:] + rows100[:1]
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.confirm(rows20, rows100, _size_record(), search_dec, config)
        self.assertIn("HOLD_E5_CONFIRMATION_SET_MISMATCH", str(ctx.exception))

    def test_20k_masquerading_as_100k_holds(self):
        rows20, config, search_dec = self._setup()
        rows100 = _with_canonical_100k(
            _all_pass_power(10) + _all_pass_power(12), studies=20_000
        )
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.confirm(rows20, rows100, _size_record(), search_dec, config)
        self.assertIn("HOLD_E5_CONFIRMATION_SET_MISMATCH", str(ctx.exception))

    def test_100k_missing_canonical_bytes_holds(self):
        rows20, config, search_dec = self._setup()
        rows100 = _all_pass_power(10) + _all_pass_power(12)
        with self.assertRaises(sd.SelectorError) as ctx:
            sd.confirm(rows20, rows100, _size_record(), search_dec, config)
        self.assertIn("HOLD_E5_CONFIRMATION_SET_MISMATCH", str(ctx.exception))

    def test_exact_100k_set_passes(self):
        rows20, config, search_dec = self._setup()
        rows100 = _with_canonical_100k(
            _all_pass_power(10) + _all_pass_power(12)
        )
        outcome = sd.confirm(rows20, rows100, _size_record(), search_dec, config)
        self.assertEqual(outcome["applicable"]["decision"], "SELECT_SMALLER")
        self.assertEqual(outcome["applicable"]["selected_n"], 30)


class SizeRecordGateTests(unittest.TestCase):
    def test_size_record_not_pass_holds(self):
        bad = dict(_size_record())
        bad["status"] = "HOLD_E5_PRIMARY_TEST_WEAK_NULL_SIZE"
        with self.assertRaises(sd.SelectorError):
            sd.search([], bad, None)

    def test_size_record_wrong_count_holds(self):
        bad = dict(_size_record())
        bad["observed_scenario_count"] = 593
        with self.assertRaises(sd.SelectorError):
            sd.search([], bad, None)


class DeterminismTests(unittest.TestCase):
    def test_search_is_deterministic(self):
        rows = _all_pass_power(10) + _all_pass_power(12)
        a = sd.search(rows, _size_record(), None)
        b = sd.search(rows, _size_record(), None)
        self.assertEqual(a, b)

    def test_confirm_is_deterministic(self):
        rows = _all_pass_power(10) + _all_pass_power(12)
        search_dec = sd.search(rows, _size_record(), None)
        rows100 = _all_pass_power(12)
        a = sd.confirm(rows, rows100, _size_record(), search_dec, None)
        b = sd.confirm(rows, rows100, _size_record(), search_dec, None)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()

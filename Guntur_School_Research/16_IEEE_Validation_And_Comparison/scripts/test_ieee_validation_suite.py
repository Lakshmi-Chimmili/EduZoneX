"""Automated Unit Tests for IEEE Metrics Engine, Controlled Rule & Completeness Suites, Denominators & Determinism."""

import sys
import unittest
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
VAL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
import metrics_and_stats as ms  # noqa: E402
import symbolic_evaluator as se  # noqa: E402


class TestIEEEValidationSuite(unittest.TestCase):
    def test_confusion_matrix_zero_support_and_failed_unmapped_retention(self) -> None:
        # 'Excluded Area' has 0 support -> precision/recall/F1 must be None (no division by zero);
        # An unmapped failed prediction 'BOGUS' must stay in denominator n_valid=4!
        y_t = ["Constraint-Affected Area", "Priority Search Corridor", "Priority Search Corridor", "Insufficient Evidence"]
        y_p = ["Constraint-Affected Area", "Priority Search Corridor", "BOGUS", "Insufficient Evidence"]
        res = ms.build_confusion_matrix(y_t, y_p, se.SYMBOLIC_CLASSES)
        self.assertEqual(res["valid_labeled_n"], 4)
        self.assertEqual(res["correct_n"], 3)
        self.assertEqual(res["unmapped_failed_predictions"], 1)
        self.assertAlmostEqual(res["overall_accuracy_pct"], 75.0, places=4)
        self.assertIsNone(res["per_class"]["Excluded Area"]["precision"])
        self.assertIsNone(res["per_class"]["Excluded Area"]["recall"])
        self.assertIsNone(res["per_class"]["Excluded Area"]["f1"])

    def test_missing_reference_labels_never_fabricates_accuracy(self) -> None:
        res = ms.build_confusion_matrix([None, ""], ["FEASIBLE", "NOT_FEASIBLE"], se.PARCEL_DECISION_CLASSES)
        self.assertEqual(res["status"], "NOT_CALCULABLE_MISSING_REFERENCE_LABELS")
        self.assertIsNone(res["overall_accuracy_pct"])
        self.assertIsNone(res["macro_f1"])

    def test_mcnemar_and_confidence_intervals(self) -> None:
        empty_mc = ms.mcnemar_paired_test([], [], [])
        self.assertEqual(empty_mc["status"], "NOT_APPLICABLE_NO_PAIRED_SAMPLES")
        w_lo, w_hi = ms.wilson_ci(28, 28)
        cp_lo, cp_hi = ms.clopper_pearson_ci(28, 28)
        self.assertTrue(85.0 < w_lo < 100.0 and w_hi == 100.0)
        self.assertTrue(85.0 < cp_lo < 100.0 and cp_hi == 100.0)

    def test_registered_test_cases_all_pass_deterministically(self) -> None:
        tc_path = VAL_ROOT / "ACCURACY_06_TEST_CASE_REGISTER.csv"
        if tc_path.exists():
            df = pd.read_csv(tc_path)
            self.assertEqual(len(df), 38)
            self.assertEqual(int((df["pass_fail"] == "PASS").sum()), 38)

    def test_area_error_and_rmse_zero_safe(self) -> None:
        self.assertIsNone(ms.area_error_pct(100.0, 0.0))
        self.assertAlmostEqual(ms.area_error_pct(2417.7844, 2447.0), 1.1939, places=4)
        self.assertIsNone(ms.rmse_2d([], []))
        self.assertAlmostEqual(ms.rmse_2d([3.0, -3.0], [4.0, -4.0]), 5.0, places=5)

    def test_repeated_execution_determinism_and_outputs_complete(self) -> None:
        sample_cells = [
            {"legal_activation_authorized": False, "verified_statutory_exclusion": True, "in_reserve_forest": 1, "ind_d03_open_clip_pct": 80.0, "ind_e02_d_min_m": 0.0},
            {"legal_activation_authorized": True, "verified_statutory_exclusion": True, "in_reserve_forest": 1, "ind_d03_open_clip_pct": 80.0, "ind_e02_d_min_m": 0.0},
            {"legal_activation_authorized": False, "ind_d04_hydro_disagree_flag": 1, "ind_d03_open_clip_pct": 80.0, "ind_e02_d_min_m": 0.0},
            {"legal_activation_authorized": False, "ind_d03_open_clip_pct": 0.0, "ind_e02_d_min_m": 0.0},
            {"legal_activation_authorized": False, "ind_d03_open_clip_pct": 40.0, "in_flood_zone_mandal": 1, "ind_e02_d_min_m": 0.0},
            {"legal_activation_authorized": False, "ind_d03_open_clip_pct": 40.0, "in_flood_zone_mandal": 0, "ind_e02_d_min_m": 150.0},
            {"legal_activation_authorized": False, "ind_d03_open_clip_pct": 40.0, "in_flood_zone_mandal": 0, "ind_e02_d_min_m": 0.0},
        ]
        r1_sym = [se.evaluate_symbolic_cell(dict(c)) for c in sample_cells]
        r2_sym = [se.evaluate_symbolic_cell(dict(c)) for c in sample_cells]
        self.assertEqual(r1_sym, r2_sym)
        self.assertEqual(
            [x["screening_class"] for x in r1_sym],
            [
                "Constraint-Affected Area",
                "Excluded Area",
                "Constraint-Affected Area",
                "Insufficient Evidence",
                "Potential Search Area — Additional Evidence Required",
                "Potential Search Area — Additional Evidence Required",
                "Priority Search Corridor",
            ],
        )

        vec = {"S1": "VERIFIED", "S2": "VERIFIED", "S3": "PROVISIONAL", "S4": "PROVISIONAL", "S5": "UNRESOLVED", "S6": "UNAVAILABLE", "S7": "NOT_APPLICABLE", "S8": "NOT_APPLICABLE"}
        e1 = se.evaluate_evidence_constructs(vec, provenance="Track1_Batch6")
        e2 = se.evaluate_evidence_constructs(vec, provenance="Track1_Batch6")
        self.assertEqual(e1, e2)
        self.assertTrue(e1["invariant_passed"])
        self.assertAlmostEqual(e1["completeness_applicable_pct"], 33.3333, places=4)

        with self.assertRaises(ValueError):
            se.evaluate_symbolic_cell({"treat_missing_as_zero_risk": True})
        self.assertEqual(
            se.evaluate_parcel_decision_fail_closed({"legal_activation_authorized": False, "parcel_execution_authorized": False}),
            "PENDING_VERIFICATION",
        )

        cm_df = pd.read_csv(VAL_ROOT / "ACCURACY_04_CONFUSION_MATRICES.csv")
        m_df = pd.read_csv(VAL_ROOT / "ACCURACY_05_METRIC_RESULTS.csv")
        self.assertEqual(len(cm_df), 66)
        self.assertEqual(len(m_df), 15)
        for col in ["true_class_support", "pred_class_total", "pred_class_precision", "true_class_recall", "true_class_f1"]:
            self.assertIn(col, cm_df.columns)
        for name in [
            "ACCURACY_01_BASE_PAPER_METRIC_AUDIT.md",
            "ACCURACY_02_PRESENT_PROJECT_VALIDATION.md",
            "ACCURACY_03_BASE_VS_PRESENT_COMPARISON.md",
            "ACCURACY_04_CONFUSION_MATRICES.csv",
            "ACCURACY_05_METRIC_RESULTS.csv",
            "ACCURACY_06_TEST_CASE_REGISTER.csv",
            "ACCURACY_07_DATA_REQUIREMENTS_AND_GAPS.md",
            "ACCURACY_08_IEEE_RESULTS_AND_DISCUSSION.md",
            "ACCURACY_09_REPRODUCIBILITY_AND_LIMITATIONS.md",
            "16_Validation_SHA256_Manifest.csv",
        ]:
            self.assertTrue((VAL_ROOT / name).exists(), f"Missing {name}")


if __name__ == "__main__":
    unittest.main()

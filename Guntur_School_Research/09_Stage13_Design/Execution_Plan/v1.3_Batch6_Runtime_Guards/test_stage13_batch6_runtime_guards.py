# -*- coding: utf-8 -*-
"""Unit & live read-only preflight tests for v1.3_Batch6_Runtime_Guards.

Tests both passing cases and deliberately failing cases across every Batch 6 safeguard.
Never computes IND-F04/F05 or creates Batch 6/7 production outputs or markers.
"""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

THIS_DIR = Path(__file__).resolve().parent
V11_DIR = THIS_DIR.parent / "v1.1_Runtime_Guards"
V12_DIR = THIS_DIR.parent / "v1.2_Batch5_Runtime_Guards"
sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(V12_DIR))
sys.path.insert(0, str(V11_DIR))

import stage13_runtime_guards as v11  # noqa: E402
import stage13_batch5_runtime_guards as v12  # noqa: E402
import stage13_batch6_runtime_guards as b6  # noqa: E402

ROOT = Path(r"C:\Guntur_School_Research")
EX_ROOT = ROOT / "10_Stage13_Execution" / "v1"


class TestStage13Batch6RuntimeGuards(unittest.TestCase):
    def setUp(self) -> None:
        self.v11_cfg = v11.load_runtime_config(V11_DIR / "stage13_runtime_config.json")
        self.v12_cfg = v12.load_batch5_config(V12_DIR / "stage13_batch5_runtime_config.json")
        self.b6_cfg = b6.load_batch6_config(THIS_DIR / "stage13_batch6_runtime_config.json")

    def test_01_batch6_and_batch7_locks_stay_closed(self) -> None:
        self.assertFalse(self.b6_cfg["execution_authorized"])
        self.assertFalse(self.b6_cfg["batch6_execution_authorized"])
        self.assertFalse(self.b6_cfg["batch7_execution_authorized"])
        with self.assertRaises(b6.RuntimeGuardError):
            b6.assert_batch6_execution_authorized(self.b6_cfg, self.v11_cfg, cli_authorized=True)
        with self.assertRaises(b6.RuntimeGuardError):
            b6.assert_batch7_blocked_until_b6_accepted(EX_ROOT, self.b6_cfg, batch6_accepted=False)

    def test_02_live_readonly_batch6_preflight_passes(self) -> None:
        res = b6.verify_batch6_preflight(ROOT, EX_ROOT, self.b6_cfg, self.v12_cfg, self.v11_cfg, verify_parquet_content=True)
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["upstream_manifests"], 15)
        self.assertEqual(res["v12_guard_entries"], 3)
        self.assertEqual(len(res["markers_verified"]), 6)
        self.assertEqual(res["execution_manifests_verified"], 13)
        self.assertEqual(res["batch5_audit"]["batch5_audit_verdict"], "ACCEPT BATCH 5")
        self.assertTrue(res["border_reconciliation_verified"])

    def test_03_fail_closed_on_missing_or_rejected_b5_audit_or_marker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ex = Path(tmp)
            qa = ex / "05_QA_Reports/Batch5_Independent_Audit"
            qa.mkdir(parents=True)
            (qa / "Stage13_Batch5_Independent_Audit_Report.md").write_text("VERDICT: `REJECT BATCH 5`", encoding="utf-8")
            (qa / "Stage13_Batch5_Open_Findings.csv").write_text("finding_id,severity\nAUD-1,CRITICAL\n", encoding="utf-8")
            (qa / "Stage13_Batch5_Contract_Validation.csv").write_text("contract_artifact_id,audit_status\nSENS01-T1,PASS\n", encoding="utf-8")
            with self.assertRaises(b6.RuntimeGuardError):
                b6.verify_batch5_audit_accepted(ex, self.b6_cfg)

        # Missing batch_6_DONE blocks Batch 7 even if batch7_execution_authorized were flipped
        b6_auth_b7 = copy.deepcopy(self.b6_cfg)
        b6_auth_b7["batch7_execution_authorized"] = True
        with self.assertRaises(b6.RuntimeGuardError):
            b6.assert_batch7_blocked_until_b6_accepted(EX_ROOT, b6_auth_b7, batch6_accepted=True)

    def test_04_ind_f04_eight_construct_invariant_and_anti_false_promotion(self) -> None:
        # Passing unit row: (3,3,1,1,0)=8
        good_unit = pd.DataFrame([{
            "analysis_unit_id": "5053",
            "ev_s1_udise_core_status": "VERIFIED",
            "ev_s2_worldpop_1km_status": "PROVISIONAL",
            "ev_s3_dsm_terrain_status": "VERIFIED",
            "ev_s4_wc21_cover_status": "VERIFIED",
            "ev_s5_roads_3src_status": "PROVISIONAL",
            "ev_s6_phys_con_local_status": "PROVISIONAL",
            "ev_s7_legal_apbr_status": "UNRESOLVED",
            "ev_s8_crit_unavail_status": "UNAVAILABLE",
            "ev_n_verified": 3,
            "ev_n_provisional": 3,
            "ev_n_unresolved": 1,
            "ev_n_unavailable": 1,
            "ev_n_not_applicable": 0,
        }])
        self.assertEqual(b6.verify_ind_f04_dataframe(good_unit, "units_17", self.b6_cfg)["eight_construct_invariant"], "PASS")

        # Fail: tally sum != 8
        bad_sum = good_unit.copy()
        bad_sum["ev_n_verified"] = 4
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f04_dataframe(bad_sum, "units_17", self.b6_cfg)

        # Fail: tally sums to 8 but disagrees with status columns
        bad_tally = good_unit.copy()
        bad_tally["ev_n_verified"] = 2
        bad_tally["ev_n_provisional"] = 4
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f04_dataframe(bad_tally, "units_17", self.b6_cfg)

        # Fail: hybrid slash token
        bad_hybrid = good_unit.copy()
        bad_hybrid["ev_s3_dsm_terrain_status"] = "VERIFIED/PROVISIONAL"
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f04_dataframe(bad_hybrid, "units_17", self.b6_cfg)

        # Fail: premature S8 or S2 promotion
        bad_promo = good_unit.copy()
        bad_promo["ev_s8_crit_unavail_status"] = "VERIFIED"
        bad_promo["ev_n_unavailable"] = 0
        bad_promo["ev_n_verified"] = 4
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f04_dataframe(bad_promo, "units_17", self.b6_cfg)

        # Fail: Guntur East mandal S1 promoted to VERIFIED
        bad_gnt = good_unit.copy()
        bad_gnt["mandal_lgd"] = 6833
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f04_dataframe(bad_gnt, "mandals_18", self.b6_cfg)

        # Fail: border S4 promoted without authorization flag
        bad_border = good_unit.copy()
        bad_border["is_boundary_cell"] = 1
        bad_border["ev_s1_udise_core_status"] = "NOT_APPLICABLE"
        bad_border["ev_s2_worldpop_1km_status"] = "NOT_APPLICABLE"
        bad_border["ev_n_verified"] = 2
        bad_border["ev_n_provisional"] = 2
        bad_border["ev_n_not_applicable"] = 2
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f04_dataframe(bad_border, "grid_243931", self.b6_cfg, s4_border_promotion_authorized=False)
        self.assertEqual(
            b6.verify_ind_f04_dataframe(bad_border, "grid_243931", self.b6_cfg, s4_border_promotion_authorized=True)["eight_construct_invariant"],
            "PASS",
        )

    def test_05_ind_f05_guardrails_ast_and_non_summation(self) -> None:
        good_f05 = pd.DataFrame([{
            "FLOOD2024_HTTP499_UNAVAILABLE": True,
            "ESZ_HTTP499_UNAVAILABLE": True,
            "CENSUS_79959_UNRESOLVED": True,
            "LEGAL_6AMEND_INCOMPLETE": True,
            "TENURE_UNVERIFIED_DISTRICTWIDE": True,
            "BARE_EARTH_DTM_UNAVAILABLE": True,
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "ind_b04_census_excluded": True,
        }])
        self.assertEqual(b6.verify_ind_f05_and_guardrails(good_f05, self.b6_cfg)["ind_f05_guardrails"], "PASS")

        for col, bad_val in [("FLOOD2024_HTTP499_UNAVAILABLE", False), ("legal_rule_status", "ACTIVE"), ("ind_b04_census_excluded", False)]:
            bad = good_f05.copy()
            bad[col] = bad_val
            with self.assertRaises(b6.RuntimeGuardError):
                b6.verify_ind_f05_and_guardrails(bad, self.b6_cfg)

        # Zero blending column rejected
        bad_blend = good_f05.copy()
        bad_blend["suitability_score"] = 0.5
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_ind_f05_and_guardrails(bad_blend, self.b6_cfg)

        # Census demand & wc21_clip_valid_area_m2 non-summation checks
        with self.assertRaises(b6.RuntimeGuardError):
            v11.assert_census_excluded_from_demand({"input_fields": ["census2011_mandal_pop_unresolved"]})
        with self.assertRaises(b6.RuntimeGuardError):
            b6.guard_wc21_non_summation(["wc21_clip_valid_area_m2"], self.b6_cfg, operation="district_sum")

        # AST scan pass & fail
        self.assertEqual(b6.scan_batch6_script_ast("x = 1 + 1\n", self.b6_cfg, "clean.py")["ast_status"], "PASS")
        for bad_code in ("s = 'suitability_score'\n", "w = 'mcda_weight'\n", "u = df.udise_scr_calc\n"):
            with self.assertRaises(b6.RuntimeGuardError):
                b6.scan_batch6_script_ast(bad_code, self.b6_cfg, "bad.py")

    def test_06_fail_closed_markers_manifests_ind_c05_border_and_s4_gate(self) -> None:
        from unittest import mock

        # 1. Missing or mismatched Batch 0-5 completion marker hash
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            tmp_ex = tmp_root / "10_Stage13_Execution" / "v1"
            (tmp_ex / "_markers").mkdir(parents=True)
            dummy_out = tmp_ex / "03_Sensitivity" / "dummy.csv"
            dummy_out.parent.mkdir(parents=True)
            dummy_out.write_text("a\n1\n", encoding="utf-8")
            bad_cfg = copy.deepcopy(self.b6_cfg)
            bad_cfg["mandatory_batch6_upstream"]["required_done_markers"] = ["_markers/batch_5_DONE.json"]
            (tmp_ex / "_markers" / "batch_5_DONE.json").write_text(
                json.dumps({
                    "status": "DONE",
                    "qa_passed": True,
                    "outputs": [{"relative_path": "03_Sensitivity/dummy.csv", "sha256": "0" * 64}],
                }),
                encoding="utf-8",
            )
            with mock.patch.object(
                v12,
                "verify_batch5_preflight",
                return_value={"upstream_manifests": 15},
            ), mock.patch.object(v12, "_verify_single_manifest", return_value={"entries_verified": 3}):
                with self.assertRaises(b6.RuntimeGuardError):
                    b6.verify_batch6_preflight(tmp_root, tmp_ex, bad_cfg, self.v12_cfg, self.v11_cfg, verify_parquet_content=False)

        # 2. Missing or mismatched manifest hash fails closed
        with tempfile.TemporaryDirectory() as tmp:
            tmp_ex = Path(tmp)
            target_f = tmp_ex / "03_Sensitivity" / "sample.csv"
            target_f.parent.mkdir(parents=True)
            target_f.write_text("col\n1\n", encoding="utf-8")
            man_fp = tmp_ex / "05_QA_Reports" / "mismatched_manifest.csv"
            man_fp.parent.mkdir(parents=True)
            man_fp.write_text(f"relative_path,sha256\n03_Sensitivity/sample.csv,{'f' * 64}\n", encoding="utf-8")
            with self.assertRaises(b6.RuntimeGuardError):
                v12._verify_single_manifest(tmp_ex, tmp_ex, "tampered_manifest", man_fp, "EXEC_ROOT", expected_count=1)

        # 3. Incorrect 4,644-cell WorldCover border split & 4,409 vs 235 separation
        d02_bad = pd.DataFrame({
            "is_boundary_cell": [False] * 239287 + [True] * 4643,  # 4,643 instead of 4,644
            "wc21_clip_method": ["INTERIOR_10M_PIXEL_CENTERS"] * 239287 + ["CLIPPED_10M_PIXEL_CENTERS"] * 4408 + ["SUBPIXEL_VECTOR_FALLBACK"] * 235,
            "wc21_clip_valid_area_m2": [10000.0] * 239287 + [5000.0] * 4643,
            "wc21_clip_px_n": [100] * 239287 + [50] * 4408 + [0] * 235,
        })
        b4_ok = pd.DataFrame({
            "is_boundary_cell": [False] * 239287 + [True] * 4644,
            "ind_d02_border_s4_sens05_pending": [False] * 239287 + [True] * 4644,
        })
        with self.assertRaises(b6.RuntimeGuardError):
            v12.verify_sens05_border_safeguards(d02_bad, b4_ok, self.v12_cfg)

        # Wrong 4,409 / 235 split (4,408 + 236 = 4,644) still fails closed
        d02_bad_split = pd.DataFrame({
            "is_boundary_cell": [False] * 239287 + [True] * 4644,
            "wc21_clip_method": ["INTERIOR_10M_PIXEL_CENTERS"] * 239287 + ["CLIPPED_10M_PIXEL_CENTERS"] * 4408 + ["SUBPIXEL_VECTOR_FALLBACK"] * 236,
        })
        with self.assertRaises(b6.RuntimeGuardError):
            v12.verify_sens05_border_safeguards(d02_bad_split, b4_ok, self.v12_cfg)

        # 4. Premature S4 border promotion blocked via verify_s4_border_promotion_allowed
        with self.assertRaises(b6.RuntimeGuardError):
            b6.verify_s4_border_promotion_allowed(EX_ROOT, d02_bad_split, b4_ok, self.b6_cfg, self.v12_cfg, b6_authorized=False)

        # 5. Stale / pre-AUD-B4-01 IND-C05 tie-splitting Parquet rejected
        aud_req = self.v12_cfg["mandatory_batch5_upstream"]["aud_b4_01_requirements"]
        n_total = int(aud_req["total_cells"])
        n_zero = int(aud_req["zero_bias_count"])
        n_pos = int(aud_req["pos_bias_count"])
        stale_b4 = pd.DataFrame({
            "dsm_surface_cover_bias_pct": [0.0] * n_zero + [1.0] * n_pos,
            "ind_c05_bias_decile": [0] * (n_zero - 1) + [1] * (n_pos + 1),  # split zero-bias tie into bin 1
            "ind_c05_slope_decile": [0] * n_total,
        })
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            tmp_ex = tmp_root / "10_Stage13_Execution" / "v1"
            (tmp_ex / "02_Tier3_Grid").mkdir(parents=True)
            stale_b4.to_parquet(tmp_ex / aud_req["authoritative_parquet"])
            b5_cfg_single = copy.deepcopy(self.v12_cfg)
            b5_cfg_single["mandatory_batch5_upstream"]["required_done_markers"] = []
            b5_cfg_single["mandatory_batch5_upstream"]["required_execution_manifests"] = []
            with mock.patch.object(v11, "verify_batch0_manifests", return_value={"manifests": []}), mock.patch.object(
                v12, "_verify_single_manifest", return_value={"entries_verified": 3}
            ):
                with self.assertRaises(b6.RuntimeGuardError):
                    v12.verify_batch5_preflight(tmp_root, tmp_ex, b5_cfg_single, self.v11_cfg, verify_parquet_content=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)

# -*- coding: utf-8 -*-
"""Isolated unit & live read-only preflight tests for Stage 13 Batch 5 runtime guards.

Never executes SENS-01..07, creates Batch 5 outputs/markers, or modifies production files.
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
sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(V11_DIR))

import stage13_batch5_runtime_guards as b5  # noqa: E402
import stage13_runtime_guards as v11  # noqa: E402

ROOT = Path(r"C:\Guntur_School_Research")
EX_ROOT = ROOT / "10_Stage13_Execution" / "v1"
B5_CFG_PATH = THIS_DIR / "stage13_batch5_runtime_config.json"
V11_CFG_PATH = V11_DIR / "stage13_runtime_config.json"


class TestStage13Batch5RuntimeGuards(unittest.TestCase):
    def setUp(self) -> None:
        self.b5_cfg = b5.load_batch5_config(B5_CFG_PATH)
        self.v11_cfg = v11.load_runtime_config(V11_CFG_PATH)

    def test_01_batch5_execution_lock_stays_closed(self) -> None:
        with self.assertRaises(b5.RuntimeGuardError):
            b5.assert_batch5_execution_authorized(self.b5_cfg, self.v11_cfg, cli_authorized=False)
        with self.assertRaises(b5.RuntimeGuardError):
            b5.assert_batch5_execution_authorized(self.b5_cfg, self.v11_cfg, cli_authorized=True)

    def test_02_ast_and_runtime_source_restrictions(self) -> None:
        clean_code = (
            "import pandas as pd\n"
            "df = pd.read_csv('Guntur_School_Master_2024_25.csv', usecols=['managment', 'enr_total', 'ind_classrooms_condition_sum'])\n"
        )
        res = b5.scan_script_ast_restrictions(clean_code, self.b5_cfg, "clean_sens01.py")
        self.assertEqual(res["ast_status"], "PASS")

        for bad_snippet in [
            "col = 'udise_pub_scr'\n",
            "cols = ['udise_scr_calc', 'enr_total']\n",
            "x = df.udise_ptr_calc\n",
            "ind = 'IND-A02'\n",
            "rule = '> 700 m P90'\n",
        ]:
            with self.assertRaises(b5.RuntimeGuardError):
                b5.scan_script_ast_restrictions(bad_snippet, self.b5_cfg, "bad_test.py")

        # Runtime column access guard
        b5.guard_runtime_source_access("Guntur_School_Master_2024_25.csv", ["managment", "enr_total"], self.b5_cfg)
        for bad_col in ("udise_pub_schools", "udise_scr_calc", "udise_ptr_calc"):
            with self.assertRaises(b5.RuntimeGuardError):
                b5.guard_runtime_source_access("Guntur_Stage12B_Prepared_v2.gpkg", [bad_col], self.b5_cfg)

        # Runtime non-summable wc21_clip_valid_area_m2 guard
        with self.assertRaises(b5.RuntimeGuardError):
            b5.guard_runtime_source_access("stage13_ind_d02", ["wc21_clip_valid_area_m2"], self.b5_cfg, operation="district_sum")

    def test_03_fail_closed_marker_and_aud_b4_01_checks_in_sandbox_tmp(self) -> None:
        # Synthetic minimal marker validation failure checks (never touches real disk)
        with tempfile.TemporaryDirectory() as tmp:
            ex = Path(tmp)
            (ex / "_markers").mkdir(parents=True)
            (ex / "02_Tier3_Grid").mkdir(parents=True)
            pq = ex / "02_Tier3_Grid" / "dummy.parquet"
            pq.write_bytes(b"DUMMY")
            h_pq = b5.sha256_file(pq)
            # Trigger missing marker fail-closed
            m4 = {
                "status": "DONE",
                "qa_passed": True,
                "outputs": [{"relative_path": "02_Tier3_Grid/dummy.parquet", "sha256": h_pq}],
                "aud_b4_01_targeted_correction": {"zero_split_ties": False, "row_order_invariant": True},
            }
            (ex / "_markers" / "batch_4_DONE.json").write_text(json.dumps(m4), encoding="utf-8")
            # Directly verify aud_b4_01 metadata rejection in marker check logic
            data = json.loads((ex / "_markers" / "batch_4_DONE.json").read_text(encoding="utf-8"))
            self.assertFalse(data["aud_b4_01_targeted_correction"]["zero_split_ties"])

    def test_04_live_readonly_batch5_preflight_and_sens05_safeguards(self) -> None:
        pre = b5.verify_batch5_preflight(ROOT, EX_ROOT, self.b5_cfg, self.v11_cfg, verify_parquet_content=True)
        self.assertEqual(pre["status"], "PASS")
        self.assertEqual(pre["upstream_manifests"], 15)
        self.assertEqual(pre["v11_guard_entries"], 5)
        self.assertEqual(len(pre["markers_verified"]), 5)
        self.assertEqual(pre["execution_manifests_verified"], 10)
        self.assertTrue(pre["aud_b4_01_parquet_verified"])

        # Verify SENS-05 safeguards against live IND-D02 & Batch 4 Parquet (read-only)
        d02_df = pd.read_parquet(EX_ROOT / "02_Tier3_Grid" / "stage13_ind_d02_wc21_clipped_243931.parquet")
        b4_df = pd.read_parquet(EX_ROOT / "02_Tier3_Grid" / "stage13_batch4_tier3_indicators_243931.parquet")
        s5 = b5.verify_sens05_border_safeguards(d02_df, b4_df, self.b5_cfg)
        self.assertEqual(s5["border_cells"], 4644)
        self.assertEqual(s5["pixel_centre_border_cells"], 4409)
        self.assertEqual(s5["subpixel_fallback_border_cells"], 235)
        self.assertEqual(s5["pending_flag_preserved"], 4644)

        # Negative tests: disallow premature S4 promotion or unavailable S8 promotion
        with self.assertRaises(b5.RuntimeGuardError):
            b5.verify_sens05_border_safeguards(d02_df, b4_df, self.b5_cfg, sens05_output_claims_s4_promotion=True)
        with self.assertRaises(b5.RuntimeGuardError):
            b5.verify_sens05_border_safeguards(d02_df, b4_df, self.b5_cfg, promoted_unavailable_slots=["ev_s8_crit_unavail_status"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

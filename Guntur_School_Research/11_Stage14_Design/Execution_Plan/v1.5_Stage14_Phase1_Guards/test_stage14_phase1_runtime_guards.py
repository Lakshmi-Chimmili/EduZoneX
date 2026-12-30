"""Unit tests for Stage 14 Phase 1 Runtime Guards (v1.5)."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from stage14_phase1_runtime_guards import (
    Phase1GuardError,
    validate_access_channel_separation,
    validate_copdem_aux_record,
    validate_evidence_disposition,
    validate_phase1_scientific_invariants,
    validate_vertical_reference,
    verify_phase1_preflight,
)

LIVE_ROOT = Path(r"C:\Guntur_School_Research")


class TestStage14Phase1RuntimeGuards(unittest.TestCase):
    def test_01_live_preflight_passes(self):
        res = verify_phase1_preflight(LIVE_ROOT)
        self.assertEqual(res["preflight_status"], "PASSED")
        self.assertTrue(res["execution_authorized"])
        self.assertGreaterEqual(res["frozen_files_verified"], 14)

    def _build_isolated_fixture(self, tmp_dir: Path) -> Path:
        root = tmp_dir / "ws"
        root.mkdir()
        src_auth = LIVE_ROOT / "11_Stage14_Design/Phase1_Supervisor_Approval/AUTH-S14-P1_Final.json"
        src_cfg = LIVE_ROOT / "11_Stage14_Design/Execution_Plan/v1.5_Stage14_Phase1_Guards/stage14_phase1_runtime_config.json"
        cfg = json.loads(src_cfg.read_text(encoding="utf-8"))
        # Copy minimal frozen files referenced in expected_frozen_hashes
        for rel in cfg["expected_frozen_hashes"]:
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(LIVE_ROOT / rel, dst)
        auth_dst = root / cfg["authorization_artifact"]
        auth_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_auth, auth_dst)
        cfg_dst = root / "11_Stage14_Design/Execution_Plan/v1.5_Stage14_Phase1_Guards/stage14_phase1_runtime_config.json"
        cfg_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_cfg, cfg_dst)
        for sub in cfg["allowed_execution_subdirs"]:
            (root / cfg["phase1_execution_root"] / sub).mkdir(parents=True, exist_ok=True)
        return root

    def test_02_fail_closed_on_unlocked_restricted_or_parcel_flag(self):
        with tempfile.TemporaryDirectory() as td:
            r = self._build_isolated_fixture(Path(td))
            auth_p = r / "11_Stage14_Design/Phase1_Supervisor_Approval/AUTH-S14-P1_Final.json"
            data = json.loads(auth_p.read_text(encoding="utf-8"))
            data["restricted_access_authorized"] = True
            auth_p.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(Phase1GuardError):
                verify_phase1_preflight(r)

    def test_03_fail_closed_on_frozen_baseline_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            r = self._build_isolated_fixture(Path(td))
            target = r / "11_Stage14_Design/Phase1_Supervisor_Approval/Stage14_Phase1_Amendment_Register.csv"
            target.write_text("tampered", encoding="utf-8")
            with self.assertRaises(Phase1GuardError):
                verify_phase1_preflight(r)

    def test_04_fail_closed_on_prohibited_wp_or_dirty_tmp(self):
        with tempfile.TemporaryDirectory() as td:
            r = self._build_isolated_fixture(Path(td))
            (r / "12_Stage14_Execution/v1/_tmp/stale.tmp").write_text("x", encoding="utf-8")
            with self.assertRaises(Phase1GuardError):
                verify_phase1_preflight(r)
            (r / "12_Stage14_Execution/v1/_tmp/stale.tmp").unlink()
            (r / "12_Stage14_Execution/v1/03_QA_Reports/WP14-03_draft.csv").write_text("x", encoding="utf-8")
            with self.assertRaises(Phase1GuardError):
                verify_phase1_preflight(r)

    def test_05_amendment_01_copdem_aux_non_substitute(self):
        validate_copdem_aux_record({
            "product_identity": "COP-DEM_GLO-30_WBM",
            "version": "2024_1",
            "resolution": "30m",
            "source_metadata": "ESA_PRISM",
            "intended_interpretation": "Global water body mask only",
            "substituted_for_local_dtm": False,
            "substituted_for_flood2024": False,
            "substituted_for_ftl": False,
        })
        with self.assertRaises(Phase1GuardError):
            validate_copdem_aux_record({
                "product_identity": "COP-DEM_GLO-30_WBM",
                "version": "2024_1",
                "resolution": "30m",
                "source_metadata": "ESA_PRISM",
                "intended_interpretation": "Water mask",
                "substituted_for_ftl": True,
            })

    def test_06_amendment_02_vertical_ref_blocks_epsg3855_msl_assumption(self):
        validate_vertical_reference({"vertical_reference_status": "UNRESOLVED"})
        with self.assertRaises(Phase1GuardError):
            validate_vertical_reference({"assumes_epsg3855_is_msl": True, "vertical_reference_status": "VERIFIED"})
        with self.assertRaises(Phase1GuardError):
            validate_vertical_reference({"silent_elevation_transform": True, "vertical_reference_status": "UNRESOLVED"})

    def test_07_amendment_03_restricted_access_separation(self):
        validate_access_channel_separation({
            "channel_type": "RESTRICTED_INSTITUTIONAL",
            "status": "HOLD_PENDING_OFFICIAL_RELEASE",
            "official_permission_documented": False,
            "retrieval_executed": False,
        }, restricted_access_authorized=False)
        with self.assertRaises(Phase1GuardError):
            validate_access_channel_separation({
                "channel_type": "RESTRICTED_INSTITUTIONAL",
                "status": "HOLD_PENDING_OFFICIAL_RELEASE",
                "retrieval_executed": True,
            }, restricted_access_authorized=False)

    def test_08_amendment_04_and_scientific_invariants(self):
        validate_evidence_disposition({
            "disposition": "ACCEPTED_FOR_DOWNSTREAM_WP",
            "accepted_target_wp": "WP14-03",
        })
        with self.assertRaises(Phase1GuardError):
            validate_evidence_disposition({"disposition": "ACCEPTED_FOR_DOWNSTREAM_WP"})
        with self.assertRaises(Phase1GuardError):
            validate_evidence_disposition({
                "disposition": "ACCEPTED_FOR_DOWNSTREAM_WP",
                "accepted_target_wp": "WP14-03",
                "establishes_vacancy": True,
            })
        with self.assertRaises(Phase1GuardError):
            validate_phase1_scientific_invariants({"automated_ocr_numeric_table_parse": True})
        with self.assertRaises(Phase1GuardError):
            validate_phase1_scientific_invariants({"forced_school_matching": True})
        with self.assertRaises(Phase1GuardError):
            validate_phase1_scientific_invariants({"census_rescaled": True})


if __name__ == "__main__":
    unittest.main(verbosity=2)

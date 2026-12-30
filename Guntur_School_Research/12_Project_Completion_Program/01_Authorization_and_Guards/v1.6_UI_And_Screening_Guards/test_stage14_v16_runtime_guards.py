"""Unit tests for Stage 14 v1.6 UI & Symbolic Screening Guards."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from stage14_v16_runtime_guards import (
    V16GuardError,
    validate_symbolic_record,
    validate_ui_payload_governance,
    verify_v16_preflight,
)

LIVE_ROOT = Path(r"C:\Guntur_School_Research")


class TestStage14V16RuntimeGuards(unittest.TestCase):
    def test_01_live_v16_preflight_passes(self):
        res = verify_v16_preflight(LIVE_ROOT)
        self.assertEqual(res["preflight_status"], "PASSED")
        self.assertEqual(res["v15_preflight"], "PASSED")
        self.assertTrue(res["ui_application_development_authorized"])
        self.assertTrue(res["symbolic_screening_research_authorized"])
        self.assertGreaterEqual(res["protected_files_verified"], 17)

    def test_02_fail_closed_if_parcel_or_scoring_unlocked(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            cfg_src = LIVE_ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards/stage14_v16_runtime_config.json"
            auth_src = LIVE_ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/AUTH-S14-UI-DEV-01_Final.json"
            cfg = json.loads(cfg_src.read_text(encoding="utf-8"))
            auth = json.loads(auth_src.read_text(encoding="utf-8"))
            auth["suitability_scoring_authorized"] = True
            bad_auth = td_p / "bad_auth.json"
            bad_auth.write_text(json.dumps(auth), encoding="utf-8")
            cfg["authorization_artifact"] = str(bad_auth)
            bad_cfg = td_p / "bad_cfg.json"
            bad_cfg.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(V16GuardError):
                verify_v16_preflight(LIVE_ROOT, bad_cfg)

    def test_03_symbolic_invariants_reject_legal_exclusion_and_zero_risk(self):
        validate_symbolic_record({
            "screening_class": "Priority Search Corridor",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "missing_hazard_treated_as_zero_risk": False,
            "claims_parcel_availability_or_vacancy": False,
        })
        with self.assertRaises(V16GuardError):
            validate_symbolic_record({
                "screening_class": "Excluded Area",
                "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
                "legal_exclusion_activated": True,
            })
        with self.assertRaises(V16GuardError):
            validate_symbolic_record({
                "screening_class": "Priority Search Corridor",
                "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
                "missing_hazard_treated_as_zero_risk": True,
            })

    def test_04_ui_governance_rejects_udise_link_and_worldpop_downscale(self):
        validate_ui_payload_governance({
            "analysis_crs": "EPSG:32644",
            "display_crs": "EPSG:4326",
            "udise_apsdma_linked": False,
            "census_demand_prohibited": True,
            "downscaled_worldpop_1km_to_100m": False,
            "claims_dsm_is_dtm": False,
        })
        with self.assertRaises(V16GuardError):
            validate_ui_payload_governance({"analysis_crs": "EPSG:32644", "udise_apsdma_linked": True})
        with self.assertRaises(V16GuardError):
            validate_ui_payload_governance({"analysis_crs": "EPSG:32644", "downscaled_worldpop_1km_to_100m": True})


if __name__ == "__main__":
    unittest.main(verbosity=2)

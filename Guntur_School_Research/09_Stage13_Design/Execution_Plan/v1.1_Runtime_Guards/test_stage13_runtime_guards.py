# -*- coding: utf-8 -*-
"""Isolated unit tests for Stage 13 runtime guards (REV-01..REV-05). Never touches production files."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage13_runtime_guards as guards  # noqa: E402

CFG_PATH = Path(__file__).resolve().parent / "stage13_runtime_config.json"


class TestStage13RuntimeGuards(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = guards.load_runtime_config(CFG_PATH)

    def test_rev01_sequential_a08_and_e02_e05(self) -> None:
        # Block IND-A08b before IND-A08a
        with self.assertRaises(guards.RuntimeGuardError):
            guards.verify_sequential_step("Batch 1", "IND-A08b", {}, self.cfg)
        # Allow IND-A08b after IND-A08a passes QA
        guards.verify_sequential_step("Batch 1", "IND-A08b", {"IND-A08a": {"status": "QA_PASS"}}, self.cfg)
        # Block IND-E05 before IND-E02 passes QA
        with self.assertRaises(guards.RuntimeGuardError):
            guards.verify_sequential_step("Batch 4", "IND-E05", {"IND-E02": {"status": "RUNNING"}}, self.cfg)
        # Allow IND-E05 after IND-E02 passes QA
        guards.verify_sequential_step("Batch 4", "IND-E05", {"IND-E02": {"status": "QA_PASS"}}, self.cfg)

    def test_rev02_batch3_d02_prerequisite_for_c05_and_batch4(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            exec_root = Path(tmp)
            (exec_root / "_markers").mkdir(parents=True)
            (exec_root / "02_Tier3_Grid").mkdir(parents=True)
            # Fail if batch_3_DONE missing (specifically testing IND-C05!)
            with self.assertRaises(guards.RuntimeGuardError):
                guards.verify_batch3_d02_prerequisite(exec_root, "Batch 4", "IND-C05", self.cfg)
            # Create valid D02 file + batch_3_DONE marker -> IND-C05 passes
            d02 = exec_root / "02_Tier3_Grid/mock_ind_d02.parquet"
            d02.write_bytes(b"MOCK_D02_VALID")
            d02_sha = guards.sha256_file(d02)
            (exec_root / "_markers/batch_3_DONE.json").write_text(json.dumps({
                "status": "DONE",
                "qa_passed": True,
                "outputs": [{"indicator_id": "IND-D02", "relative_path": "02_Tier3_Grid/mock_ind_d02.parquet", "sha256": d02_sha}],
            }), encoding="utf-8")
            marker = guards.verify_batch3_d02_prerequisite(exec_root, "Batch 4", "IND-C05", self.cfg)
            self.assertTrue(marker["qa_passed"])
            # Tamper D02 file -> hash mismatch halts IND-C05
            d02.write_bytes(b"TAMPERED")
            with self.assertRaises(guards.RuntimeGuardError):
                guards.verify_batch3_d02_prerequisite(exec_root, "Batch 4", "IND-C05", self.cfg)

    def test_rev03_batch0_manifest_membership_and_mock_verification(self) -> None:
        # Real config lists Stage13_Execution_Plan_SHA256.csv & Stage13_Final_Runtime_Guardrails_Extraction.md
        manifests = set(self.cfg["rev_03_batch0_verification_targets"]["manifests"])
        req_files = {x["relative_path"] for x in self.cfg["rev_03_batch0_verification_targets"]["individual_files_required"]}
        self.assertIn("09_Stage13_Design/Execution_Plan/v1/Stage13_Execution_Plan_SHA256.csv", manifests)
        self.assertIn("09_Stage13_Design/Supervisor_Review/v1.2/Stage13_Final_Runtime_Guardrails_Extraction.md", req_files)
        # Verify synthetic mock manifest validation succeeds, and fails if a required file is missing
        with tempfile.TemporaryDirectory() as tmp:
            mroot = Path(tmp)
            p_doc = mroot / "09_Stage13_Design/Supervisor_Review/v1.2/Stage13_Final_Runtime_Guardrails_Extraction.md"
            p_doc.parent.mkdir(parents=True)
            p_doc.write_text("mock guardrails", encoding="utf-8")
            p_plan_doc = mroot / "09_Stage13_Design/Execution_Plan/v1/dummy.md"
            p_plan_doc.parent.mkdir(parents=True)
            p_plan_doc.write_text("mock plan", encoding="utf-8")
            m_plan = mroot / "09_Stage13_Design/Execution_Plan/v1/Stage13_Execution_Plan_SHA256.csv"
            with m_plan.open("w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["file_name", "relative_path", "sha256"])
                w.writerow(["dummy.md", "09_Stage13_Design/Execution_Plan/v1/dummy.md", guards.sha256_file(p_plan_doc)])
            m_aud = mroot / "09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Independent_Audit_SHA256.csv"
            with m_aud.open("w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["file_name", "relative_path", "sha256"])
                w.writerow(["Stage13_Final_Runtime_Guardrails_Extraction.md", "09_Stage13_Design/Supervisor_Review/v1.2/Stage13_Final_Runtime_Guardrails_Extraction.md", guards.sha256_file(p_doc)])
            mock_cfg = {
                "rev_03_batch0_verification_targets": {
                    "manifests": [
                        "09_Stage13_Design/Execution_Plan/v1/Stage13_Execution_Plan_SHA256.csv",
                        "09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Independent_Audit_SHA256.csv",
                    ],
                    "individual_files_required": [
                        {"relative_path": "09_Stage13_Design/Supervisor_Review/v1.2/Stage13_Final_Runtime_Guardrails_Extraction.md", "expected_sha256": guards.sha256_file(p_doc)}
                    ],
                }
            }
            res = guards.verify_batch0_manifests(mroot, mock_cfg)
            self.assertEqual(res["status"], "PASS")
            p_doc.unlink()
            with self.assertRaises(guards.RuntimeGuardError):
                guards.verify_batch0_manifests(mroot, mock_cfg)

    def test_rev04_batch7_provenance_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eroot = Path(tmp)
            f1 = eroot / "01_Tier1_2_Tables/mock_b1.csv"
            f1.parent.mkdir(parents=True)
            f1.write_text("col1\n1\n", encoding="utf-8")
            out_m = eroot / "05_QA_Reports/Stage13_Execution_SHA256_Manifest.csv"
            guards.write_batch7_provenance_manifest(
                eroot, out_m,
                [{"relative_path": "01_Tier1_2_Tables/mock_b1.csv", "batch_id": "Batch 1", "indicator_ids": "IND-A01,IND-A03", "source_provenance": "SRC-L01:Guntur_School_Master_2024_25.csv"}],
                self.cfg,
            )
            with out_m.open(encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                rows = list(reader)
            for col in ("batch_id", "indicator_ids", "source_provenance", "sha256", "size_bytes", "relative_path"):
                self.assertIn(col, reader.fieldnames)
            self.assertEqual(rows[0]["batch_id"], "Batch 1")
            # Reject missing provenance
            with self.assertRaises(guards.RuntimeGuardError):
                guards.write_batch7_provenance_manifest(
                    eroot, out_m,
                    [{"relative_path": "01_Tier1_2_Tables/mock_b1.csv", "batch_id": "Batch 1", "indicator_ids": "IND-A01", "source_provenance": ""}],
                    self.cfg,
                )

    def test_rev05_a11c_a10c_zero_fill_and_b04_quarantine_and_blk02(self) -> None:
        valid_a11c = {
            "bpl": {"row_present_count": 1817, "omitted_count": 1, "denominator_used": 1817, "zero_filled_rows": 0},
            "minority": {"row_present_count": 1428, "omitted_count": 390, "denominator_used": 1428, "zero_filled_rows": 0},
            "cwsn": {"row_present_count": 950, "omitted_count": 868, "denominator_used": 950, "zero_filled_rows": 0},
        }
        valid_a10c = {"hs_applicable_count": 188, "non_hs_not_applicable_count": 1630, "zero_filled_rows": 0}
        guards.guard_a11c_a10c_denominators(valid_a11c, valid_a10c, self.cfg)
        # Halt on BPL zero-fill
        bad_a11c = json.loads(json.dumps(valid_a11c))
        bad_a11c["bpl"]["zero_filled_rows"] = 1
        with self.assertRaises(guards.RuntimeGuardError):
            guards.guard_a11c_a10c_denominators(bad_a11c, valid_a10c, self.cfg)
        # Halt on IND-A10c denominator shift
        with self.assertRaises(guards.RuntimeGuardError):
            guards.guard_a11c_a10c_denominators(valid_a11c, {"hs_applicable_count": 190, "non_hs_not_applicable_count": 1628, "zero_filled_rows": 0}, self.cfg)
        # IND-B04 quarantine valid + demand blocking
        b04 = guards.guard_b04_census_quarantine(2280250, 2200291, 79959, self.cfg)
        self.assertEqual(b04["Evidence_Class"], "UNRESOLVED")
        self.assertTrue(b04["DEMAND_USE_PROHIBITED"])
        self.assertTrue(b04["ind_f05_census_quarantine_flag"])
        with self.assertRaises(guards.RuntimeGuardError):
            guards.assert_census_excluded_from_demand({"input_sources": ["IND-B04"], "input_fields": ["tot_p"]})
        # BLK-02 Option A check + execution lock check
        guards.assert_blk02_resolved(self.cfg)
        with self.assertRaises(guards.RuntimeGuardError):
            guards.assert_blk02_resolved(self.cfg, requested_phase="Stage13A")
        with self.assertRaises(guards.RuntimeGuardError):
            guards.assert_execution_authorized(self.cfg, cli_authorized=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)

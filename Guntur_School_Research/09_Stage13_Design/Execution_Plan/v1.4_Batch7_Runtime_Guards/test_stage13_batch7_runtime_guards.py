# -*- coding: utf-8 -*-
"""Unit & live read-only preflight tests for v1.4_Batch7_Runtime_Guards.

All fail-closed negative scenarios use isolated tempfile.TemporaryDirectory() fixtures
to eliminate live-root coupling (AUD-B6-01 lesson applied without touching accepted v1.3).
Never executes Batch 7 scientific/QA jobs or creates live Batch 7 / Stage 14 artifacts.
"""

import copy
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

THIS_DIR = Path(__file__).resolve().parent
EXEC_PLAN = THIS_DIR.parent
for _p in (
    str(THIS_DIR),
    str(EXEC_PLAN / "v1.3_Batch6_Runtime_Guards"),
    str(EXEC_PLAN / "v1.2_Batch5_Runtime_Guards"),
    str(EXEC_PLAN / "v1.1_Runtime_Guards"),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage13_runtime_guards as v11  # noqa: E402
import stage13_batch5_runtime_guards as v12  # noqa: E402
import stage13_batch6_runtime_guards as b6  # noqa: E402
import stage13_batch7_runtime_guards as b7  # noqa: E402

ROOT = Path(r"C:\Guntur_School_Research")
EX_ROOT = ROOT / "10_Stage13_Execution" / "v1"


class TestStage13Batch7RuntimeGuards(unittest.TestCase):
    def setUp(self) -> None:
        self.v11_cfg = v11.load_runtime_config(EXEC_PLAN / "v1.1_Runtime_Guards" / "stage13_runtime_config.json")
        self.v12_cfg = v12.load_batch5_config(EXEC_PLAN / "v1.2_Batch5_Runtime_Guards" / "stage13_batch5_runtime_config.json")
        self.b6_cfg = b6.load_batch6_config(EXEC_PLAN / "v1.3_Batch6_Runtime_Guards" / "stage13_batch6_runtime_config.json")
        self.b7_cfg = b7.load_batch7_config(THIS_DIR / "stage13_batch7_runtime_config.json")

    def test_01_batch7_and_stage14_locks_stay_closed(self) -> None:
        self.assertFalse(self.b7_cfg["execution_authorized"])
        self.assertFalse(self.b7_cfg["batch7_execution_authorized"])
        self.assertFalse(self.b7_cfg["stage14_execution_authorized"])
        with self.assertRaises(b7.RuntimeGuardError):
            b7.assert_batch7_execution_authorized(self.b7_cfg, self.v11_cfg, self.b6_cfg, cli_authorized=True)
        with self.assertRaises(b7.RuntimeGuardError):
            b7.assert_stage14_blocked(ROOT, EX_ROOT, self.b7_cfg, stage14_authorized=True)

        with tempfile.TemporaryDirectory() as tmp:
            t_root = Path(tmp)
            (t_root / "Stage14").mkdir()
            with self.assertRaises(b7.RuntimeGuardError):
                b7.assert_stage14_blocked(t_root, t_root, self.b7_cfg, stage14_authorized=False)

    def test_02_live_readonly_batch7_preflight_passes(self) -> None:
        res = b7.verify_batch7_preflight(
            ROOT, EX_ROOT, self.b7_cfg, self.b6_cfg, self.v12_cfg, self.v11_cfg, verify_parquet_content=True
        )
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(len(res["markers_verified"]), 7)
        self.assertEqual(res["baseline_21_manifests_verified"], 21)
        self.assertEqual(res["batch7_pre_review_manifest_verified"], 6)
        self.assertEqual(res["batch6_audit"]["batch6_audit_verdict"], "ACCEPT BATCH 6")
        self.assertEqual(res["production_files_verified"], 33)

    def test_03_isolated_b6_marker_and_audit_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ex = Path(tmp)
            b6_auth = copy.deepcopy(self.b6_cfg)
            b6_auth["batch7_execution_authorized"] = True

            # Missing batch_6_DONE.json fails closed cleanly in isolated tmp
            with self.assertRaises(b7.RuntimeGuardError):
                b6.assert_batch7_blocked_until_b6_accepted(ex, b6_auth, batch6_accepted=True)

            # Invalid batch_6_DONE.json (qa_passed=False) fails closed
            (ex / "_markers").mkdir()
            (ex / "_markers" / "batch_6_DONE.json").write_text(json.dumps({"status": "DONE", "qa_passed": False}), encoding="utf-8")
            with self.assertRaises(b7.RuntimeGuardError):
                b6.assert_batch7_blocked_until_b6_accepted(ex, b6_auth, batch6_accepted=True)

            # Valid batch_6_DONE.json passes only when authorized & accepted
            (ex / "_markers" / "batch_6_DONE.json").write_text(json.dumps({"status": "DONE", "qa_passed": True}), encoding="utf-8")
            b6.assert_batch7_blocked_until_b6_accepted(ex, b6_auth, batch6_accepted=True)

            # Rejected Batch 6 Independent Audit fails closed
            aud = ex / "05_QA_Reports" / "Batch6_Independent_Audit"
            aud.mkdir(parents=True)
            (aud / "Stage13_Batch6_Independent_Audit_Report.md").write_text("**REJECT BATCH 6**", encoding="utf-8")
            (aud / "Stage13_Batch6_Open_Findings.csv").write_text("finding_id,severity\nAUD-1,MINOR\n", encoding="utf-8")
            (aud / "Stage13_Batch6_Contract_Validation.csv").write_text("contract_id,audit_status\nB6-OUT-01,PASS\n", encoding="utf-8")
            with self.assertRaises(b7.RuntimeGuardError):
                b7.verify_batch6_audit_accepted(ex, self.b7_cfg)

    def test_04_upstream_mutation_unexpected_files_and_stale_tmp_fail_closed(self) -> None:
        # Live snapshot passes zero-mutation check
        snap = b7.snapshot_upstream_hashes(ROOT, EX_ROOT, self.b7_cfg)
        self.assertGreaterEqual(len(snap), 60)
        self.assertEqual(b7.assert_zero_upstream_mutation(ROOT, EX_ROOT, snap)["upstream_mutation_check"], "PASS")

        # Simulated 1-byte tamper triggers RuntimeGuardError
        bad_snap = dict(snap)
        first_key = next(iter(bad_snap))
        bad_snap[first_key] = "0" * 64
        with self.assertRaises(b7.RuntimeGuardError):
            b7.assert_zero_upstream_mutation(ROOT, EX_ROOT, bad_snap)

        # Synthetic 34th production file fails verify_33_production_files
        with tempfile.TemporaryDirectory() as tmp:
            ex = Path(tmp)
            for folder, cnt in self.b7_cfg["mandatory_batch7_upstream"]["expected_production_folders"].items():
                d = ex / folder
                d.mkdir(parents=True)
                for i in range(cnt):
                    (d / f"f_{i}.csv").write_text("a\n1\n", encoding="utf-8")
            self.assertEqual(b7.verify_33_production_files(ex, self.b7_cfg)["production_files_verified"], 33)
            (ex / "04_Completeness" / "unauthorized_extra.csv").write_text("x\n1\n", encoding="utf-8")
            with self.assertRaises(b7.RuntimeGuardError):
                b7.verify_33_production_files(ex, self.b7_cfg)

        # Non-empty _tmp/ triggers preflight halt
        with tempfile.TemporaryDirectory() as tmp:
            ex = Path(tmp)
            (ex / "_tmp").mkdir()
            (ex / "_tmp" / "stale.part").write_text("partial", encoding="utf-8")
            with mock.patch.object(b6, "verify_batch6_preflight", return_value={"upstream_manifests": 15}):
                with self.assertRaises(b7.RuntimeGuardError):
                    b7.verify_batch7_preflight(ROOT, ex, self.b7_cfg, self.b6_cfg, self.v12_cfg, self.v11_cfg, verify_parquet_content=False)

    def test_05_stage14_and_blending_ast_scan(self) -> None:
        self.assertEqual(b7.scan_batch7_script_ast("x = 2 + 2\n", self.b7_cfg, self.b6_cfg, "clean.py")["ast_status"], "PASS")
        for bad_line in (
            "s = 'suitability_score'\n",
            "w = 'mcda_weight'\n",
            "p = 'run_stage14'\n",
            "l = 'legal_setback_active'\n",
            "u = df.udise_scr_calc\n",
        ):
            with self.assertRaises(b7.RuntimeGuardError):
                b7.scan_batch7_script_ast(bad_line, self.b7_cfg, self.b6_cfg, "bad.py")

    def test_06_batch7_manifest_and_marker_37_vs_38_contract(self) -> None:
        bc = self.b7_cfg["batch7_output_contract"]
        req_cols = self.v11_cfg["rev_04_batch7_manifest_schema"]["required_columns"]
        with tempfile.TemporaryDirectory() as tmp:
            ex = Path(tmp)
            rels_prod = []
            for folder, cnt in self.b7_cfg["mandatory_batch7_upstream"]["expected_production_folders"].items():
                d = ex / folder
                d.mkdir(parents=True)
                for i in range(cnt):
                    fp = d / f"prod_{i}.csv"
                    fp.write_text(f"id\n{i}\n", encoding="utf-8")
                    rels_prod.append(f"{folder}/{fp.name}")

            rels_qa = [bc["validation_report_path"]] + bc["companion_csv_paths"]
            for r in rels_qa:
                fp = ex / r
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_text("ok\n", encoding="utf-8")

            manifest_fp = ex / bc["manifest_path"]
            marker_fp = ex / bc["marker_path"]
            marker_fp.parent.mkdir(parents=True, exist_ok=True)

            def build_manifest(items):
                with manifest_fp.open("w", encoding="utf-8", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=req_cols)
                    w.writeheader()
                    for rel, bid, inds in items:
                        fp = ex / rel
                        w.writerow({
                            "file_name": fp.name,
                            "relative_path": rel,
                            "size_bytes": fp.stat().st_size,
                            "sha256": b7.sha256_file(fp),
                            "generated_date": "2026-12-11",
                            "stage_status": "STAGE13_COMPLETE",
                            "batch_id": bid,
                            "indicator_ids": inds,
                            "source_provenance": "test",
                        })

            valid_items = [(r, "Batch 1..6", "IND-A01") for r in rels_prod] + [(r, "Batch 7", "BATCH7_FINAL_QA") for r in rels_qa]
            build_manifest(valid_items)
            m_outputs = [{"relative_path": r, "sha256": b7.sha256_file(ex / r)} for r, _, _ in valid_items]
            m_outputs.append({"relative_path": bc["manifest_path"], "sha256": b7.sha256_file(manifest_fp)})
            marker_fp.write_text(json.dumps({"status": "DONE", "qa_passed": True, "outputs": m_outputs}), encoding="utf-8")

            res = b7.validate_batch7_manifest_and_marker_contract(ex, manifest_fp, marker_fp, self.b7_cfg, self.v11_cfg)
            self.assertEqual(res["manifest_entries_verified"], 37)
            self.assertEqual(res["marker_outputs_verified"], 38)

            # Fail closed: invalid QA token
            bad_tok = list(valid_items)
            bad_tok[-1] = (rels_qa[-1], "Batch 7", "FABRICATED_IND_99")
            build_manifest(bad_tok)
            with self.assertRaises(b7.RuntimeGuardError):
                b7.validate_batch7_manifest_and_marker_contract(ex, manifest_fp, marker_fp, self.b7_cfg, self.v11_cfg)

            # Fail closed: self-referencing manifest included as 38th manifest row
            bad_self = list(valid_items) + [(bc["manifest_path"], "Batch 7", "BATCH7_FINAL_QA")]
            with manifest_fp.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=req_cols)
                w.writeheader()
                for rel, bid, inds in bad_self:
                    fp = ex / rel
                    w.writerow({
                        "file_name": fp.name, "relative_path": rel, "size_bytes": fp.stat().st_size,
                        "sha256": b7.sha256_file(fp), "generated_date": "2026-12-11",
                        "stage_status": "STAGE13_COMPLETE", "batch_id": bid, "indicator_ids": inds, "source_provenance": "test",
                    })
            with self.assertRaises(b7.RuntimeGuardError):
                b7.validate_batch7_manifest_and_marker_contract(ex, manifest_fp, marker_fp, self.b7_cfg, self.v11_cfg)


if __name__ == "__main__":
    unittest.main(verbosity=2)

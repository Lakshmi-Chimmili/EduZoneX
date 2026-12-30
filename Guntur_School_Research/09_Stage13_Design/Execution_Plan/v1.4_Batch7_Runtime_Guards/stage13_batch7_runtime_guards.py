# -*- coding: utf-8 -*-
"""Stage 13 Batch 7 Runtime Guard Package (v1.4_Batch7_Runtime_Guards).

Strictly isolated extension over frozen v1.1_Runtime_Guards, v1.2_Batch5_Runtime_Guards,
and accepted v1.3_Batch6_Runtime_Guards.
Verifies Batches 0-6 DONE markers, all 21 baseline SHA-256 manifests + Batch 7 Pre-Execution
Review manifest, Batch 6 Independent Audit ACCEPT BATCH 6 verdict, all 33 committed
scientific production files, zero _tmp/ leftovers, zero upstream mutation, and strict
Batch 7 & Stage 14 execution/contract guards.
"""

from __future__ import annotations

import ast
import csv
import json
import sys
from pathlib import Path
from typing import Any, Mapping

import pandas as pd

EXEC_PLAN_DIR = Path(__file__).resolve().parent.parent
V11_GUARD_DIR = EXEC_PLAN_DIR / "v1.1_Runtime_Guards"
V12_GUARD_DIR = EXEC_PLAN_DIR / "v1.2_Batch5_Runtime_Guards"
V13_GUARD_DIR = EXEC_PLAN_DIR / "v1.3_Batch6_Runtime_Guards"
for _p in (str(V13_GUARD_DIR), str(V12_GUARD_DIR), str(V11_GUARD_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage13_runtime_guards as v11  # noqa: E402
import stage13_batch5_runtime_guards as v12  # noqa: E402
import stage13_batch6_runtime_guards as b6  # noqa: E402

RuntimeGuardError = v11.RuntimeGuardError
sha256_file = v11.sha256_file


def load_batch7_config(config_path: Path) -> dict[str, Any]:
    """Load Batch 7 runtime guard configuration."""
    return json.loads(config_path.read_text(encoding="utf-8"))


def assert_batch7_execution_authorized(
    b7_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
    b6_config: Mapping[str, Any],
    cli_authorized: bool = False,
) -> None:
    """Block Batch 7 execution unless explicitly authorized across all configs and CLI."""
    v11.assert_execution_authorized(v11_config, cli_authorized=cli_authorized)
    if not (
        b7_config.get("execution_authorized")
        and b7_config.get("batch7_execution_authorized")
        and b6_config.get("batch7_execution_authorized")
        and cli_authorized
    ):
        raise RuntimeGuardError("EXECUTION_LOCKED: Batch 7 execution requires explicit supervisor authorization (AUTH-B7).")


def assert_stage14_blocked(
    root: Path,
    exec_root: Path,
    b7_config: Mapping[str, Any],
    stage14_authorized: bool = False,
) -> None:
    """Fail closed if Stage 14 authorization, directories, scores, or legal activation appear."""
    if stage14_authorized or b7_config.get("stage14_execution_authorized", False):
        raise RuntimeGuardError("STAGE14 BLOCKED: Stage 14 execution is strictly prohibited under Stage 13.")
    for dname in b7_config["stage14_and_blending_guardrails"]["prohibited_stage14_dirs"]:
        if (root / dname).exists() or (exec_root / dname).exists():
            raise RuntimeGuardError(f"STAGE14 BLOCKED: Prohibited Stage 14 directory '{dname}' detected.")


def verify_batch6_audit_accepted(exec_root: Path, b7_config: Mapping[str, Any]) -> dict[str, Any]:
    """Verify Batch 6 Independent Audit exists, passes 3/3 contracts, and holds ACCEPT BATCH 6."""
    req = b7_config["mandatory_batch7_upstream"]["batch6_audit_requirements"]
    rep_fp = exec_root / req["audit_report_path"]
    of_fp = exec_root / req["open_findings_path"]
    cv_fp = exec_root / req["contract_validation_path"]
    for fp in (rep_fp, of_fp, cv_fp):
        if not fp.is_file():
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Missing Batch 6 audit artifact {fp}.")

    rep_txt = rep_fp.read_text(encoding="utf-8")
    if req["required_verdict_token"] not in rep_txt:
        raise RuntimeGuardError("BATCH7 PREFLIGHT FAIL: Batch 6 Independent Audit verdict is NOT 'ACCEPT BATCH 6'.")

    bad_sev = set(req["forbidden_finding_severities"])
    with of_fp.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            sev = str(row.get("severity", "")).strip().upper()
            if sev in bad_sev:
                raise RuntimeGuardError(
                    f"BATCH7 PREFLIGHT FAIL: Batch 6 audit has blocking finding {row.get('finding_id')} ({sev})."
                )

    with cv_fp.open("r", encoding="utf-8-sig", newline="") as fh:
        cv_rows = list(csv.DictReader(fh))
    if len(cv_rows) != int(req["expected_contracts_count"]):
        raise RuntimeGuardError(
            f"BATCH7 PREFLIGHT FAIL: Batch 6 Contract Validation rows={len(cv_rows)} != {req['expected_contracts_count']}."
        )
    for row in cv_rows:
        if row.get("audit_status") != "PASS":
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Contract {row.get('contract_id')} did not PASS.")

    return {"batch6_audit_verdict": "ACCEPT BATCH 6", "contracts_verified": len(cv_rows)}


def verify_33_production_files(exec_root: Path, b7_config: Mapping[str, Any]) -> dict[str, Any]:
    """Verify exact 33 production files across the 4 Stage 13 data directories with zero unexpected files."""
    exp_folders = b7_config["mandatory_batch7_upstream"]["expected_production_folders"]
    found: list[str] = []
    for folder, exp_cnt in exp_folders.items():
        dpath = exec_root / folder
        if not dpath.is_dir():
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Missing production directory {dpath}.")
        files = sorted(p for p in dpath.iterdir() if p.is_file())
        if len(files) != int(exp_cnt):
            raise RuntimeGuardError(
                f"BATCH7 PREFLIGHT FAIL: Directory '{folder}' has {len(files)} files (expected {exp_cnt})."
            )
        found.extend(f"{folder}/{p.name}" for p in files)
    if len(found) != int(b7_config["mandatory_batch7_upstream"]["expected_production_total"]):
        raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Production file total {len(found)} != 33.")
    return {"production_files_verified": len(found), "paths": found}


def verify_batch7_preflight(
    root: Path,
    exec_root: Path,
    b7_config: Mapping[str, Any],
    b6_config: Mapping[str, Any],
    b5_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
    verify_parquet_content: bool = True,
    require_no_tmp_or_b7_done: bool = True,
) -> dict[str, Any]:
    """Fail-closed Batch 7 preflight verifying Batches 0-6, 21 manifests, Batch 6 Audit, 33 outputs, and clean _tmp/."""
    assert_stage14_blocked(root, exec_root, b7_config, stage14_authorized=False)

    # 1. Run v1.3 Batch 6 preflight checks (Stage 13 upstream manifests + Batches 0-5 + Batch 5 Audit)
    pre_b6 = b6.verify_batch6_preflight(
        root, exec_root, b6_config, b5_config, v11_config, verify_parquet_content=verify_parquet_content
    )

    # 2. Check no _FAILED markers (including batch_6_FAILED / batch_7_FAILED)
    for rel_fail in b7_config["mandatory_batch7_upstream"]["forbidden_failed_markers"]:
        fp = exec_root / rel_fail
        if fp.exists():
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Forbidden failure marker present: {fp}")

    if require_no_tmp_or_b7_done:
        tmp_dir = exec_root / "_tmp"
        if tmp_dir.exists() and any(tmp_dir.rglob("*")):
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Non-empty _tmp/ staging directory at {tmp_dir}.")
        b7_done = exec_root / "_markers" / "batch_7_DONE.json"
        if b7_done.exists():
            raise RuntimeGuardError("BATCH7 PREFLIGHT FAIL: _markers/batch_7_DONE.json already exists before authorized run.")

    # 3. Verify ALL Batch 0..6 DONE markers and every persisted output hash
    marker_summaries = []
    for rel_mrk in b7_config["mandatory_batch7_upstream"]["required_done_markers"]:
        mp = exec_root / rel_mrk
        if not mp.is_file():
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Missing completion marker {mp}")
        marker = json.loads(mp.read_text(encoding="utf-8"))
        if marker.get("status") != "DONE" or marker.get("qa_passed") is not True:
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Marker {mp.name} not DONE/qa_passed=True.")
        outputs = marker.get("outputs", [])
        if not outputs:
            raise RuntimeGuardError(f"BATCH7 PREFLIGHT FAIL: Marker {mp.name} has empty outputs ledger.")
        for entry in outputs:
            out_fp = exec_root / entry.get("relative_path", "")
            exp_h = str(entry.get("sha256", "")).lower()
            if not v12.HEX64.match(exp_h) or not out_fp.is_file() or sha256_file(out_fp).lower() != exp_h:
                raise RuntimeGuardError(
                    f"BATCH7 PREFLIGHT FAIL: Marker {mp.name} verification failed on {entry.get('relative_path')}."
                )
        marker_summaries.append({"marker": mp.name, "outputs_verified": len(outputs)})

    # 4. Verify all 21 baseline manifests + Batch 7 Pre-Execution Review manifest
    man_summaries = []
    for item in b7_config["mandatory_batch7_upstream"]["required_21_baseline_manifests"]:
        mpath = (root / item["path"]) if item["base"] == "ROOT" else (exec_root / item["path"])
        res = v12._verify_single_manifest(
            root, exec_root, item["label"], mpath, item["base"], expected_count=item.get("expected_count")
        )
        man_summaries.append(res)

    b7_per = b7_config["mandatory_batch7_upstream"]["batch7_pre_review_manifest"]
    b7_per_fp = exec_root / b7_per["path"]
    b7_per_res = v12._verify_single_manifest(
        root, exec_root, b7_per["label"], b7_per_fp, b7_per["base"], expected_count=b7_per["expected_count"]
    )

    # 5. Verify Batch 6 Independent Audit ACCEPT BATCH 6
    b6_aud = verify_batch6_audit_accepted(exec_root, b7_config)

    # 6. Verify 33 scientific production files + Batch 6 completeness invariants on disk
    prod_res = verify_33_production_files(exec_root, b7_config)
    if verify_parquet_content:
        u17 = pd.read_csv(exec_root / "04_Completeness" / "stage13_f04_f05_units_17.csv", dtype={"analysis_unit_id": str})
        m18 = pd.read_csv(exec_root / "04_Completeness" / "stage13_f04_f05_mandals_18.csv", dtype={"mandal_lgd": "int64"})
        g243 = pd.read_parquet(exec_root / "04_Completeness" / "stage13_f04_f05_grid_243931.parquet")
        b6.verify_ind_f04_dataframe(u17, "units_17", b6_config, s4_border_promotion_authorized=False)
        b6.verify_ind_f04_dataframe(m18, "mandals_18", b6_config, s4_border_promotion_authorized=False)
        b6.verify_ind_f04_dataframe(g243, "grid_243931", b6_config, s4_border_promotion_authorized=True)
        b6.verify_ind_f05_and_guardrails(u17, b6_config)
        b6.verify_ind_f05_and_guardrails(m18, b6_config)
        b6.verify_ind_f05_and_guardrails(g243, b6_config)

    return {
        "status": "PASS",
        "upstream_stage13_manifests": pre_b6["upstream_manifests"],
        "markers_verified": marker_summaries,
        "baseline_21_manifests_verified": len(man_summaries),
        "batch7_pre_review_manifest_verified": b7_per_res["entries_verified"],
        "batch6_audit": b6_aud,
        "production_files_verified": prod_res["production_files_verified"],
    }


def snapshot_upstream_hashes(root: Path, exec_root: Path, b7_config: Mapping[str, Any]) -> dict[str, str]:
    """Capture deterministic SHA-256 baseline of all 33 production files, markers, manifests, and guard packages."""
    snap: dict[str, str] = {}
    prod_res = verify_33_production_files(exec_root, b7_config)
    for rel in prod_res["paths"]:
        snap[f"EX:{rel}"] = sha256_file(exec_root / rel)
    for rel_mrk in b7_config["mandatory_batch7_upstream"]["required_done_markers"]:
        snap[f"EX:{rel_mrk}"] = sha256_file(exec_root / rel_mrk)
    for item in b7_config["mandatory_batch7_upstream"]["required_21_baseline_manifests"]:
        p = (root / item["path"]) if item["base"] == "ROOT" else (exec_root / item["path"])
        key_pfx = "RT" if item["base"] == "ROOT" else "EX"
        snap[f"{key_pfx}:{item['path']}"] = sha256_file(p)
    for gdir in b7_config["base_guard_packages"]:
        for fp in sorted((root / gdir).glob("*")):
            if fp.is_file():
                rel_p = str(fp.relative_to(root)).replace("\\", "/")
                snap[f"RT:{rel_p}"] = sha256_file(fp)
    return snap


def assert_zero_upstream_mutation(
    root: Path,
    exec_root: Path,
    baseline_snapshot: Mapping[str, str],
) -> dict[str, Any]:
    """Fail closed if ANY Batch 0-6 production artifact, marker, manifest, or guard file mutated."""
    drifts: list[str] = []
    for k, exp_h in baseline_snapshot.items():
        base_tag, rel = k.split(":", 1)
        fp = (root / rel) if base_tag == "RT" else (exec_root / rel)
        if not fp.is_file() or sha256_file(fp).lower() != exp_h.lower():
            drifts.append(rel)
    if drifts:
        raise RuntimeGuardError(f"UPSTREAM MUTATION DETECTED in {len(drifts)} file(s): {drifts[:5]}")
    return {"upstream_mutation_check": "PASS", "files_verified": len(baseline_snapshot)}


def scan_batch7_script_ast(source_code: str, b7_config: Mapping[str, Any], b6_config: Mapping[str, Any], script_label: str = "<script>") -> dict[str, Any]:
    """Static AST scan prohibiting Stage 14, scoring, weighting, ranking, legal activation, and UDISE pooled tokens."""
    b6.scan_batch6_script_ast(source_code, b6_config, script_label=script_label)
    tree = ast.parse(source_code, filename=script_label)
    bad = tuple(t.lower() for t in b7_config["stage14_and_blending_guardrails"]["prohibited_ast_tokens"])
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            low = node.value.lower()
            for tok in bad:
                if tok in low:
                    violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited Stage 14/blending token '{tok}'")
    if violations:
        raise RuntimeGuardError(f"BATCH7 AST HALT in {script_label}: " + "; ".join(violations[:10]))
    return {"script": script_label, "ast_status": "PASS", "violations": 0}


def validate_batch7_manifest_and_marker_contract(
    exec_root: Path,
    manifest_fp: Path,
    marker_fp: Path,
    b7_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
) -> dict[str, Any]:
    """Enforce DEC-B7-01 / DEC-B7-02 exact N=37 manifest & N+1=38 DONE marker contract."""
    bc = b7_config["batch7_output_contract"]
    req_cols = v11_config["rev_04_batch7_manifest_schema"]["required_columns"]

    if not manifest_fp.is_file():
        raise RuntimeGuardError(f"BATCH7 CONTRACT FAIL: Missing manifest {manifest_fp}.")
    with manifest_fp.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != req_cols:
            raise RuntimeGuardError(f"BATCH7 MANIFEST SCHEMA FAIL: columns {reader.fieldnames} != {req_cols}.")
        rows = list(reader)

    if len(rows) != int(bc["expected_manifest_entries"]):
        raise RuntimeGuardError(f"BATCH7 MANIFEST COUNT FAIL: {len(rows)} != {bc['expected_manifest_entries']} (33 prod + 4 QA).")

    prod_res = verify_33_production_files(exec_root, b7_config)
    expected_qa = set(bc["companion_csv_paths"]) | {bc["validation_report_path"]}
    expected_set = set(prod_res["paths"]) | expected_qa

    seen: list[str] = []
    qa_token = bc["reserved_qa_tokens"]["batch7_qa"]
    for row in rows:
        rel = str(row["relative_path"]).replace("\\", "/")
        if rel == bc["manifest_path"] or rel == bc["marker_path"]:
            raise RuntimeGuardError(f"BATCH7 MANIFEST FAIL: Forbidden self/marker entry '{rel}' in manifest.")
        if not row["indicator_ids"] or not str(row["indicator_ids"]).strip():
            raise RuntimeGuardError(f"BATCH7 MANIFEST FAIL: Blank indicator_ids on '{rel}'.")
        if rel in expected_qa and row["indicator_ids"].strip() != qa_token:
            raise RuntimeGuardError(f"BATCH7 MANIFEST FAIL: QA artifact '{rel}' must carry token '{qa_token}'.")
        fp = exec_root / rel
        if not fp.is_file() or sha256_file(fp).lower() != str(row["sha256"]).lower() or fp.stat().st_size != int(row["size_bytes"]):
            raise RuntimeGuardError(f"BATCH7 MANIFEST HASH/SIZE FAIL on '{rel}'.")
        seen.append(rel)

    if len(set(seen)) != len(seen) or set(seen) != expected_set:
        raise RuntimeGuardError("BATCH7 MANIFEST COVERAGE FAIL: Duplicate, missing, or unrecognized relative_path entries.")

    if not marker_fp.is_file():
        raise RuntimeGuardError(f"BATCH7 MARKER FAIL: Missing marker {marker_fp}.")
    mdata = json.loads(marker_fp.read_text(encoding="utf-8"))
    if mdata.get("status") != "DONE" or mdata.get("qa_passed") is not True:
        raise RuntimeGuardError("BATCH7 MARKER FAIL: status != DONE or qa_passed != True.")
    outputs = mdata.get("outputs", [])
    if len(outputs) != int(bc["expected_marker_outputs"]):
        raise RuntimeGuardError(f"BATCH7 MARKER COUNT FAIL: {len(outputs)} != {bc['expected_marker_outputs']} (37 + manifest).")

    exp_marker_set = expected_set | {bc["manifest_path"]}
    m_seen = []
    for ent in outputs:
        rel = str(ent.get("relative_path", "")).replace("\\", "/")
        fp = exec_root / rel
        if not fp.is_file() or sha256_file(fp).lower() != str(ent.get("sha256", "")).lower():
            raise RuntimeGuardError(f"BATCH7 MARKER HASH FAIL on '{rel}'.")
        m_seen.append(rel)
    if len(set(m_seen)) != len(m_seen) or set(m_seen) != exp_marker_set:
        raise RuntimeGuardError("BATCH7 MARKER COVERAGE FAIL: Marker outputs != 37 manifest entries + Stage13_Execution_SHA256_Manifest.csv.")

    return {"manifest_entries_verified": len(rows), "marker_outputs_verified": len(outputs), "contract_status": "PASS"}

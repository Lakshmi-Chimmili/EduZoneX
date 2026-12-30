# -*- coding: utf-8 -*-
"""Runtime guard implementation for Stage 13 unified batch execution (REV-01..REV-05)."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Sequence


class RuntimeGuardError(RuntimeError):
    """Raised whenever a mandatory Stage 13 runtime guard or prerequisite fails."""


def sha256_file(path: Path) -> str:
    """Compute lowercase hexadecimal SHA-256 digest for a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_runtime_config(config_path: Path) -> dict[str, Any]:
    """Load and validate Stage 13 runtime configuration."""
    return json.loads(config_path.read_text(encoding="utf-8"))


def assert_execution_authorized(config: Mapping[str, Any], cli_authorized: bool = False) -> None:
    """Block accidental indicator execution unless explicitly authorized."""
    if not (config.get("execution_authorized") and cli_authorized):
        raise RuntimeGuardError("EXECUTION_LOCKED: Stage 13 execution requires explicit supervisor authorization.")


def assert_blk02_resolved(config: Mapping[str, Any], requested_phase: str | None = None) -> None:
    """REV-05 / BLK-02: Enforce Option A unified batch architecture and reject Stage13A/13B splits."""
    blk02 = config.get("blk_02_resolution", {})
    if blk02.get("status") != "RESOLVED" or blk02.get("selected_architecture") != "OPTION_A_UNIFIED_DEPENDENCY_BATCHES":
        raise RuntimeGuardError("BLK-02: Architecture Option A is not locked cleanly in runtime config.")
    if requested_phase and requested_phase in set(blk02.get("forbidden_phase_split", [])):
        raise RuntimeGuardError(f"BLK-02: Forbidden phase split '{requested_phase}' requested; Option A forbids Stage13A/13B.")


def verify_sequential_step(
    batch_id: str,
    target_indicator: str,
    completed_steps: Mapping[str, Mapping[str, Any]],
    config: Mapping[str, Any],
) -> None:
    """REV-01: Require strict sequential completion and QA PASS for intra-batch prerequisite indicators."""
    chains = config.get("rev_01_sequential_chains", {}).get(batch_id, [])
    for upstream, downstream in chains:
        if target_indicator != downstream:
            continue
        rec = completed_steps.get(upstream)
        if rec is None or rec.get("status") != "QA_PASS":
            raise RuntimeGuardError(
                f"REV-01: Sequential gate blocked {downstream} in {batch_id}; prerequisite {upstream} has not passed QA."
            )


def verify_batch3_d02_prerequisite(
    exec_root: Path,
    target_batch: str,
    target_indicator: str,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    """REV-02: Require verified batch_3_DONE.json and valid IND-D02 output SHA-256 hashes before Batch 4 (incl. IND-C05)."""
    gate_cfg = config["rev_02_batch3_hard_prerequisite"]
    gated_batches = set(gate_cfg.get("dependent_batches", []))
    gated_inds = set(gate_cfg.get("explicitly_gated_batch4_indicators", []))
    if target_batch not in gated_batches and target_indicator not in gated_inds:
        return {}

    failed_marker = exec_root / "_markers" / "batch_3_FAILED.json"
    if failed_marker.exists():
        raise RuntimeGuardError(f"REV-02: Failed marker present ({failed_marker}); cannot run {target_indicator}.")

    done_marker = exec_root / gate_cfg["required_marker"]
    if not done_marker.exists():
        raise RuntimeGuardError(f"REV-02: Missing required Batch 3 marker ({done_marker}) for {target_indicator}.")

    marker = json.loads(done_marker.read_text(encoding="utf-8"))
    if marker.get("status") != "DONE" or marker.get("qa_passed") is not True:
        raise RuntimeGuardError(f"REV-02: Batch 3 marker not QA-verified DONE for {target_indicator}.")

    outputs = marker.get("outputs", [])
    d02_outputs = [o for o in outputs if o.get("indicator_id") == "IND-D02" or "d02" in str(o.get("relative_path", "")).lower()]
    if not d02_outputs:
        raise RuntimeGuardError("REV-02: Batch 3 marker lacks persisted IND-D02 output hash records.")

    for entry in d02_outputs:
        out_path = exec_root / entry["relative_path"]
        if not out_path.exists():
            raise RuntimeGuardError(f"REV-02: Missing IND-D02 artifact {out_path} required by {target_indicator}.")
        actual_sha = sha256_file(out_path).lower()
        if actual_sha != str(entry["sha256"]).lower():
            raise RuntimeGuardError(f"REV-02: SHA-256 mismatch on IND-D02 artifact {out_path} ({actual_sha}).")
    return marker


def _resolve_manifest_entry_path(root: Path, manifest_path: Path, row: Mapping[str, str]) -> Path:
    rel = row.get("relative_path") or row.get("path") or ""
    norm_mp = str(manifest_path).replace("\\", "/")
    if "Stage12A/Stage12A_SHA256_Manifest.csv" in norm_mp:
        return root / "08_Stage12_Revised_Preparation/v1/01_Raw_Downloads" / rel
    if "Stage12A_Revision_SHA256_Manifest.csv" in norm_mp:
        return root / "08_Stage12_Revised_Preparation/v1" / rel
    if row.get("full_path"):
        return Path(row["full_path"])
    return root / rel if rel else Path("")


def verify_batch0_manifests(root: Path, config: Mapping[str, Any]) -> dict[str, Any]:
    """REV-03: Verify all required upstream manifests + Stage13_Execution_Plan_SHA256.csv + Guardrails extraction file."""
    targets = config["rev_03_batch0_verification_targets"]
    manifest_rels = targets["manifests"]
    required_check = {
        "09_Stage13_Design/Execution_Plan/v1/Stage13_Execution_Plan_SHA256.csv",
        "09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Independent_Audit_SHA256.csv",
    }
    if not required_check.issubset(set(manifest_rels)):
        raise RuntimeGuardError("REV-03: Batch 0 config omits mandatory Execution_Plan or Audit v1.2 manifest.")

    req_files = targets.get("individual_files_required", [])
    if not any("Stage13_Final_Runtime_Guardrails_Extraction.md" in f["relative_path"] for f in req_files):
        raise RuntimeGuardError("REV-03: Batch 0 config omits Stage13_Final_Runtime_Guardrails_Extraction.md.")

    manifest_summary = []
    for rel_mp in manifest_rels:
        mp = root / rel_mp
        if not mp.exists():
            raise RuntimeGuardError(f"REV-03: Missing required manifest {mp}.")
        with mp.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        for r in rows:
            p = _resolve_manifest_entry_path(root, mp, r)
            if not p.exists():
                raise RuntimeGuardError(f"REV-03: Missing file referenced in {rel_mp}: {p}")
            if sha256_file(p).lower() != str(r["sha256"]).lower():
                raise RuntimeGuardError(f"REV-03: SHA-256 mismatch for {p} in {rel_mp}")
        manifest_summary.append({"manifest": rel_mp, "entries_verified": len(rows), "self_sha256": sha256_file(mp)})

    file_summary = []
    for item in req_files:
        fp = root / item["relative_path"]
        if not fp.exists():
            raise RuntimeGuardError(f"REV-03: Missing required governance file {fp}.")
        actual = sha256_file(fp).lower()
        exp = item.get("expected_sha256")
        if exp and actual != str(exp).lower():
            raise RuntimeGuardError(f"REV-03: SHA-256 mismatch for {fp}: got {actual}, expected {exp}")
        file_summary.append({"file": item["relative_path"], "sha256": actual})

    return {"manifests": manifest_summary, "required_files": file_summary, "status": "PASS"}


def guard_a11c_a10c_denominators(
    a11c_stats: Mapping[str, Mapping[str, Any]],
    a10c_stats: Mapping[str, Any],
    config: Mapping[str, Any],
) -> None:
    """REV-05.1: Enforce zero-fill halt trigger and strict denominator invariance on IND-A11c and IND-A10c."""
    rules = config["rev_05_safeguards"]
    expected_omitted = rules["ind_a11c_expected_omitted"]
    expected_total = int(rules["ind_a11c_expected_total_schools"])

    for key, exp_omit in expected_omitted.items():
        rec = a11c_stats.get(key)
        if not rec:
            raise RuntimeGuardError(f"REV-05: Missing IND-A11c sub-table summary for '{key}'.")
        if rec.get("zero_filled_rows", 0) > 0:
            raise RuntimeGuardError(f"REV-05 ZERO-FILL HALT: Zero-fill detected in IND-A11c '{key}' ({rec['zero_filled_rows']} rows).")
        present = int(rec["row_present_count"])
        omitted = int(rec["omitted_count"])
        denom = int(rec["denominator_used"])
        if present + omitted != expected_total or omitted != exp_omit or denom != present:
            raise RuntimeGuardError(
                f"REV-05 DENOMINATOR HALT: IND-A11c '{key}' present={present}, omitted={omitted} (expected {exp_omit}), denom={denom}."
            )

    hs_app = int(a10c_stats.get("hs_applicable_count", -1))
    hs_na = int(a10c_stats.get("non_hs_not_applicable_count", -1))
    hs_zero_filled = int(a10c_stats.get("zero_filled_rows", 0))
    if hs_zero_filled > 0:
        raise RuntimeGuardError("REV-05 ZERO-FILL HALT: Zero-fill detected on IND-A10c NOT_APPLICABLE schools.")
    if hs_app != int(rules["ind_a10c_expected_hs_applicable"]) or hs_na != int(rules["ind_a10c_expected_na"]):
        raise RuntimeGuardError(
            f"REV-05 DENOMINATOR HALT: IND-A10c denominator shift (hs_app={hs_app}, na={hs_na}; expected 188 / 1,630)."
        )


def guard_b04_census_quarantine(
    village_sum: int,
    mandal_sum: int,
    reconciled_divergence: int,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    """REV-05.2: Emit quarantined IND-B04 audit payload ONLY and block mismatched Census reconciliation."""
    qcfg = config["rev_05_safeguards"]["ind_b04_census_quarantine"]
    observed_gap = int(village_sum) - int(mandal_sum)
    expected_gap = int(qcfg["expected_divergence"])
    if observed_gap != expected_gap or int(reconciled_divergence) != expected_gap:
        raise RuntimeGuardError(
            f"REV-05 IND-B04 HALT: Census divergence mismatch (observed={observed_gap}, stage9b={reconciled_divergence}, expected={expected_gap})."
        )
    return {
        "indicator_id": "IND-B04",
        "Evidence_Class": qcfg["evidence_class"],
        "DEMAND_USE_PROHIBITED": bool(qcfg["demand_use_prohibited"]),
        "village_sum": int(village_sum),
        "mandal_sum": int(mandal_sum),
        "ind_b04_census_gap_persons": observed_gap,
        "reconciliation_source": qcfg["reconciliation_source"],
        "ind_f05_census_quarantine_flag": True,
    }


def assert_census_excluded_from_demand(payload_or_inputs: Mapping[str, Any]) -> None:
    """REV-05.2: Reject any demand/ratio/ranking/weight pipeline referencing Census 2011 or missing quarantine block."""
    forbidden_keys = {"census2011_mandal_pop_unresolved", "tot_p", "total_population", "IND-B04", "IND-B05"}
    used_sources = set(payload_or_inputs.get("input_sources", [])) | set(payload_or_inputs.get("input_fields", []))
    overlap = forbidden_keys & used_sources
    if overlap:
        raise RuntimeGuardError(f"REV-05 CENSUS BLOCK: Demand pipeline illegally referenced quarantined Census keys: {sorted(overlap)}.")
    if payload_or_inputs.get("census_demand_allowed", False):
        raise RuntimeGuardError("REV-05 CENSUS BLOCK: census_demand_allowed=True is strictly prohibited.")


def write_batch7_provenance_manifest(
    exec_root: Path,
    manifest_out: Path,
    records: Sequence[Mapping[str, Any]],
    config: Mapping[str, Any],
    generated_date: str = "2026-12-10",
    stage_status: str = "STAGE13_EXECUTION_VALIDATED",
) -> Path:
    """REV-04: Write Batch 7 Stage13_Execution_SHA256_Manifest.csv with mandatory provenance columns."""
    req_cols = config["rev_04_batch7_manifest_schema"]["required_columns"]
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = manifest_out.with_suffix(".csv.part")
    with tmp_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=req_cols)
        writer.writeheader()
        for rec in records:
            for req_meta in ("batch_id", "indicator_ids", "source_provenance", "relative_path"):
                if not rec.get(req_meta) or str(rec[req_meta]).strip() == "":
                    raise RuntimeGuardError(f"REV-04: Missing required provenance metadata '{req_meta}' in Batch 7 manifest record.")
            fp = exec_root / rec["relative_path"]
            if not fp.exists():
                raise RuntimeGuardError(f"REV-04: Output file does not exist for hashing: {fp}")
            writer.writerow({
                "file_name": fp.name,
                "relative_path": str(rec["relative_path"]).replace("\\", "/"),
                "size_bytes": fp.stat().st_size,
                "sha256": sha256_file(fp),
                "generated_date": rec.get("generated_date", generated_date),
                "stage_status": rec.get("stage_status", stage_status),
                "batch_id": rec["batch_id"],
                "indicator_ids": rec["indicator_ids"],
                "source_provenance": rec["source_provenance"],
            })
    tmp_path.replace(manifest_out)
    return manifest_out

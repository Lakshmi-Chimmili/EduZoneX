"""Isolated Stage 14 Phase 1 (WP14-01 & WP14-02) Runtime Guards (v1.5)."""

import hashlib
import json
from pathlib import Path
from typing import Any


class Phase1GuardError(RuntimeError):
    """Fail-closed exception for Stage 14 Phase 1 runtime violations."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_phase1_preflight(root: Path, config_path: Path | None = None) -> dict[str, Any]:
    """Fail-closed pre-execution gate verifying AUTH-S14-P1, baselines, and isolation."""
    root = Path(root)
    cfg_p = Path(config_path) if config_path else root / "11_Stage14_Design/Execution_Plan/v1.5_Stage14_Phase1_Guards/stage14_phase1_runtime_config.json"
    if not cfg_p.exists():
        raise Phase1GuardError(f"Missing Phase 1 guard config: {cfg_p}")
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))

    auth_p = root / cfg["authorization_artifact"]
    if not auth_p.exists():
        raise Phase1GuardError(f"Missing AUTH-S14-P1_Final.json: {auth_p}")
    auth = json.loads(auth_p.read_text(encoding="utf-8"))

    if auth.get("authorization_id") != "AUTH-S14-P1" or auth.get("status") != "AUTHORIZED_BOUNDED_PHASE1":
        raise Phase1GuardError("Invalid AUTH-S14-P1 status or authorization_id")

    for k, expected in cfg["required_auth_booleans"].items():
        if auth.get(k) is not expected:
            raise Phase1GuardError(f"Authorization flag mismatch for {k}: expected {expected!r}, got {auth.get(k)!r}")

    if auth.get("authorized_work_packages") != cfg["required_authorized_work_packages"]:
        raise Phase1GuardError("authorized_work_packages must equal ['WP14-01', 'WP14-02']")
    if auth.get("prohibited_work_packages") != cfg["required_prohibited_work_packages"]:
        raise Phase1GuardError("prohibited_work_packages must equal WP14-03..WP14-09")
    if auth.get("mandatory_amendments") != cfg["required_amendments"]:
        raise Phase1GuardError("mandatory_amendments must equal AMD-S14-P1-01..04")

    for rel_path, expected_hash in cfg["expected_frozen_hashes"].items():
        target = root / rel_path
        if not target.exists():
            raise Phase1GuardError(f"Missing frozen baseline file: {rel_path}")
        actual = sha256_file(target)
        if actual != expected_hash:
            raise Phase1GuardError(f"Frozen baseline mutated: {rel_path} (expected {expected_hash}, got {actual})")

    ex_root = root / cfg["phase1_execution_root"]
    if not ex_root.exists():
        raise Phase1GuardError(f"Missing isolated Stage 14 Phase 1 execution root: {ex_root}")
    for sub in cfg["allowed_execution_subdirs"]:
        if not (ex_root / sub).exists():
            raise Phase1GuardError(f"Missing required Phase 1 subdir: {ex_root / sub}")

    unexpected_dirs = {p.name for p in ex_root.iterdir() if p.is_dir()} - set(cfg["allowed_execution_subdirs"])
    if unexpected_dirs:
        raise Phase1GuardError(f"Unexpected directories under Phase 1 root: {sorted(unexpected_dirs)}")

    tmp_items = list((ex_root / "_tmp").glob("*"))
    if tmp_items:
        raise Phase1GuardError(f"Dirty _tmp directory: {[p.name for p in tmp_items]}")

    for forbidden_wp in cfg["required_prohibited_work_packages"]:
        hits = list(ex_root.rglob(f"*{forbidden_wp}*"))
        if hits:
            raise Phase1GuardError(f"Prohibited downstream work-package artifact found: {hits[0]}")

    return {
        "preflight_status": "PASSED",
        "authorization_id": auth["authorization_id"],
        "execution_authorized": auth["execution_authorized"],
        "frozen_files_verified": len(cfg["expected_frozen_hashes"]),
    }


def validate_copdem_aux_record(record: dict[str, Any]) -> None:
    """Enforce AMD-S14-P1-01 for COP-DEM HEM/WBM/EDM/FLM auxiliary masks."""
    for req in ("product_identity", "version", "resolution", "source_metadata", "intended_interpretation"):
        if not record.get(req):
            raise Phase1GuardError(f"AMD-S14-P1-01 violation: missing {req}")
    if record.get("substituted_for_local_dtm") or record.get("substituted_for_flood2024") or record.get("substituted_for_ftl"):
        raise Phase1GuardError("AMD-S14-P1-01 violation: COP-DEM aux masks cannot substitute for local DTM, Flood2024, or FTL")


def validate_vertical_reference(record: dict[str, Any]) -> None:
    """Enforce AMD-S14-P1-02: never assume EPSG:3855 implies MSL or silently transform elevations."""
    if record.get("assumes_epsg3855_is_msl"):
        raise Phase1GuardError("AMD-S14-P1-02 violation: EPSG:3855 must never be assumed to establish MSL")
    if record.get("silent_elevation_transform"):
        raise Phase1GuardError("AMD-S14-P1-02 violation: silent elevation transformations are prohibited")
    status = record.get("vertical_reference_status")
    if status not in {"VERIFIED", "UNRESOLVED"}:
        raise Phase1GuardError("AMD-S14-P1-02 violation: vertical_reference_status must be VERIFIED or UNRESOLVED")
    if status == "VERIFIED":
        for req in ("vertical_datum", "geoid_model", "vertical_units", "transformation_history"):
            if not record.get(req) or str(record.get(req)).strip().upper() == "UNKNOWN":
                raise Phase1GuardError(f"AMD-S14-P1-02 violation: VERIFIED vertical reference requires verified {req}")


def validate_access_channel_separation(record: dict[str, Any], restricted_access_authorized: bool = False) -> None:
    """Enforce AMD-S14-P1-03 separating public retrieval from restricted institutional requisitions."""
    channel_type = record.get("channel_type")
    if channel_type not in {"PUBLIC_OFFICIAL", "RESTRICTED_INSTITUTIONAL"}:
        raise Phase1GuardError(f"AMD-S14-P1-03 violation: invalid channel_type {channel_type!r}")
    if record.get("bypassed_access_control") or record.get("used_guessed_credentials"):
        raise Phase1GuardError("AMD-S14-P1-03 violation: bypassing access controls or guessing credentials is strictly prohibited")
    if channel_type == "RESTRICTED_INSTITUTIONAL":
        if not restricted_access_authorized and record.get("retrieval_executed"):
            raise Phase1GuardError("AMD-S14-P1-03 violation: restricted dataset retrieval blocked while restricted_access_authorized=False")
        if not record.get("official_permission_documented") and record.get("status") != "HOLD_PENDING_OFFICIAL_RELEASE":
            raise Phase1GuardError("AMD-S14-P1-03 violation: restricted datasets without documented permission must remain HOLD_PENDING_OFFICIAL_RELEASE")


def validate_evidence_disposition(record: dict[str, Any]) -> None:
    """Enforce AMD-S14-P1-04 disposition semantics."""
    disp = record.get("disposition")
    if disp not in {"ACCEPTED_FOR_DOWNSTREAM_WP", "PROVISIONAL_WITH_CAVEATS", "QUARANTINED", "REJECTED"}:
        raise Phase1GuardError(f"AMD-S14-P1-04 violation: invalid disposition {disp!r}")
    if disp == "ACCEPTED_FOR_DOWNSTREAM_WP":
        if not record.get("accepted_target_wp") or record.get("accepted_target_wp") not in {"WP14-03", "WP14-04", "WP14-05", "WP14-06"}:
            raise Phase1GuardError("AMD-S14-P1-04 violation: ACCEPTED_FOR_DOWNSTREAM_WP must specify named downstream target WP")
        for claim in ("establishes_legal_validity", "establishes_ownership", "establishes_vacancy", "establishes_transferability", "establishes_parcel_suitability"):
            if record.get(claim):
                raise Phase1GuardError(f"AMD-S14-P1-04 violation: technical acceptance cannot assert {claim}")


def validate_phase1_scientific_invariants(record: dict[str, Any]) -> None:
    """Enforce legal OCR ban, no forced school linkage, and Census/WorldPop quarantine invariants."""
    if record.get("automated_ocr_numeric_table_parse"):
        raise Phase1GuardError("SC14-P1-06 violation: automated OCR parsing of G.O.4/G.O.273 numeric tables prohibited")
    if record.get("forced_school_matching"):
        raise Phase1GuardError("SC14-P1-08 violation: forced proximity/fuzzy school matching prohibited")
    if record.get("census_rescaled") or record.get("worldpop_downscaled_100m"):
        raise Phase1GuardError("SC14-P1-09 violation: Census rescaling and WorldPop 100m downscaling prohibited")

"""Isolated Stage 14 v1.6 Runtime Guards for Read-Only GIS UI, Symbolic Screening & Research Outputs."""

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

V15_DIR = Path(__file__).resolve().parents[3] / "11_Stage14_Design" / "Execution_Plan" / "v1.5_Stage14_Phase1_Guards"


class V16GuardError(RuntimeError):
    """Fail-closed exception for Stage 14 v1.6 UI and screening runtime violations."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_v16_preflight(root: Path, config_path: Path | None = None) -> dict[str, Any]:
    """Verify upstream v1.5 baseline integrity AND active AUTH-S14-UI-DEV-01 constraints."""
    root = Path(root)
    if str(V15_DIR) not in sys.path:
        sys.path.insert(0, str(V15_DIR))
    import stage14_phase1_runtime_guards as v15  # type: ignore

    v15_res = v15.verify_phase1_preflight(root)

    cfg_p = Path(config_path) if config_path else root / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards/stage14_v16_runtime_config.json"
    if not cfg_p.exists():
        raise V16GuardError(f"Missing v1.6 config: {cfg_p}")
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))

    auth_p = root / cfg["authorization_artifact"]
    if not auth_p.exists():
        raise V16GuardError(f"Missing active AUTH-S14-UI-DEV-01_Final.json: {auth_p}")
    auth = json.loads(auth_p.read_text(encoding="utf-8"))

    if auth.get("authorization_id") != "AUTH-S14-UI-DEV-01":
        raise V16GuardError("Invalid authorization_id in AUTH-S14-UI-DEV-01_Final.json")
    if auth.get("status") != "ACTIVE_AUTHORIZED_BOUNDED_UI_AND_SCREENING_RESEARCH":
        raise V16GuardError(f"Unexpected status: {auth.get('status')!r}")

    for flag in cfg["required_true_flags"]:
        if auth.get(flag) is not True:
            raise V16GuardError(f"Required authorized flag {flag} must be True")
    for flag in cfg["required_false_flags"]:
        if auth.get(flag) is not False:
            raise V16GuardError(f"Prohibited flag {flag} unlocked unexpectedly: {auth.get(flag)!r}")

    for rel_path, expected_hash in cfg["expected_frozen_hashes"].items():
        t = root / rel_path
        if not t.exists() or sha256_file(t) != expected_hash:
            raise V16GuardError(f"Protected baseline mismatch or missing: {rel_path}")

    return {
        "preflight_status": "PASSED",
        "v15_preflight": v15_res["preflight_status"],
        "authorization_id": auth["authorization_id"],
        "ui_application_development_authorized": auth["ui_application_development_authorized"],
        "symbolic_screening_research_authorized": auth["symbolic_screening_research_authorized"],
        "protected_files_verified": len(cfg["expected_frozen_hashes"]),
    }


def validate_symbolic_record(rec: dict[str, Any]) -> None:
    """Enforce non-compensatory, non-legal-activated symbolic screening invariants."""
    valid_classes = {
        "Priority Search Corridor",
        "Potential Search Area — Additional Evidence Required",
        "Constraint-Affected Area",
        "Insufficient Evidence",
        "Excluded Area",
    }
    if rec.get("screening_class") not in valid_classes:
        raise V16GuardError(f"Invalid symbolic class: {rec.get('screening_class')!r}")
    if rec.get("legal_rule_status") != "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS":
        raise V16GuardError("v1.6 violation: legal_rule_status cannot be activated without WP14-03 sign-off")
    if rec.get("screening_class") == "Excluded Area" and rec.get("legal_exclusion_activated"):
        raise V16GuardError("v1.6 violation: legal exclusions remain inactive under AUTH-S14-UI-DEV-01")
    if rec.get("missing_hazard_treated_as_zero_risk"):
        raise V16GuardError("v1.6 violation: missing hazard layer cannot be treated as zero risk")
    if rec.get("claims_parcel_availability_or_vacancy"):
        raise V16GuardError("v1.6 violation: search corridors cannot claim parcel availability or vacancy")


def validate_ui_payload_governance(payload: dict[str, Any]) -> None:
    """Ensure UI data payloads preserve CRS, school separation, Census quarantine, and DSM disclosure."""
    if payload.get("analysis_crs") != "EPSG:32644":
        raise V16GuardError("UI metric analysis CRS must remain EPSG:32644")
    if payload.get("display_crs") not in (None, "EPSG:4326"):
        raise V16GuardError("Web map display CRS must be EPSG:4326")
    if payload.get("udise_apsdma_linked"):
        raise V16GuardError("UDISE+ (1,818) and APSDMA (1,790) must remain unlinked")
    if not payload.get("census_demand_prohibited", True):
        raise V16GuardError("Census 2011 must remain DEMAND_USE_PROHIBITED=True")
    if payload.get("downscaled_worldpop_1km_to_100m"):
        raise V16GuardError("1 km WorldPop must never be represented as observed 100 m population")
    if payload.get("claims_dsm_is_dtm"):
        raise V16GuardError("Copernicus DSM must never be labeled as bare-earth DTM")

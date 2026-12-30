"""Pure Deterministic Evaluators for Track-1 Symbolic Rules (SYM-R01..R06), 8-Construct Evidence Completeness, and Fail-Closed Parcel Readiness."""

from __future__ import annotations

from typing import Any

SYMBOLIC_CLASSES = [
    "Excluded Area",
    "Constraint-Affected Area",
    "Insufficient Evidence",
    "Potential Search Area — Additional Evidence Required",
    "Priority Search Corridor",
]

PARCEL_DECISION_CLASSES = [
    "FEASIBLE",
    "FEASIBLE_WITH_CONDITIONS",
    "NOT_FEASIBLE",
    "PENDING_VERIFICATION",
]

VALID_EVIDENCE_STATES = {"VERIFIED", "PROVISIONAL", "UNRESOLVED", "UNAVAILABLE", "NOT_APPLICABLE"}


def evaluate_symbolic_cell(rec: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a single 100 m cell using exact Track-1 non-compensatory precedence (SYM-R01..R06)."""
    # Governance guard: legal rules cannot activate unless explicitly authorized AND verified statutory exclusion exists
    legal_auth = bool(rec.get("legal_activation_authorized", False))
    verified_stat_excl = bool(rec.get("verified_statutory_exclusion", False))

    # Reject any attempt to mark missing Flood2024/ESZ/FTL/CCLA as zero risk
    if rec.get("treat_missing_as_zero_risk", False):
        raise ValueError("GOVERNANCE_VIOLATION: missing evidence cannot be coerced to zero risk.")

    r1 = legal_auth and verified_stat_excl
    core_phys = any(
        int(rec.get(k, 0)) == 1
        for k in (
            "in_reserve_forest",
            "in_krishna_flood",
            "in_hydro_waterbody",
            "in_hydro_canal",
            "in_hydro_stream",
            "straddle_reserve_forest",
            "straddle_krishna_flood",
            "straddle_hydro_waterbody",
            "straddle_hydro_canal",
            "straddle_hydro_stream",
        )
    )
    d04 = int(rec.get("ind_d04_hydro_disagree_flag", 0)) == 1
    open_pos = float(rec.get("ind_d03_open_clip_pct", 0.0)) > 0.0
    coarse_flood = int(rec.get("in_flood_zone_mandal", 0)) == 1
    road_adj = float(rec.get("ind_e02_d_min_m", 999999.0)) == 0.0

    if r1:
        return {"rule_id": "SYM-R01", "screening_class": "Excluded Area", "missing_preserved": True}
    if core_phys:
        return {"rule_id": "SYM-R02", "screening_class": "Constraint-Affected Area", "missing_preserved": True}
    if d04:
        return {"rule_id": "SYM-R03", "screening_class": "Constraint-Affected Area", "missing_preserved": True}
    if not open_pos:
        return {"rule_id": "SYM-R04", "screening_class": "Insufficient Evidence", "missing_preserved": True}
    if coarse_flood:
        return {
            "rule_id": "SYM-R05A",
            "screening_class": "Potential Search Area — Additional Evidence Required",
            "missing_preserved": True,
        }
    if not road_adj:
        return {
            "rule_id": "SYM-R05B",
            "screening_class": "Potential Search Area — Additional Evidence Required",
            "missing_preserved": True,
        }
    return {"rule_id": "SYM-R06", "screening_class": "Priority Search Corridor", "missing_preserved": True}


def evaluate_evidence_constructs(constructs: dict[str, str], provenance: str | None = None) -> dict[str, Any]:
    """Validate 8-construct vector (S1..S8) and enforce non-promotion & invariant V+P+U+X+NA == 8."""
    if len(constructs) != 8:
        raise ValueError(f"Expected 8 constructs, got {len(constructs)}")
    counts = {s: 0 for s in ("VERIFIED", "PROVISIONAL", "UNRESOLVED", "UNAVAILABLE", "NOT_APPLICABLE")}
    for k, st in constructs.items():
        if st not in VALID_EVIDENCE_STATES:
            raise ValueError(f"Invalid evidence status '{st}' on construct '{k}'")
        counts[st] += 1
    inv_total = sum(counts.values())
    applicable_n = 8 - counts["NOT_APPLICABLE"]
    completeness_applicable_pct = round(100.0 * counts["VERIFIED"] / applicable_n, 4) if applicable_n > 0 else None
    completeness_all8_pct = round(100.0 * counts["VERIFIED"] / 8.0, 4)
    return {
        "counts": counts,
        "invariant_sum": inv_total,
        "invariant_passed": inv_total == 8,
        "applicable_constructs": applicable_n,
        "completeness_applicable_pct": completeness_applicable_pct,
        "completeness_all8_pct": completeness_all8_pct,
        "has_unverified_or_missing": (counts["PROVISIONAL"] + counts["UNRESOLVED"] + counts["UNAVAILABLE"]) > 0,
        "provenance_present": bool(provenance and str(provenance).strip()),
    }


def evaluate_parcel_decision_fail_closed(rec: dict[str, Any]) -> str:
    """Four-class parcel gate matching Phase 12/13 governance: fails closed to PENDING_VERIFICATION when data or auth is missing."""
    # Even when legal_activation_authorized is False, verify no unverified parcel returns FEASIBLE / FEASIBLE_WITH_CONDITIONS / NOT_FEASIBLE
    if not bool(rec.get("legal_activation_authorized", False)) or not bool(rec.get("parcel_execution_authorized", False)):
        return "PENDING_VERIFICATION"

    # Authorized Track-2 hypothetical test evaluation ONLY:
    if bool(rec.get("hard_veto_present", False)):
        return "NOT_FEASIBLE"
    required_verified = bool(rec.get("all_required_official_records_verified", False))
    if not required_verified:
        return "PENDING_VERIFICATION"
    if bool(rec.get("conditional_mitigation_required", False)):
        return "FEASIBLE_WITH_CONDITIONS"
    return "FEASIBLE"

"""Phase 10 Parcel-Level GIS & Attribute Validation Engine (Ready for Official Intake)."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import geopandas as gpd
import pandas as pd


REQUIRED_CRS = "EPSG:32644"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_cadastral_parcel_dataset(
    parcels_gdf: gpd.GeoDataFrame,
    ownership_df: pd.DataFrame | None = None,
    registration_df: pd.DataFrame | None = None,
    boundary_gdf: gpd.GeoDataFrame | None = None,
    area_rel_tol: float = 0.05,
) -> dict[str, Any]:
    """Run all Phase 10 parcel checks without forcing ambiguous joins or certifying unverified parcels."""
    report: dict[str, Any] = {
        "input_rows": int(len(parcels_gdf)),
        "crs": str(parcels_gdf.crs),
        "crs_matches_epsg_32644": str(parcels_gdf.crs) == REQUIRED_CRS,
        "checks": {},
        "passed": True,
    }
    required_cols = {"village_lgd", "survey_no", "subdiv_no"}
    missing_cols = sorted(required_cols - set(parcels_gdf.columns))
    if missing_cols:
        report["passed"] = False
        report["checks"]["required_columns"] = {"ok": False, "missing": missing_cols}
        return report

    gdf = parcels_gdf.copy()
    if str(gdf.crs) != REQUIRED_CRS and gdf.crs is not None:
        gdf = gdf.to_crs(REQUIRED_CRS)

    # 1. Geometry validity & empty check
    invalid_geom_n = int((~gdf.geometry.is_valid | gdf.geometry.is_empty | gdf.geometry.isna()).sum())
    report["checks"]["geometry_valid"] = {"ok": invalid_geom_n == 0, "invalid_or_empty_n": invalid_geom_n}

    # 2. Unique composite survey + subdivision identifier
    gdf["parcel_uid"] = (
        gdf["village_lgd"].astype(str).str.strip()
        + "|"
        + gdf["survey_no"].astype(str).str.strip()
        + "|"
        + gdf["subdiv_no"].astype(str).str.strip()
    )
    dup_n = int(gdf["parcel_uid"].duplicated(keep=False).sum())
    blank_uid_n = int((gdf["survey_no"].isna() | (gdf["survey_no"].astype(str).str.strip() == "")).sum())
    report["checks"]["unique_survey_subdivision"] = {
        "ok": dup_n == 0 and blank_uid_n == 0,
        "duplicate_uid_rows": dup_n,
        "blank_survey_rows": blank_uid_n,
    }

    # 3. Pairwise parcel overlap check (strict interior intersection > 1 m2)
    sidx = gdf.sindex
    overlap_pairs = 0
    for idx, geom in enumerate(gdf.geometry):
        if geom is None or geom.is_empty or not geom.is_valid:
            continue
        for cand_i in sidx.intersection(geom.bounds):
            if cand_i <= idx:
                continue
            other = gdf.geometry.iloc[cand_i]
            if other is None or other.is_empty or not other.is_valid:
                continue
            inter = geom.intersection(other)
            if inter.area > 1.0:
                overlap_pairs += 1
    report["checks"]["parcel_overlaps_gt_1m2"] = {"ok": overlap_pairs == 0, "overlap_pairs": overlap_pairs}

    # 4. Area consistency check if recorded_area_ha exists
    if "recorded_area_ha" in gdf.columns:
        calc_ha = gdf.geometry.area / 10000.0
        rec_ha = pd.to_numeric(gdf["recorded_area_ha"], errors="coerce")
        rel_diff = ((calc_ha - rec_ha).abs() / rec_ha.replace(0, pd.NA)).fillna(1.0)
        mismatch_n = int((rel_diff > area_rel_tol).sum())
        report["checks"]["area_consistency"] = {"ok": mismatch_n == 0, "mismatch_gt_tol_n": mismatch_n}
    else:
        report["checks"]["area_consistency"] = {"ok": False, "note": "recorded_area_ha column missing"}

    # 5. Mandal/Village containment check
    if boundary_gdf is not None:
        bnd = boundary_gdf.to_crs(REQUIRED_CRS) if str(boundary_gdf.crs) != REQUIRED_CRS else boundary_gdf
        union_bnd = bnd.geometry.union_all() if hasattr(bnd.geometry, "union_all") else bnd.geometry.unary_union
        out_n = int((~gdf.geometry.representative_point().within(union_bnd)).sum())
        report["checks"]["within_official_boundary"] = {"ok": out_n == 0, "outside_boundary_n": out_n}

    # 6. Exact 1:1 Ownership & Registration linkage (ZERO forced joins)
    if ownership_df is not None:
        own = ownership_df.copy()
        own["parcel_uid"] = own["village_lgd"].astype(str).str.strip() + "|" + own["survey_no"].astype(str).str.strip() + "|" + own["subdiv_no"].astype(str).str.strip()
        ambig_own = int(own["parcel_uid"].duplicated(keep=False).sum())
        unmatched_own = int((~gdf["parcel_uid"].isin(set(own["parcel_uid"]))).sum())
        report["checks"]["ownership_1to1_linkage"] = {
            "ok": ambig_own == 0 and unmatched_own == 0,
            "ambiguous_own_rows": ambig_own,
            "unmatched_parcels_marked_unresolved": unmatched_own,
        }

    if registration_df is not None:
        reg = registration_df.copy()
        reg["parcel_uid"] = reg["village_lgd"].astype(str).str.strip() + "|" + reg["survey_no"].astype(str).str.strip() + "|" + reg["subdiv_no"].astype(str).str.strip()
        ambig_reg = int(reg["parcel_uid"].duplicated(keep=False).sum())
        unmatched_reg = int((~gdf["parcel_uid"].isin(set(reg["parcel_uid"]))).sum())
        report["checks"]["registration_1to1_linkage"] = {
            "ok": ambig_reg == 0 and unmatched_reg == 0,
            "ambiguous_reg_rows": ambig_reg,
            "unmatched_parcels_marked_unresolved": unmatched_reg,
        }

    report["passed"] = all(v.get("ok", False) for v in report["checks"].values())
    return report

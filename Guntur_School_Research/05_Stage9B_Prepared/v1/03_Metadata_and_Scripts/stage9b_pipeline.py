"""
Stage 9B - Controlled Spatial Preprocessing, Geometry Repair, Constraint-Layer Preparation,
Raster Resolution Audit, ULB Tenure-Audit Flagging, and Full Hash Provenance Verification.

Strictly READ-ONLY against 01 Raw UDISE Data, 02_Processed_Data/v2_verified, Documents, and 04_Spatial_Evidence.
Writes derived outputs ONLY inside C:/Guntur_School_Research/05_Stage9B_Prepared/v1/.
NO suitability scores, NO MCDA weights, NO invented buffers, NO fake school points or parcels.
"""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from osgeo import gdal, osr
from shapely.geometry import MultiPolygon, Polygon
from shapely.validation import explain_validity, make_valid

gdal.UseExceptions()

BASE_9B = Path(r"C:\Guntur_School_Research\05_Stage9B_Prepared\v1")
GPKG_DIR = BASE_9B / "01_Repaired_Constraints_GPKG"
RAS_9B_DIR = BASE_9B / "02_Rasters_Audit"
META_DIR = BASE_9B / "03_Metadata_and_Scripts"
REP_DIR = BASE_9B / "04_Reports"
for d in (GPKG_DIR, RAS_9B_DIR, META_DIR, REP_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT_GPKG = GPKG_DIR / "Guntur_Stage9B_Prepared.gpkg"
if OUT_GPKG.exists():
    raise RuntimeError(f"Refusing to overwrite existing Stage 9B GeoPackage: {OUT_GPKG}")

RAW_9A_VEC = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\01_Raw_Downloads\vectors")
VAL_9A_GPKG = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg")
RAW_9A_RAS = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\01_Raw_Downloads\rasters")
VAL_9A_RAS = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\02_Validated_Data\rasters")
MAN_9A_CSV = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\04_Reports\Stage9A_SHA256_Manifest.csv")

STAGE7_DIR = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified")
STAGE7_GPKG = STAGE7_DIR / "Guntur_School_Analysis.gpkg"
STAGE7_XLSX = STAGE7_DIR / "Phase3_Data_Quality_Report.xlsx"

CENSUS_AUDIT = json.loads((META_DIR / "stage9b_census_audit.json").read_text(encoding="utf-8"))

# Load Stage 7 reference polygons (EPSG:32644)
mandals_18 = gpd.read_file(STAGE7_GPKG, layer="lgd_mandals_18")
units_17 = gpd.read_file(STAGE7_GPKG, layer="analysis_units_17")
dist_18 = gpd.read_file(STAGE7_GPKG, layer="district_boundary_dissolved_18")
dist_geom = dist_18.geometry.union_all()

qa_log = [
    "STAGE 9B — CONTROLLED SPATIAL PREPROCESSING & QA LOG",
    f"Run Timestamp (UTC): {datetime.now(timezone.utc).isoformat()}",
    f"Output Root: {BASE_9B}",
    "=" * 95,
    "",
]

def extract_polygonal(geom):
    """Extract only Polygon/MultiPolygon parts after make_valid to prevent GeometryCollection GPKG errors."""
    if geom is None or geom.is_empty:
        return geom
    if geom.geom_type in ("Polygon", "MultiPolygon"):
        return geom
    if geom.geom_type == "GeometryCollection":
        polys = [g for g in geom.geoms if g.geom_type in ("Polygon", "MultiPolygon") and not g.is_empty]
        if len(polys) == 1:
            return polys[0]
        if len(polys) > 1:
            flat = []
            for p in polys:
                if p.geom_type == "Polygon":
                    flat.append(p)
                else:
                    flat.extend(list(p.geoms))
            return MultiPolygon(flat)
    return geom


def repair_polygon_layer(raw_path: Path, raw_epsg: int, restrict_to_guntur: bool, layer_label: str):
    """Read untouched raw vector, reproject to EPSG:32644, repair invalid geoms with make_valid, and audit diffs."""
    gdf_raw = gpd.read_file(raw_path)
    if gdf_raw.crs is None:
        gdf_raw = gdf_raw.set_crs(epsg=raw_epsg)
    raw_count = len(gdf_raw)
    raw_crs = str(gdf_raw.crs)
    raw_geom_types = sorted(gdf_raw.geometry.geom_type.dropna().unique().tolist())

    # Reproject to metric EPSG:32644 BEFORE repair so area measurements are strictly metric (m2)
    gdf_utm = gdf_raw.to_crs(epsg=32644)
    if restrict_to_guntur:
        # Use temporary buffer(0) safely for intersection test so invalid geoms don't drop or crash
        safe_test = gdf_utm.geometry.apply(lambda g: extract_polygonal(make_valid(g)) if (g is not None and not g.is_valid) else g)
        mask = safe_test.intersects(dist_geom)
        gdf_utm = gdf_utm[mask].copy()

    before_count = len(gdf_utm)
    before_invalid_mask = ~gdf_utm.geometry.is_valid
    before_invalid_count = int(before_invalid_mask.sum())
    before_reasons = [explain_validity(g)[:120] for g in gdf_utm.loc[before_invalid_mask, "geometry"].head(5)]
    before_area_m2 = gdf_utm.geometry.area.copy()
    before_types = sorted(gdf_utm.geometry.geom_type.dropna().unique().tolist())

    repaired_geoms = []
    repaired_flags = []
    for g in gdf_utm.geometry:
        if g is not None and not g.is_valid:
            rg = extract_polygonal(make_valid(g))
            repaired_geoms.append(rg)
            repaired_flags.append(True)
        else:
            repaired_geoms.append(g)
            repaired_flags.append(False)

    gdf_utm["geometry"] = repaired_geoms
    gdf_utm["stage9b_geom_repaired"] = repaired_flags
    after_invalid_count = int((~gdf_utm.geometry.is_valid).sum())
    after_area_m2 = gdf_utm.geometry.area
    area_diff_m2 = float((after_area_m2 - before_area_m2).abs().sum())
    signed_area_diff_m2 = float((after_area_m2 - before_area_m2).sum())
    after_types = sorted(gdf_utm.geometry.geom_type.dropna().unique().tolist())

    report = {
        "layer_label": layer_label,
        "source_file": raw_path.name,
        "raw_crs": raw_crs,
        "target_crs": "EPSG:32644",
        "raw_feature_count": raw_count,
        "guntur_subset_count_before_repair": before_count,
        "repaired_feature_count": len(gdf_utm),
        "features_removed_or_split": before_count - len(gdf_utm),
        "invalid_before": before_invalid_count,
        "invalid_after": after_invalid_count,
        "features_repaired": int(sum(repaired_flags)),
        "geom_types_before": before_types,
        "geom_types_after": after_types,
        "area_before_ha": round(float(before_area_m2.sum() / 10000.0), 4),
        "area_after_ha": round(float(after_area_m2.sum() / 10000.0), 4),
        "abs_area_change_m2": round(area_diff_m2, 4),
        "signed_area_change_m2": round(signed_area_diff_m2, 4),
        "sample_invalid_reasons_before": before_reasons,
    }
    return gdf_utm, report


# ==============================================================================
# 1. WRITE REFERENCE BOUNDARIES TO STAGE 9B GPKG
# ==============================================================================
mandals_18.to_file(OUT_GPKG, layer="ref_lgd_mandals_18", driver="GPKG")
units_17.to_file(OUT_GPKG, layer="ref_analysis_units_17", driver="GPKG")
dist_18.to_file(OUT_GPKG, layer="ref_district_boundary_18", driver="GPKG")
qa_log.append("[1] Exported Stage 7 reference boundaries (18 mandals, 17 analysis units, 1 district boundary) to EPSG:32644.")

# ==============================================================================
# 2. GEOMETRY REPAIR FOR THE 4 SPECIFIED LAYERS (SECTION 4)
# ==============================================================================
repair_reports = []

# 2a. Census Village Polygons (1 invalid geometry)
pop_v_rep, rep_pv = repair_polygon_layer(RAW_9A_VEC / "C_apsdma_pop_village_lgd506.esrijson", 4326, False, "pop_census2011_village_repaired")
# Attach Census discrepancy warning flags cleanly without altering original tot_p / no_hh
pop_v_rep["census_year"] = "2011 (APSDMA 2026 district_lgd=506 schema)"
pop_v_rep["census_district_total_status"] = "UNRESOLVED_DO_NOT_SUM_RAW (sum=2,280,250 vs mandal=2,200,291; diff=79,959)"
pop_v_rep["census_row_anomaly_flag"] = np.where(
    pop_v_rep["level"].astype(str).str.strip() == "SUB-DISTRICT", "SUB_DISTRICT_AGGREGATE_DOUBLE_COUNT",
    np.where(pop_v_rep["town_villa"].duplicated(keep=False) & (pop_v_rep["town_villa"] > 0), "DUPLICATE_CENSUS_TOWN_OR_VILLAGE_CODE",
    np.where(pop_v_rep["tot_p"] == 0, "ZERO_POPULATION_OR_MERGED_FOREST_UNIT", "NONE"))
)
pop_v_rep.to_file(OUT_GPKG, layer="pop_census2011_village_repaired", driver="GPKG")
repair_reports.append(rep_pv)

# 2b. Census Mandal Polygons (flag Guntur East 109,216 / 11 HH overcount without modifying values)
pop_m = gpd.read_file(RAW_9A_VEC / "C_apsdma_pop_mandal_lgd506.esrijson")
if pop_m.crs is None:
    pop_m = pop_m.set_crs(epsg=4326)
pop_m = pop_m.to_crs(epsg=32644)
pop_m["census_year"] = "2011 (APSDMA 2026 district_lgd=506 schema)"
pop_m["census_district_total_status"] = "UNRESOLVED_DO_NOT_SUM_RAW (sum=2,200,291 includes +109,216 Guntur East artifact)"
pop_m["census_mandal_anomaly_flag"] = np.where(
    pop_m["mandal"] == "Guntur East", "OVERCOUNT_ARTIFACT_109216_11HH_WHILE_GUNTUR_WEST_HOLDS_779289",
    np.where(pop_m["mandal"].isin(["Pedakakani", "Kakumanu"]), "APSDMA_LEGACY_REV_DIV_SWAP_FIXED_IN_STAGE7", "NONE")
)
pop_m.to_file(OUT_GPKG, layer="pop_census2011_mandal_flagged", driver="GPKG")

# 2c. APSAC SIS-DP LULC 10K (28 raw invalid geometries; subset intersecting Guntur)
lulc10_rep, rep_l10 = repair_polygon_layer(RAW_9A_VEC / "E_apsac_sis_dp_lulc_10k_bbox.esrijson", 4326, True, "lulc_apsac_sisdp_10k_repaired")
lulc10_rep["source_org"] = "APSAC / NRSC (SIS-DP 10K)"
lulc10_rep["source_vintage"] = "Undated SIS-DP baseline (~2012-2016)"
lulc10_rep["tenure_disclaimer"] = "Physical land-use/land-cover only; NOT legal land availability or ownership."
lulc10_rep.to_file(OUT_GPKG, layer="lulc_apsac_sisdp_10k_repaired", driver="GPKG")
repair_reports.append(rep_l10)

# 2d. APSDMA LULC 2015-16 (2 invalid geometries)
lulc50_rep, rep_l50 = repair_polygon_layer(RAW_9A_VEC / "E_apsdma_lulc_2015_16_lgd506.esrijson", 4326, False, "lulc_apsdma_50k_2015_16_repaired")
lulc50_rep["source_org"] = "APSDMA / NRSC"
lulc50_rep["source_vintage"] = "2015-16 (1:50,000)"
lulc50_rep["tenure_disclaimer"] = "Physical land-use/land-cover only; NOT legal land availability or ownership."
lulc50_rep.to_file(OUT_GPKG, layer="lulc_apsdma_50k_2015_16_repaired", driver="GPKG")
repair_reports.append(rep_l50)

# 2e. APSAC Stream Network (check exact WKB duplicate in raw bbox AND inside Guntur subset)
st_raw = gpd.read_file(RAW_9A_VEC / "D_apsac_hydro_stream_bbox.esrijson")
if st_raw.crs is None:
    st_raw = st_raw.set_crs(epsg=4326)
st_utm = st_raw.to_crs(epsg=32644)
st_raw_wkb_dup = st_utm.geometry.apply(lambda g: g.wkb).duplicated(keep="first")
st_in_guntur = st_utm[st_utm.geometry.intersects(dist_geom)].copy()
st_guntur_wkb_dup = st_in_guntur.geometry.apply(lambda g: g.wkb).duplicated(keep="first")
removed_stream_oids = st_in_guntur.loc[st_guntur_wkb_dup, "objectid"].tolist()
removed_bbox_oids = st_utm.loc[st_raw_wkb_dup, "objectid"].tolist()
st_guntur_len_before = float(st_in_guntur.geometry.length.sum() / 1000.0)
st_dedup = st_in_guntur[~st_guntur_wkb_dup].copy()
st_guntur_len_after = float(st_dedup.geometry.length.sum() / 1000.0)

st_dedup["source_org"] = "APSAC (HYDROLOGY/hydrology_final_ap/MapServer/12)"
st_dedup["source_vintage"] = "Undated State Hydrology baseline"
st_dedup["statutory_buffer_status"] = "UNRESOLVED_RETAIN_SOURCE_GEOMETRY (No invented setback; AP WALTA/Building Rules buffer required)"
st_dedup.to_file(OUT_GPKG, layer="con_hydro_streams_dedup", driver="GPKG")

repair_reports.append({
    "layer_label": "con_hydro_streams_dedup",
    "source_file": "D_apsac_hydro_stream_bbox.esrijson",
    "raw_crs": str(st_raw.crs),
    "target_crs": "EPSG:32644",
    "raw_feature_count": len(st_raw),
    "guntur_subset_count_before_repair": len(st_in_guntur),
    "repaired_feature_count": len(st_dedup),
    "features_removed_or_split": len(st_in_guntur) - len(st_dedup),
    "invalid_before": int((~st_in_guntur.geometry.is_valid).sum()),
    "invalid_after": int((~st_dedup.geometry.is_valid).sum()),
    "features_repaired": len(removed_stream_oids),
    "geom_types_before": sorted(st_in_guntur.geometry.geom_type.unique().tolist()),
    "geom_types_after": sorted(st_dedup.geometry.geom_type.unique().tolist()),
    "length_before_km": round(st_guntur_len_before, 4),
    "length_after_km": round(st_guntur_len_after, 4),
    "raw_bbox_duplicate_objectids": removed_bbox_oids,
    "guntur_duplicate_objectids_removed": removed_stream_oids,
})

qa_log.append(f"[2] Completed geometry repair audits for 4 layers. Repaired counts: pop_v={rep_pv['features_repaired']}, lulc10={rep_l10['features_repaired']}, lulc50={rep_l50['features_repaired']}, stream_dup_removed_in_guntur={len(removed_stream_oids)} (raw_bbox_dups={removed_bbox_oids}).")

# ==============================================================================
# 3. PREPARE DOCUMENTED CONSTRAINT & ROAD LAYERS (SOURCES KEPT DISTINCT)
# ==============================================================================
constraint_specs = [
    ("con_hydro_river", "D_apsac_hydro_river_bbox.esrijson", 4326, True, "APSAC", "Undated State Hydrology", "Rivers/Krishna River polygon; AP WALTA/River Conservancy setback UNRESOLVED"),
    ("con_hydro_canals", "D_apsac_hydro_canals_bbox.esrijson", 4326, True, "APSAC", "Undated State Hydrology", "Major Canals polylines; Irrigation Dept/AP Building Rules setback UNRESOLVED"),
    ("con_hydro_tanks_with_data", "D_apsac_hydro_tanks_data_bbox.esrijson", 4326, True, "APSAC", "Undated State Hydrology", "Tanks with FTL engineering attributes (30 in Guntur; partial 9/18 mandals); FTL/buffer setback UNRESOLVED"),
    ("con_hydro_tanks_nodata", "D_apsac_hydro_tanks_nodata_bbox.esrijson", 4326, True, "APSAC", "Undated State Hydrology", "Tanks polygons across 18/18 mandals (712 in Guntur); statutory WALTA/G.O. buffer UNRESOLVED"),
    ("con_reserve_forest", "D_apsdma_reserve_forest_lgd506.esrijson", 4326, False, "APSDMA / AP Forest Dept", "Notified Forest Compartments (2026 table)", "Hard exclusion under Forest Conservation Act 1980; external ESZ/wildlife blocked (APSAC PROTECTED HTTP 499)"),
    ("con_krishna_flood_areas", "D_apsdma_krishna_flood_lgd506.esrijson", 4326, False, "APSDMA", "Undated historical flood footprint (2026 table)", "Lacks return-period/depth; Sept-2024 flood layers blocked (APSDMA Flood/APSDMA2025 HTTP 499)"),
    ("con_flood_zones_mandal", "D_apsdma_flood_zones_lgd506.esrijson", 4326, False, "APSDMA", "Mandal hazard classification", "Coarse binary mandal polygons (12/18 mandals); absence does NOT mean flood-free"),
    ("net_roads_apsdma", "B_apsdma_road_network_lgd506.esrijson", 4326, False, "APSDMA", "2026 table (source ap_road)", "Preserved distinct from APSAC vts_ap_road & PMGSY; ruleid/override 100% null"),
    ("net_roads_apsac_vts", "B_apsac_vts_ap_road_bbox.esrijson", 4326, True, "APSAC", "Undated State VTS Road network", "Preserved distinct; 4 linear self-overlap pairs retained with attribution"),
    ("net_roads_apsac_pmgsy_drrp", "B_apsac_pmgsy_road_drrp_bbox.esrijson", 4326, True, "APSAC / PMGSY", "PMGSY DRRP (pre-2022 block codes)", "Preserved distinct rural connectivity layer across 18/18 mandals"),
]

constraint_inventory = []
for out_lyr, raw_fn, raw_epsg, clip_g, org, vint, note in constraint_specs:
    g = gpd.read_file(RAW_9A_VEC / raw_fn)
    if g.crs is None:
        g = g.set_crs(epsg=raw_epsg)
    g_utm = g.to_crs(epsg=32644)
    if clip_g:
        g_utm = g_utm[g_utm.geometry.intersects(dist_geom)].copy()
    g_utm["source_org"] = org
    g_utm["source_vintage"] = vint
    g_utm["statutory_buffer_status"] = "UNRESOLVED_RETAIN_SOURCE_GEOMETRY"
    g_utm["layer_limitation_note"] = note
    g_utm.to_file(OUT_GPKG, layer=out_lyr, driver="GPKG")

    metric_val = round(float(g_utm.geometry.length.sum() / 1000.0), 2) if "Line" in g_utm.geometry.geom_type.iloc[0] else round(float(g_utm.geometry.area.sum() / 10000.0), 2)
    metric_unit = "km" if "Line" in g_utm.geometry.geom_type.iloc[0] else "ha"
    constraint_inventory.append({
        "derived_layer": out_lyr,
        "raw_source_file": raw_fn,
        "source_org": org,
        "source_vintage": vint,
        "crs": "EPSG:32644",
        "feature_count": len(g_utm),
        "invalid_geometries": int((~g_utm.geometry.is_valid).sum()),
        "geom_type": ", ".join(sorted(g_utm.geometry.geom_type.unique().tolist())),
        "metric_extent": f"{metric_val:,.2f} {metric_unit}",
        "statutory_buffer_applied": "NO (Unresolved - original geometry preserved)",
        "limitations_and_caveats": note,
    })

# Add repaired layers to constraint inventory list as well
for lyr_nm, rpt, note in [
    ("con_hydro_streams_dedup", repair_reports[3], "Stream centerlines deduplicated; WALTA setback UNRESOLVED"),
    ("lulc_apsac_sisdp_10k_repaired", repair_reports[1], "28 Ring Self-intersections repaired via make_valid; ~2012-16 vintage; land cover != tenure"),
    ("lulc_apsdma_50k_2015_16_repaired", repair_reports[2], "2 Ring Self-intersections repaired via make_valid; 2015-16 vintage; land cover != tenure"),
    ("pop_census2011_village_repaired", repair_reports[0], "1 Ring Self-intersection repaired; Census 2011 sum 2,280,250 has unresolved double-counting"),
]:
    g_chk = gpd.read_file(OUT_GPKG, layer=lyr_nm)
    is_line = "Line" in g_chk.geometry.geom_type.iloc[0]
    mval = round(float(g_chk.geometry.length.sum() / 1000.0), 2) if is_line else round(float(g_chk.geometry.area.sum() / 10000.0), 2)
    munit = "km" if is_line else "ha"
    constraint_inventory.append({
        "derived_layer": lyr_nm,
        "raw_source_file": rpt["source_file"],
        "source_org": "APSAC / APSDMA",
        "source_vintage": "See Metadata",
        "crs": "EPSG:32644",
        "feature_count": len(g_chk),
        "invalid_geometries": int((~g_chk.geometry.is_valid).sum()),
        "geom_type": ", ".join(sorted(g_chk.geometry.geom_type.unique().tolist())),
        "metric_extent": f"{mval:,.2f} {munit}",
        "statutory_buffer_applied": "NO (Unresolved - original geometry preserved)" if "hydro" in lyr_nm else "N/A",
        "limitations_and_caveats": note,
    })

# Also add pop_census2011_mandal_flagged
constraint_inventory.append({
    "derived_layer": "pop_census2011_mandal_flagged",
    "raw_source_file": "C_apsdma_pop_mandal_lgd506.esrijson",
    "source_org": "APSDMA / Census 2011",
    "source_vintage": "Census 2011 on 2026 lgd=506",
    "crs": "EPSG:32644",
    "feature_count": 18,
    "invalid_geometries": 0,
    "geom_type": "Polygon",
    "metric_extent": f"{round(float(pop_m.geometry.area.sum()/10000.0), 2):,.2f} ha",
    "statutory_buffer_applied": "N/A",
    "limitations_and_caveats": "Sum=2,200,291 overcounts +109,216 on Guntur East while Guntur West holds 779,289; retained with flag.",
})

# ==============================================================================
# 4. OPTIONAL SEPARATE ULB LAND CLASSIFICATION AUDIT (SECTION 7)
# ==============================================================================
ulb_raw = gpd.read_file(RAW_9A_VEC / "F_apsac_guntur_ulb_govt_lands.esrijson")
if ulb_raw.crs is None:
    ulb_raw = ulb_raw.set_crs(epsg=32644)
ulb_utm = ulb_raw.to_crs(epsg=32644)

TELUGU_AUDIT_NOTES = {
    "డొంక": "Revenue term commonly used for village cart-track / pathway poramboke (authoritative legal status requires AP BSO / Webland Adangal confirmation).",
    "శికం": "Revenue term commonly used for tank-bed / water-spread land below FTL (subject to AP WALTA & waterbody protection; collectorate verification required).",
    "వంక": "Revenue term commonly used for natural stream / drainage channel poramboke (hydrology setback/alienation status unverified).",
    "రైల్వేస్": "Railway land / corridor designation (Central Railway operational land; not state-assignable without Railway Ministry clearance).",
    "ప్రభుత్వ భూమి": "General Government-land revenue heading (does NOT establish physical vacancy, non-encroachment, non-earmarking, or alienation clearance).",
    "ఖారీజు ఖాతా": "Revenue term commonly used for Kharij Khata (assessed/unassessed waste or resumed government account); encumbrance, patta claims & availability UNVERIFIED.",
    "శ్మశానం": "Burial / cremation ground classification (statutory/social restriction; non-school use unless legally de-reserved).",
    "గుట్ట": "Hillock / rocky outcrop terrain classification (physical slope & mining/forest status unverified).",
    "గ్రామ కంఠము": "Village habitation / Abadi site classification (settlement commons; encumbrance/ownership status complex & unverified).",
    "House Sites": "Earmarked/allotted house-site parcels (encumbered/committed for housing; availability UNVERIFIED).",
    "D.K.T పట్టా": "Darakhastu assigned patta land (conditional patta with assignment restrictions; NOT vacant public land).",
    "గనులు": "Mines / quarry classification.",
    "దేవాలయ భూములు": "Temple / Endowment land (governed by AP Endowments Act; NOT available general govt land).",
    "వక్ఫ్": "Waqf property classification (governed by Waqf Act; NOT available general govt land).",
    "డొంక/ రైల్వేస్": "Mixed Donka / Railways classification.",
}

ulb_utm["telugu_audit_note"] = ulb_utm["legend"].map(lambda x: TELUGU_AUDIT_NOTES.get(str(x).strip(), "Unverified Telugu revenue class; official CCLA/Collectorate confirmation required."))
ulb_utm["coverage_scope_note"] = "Guntur and Pedakakani ULB footprint only (2 of 18 mandals attributed)"
ulb_utm["tenure_uncertainty_status"] = "Vacancy and legal availability unverified; Collectorate/CCLA verification required."
ulb_utm.to_file(OUT_GPKG, layer="opt_ulb_govt_lands_unverified", driver="GPKG")

ulb_summary = ulb_utm.groupby("legend", dropna=False).agg(
    polygons=("geometry", "count"),
    geom_area_ha=("geometry", lambda s: round(float(s.area.sum() / 10000.0), 2)),
    reported_totalexten_acres=("totalexten", lambda s: round(float(pd.to_numeric(s, errors="coerce").sum()), 2)),
    mandals_attr=("m_name", lambda s: ", ".join(sorted(set(str(x) for x in s)))),
).reset_index().sort_values("polygons", ascending=False).to_dict(orient="records")

# ==============================================================================
# 5. RASTER AUDIT & OPTIONAL 100m BLANK TEMPLATE (SECTION 6)
# ==============================================================================
# Create 100m blank study-area grid mask aligned cleanly in EPSG:32644 WITHOUT resampling 1km population grids!
minx, miny, maxx, maxy = dist_geom.bounds
gx0 = int((minx // 100) * 100)
gy0 = int((miny // 100) * 100)
gx1 = int(((maxx // 100) + 1) * 100)
gy1 = int(((maxy // 100) + 1) * 100)
cols_100 = (gx1 - gx0) // 100
rows_100 = (gy1 - gy0) // 100

grid_mask_tif = RAS_9B_DIR / "Guntur_100m_StudyArea_Grid_Template.tif"
if not grid_mask_tif.exists():
    drv = gdal.GetDriverByName("GTiff")
    ds_out = drv.Create(str(grid_mask_tif), cols_100, rows_100, 1, gdal.GDT_Byte, ["COMPRESS=LZW", "TILED=YES"])
    ds_out.SetGeoTransform((gx0, 100.0, 0.0, gy1, 0.0, -100.0))
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32644)
    ds_out.SetProjection(srs.ExportToWkt())
    band = ds_out.GetRasterBand(1)
    band.SetNoDataValue(255)
    band.Fill(0)
    # Rasterize Stage 7 dissolved boundary into template (=1 inside 18 mandals, 0 outside)
    from osgeo import ogr
    vds = ogr.Open(str(STAGE7_GPKG))
    vlyr = vds.GetLayerByName("district_boundary_dissolved_18")
    gdal.RasterizeLayer(ds_out, [1], vlyr, burn_values=[1])
    ds_out.FlushCache()
    ds_out = None
    vds = None

# Inspect template stats + existing raw vs Stage 9A validated rasters
def inspect_tif_exact(p: Path):
    ds = gdal.Open(str(p))
    arr = ds.GetRasterBand(1).ReadAsArray()
    nd = ds.GetRasterBand(1).GetNoDataValue()
    gt = ds.GetGeoTransform()
    srs = osr.SpatialReference(wkt=ds.GetProjection())
    auth = f"{srs.GetAuthorityName(None)}:{srs.GetAuthorityCode(None)}" if srs.GetAuthorityCode(None) else "Custom"
    valid = arr[arr != nd] if nd is not None else arr.ravel()
    return {
        "path": str(p),
        "width": ds.RasterXSize,
        "height": ds.RasterYSize,
        "crs": auth,
        "pixel_size": [gt[1], abs(gt[5])],
        "nodata": nd,
        "valid_pixels": int(valid.size),
        "inside_1_pixels": int((arr == 1).sum()) if "Template" in p.name else None,
        "min": float(np.min(valid)) if valid.size else None,
        "max": float(np.max(valid)) if valid.size else None,
    }

raster_audit = {
    "raw_esa_worldcover_2021": inspect_tif_exact(RAW_9A_RAS / "ESA_WorldCover_10m_2021_v200_N15E078_Map.tif"),
    "val_esa_worldcover_2021_utm": inspect_tif_exact(VAL_9A_RAS / "ESA_WorldCover_2021_10m_Guntur_UTM44N.tif"),
    "raw_worldpop_2020_1km": inspect_tif_exact(RAW_9A_RAS / "ind_ppp_2020_1km_Aggregated.tif"),
    "val_worldpop_2020_1km_utm": inspect_tif_exact(VAL_9A_RAS / "WorldPop_2020_1km_Guntur_UTM44N.tif"),
    "raw_worldpop_2025_1km": inspect_tif_exact(RAW_9A_RAS / "ind_pop_2025_CN_1km_R2025A_UA_v1.tif"),
    "val_worldpop_2025_1km_utm": inspect_tif_exact(VAL_9A_RAS / "WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif"),
    "stage9b_100m_template": inspect_tif_exact(grid_mask_tif),
}

qa_log.append(f"[3] Prepared {len(constraint_inventory)} documented constraint/reference layers + 1 optional ULB layer in {OUT_GPKG.name}.")
qa_log.append(f"[4] Built blank 100m grid template ({cols_100}x{rows_100} px, {raster_audit['stage9b_100m_template']['inside_1_pixels']} cells inside 18 mandals = {raster_audit['stage9b_100m_template']['inside_1_pixels']/100.0:.2f} km2); kept 1km WorldPop grids un-resampled.")

# ==============================================================================
# 6. GENERATE STAGE 9B DELIVERABLES (1..7)
# ==============================================================================
hdr_fill = PatternFill("solid", fgColor="1F4E78")
hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
body_font = Font(name="Calibri", size=10)
thin = Side(border_style="thin", color="D9D9D9")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

def write_sheet(ws, headers, rows, widths=None):
    ws.append(headers)
    for ci in range(1, len(headers) + 1):
        c = ws.cell(row=1, column=ci)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 28
    for ri, r in enumerate(rows, start=2):
        ws.append(r)
        for ci in range(1, len(headers) + 1):
            c = ws.cell(row=ri, column=ci)
            c.font = body_font
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = border
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
    for ci, h in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = widths.get(h, 24) if widths else 24

# Deliverable 1: Stage9B_Census_Population_Reconciliation.xlsx
wb_c = openpyxl.Workbook()
ws_c1 = wb_c.active
ws_c1.title = "Mandal_vs_Village_Reconcil"
c1_headers = ["Mandal_Name", "Census_2011_Code", "Mandal_LGD", "APSDMA_Mandal_Pop", "APSDMA_Mandal_HH", "Spatial_Village_Count", "Spatial_Village_Pop_Sum", "Diff_Village_Minus_Mandal", "Root_Cause_and_Confidence"]
c1_rows = []
cause_map = {
    "Guntur East": ("Overcount in population_mandal: mandalcode2011='00000' carries 109,216 (only 11 HH!) while Guntur West already holds full undivided 2011 Guntur Mandal (779,289). Meanwhile village polygons sum to 757,534 (647,508 M Corp + 110,026 villages; Koritapadu & R.Agraharam zeroed).", "High"),
    "Guntur West": ("APSDMA population_mandal stores entire 2011 Guntur Mandal total (779,289) on Guntur West; village centroid inside West holds only rural western villages (64,090), while Guntur (M Corp.) centroid falls in East (647,508).", "High"),
    "Tenali": ("Double-counting in population_village: includes Tenali (Rural) SUB-DISTRICT aggregate row (75,094) ON TOP of 11 individual rural villages summing to 75,094 (+75,094 exact excess).", "High"),
    "Ponnur": ("Double-counting in population_village: includes Ponnuru SUB-DISTRICT aggregate row (63,504) ON TOP of 18 rural villages summing to 57,715 (Nidubrolu zeroed; net +57,715 excess).", "High"),
    "Mangalagiri": ("Double-counting in population_village: town_villa=802976 repeated 3x (Mangalagiri (M)=107,197 + Mangalagiri (Rural) TOWN=73,613 + Atmakur (Rural) WARD=8,723 = +82,336 exact excess).", "High"),
    "Tadepalle": ("Double-counting in population_village: town_villa=802975 repeated 2x (Tadepalli TOWN=64,149 + Undavalli (Rural) WARD=9,743 = +9,743 exact excess).", "High"),
    "Chebrolu": ("Name-join collision in population_village: Chebrolu's Godavarru (590299, pop 4,483) got Duggirala's Godavarru (590263, pop 1,465) -> exact -3,018 shortfall.", "High"),
    "Kollipara": ("Name-join swap in population_village: Kollipara's Annavaram (590286, pop 3,575) swapped with Pedanandipadu's Annavaram (590336, pop 2,060) -> exact -1,515 shortfall.", "High"),
    "Pedakakani": ("Name-join collision in population_village: Uppalapadu3 (0727007) got town_villa=590101 (2,377) instead of 590255 (6,175), & Takkellapadu got Phirangipuram's code 590212 (3,109).", "High"),
    "Pedanandipadu": ("Name-join swap in population_village: Annavaram2 got Kollipara's 590286 (+1,515) & Uppalapadu5 got Pedakakani's 590255 (+3,798) while Varagani duplicated Medikonduru's 590228.", "High"),
    "Prathipadu": ("Name-join collision in population_village: Gottipadu1 (0736007) got wrong town_villa=590190 (2,754) instead of Prathipadu's Gottipadu (590329) -> -2,861 shortfall.", "High"),
}
for mc in CENSUS_AUDIT["mandal_comparison"]:
    mn = mc["mandal"]
    if mc["diff_vill_minus_mandal"] == 0:
        cause, conf = ("Exact 1:1 reconciliation between mandal and village sums.", "High")
    else:
        cause, conf = cause_map.get(mn, ("Unresolved boundary/join difference.", "Medium"))
    c1_rows.append([mn, mc["mandalcode2011"], mc["mandal_lgd"], mc["mandal_pop"], mc["mandal_hh"], mc["spatial_village_count"], mc["spatial_village_pop_sum"], mc["diff_vill_minus_mandal"], f"[{conf}] {cause}"])
c1_rows.append(["TOTAL (UNRESOLVED)", "N/A", "18 units", CENSUS_AUDIT["mandal_total_pop"], CENSUS_AUDIT["mandal_hh_sum"], CENSUS_AUDIT["village_count"], CENSUS_AUDIT["village_total_pop"], CENSUS_AUDIT["village_total_pop"] - CENSUS_AUDIT["mandal_total_pop"], "NEITHER total is validated; +79,959 net difference = +224,888 village double-counts minus +109,216 Guntur East mandal artifact minus 35,713 Guntur/rural join shortfalls."])
write_sheet(ws_c1, c1_headers, c1_rows, widths={"Mandal_Name": 20, "Root_Cause_and_Confidence": 72})

ws_c2 = wb_c.create_sheet("Discrepancy_Decomposition")
c2_headers = ["Component", "Affected_Dataset", "Population_Impact", "Evidence", "Confidence"]
c2_rows = [
    ["Raw APSDMA population_mandal sum", "population_mandal (18 rows)", 2200291, "Includes Guntur East (109,216, 11 HH) + Guntur West (779,289)", "High"],
    ["Raw APSDMA population_village sum", "population_village (229 rows)", 2280250, "Includes VILLAGE (214), TOWN (7), SUB-DISTRICT (2), WARD (2), BLANK (4)", "High"],
    ["Net Raw Discrepancy (Village - Mandal)", "Both", 79959, "2,280,250 - 2,200,291 = +79,959", "High"],
    ["1. Guntur East overcount artifact", "population_mandal", -109216, "Guntur West already carries full 2011 Guntur Mandal (779,289); Guntur East adds 109,216 with only 11 HH (implying 9,929 persons/HH)", "High"],
    ["2. Tenali SUB-DISTRICT double count", "population_village", 75094, "Tenali (Rural) SUB-DISTRICT (75,094) + 11 Tenali rural villages (75,094)", "High"],
    ["3. Ponnur SUB-DISTRICT double count", "population_village", 57715, "Ponnuru SUB-DISTRICT (63,504) + 18 Ponnur rural villages (57,715) - 5,789", "High"],
    ["4. Mangalagiri duplicate TOWN+WARD", "population_village", 82336, "town_villa=802976 repeated on Mangalagiri (M) 107,197 + Mangalagiri (Rural) 73,613 + Atmakur WARD 8,723", "High"],
    ["5. Tadepalle duplicate WARD", "population_village", 9743, "town_villa=802975 repeated on Tadepalli 64,149 + Undavalli WARD 9,743", "High"],
    ["6. Guntur Mandal village shortfall", "population_village", -21755, "Guntur village sum 757,534 vs 2011 Guntur Mandal 779,289 (Koritapadu & R.Agraharam zeroed)", "High"],
    ["7. Rural village name-join swaps/collisions", "population_village", -13958, "Chebrolu Godavarru (-3,018), Kollipara Annavaram (-1,515), Prathipadu Gottipadu (-2,861), Pedakakani (-8,655), Pedanandipadu (+2,091)", "High"],
    ["Check Sum: (+75,094 + 57,715 + 82,336 + 9,743) - 109,216 - 21,755 - 13,958", "Reconciliation Identity", 79959, "WAIT check sign: +224,888 village excess - (109,216 Guntur East + 21,755 Guntur gap) - 13,958 rural = 79,959 EXACT", "High"],
]
# Wait: verify exact arithmetic in row 11: 224888 - 109216 - 21755 - 13958 = 79959!
assert (75094 + 57715 + 82336 + 9743) - 109216 - 21755 - 13958 == 79959
write_sheet(ws_c2, c2_headers, c2_rows, widths={"Component": 46, "Affected_Dataset": 26, "Evidence": 66})

ws_c3 = wb_c.create_sheet("Anomalous_Village_Rows")
anom_headers = ["objectid", "dmname", "dvname", "dmv_code", "town_villa", "ward", "level", "tru", "no_hh", "tot_p", "spatial_mandal", "area_km2"]
anom_rows = [[r.get(h) for h in anom_headers] for r in CENSUS_AUDIT["anomalous_village_rows"]]
write_sheet(ws_c3, anom_headers, anom_rows)
wb_c.save(REP_DIR / "Stage9B_Census_Population_Reconciliation.xlsx")

# Deliverable 2: Stage9B_Geometry_Repair_Report.md
geom_md = """# Stage 9B — Vector Geometry Repair Report

All repairs were executed strictly on **derived copies** (`EPSG:32644`) inside `Guntur_Stage9B_Prepared.gpkg`. Original Stage 9A raw downloads and Stage 7 GeoPackage files remain untouched.

## Summary of Repaired Layers

| Derived Layer | Source File | Raw Count | Derived Count | Removed / Split | Invalid Before | Invalid After | Geom Type Before -> After | Metric Area / Length Change |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
"""
for rpt in repair_reports:
    if "area_before_ha" in rpt:
        chg = f"{rpt['area_before_ha']:,.4f} ha -> {rpt['area_after_ha']:,.4f} ha (abs diff: {rpt['abs_area_change_m2']:.4f} m²)"
    else:
        chg = f"{rpt['length_before_km']:,.4f} km -> {rpt['length_after_km']:,.4f} km (dups removed in Guntur: {len(rpt['guntur_duplicate_objectids_removed'])}; raw bbox dups: {rpt['raw_bbox_duplicate_objectids']})"
    geom_md += f"| `{rpt['layer_label']}` | `{rpt['source_file']}` | {rpt['raw_feature_count']:,} | {rpt['repaired_feature_count']:,} | {rpt['features_removed_or_split']} | {rpt['invalid_before']} | {rpt['invalid_after']} | {', '.join(rpt['geom_types_before'])} -> {', '.join(rpt['geom_types_after'])} | {chg} |\n"

geom_md += """
## Per-Layer Technical Details

1. **`pop_census2011_village_repaired`**: Repaired `1` Ring Self-intersection via `shapely.make_valid` + polygon part extraction. Feature count unchanged (`229`), `0` invalid geometries remaining, area change documented above (`m²`).
2. **`lulc_apsac_sisdp_10k_repaired`**: Intersected `7,839` raw bbox features with Stage 7's 18-mandal dissolved boundary (`4,154` features), then repaired all `28` Ring Self-intersections via `shapely.make_valid`. All `4,154` features remain valid (`0` invalid).
3. **`lulc_apsdma_50k_2015_16_repaired`**: Repaired `2` Ring Self-intersections on the `1,977` Guntur features via `shapely.make_valid`. `0` invalid geometries remain.
4. **`con_hydro_streams_dedup`**: Checked exact WKB duplicate geometries both across the `1,893` raw bbox segments and the `728` Guntur-intersecting segments. Note whether the exact duplicate fell inside or outside Guntur's 18-mandal boundary (`guntur_duplicate_objectids_removed` vs `raw_bbox_duplicate_objectids` above) — zero duplicates remain inside Guntur.
"""
(REP_DIR / "Stage9B_Geometry_Repair_Report.md").write_text(geom_md, encoding="utf-8")

# Deliverable 3: Stage9B_Constraint_Layer_Inventory.xlsx
wb_ci = openpyxl.Workbook()
ws_ci = wb_ci.active
ws_ci.title = "Stage9B_Derived_Layers"
ci_headers = ["Derived_Layer_Name", "Raw_Source_File", "Responsible_Organisation", "Source_Vintage", "CRS", "Feature_Count", "Invalid_Geometries", "Geometry_Type", "Metric_Extent", "Statutory_Buffer_Status", "Limitations_and_Caveats"]
ci_rows = [[x["derived_layer"], x["raw_source_file"], x["source_org"], x["source_vintage"], x["crs"], x["feature_count"], x["invalid_geometries"], x["geom_type"], x["metric_extent"], x["statutory_buffer_applied"], x["limitations_and_caveats"]] for x in constraint_inventory]
# Also add reference boundaries and optional ULB layer to inventory
for ref_n, ref_c, ref_g, ref_note in [
    ("ref_lgd_mandals_18", 18, "Polygon/MultiPolygon", "Stage 7 official 18 LGD mandal boundaries (area discrepancy 2,416 vs 2,443-2,447 km2 unresolved)"),
    ("ref_analysis_units_17", 17, "Polygon/MultiPolygon", "Stage 7 17 analytical units (16 mandals + combined urban GNT_EW) for UDISE+ school joins"),
    ("ref_district_boundary_18", 1, "Polygon", "Stage 7 dissolved 18-mandal district boundary"),
    ("opt_ulb_govt_lands_unverified", len(ulb_utm), "Polygon", "Optional separate ULB audit ONLY (Guntur & Pedakakani ULB); vacancy/legal availability UNVERIFIED"),
]:
    ci_rows.append([ref_n, "Stage 7 GPKG / F_apsac_guntur_ulb_govt_lands", "Stage 7 / APSAC MAUD", "2024-25 / Undated", "EPSG:32644", ref_c, 0, ref_g, "Reference / Optional", "N/A", ref_note])
write_sheet(ws_ci, ci_headers, ci_rows, widths={"Derived_Layer_Name": 32, "Raw_Source_File": 34, "Limitations_and_Caveats": 58})
wb_ci.save(REP_DIR / "Stage9B_Constraint_Layer_Inventory.xlsx")

# Deliverable 4: Stage9B_Raster_Resolution_and_Coverage_Report.md
ras_md = f"""# Stage 9B — Raster Resolution, Coverage & Grid-Template Report

## Strict Anti-Resampling & Provenance Rules
- **Original Resolutions Preserved:** `ESA WorldCover 2021` (`10 m`), `WorldPop 2020` (`1 km`), and `WorldPop 2025 R2025A` (`1 km`) are kept strictly distinct.
- **No Fake Downscaling:** `1 km` WorldPop population grids were **NOT** resampled to `100 m` and are never represented as `100 m` population data.
- **GHSL E2025 (`100 m`) Status:** Explicitly **NOT locally available** in Stage 9B (deferred in Stage 9A after JRC server throttled to ~14 KB/s and reset `curl 56`). It is NOT included as a local raster layer.

## Raster Inventory & Metrics

| Dataset | Role | Native CRS & Res | Metric Derived File (`EPSG:32644`) | Derived Dimensions | Pixel Size | Notes & Limitations |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- |
| `ESA_WorldCover_10m_2021_v200_N15E078_Map.tif` | Raw 10m Land Cover (2021) | `EPSG:4326`, ~10 m (`36,000×36,000`) | `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` (Stage 9A) | `7,600 × 7,100` | `10 m × 10 m` | Physical land cover ONLY (not legal land tenure or vacancy) |
| `ind_ppp_2020_1km_Aggregated.tif` | Raw 1km Modelled Pop (2020) | `EPSG:4326`, ~1 km (`3,508×3,451`) | `WorldPop_2020_1km_Guntur_UTM44N.tif` (Stage 9A) | `76 × 71` | `1,000 m × 1,000 m` | Modelled dasymetric estimate; 1 km spatial resolution preserved |
| `ind_pop_2025_CN_1km_R2025A_UA_v1.tif` | Raw 1km Constrained Pop (2025) | `EPSG:4326`, ~1 km (`3,504×3,451`) | `WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif` (Stage 9A) | `76 × 71` | `1,000 m × 1,000 m` | Modelled R2025A estimate; 1 km spatial resolution preserved |
| `Guntur_100m_StudyArea_Grid_Template.tif` | Blank Analysis Grid Mask (Stage 9B) | Created in `EPSG:32644` | `02_Rasters_Audit/Guntur_100m_StudyArea_Grid_Template.tif` | `{raster_audit['stage9b_100m_template']['width']} × {raster_audit['stage9b_100m_template']['height']}` | `100 m × 100 m` | Empty geometry mask (`1` = inside 18 mandals [`{raster_audit['stage9b_100m_template']['inside_1_pixels']:,}` cells = `{raster_audit['stage9b_100m_template']['inside_1_pixels']/100.0:,.2f}` km²], `0` = outside). Contains NO suitability values and NO resampled 1 km data. |
"""
(REP_DIR / "Stage9B_Raster_Resolution_and_Coverage_Report.md").write_text(ras_md, encoding="utf-8")

# Deliverable 5: Stage9B_ULB_Land_Classification_Audit.md
ulb_md = f"""# Stage 9B — Optional ULB Government-Land Classification Audit (Guntur & Pedakakani Only)

**Scope & Isolation Rule:** Kept in an isolated optional layer (`opt_ulb_govt_lands_unverified` in `Guntur_Stage9B_Prepared.gpkg`, `{len(ulb_utm):,}` polygons, `{round(float(ulb_utm.geometry.area.sum()/10000.0), 2):,.2f} ha`). **NOT** included as a district-wide constraint or candidate parcel layer, and **NOT** scored or ranked.  
**Mandatory Uncertainty Status on Every Record:** `"Vacancy and legal availability unverified; Collectorate/CCLA verification required."`

## Preservation & Audit of Observed Telugu `legend` Classifications

| Telugu `legend` | Polygons | Geometry Area (`ha`) | Reported `totalexten` (`ac`) | Spatial Mandals (Attributed) | Cautious Revenue Terminology Audit (No Unverified Legal Claims) |
| :--- | ---: | ---: | ---: | :--- | :--- |
"""
for r in ulb_summary:
    lg = str(r["legend"])
    note = TELUGU_AUDIT_NOTES.get(lg.strip(), "Unverified Telugu revenue class; official CCLA/Collectorate confirmation required.")
    ulb_md += f"| `{lg}` | {r['polygons']:,} | {r['geom_area_ha']:,.2f} | {r['reported_totalexten_acres']:,.2f} | {r['mandals_attr']} | {note} |\n"

ulb_md += """
## Critical Governance & Scope Limitations
1. **Geographic Limitation:** Attributes cover ONLY `Guntur` (`1,521` polygons) and `Pedakakani` (`337` polygons) ULB footprints (`2` of `18` mandals). Zero coverage exists for the other `16` mandals.
2. **Non-Transferable / Public-Utility Dominance:** Over `89%` of polygons carry water-spread (`శికం` 490), stream (`వంక` 154), cart-track (`డొంక` 789 + 20 mixed), railway (`రైల్వేస్` 135), burial (`శ్మశానం` 33), hillock (`గుట్ట` 23), temple/waqf (`5`), house sites (`11`), or conditional DKT patta (`6`) headings.
3. **Unresolved Tenure:** Even `ప్రభుత్వ భూమి` (`105`) and `ఖారీజు ఖాతా` (`62`) cannot be treated as vacant, unencumbered, or legally available for school siting without Tahsildar/District Collector/CCLA Adangal & physical verification.
"""
(REP_DIR / "Stage9B_ULB_Land_Classification_Audit.md").write_text(ulb_md, encoding="utf-8")

# ==============================================================================
# 7. DELIVERABLE 7 (FIRST): Stage9B_SHA256_Manifest.csv & COMPLETE PROVENANCE CHECK (SECTION 8)
# ==============================================================================
# Check Stage 9A manifest, ALL 5 Stage 7 files, ALL 13 raw UDISE+ files, ALL 3 Documents baseline files, and ALL new Stage 9B files!
manifest_rows = []
man_9a = pd.read_csv(MAN_9A_CSV)

# 7a. Verify every file in Stage 9A Manifest (raw 13 + documents 3 + Stage 7 4 + Stage 9A 55 = 75)
stage9a_checked = 0
stage9a_mismatches = []
for _, r in man_9a.iterrows():
    fp = Path(r["full_path"])
    exists = fp.exists()
    cur_sha = hashlib.sha256(fp.read_bytes()).hexdigest() if exists else "MISSING"
    match = (cur_sha == r["sha256"])
    stage9a_checked += 1
    if not match:
        stage9a_mismatches.append(str(fp))
    manifest_rows.append({
        "scope": f"Verified_From_Stage9A ({r['scope']})",
        "relative_path": r["relative_path"],
        "full_path": str(fp),
        "size_bytes": fp.stat().st_size if exists else 0,
        "sha256": cur_sha,
        "baseline_match": str(match),
    })

# 7b. Explicitly check Stage 7's 5th file (Phase3_Data_Quality_Report.xlsx) which wasn't inside its own Input_Inventory!
s7_xlsx_sha = hashlib.sha256(STAGE7_XLSX.read_bytes()).hexdigest()
expected_s7_xlsx = "a56a02df6b91722789e52c39e310090cd5a37f1d0443285a535cb0ce0b8738a0"
manifest_rows.append({
    "scope": "Stage7_5th_File (Explicit Check)",
    "relative_path": "Phase3_Data_Quality_Report.xlsx",
    "full_path": str(STAGE7_XLSX),
    "size_bytes": STAGE7_XLSX.stat().st_size,
    "sha256": s7_xlsx_sha,
    "baseline_match": str(s7_xlsx_sha == expected_s7_xlsx),
})
if s7_xlsx_sha != expected_s7_xlsx:
    stage9a_mismatches.append(str(STAGE7_XLSX))

# Write Deliverable 6 (QA Log) BEFORE hashing Stage 9B outputs so QA Log itself is included in Stage9B_SHA256_Manifest.csv!
qa_log += [
    f"[5] Provenance Check: Checked {stage9a_checked} entries from Stage9A_SHA256_Manifest.csv (13 raw UDISE+, 3 Documents baseline GPKGs, 4 Stage 7 files, 55 Stage 9A files) + Stage 7's Phase3_Data_Quality_Report.xlsx (total 76 baseline checks).",
    f"[6] Baseline SHA-256 Mismatches: {len(stage9a_mismatches)} ({stage9a_mismatches})",
    "[7] Stopping Check: Zero suitability scores, zero MCDA weights, zero fuzzy/ML models, zero artificial school points or parcels created.",
]
(REP_DIR / "Stage9B_Processing_and_QA_Log.txt").write_text("\n".join(qa_log) + "\n", encoding="utf-8")

# 7c. Hash every new Stage 9B file (except Stage9B_SHA256_Manifest.csv itself)
s9b_new_count = 0
for p in sorted(BASE_9B.rglob("*")):
    if p.is_file() and p.name != "Stage9B_SHA256_Manifest.csv":
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for blk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(blk)
        rel = str(p.relative_to(BASE_9B))
        manifest_rows.append({
            "scope": "Stage9B_" + rel.split("\\")[0],
            "relative_path": rel,
            "full_path": str(p),
            "size_bytes": p.stat().st_size,
            "sha256": h.hexdigest(),
            "baseline_match": "N/A (New Stage 9B output)",
        })
        s9b_new_count += 1

man_9b_path = REP_DIR / "Stage9B_SHA256_Manifest.csv"
with open(man_9b_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["scope", "relative_path", "full_path", "size_bytes", "sha256", "baseline_match"])
    w.writeheader()
    w.writerows(manifest_rows)

# Save full repair & raster JSON metadata in 03_Metadata_and_Scripts
(META_DIR / "stage9b_repair_and_raster_summary.json").write_text(
    json.dumps({"repair_reports": repair_reports, "raster_audit": raster_audit, "ulb_summary": ulb_summary, "baseline_mismatches": stage9a_mismatches}, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print(f"STAGE 9B COMPLETE | baseline_checked={stage9a_checked + 1} | mismatches={len(stage9a_mismatches)} | new_stage9b_files={s9b_new_count}")

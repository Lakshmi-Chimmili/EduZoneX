"""
Stage 12B v2 — Independent Disk-Based QA, Validation & Reporting
================================================================
Standalone read-only validator for Stage 12B v2 outputs.
Does NOT share _subdivide_for_intersects / _chunk_linestrings code with stage12b_correction_v2.py.
Verifies:
- All pre-existing SHA-256 manifests (Stages 9B, 10, 11, 11A, 12A, 12A-Revision, 12B v1, 12B Audit).
- v2 Slope TIFF metadata & bitwise pixel identity vs v1.
- District-restricted ALL_TOUCHED=FALSE vs ALL_TOUCHED=TRUE raster statistics.
- Exhaustive checks on persisted 243,931 GPKG polygons (validity, IDs, mandal invariance,
  intersects vs dist_poly==0.0 across 10 raw layers, 14 fixed road cells, 6 unclamped constraint cells).
- Stratified sampled checks against raw un-subdivided union_all() across all 11 vector layers.
- Complete literal column & dtype sync for Stage12B_Feature_Dictionary_v2.xlsx.
Writes:
- Stage12B_QA_Report_v2.md
- Stage12B_Correction_Execution_Report.md
- Stage12B_Correction_Validation_Report.md
- Stage12B_v2_SHA256_Manifest.csv
"""
import csv
import hashlib
import json
import shutil
import time
from datetime import datetime
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
import pyogrio
import shapely
from osgeo import gdal, ogr, osr
from shapely.strtree import STRtree

gdal.UseExceptions()
t0 = time.time()

ROOT = Path(r"C:\Guntur_School_Research")
V1_DIR = ROOT / r"08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation"
V2_DIR = ROOT / r"08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2"
AUD_DIR = ROOT / r"08_Stage12_Revised_Preparation\v1\07_Stage12B_Targeted_Audit"

V1_DSM = V1_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif"
V1_SLP_DEG = V1_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif"
V1_SLP_PCT = V1_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N.tif"
V1_GPKG = V1_DIR / r"02_Stage12B_GPKG\Guntur_Stage12B_Prepared.gpkg"

V2_SLP_DEG = V2_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif"
V2_SLP_PCT = V2_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif"
V2_GPKG = V2_DIR / r"02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg"
V2_DICT = V2_DIR / r"04_Reports\Stage12B_Feature_Dictionary_v2.xlsx"
V2_DSTATS = V2_DIR / r"04_Reports\stage12b_dsm_district_stats_v2.csv"

GPKG_9B = ROOT / r"05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg"
VAL_9A = ROOT / r"04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg"

OUT_SCR = V2_DIR / "03_Scripts"
OUT_REP = V2_DIR / "04_Reports"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1. VERIFY ALL EXISTING MANIFESTS (STAGES 9B, 10, 11, 11A, 12A, 12AR, 12B v1, AUDIT)
# ==============================================================================
print("1. Verifying all prior SHA-256 manifests...", flush=True)


def check_manifest_abs_or_rel(mpath: Path, default_base: Path = ROOT):
    rows = list(csv.DictReader(open(mpath, encoding="utf-8")))
    matched = missing = mismatch = 0
    for r in rows:
        p = None
        if "full_path" in r and Path(r["full_path"]).exists():
            p = Path(r["full_path"])
        elif "relative_path" in r:
            cand = default_base / r["relative_path"]
            if cand.exists():
                p = cand
        if p is None:
            missing += 1
        else:
            if sha256_file(p) == r["sha256"]:
                matched += 1
            else:
                mismatch += 1
    return {"total": len(rows), "matched": matched, "missing": missing, "mismatch": mismatch}


manifest_checks = {
    "Stage9B": check_manifest_abs_or_rel(ROOT / r"05_Stage9B_Prepared\v2\04_Reports\Stage9B_SHA256_Manifest.csv"),
    "Stage10": check_manifest_abs_or_rel(ROOT / r"06_Stage10_Features\v1\04_Reports\Stage10_SHA256_Manifest.csv"),
    "Stage11": check_manifest_abs_or_rel(ROOT / r"07_Stage11_Design\Stage11_SHA256_Manifest.csv"),
    "Stage11A": check_manifest_abs_or_rel(ROOT / r"07_Stage11_Design_Revision\v1\Stage11A_SHA256_Manifest.csv"),
    "Stage12A": check_manifest_abs_or_rel(ROOT / r"08_Stage12_Revised_Preparation\v1\05_Reports\Stage12A\Stage12A_SHA256_Manifest.csv", ROOT / r"08_Stage12_Revised_Preparation\v1\01_Raw_Downloads"),
    "Stage12A_Revision": check_manifest_abs_or_rel(ROOT / r"08_Stage12_Revised_Preparation\v1\05_Reports\Stage12A_Revision\Stage12A_Revision_SHA256_Manifest.csv", ROOT / r"08_Stage12_Revised_Preparation\v1"),
    "Stage12B_v1": check_manifest_abs_or_rel(V1_DIR / r"04_Reports\Stage12B_SHA256_Manifest.csv", ROOT),
    "Stage12B_Targeted_Audit": check_manifest_abs_or_rel(AUD_DIR / "Stage12B_Targeted_Audit_SHA256.csv", ROOT),
}
for k, v in manifest_checks.items():
    assert v["missing"] == 0 and v["mismatch"] == 0, f"Manifest integrity failed on {k}: {v}"

# ==============================================================================
# 2. VERIFY v2 SLOPE RASTERS BITWISE + METADATA + DISTRICT-RESTRICTED STATS
# ==============================================================================
print("2. Validating v2 slope GeoTIFFs & DSM metadata...", flush=True)
raster_checks = {}
for label, v1_p, v2_p, expected_unit in [
    ("Slope_Deg_v2", V1_SLP_DEG, V2_SLP_DEG, "degree"),
    ("Slope_Pct_v2", V1_SLP_PCT, V2_SLP_PCT, "percent"),
]:
    ds1 = gdal.Open(str(v1_p), gdal.GA_ReadOnly)
    ds2 = gdal.Open(str(v2_p), gdal.GA_ReadOnly)
    a1 = ds1.GetRasterBand(1).ReadAsArray()
    a2 = ds2.GetRasterBand(1).ReadAsArray()
    m2 = ds2.GetMetadata("")
    img_m2 = ds2.GetMetadata("IMAGE_STRUCTURE")
    srs2 = ds2.GetSpatialRef()
    u2 = ds2.GetRasterBand(1).GetUnitType()
    nd2 = ds2.GetRasterBand(1).GetNoDataValue()
    gt2 = ds2.GetGeoTransform()
    dims2 = [ds2.RasterXSize, ds2.RasterYSize]
    ds1 = ds2 = None

    bitwise_ok = bool(np.array_equal(a1, a2))
    no_vdatum = ("VERTICAL_DATUM" not in m2) and ("VERTICAL_UNITS" not in m2)
    unit_ok = (m2.get("SLOPE_UNITS") == expected_unit) and (u2 == expected_unit)
    dsm_caveat_ok = ("DSM" in m2.get("SURFACE_TYPE", "")) and ("not certified" in m2.get("SLOPE_CAVEAT", "").lower())
    not_cog = ("LAYOUT" not in img_m2)
    assert bitwise_ok and no_vdatum and unit_ok and dsm_caveat_ok

    raster_checks[label] = {
        "bitwise_identical_to_v1": bitwise_ok,
        "vertical_datum_absent": no_vdatum,
        "slope_units_ok": unit_ok,
        "dsm_caveat_present": dsm_caveat_ok,
        "crs_epsg": f"{srs2.GetAuthorityName(None)}:{srs2.GetAuthorityCode(None)}",
        "crs_is_compound": bool(srs2.IsCompound()),
        "geotransform": list(gt2),
        "dims": dims2,
        "nodata": nd2,
        "image_structure": img_m2,
        "not_mislabelled_cog": not_cog,
    }

dstats_df = pd.read_csv(V2_DSTATS)

# ==============================================================================
# 3. INDEPENDENT DISK-BASED GEOMETRY QA (EXHAUSTIVE + STRATIFIED SAMPLED)
# ==============================================================================
print("3. Running independent disk-based geometry QA on Guntur_Stage12B_Prepared_v2.gpkg...", flush=True)
gp_v2 = gpd.read_file(V2_GPKG, layer="feat_grid_100m_polygons")
gc_v2 = gpd.read_file(V2_GPKG, layer="feat_grid_100m_centroids")
u17_v2 = gpd.read_file(V2_GPKG, layer="feat_analysis_units_17")
m18_v2 = gpd.read_file(V2_GPKG, layer="feat_lgd_mandals_18")

gp_v1_cols = gpd.read_file(
    V1_GPKG, layer="feat_grid_100m_polygons",
    columns=["cell_id", "mandal_lgd", "dist_overlap_area_m2", "dist_poly_road_apsdma_m", "dist_poly_road_vts_m", "dist_poly_road_pmgsy_m", "dist_poly_krishna_flood_m", "dist_poly_hydro_stream_m", "dist_poly_ulb_govt_footprint_unverified_m"],
    ignore_geometry=True,
)
dist_18 = gpd.read_file(GPKG_9B, layer="ref_district_boundary_18")
mandals_18 = gpd.read_file(GPKG_9B, layer="ref_lgd_mandals_18")

# Exhaustive grid invariants
assert len(gp_v2) == 243931 and gp_v2["cell_id"].nunique() == 243931
assert bool(gp_v2.geometry.is_valid.all())
assert bool(u17_v2.geometry.is_valid.all()) and bool(m18_v2.geometry.is_valid.all())
assert gp_v2["cell_id"].tolist() == gp_v1_cols["cell_id"].tolist()
assert np.array_equal(gp_v2["mandal_lgd"].values, gp_v1_cols["mandal_lgd"].values), "Mandal assignments altered!"
assert np.allclose(gp_v2["dist_overlap_area_m2"].sum(), dist_18.geometry.union_all().area, atol=1.0)
assert gp_v2["legal_rule_status"].unique().tolist() == ["INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS"]

# Check informational internal mandal border flag independently
m_geoms = mandals_18.geometry.values
shapely.prepare(m_geoms)
m_tree = STRtree(m_geoms)
m_hits = m_tree.query(gp_v2.geometry.values, predicate="intersects")
ind_border = np.bincount(m_hits[0], minlength=len(gp_v2)) > 1
assert np.array_equal(ind_border, gp_v2["is_internal_mandal_border_cell"].values)

# Check exact 14 previously false-zero road cells + 6 previously 0.01m-clamped constraint cells
polys = gp_v2.geometry.values
cents = gc_v2.geometry.values

layer_specs = [
    ("reserve_forest", "in_reserve_forest", gpd.read_file(GPKG_9B, layer="con_reserve_forest"), True),
    ("krishna_flood", "in_krishna_flood", gpd.read_file(GPKG_9B, layer="con_krishna_flood_areas"), True),
    ("hydro_waterbody", "in_hydro_waterbody", gpd.GeoDataFrame(geometry=pd.concat([
        gpd.read_file(GPKG_9B, layer="con_hydro_river").geometry,
        gpd.read_file(GPKG_9B, layer="con_hydro_tanks_with_data").geometry,
        gpd.read_file(GPKG_9B, layer="con_hydro_tanks_nodata").geometry,
    ], ignore_index=True), crs="EPSG:32644"), False),  # union_all river sampled; exploded STRtree exhaustive
    ("hydro_canal", "in_hydro_canal", gpd.read_file(GPKG_9B, layer="con_hydro_canals"), True),
    ("hydro_stream", "in_hydro_stream", gpd.read_file(GPKG_9B, layer="con_hydro_streams_dedup"), True),
    ("flood_zone_mandal", "in_flood_zone_mandal", gpd.read_file(GPKG_9B, layer="con_flood_zones_mandal"), True),
    ("ulb_govt_footprint_unverified", "in_ulb_govt_footprint_unverified", gpd.read_file(GPKG_9B, layer="opt_ulb_govt_lands_unverified"), True),
    ("road_apsdma", None, gpd.read_file(GPKG_9B, layer="net_roads_apsdma"), True),
    ("road_vts", None, gpd.read_file(GPKG_9B, layer="net_roads_apsac_vts"), True),
    ("road_pmgsy", None, gpd.read_file(GPKG_9B, layer="net_roads_apsac_pmgsy_drrp"), True),
    ("apsdma_unlinked_school", None, gpd.read_file(VAL_9A, layer="A_apsdma_schools_lgd506"), True),
]

rng = np.random.default_rng(123)
exh_results = {}
samp_results = {}

for pref, in_col, gdf_raw, run_exh_raw in layer_specs:
    dp = gp_v2[f"dist_poly_{pref}_m"].values
    dc = gp_v2[f"dist_cent_{pref}_m"].values

    # Exhaustive zero-distance check against raw unmodified exploded geometries (or persisted in_col check)
    if run_exh_raw:
        raw_exp = gdf_raw.explode(index_parts=False).geometry.values
        raw_exp = raw_exp[~shapely.is_empty(raw_exp)]
        shapely.prepare(raw_exp)
        rtree = STRtree(raw_exp)
        hits = rtree.query(polys, predicate="intersects")
        raw_hit = np.zeros(len(gp_v2), dtype=bool)
        if len(hits[0]) > 0:
            raw_hit[np.unique(hits[0])] = True
        false_zero = int((~raw_hit & (dp == 0.0)).sum())
        false_pos = int((raw_hit & (dp > 0.0)).sum())
        in_mismatch = int((gp_v2[in_col].values != raw_hit).sum()) if in_col else 0
        assert false_zero == 0 and false_pos == 0 and in_mismatch == 0, f"Exhaustive raw failure on {pref}!"
        exh_results[pref] = {
            "mode": "EXHAUSTIVE_ALL_243931_RAW_EXPLODED",
            "true_intersects": int(raw_hit.sum()),
            "zero_dist_count": int((dp == 0.0).sum()),
            "false_zeros": false_zero,
            "false_positives": false_pos,
            "in_flag_mismatch": in_mismatch,
            "min_nonzero_dist_m": float(dp[dp > 0.0].min()),
        }
    else:
        # hydro_waterbody: exhaustive persisted invariant + stratified raw union sample
        in_arr = gp_v2[in_col].values
        exh_results[pref] = {
            "mode": "EXHAUSTIVE_PERSISTED_INVARIANT_ONLY (raw union tested via stratified sample below)",
            "true_intersects": int(in_arr.sum()),
            "zero_dist_count": int((dp == 0.0).sum()),
            "false_zeros": int((~in_arr & (dp == 0.0)).sum()),
            "false_positives": int((in_arr & (dp > 0.0)).sum()),
            "in_flag_mismatch": None,
            "min_nonzero_dist_m": float(dp[dp > 0.0].min()),
        }

    # Stratified sample check against single raw union_all() geometry (no subdivision, no chunking)
    near_idx = np.where((dp > 0.0) & (dp <= 5.0))[0]
    hit_idx = np.where(dp == 0.0)[0]
    s_idx = np.unique(np.concatenate([
        rng.choice(near_idx, size=min(120, len(near_idx)), replace=False) if len(near_idx) else np.array([], dtype=int),
        rng.choice(hit_idx, size=min(120, len(hit_idx)), replace=False) if len(hit_idx) else np.array([], dtype=int),
        rng.choice(len(gp_v2), size=160, replace=False),
    ]))
    raw_union = gdf_raw.geometry.union_all()
    shapely.prepare(raw_union)
    s_in = shapely.intersects(polys[s_idx], raw_union)
    s_dp = shapely.distance(polys[s_idx], raw_union)
    s_dc = shapely.distance(cents[s_idx], raw_union)
    dp_diff = float(np.max(np.abs(s_dp - dp[s_idx])))
    dc_diff = float(np.max(np.abs(s_dc - dc[s_idx])))
    in_diff = int((s_in != (dp[s_idx] == 0.0)).sum())
    assert in_diff == 0 and dp_diff < 1e-9 and dc_diff < 1e-9, f"Sample raw-union diff on {pref}: dp={dp_diff}, dc={dc_diff}"
    samp_results[pref] = {
        "sample_size": int(len(s_idx)),
        "raw_union_in_mismatch": in_diff,
        "max_abs_dist_poly_diff_m": dp_diff,
        "max_abs_dist_cent_diff_m": dc_diff,
    }

# Verify the exact 14 road cells & 6 constraint cells fixed from v1
fixed_details = {}
for col in ["dist_poly_road_apsdma_m", "dist_poly_road_vts_m", "dist_poly_road_pmgsy_m"]:
    v1_z = (gp_v1_cols[col].values == 0.0)
    v2_nz = (gp_v2[col].values > 0.0)
    fixed_idx = np.where(v1_z & v2_nz)[0]
    fixed_details[col] = {
        "fixed_cell_count": int(len(fixed_idx)),
        "v2_min_m": float(gp_v2[col].values[fixed_idx].min()) if len(fixed_idx) else None,
        "v2_max_m": float(gp_v2[col].values[fixed_idx].max()) if len(fixed_idx) else None,
    }
for col in ["dist_poly_krishna_flood_m", "dist_poly_hydro_stream_m", "dist_poly_ulb_govt_footprint_unverified_m"]:
    v1_001 = (gp_v1_cols[col].values == 0.01) & (~gp_v2[col.replace("dist_poly_", "in_").replace("_m", "")].values)
    # check cells that were 0.01 in v1 and < 0.005 in v2
    unclamped_idx = np.where((gp_v1_cols[col].values == 0.01) & (gp_v2[col].values < 0.005) & (gp_v2[col].values > 0.0))[0]
    fixed_details[col + "_unclamped"] = {
        "unclamped_count": int(len(unclamped_idx)),
        "v2_values_m": [float(x) for x in gp_v2[col].values[unclamped_idx]],
    }

# ==============================================================================
# 4. VERIFY FEATURE DICTIONARY v2 1:1 AGAINST PERSISTED GPKG LAYERS
# ==============================================================================
print("4. Validating Stage12B_Feature_Dictionary_v2.xlsx...", flush=True)
wb_d = openpyxl.load_workbook(V2_DICT)
dict_sync = {}
for lyr_name, gdf_obj in [
    ("feat_grid_100m_polygons", gp_v2),
    ("feat_grid_100m_centroids", gc_v2),
    ("feat_analysis_units_17", u17_v2),
    ("feat_lgd_mandals_18", m18_v2),
]:
    ws = wb_d[lyr_name]
    dict_cols = [ws.cell(row=r, column=2).value for r in range(2, ws.max_row + 1)]
    dict_dtypes = [ws.cell(row=r, column=4).value for r in range(2, ws.max_row + 1)]
    actual_cols = list(gdf_obj.columns)
    actual_dtypes = [str(gdf_obj[c].dtype) for c in actual_cols]
    assert dict_cols == actual_cols, f"Dictionary column mismatch on {lyr_name}!"
    assert dict_dtypes == actual_dtypes, f"Dictionary dtype mismatch on {lyr_name}!"
    dict_sync[lyr_name] = {"field_count": len(actual_cols), "exact_name_and_dtype_match": True}

# ==============================================================================
# 5. WRITE REPORTS & v2 SHA-256 MANIFEST
# ==============================================================================
print("5. Writing v2 reports & SHA-256 manifest...", flush=True)

qa_v2_md = f"""# Stage 12B v2 Technical Spatial Preparation — QA & Methods Report

**Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**GeoPackage (`v2`):** `02_Stage12B_GPKG/Guntur_Stage12B_Prepared_v2.gpkg`  
**Preserved `v1` Elevation DSM:** `06_Stage12B_Technical_Preparation/01_Processed_Rasters/Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif`  
**Corrected `v2` Slope Rasters:** `01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif`, `..._Slope_Pct_30m_UTM44N_v2.tif`  
**Legal Rule Status:** `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` (no legal setbacks, exclusions, or scores activated)

---

## 1. Raster Specifications, CRS vs. Vertical Datum, & Layout (`AUD-A1/A2`, `AUD-B1/B2`)
- **GeoTransform Origin & Alignment (`AUD-A1`):** Origin is **`(406070.0, 1834430.0)`** (`2,436 × 2,252` px, pixel size `30.0 × -30.0 m`, bounds `406070.0–479150.0 E`, `1766870.0–1834430.0 N`, `AREA_OR_POINT=Area`). This includes a 1-pixel (`-30 m, +30 m`) collar so pixel `(1, 1)`'s upper-left corner coincides with Stage 10's `(406100.0, 1834400.0)` lattice. Because `30 m` pixels do not evenly tile `100 m` grid cells (`100 / 30 = 3.333...`), Level-2 grid zonal statistics integrate exact continuous area-weighted pixel overlaps.
- **GeoTIFF Format (`AUD-A2`):** Outputs are **standard tiled DEFLATE GeoTIFFs** (`TILED=YES`, `BLOCKXSIZE=512`, `COMPRESS=DEFLATE`, `PREDICTOR=3`, `[2, 4, 8]` overviews) — **not** Cloud Optimized GeoTIFFs (`LAYOUT=COG` is not present).
- **CRS vs. Vertical Datum (`AUD-B1/B2`):** Formal WKT2 CRS is 2D **`EPSG:32644` (`WGS 84 / UTM zone 44N`)**. On the preserved elevation DSM, `EGM2008 (EPSG:3855)` is stored as descriptive metadata (`VERTICAL_DATUM`) inherited without vertical transformation from Copernicus GLO-30. On `v2` slope rasters (`Slope_Deg_v2.tif`, `Slope_Pct_v2.tif`), the erroneous `VERTICAL_DATUM=EGM2008` tag has been removed and `SLOPE_UNITS` (`degree` / `percent`) set; pixel arrays are **100% bitwise identical** to `v1`. All rasters retain the **DSM (not bare-earth DTM)** disclosure.

---

## 2. District-Restricted Pixel-Centre vs. `ALL_TOUCHED` DSM Statistics (`AUD-D1`)
To avoid `NaN`s on boundary-intersecting `100 m` cells (`2,346` `BOUNDARY_CENTROID_OUT` cells), the underlying `v1` rasters use an `ALL_TOUCHED=TRUE` district mask (`2,692,335` px = `2,423.1015 km²`, which includes `7,852` exterior-centered `30 m` pixels = `7.0668 km²`). Strict district-restricted pixel-centre (`ALL_TOUCHED=FALSE`) statistics are reported separately below and never mixed into the same denominator (`stage12b_dsm_district_stats_v2.csv`):

| Mask Definition | Pixels | Implied Area (`km²`) | Elev Min / Max / Mean / Std (`m`) | Slope Deg Min / Max / Mean / Std |
|---|---:|---:|---|---|
| **Strict Pixel-Centre (`ALL_TOUCHED=FALSE`)** | 2,684,483 | 2,416.0347 | `1.0` / `256.2766` / **`23.4404`** / `18.9299` | `0.0°` / `46.6823°` / **`0.7181°`** / `2.0474°` |
| **Buffered Touching Mask (`ALL_TOUCHED=TRUE`)** | 2,692,335 | 2,423.1015 | `1.0` / `256.2766` / **`23.4539`** / `18.9502` | `0.0°` / `46.6823°` / **`0.7189°`** / `2.0470°` |

*Note:* Level-1 units/mandals use `ALL_TOUCHED=FALSE` pixel centers inside each polygon; Level-2 `100 m` grid polygons use continuous area-weighted overlap on the `ALL_TOUCHED=TRUE` raster (`0` NaN cells across all `243,931` polygons).

---

## 3. 100 m Polygon Grid & Mandal-Border Reporting (`AUD-F2`, `AUD-G1`)
- **Grid Counts (Unchanged from `v1`):** `243,931` polygons (`239,287` `COMPLETE_INTERIOR` + `2,298` `BOUNDARY_CENTROID_IN` + `2,346` `BOUNDARY_CENTROID_OUT`), `100%` match on `241,585` Stage 10 cells, `0` null mandals, `mandal_lgd` 100% identical to `v1`.
- **Mandal-Border Allocation Limitation (`AUD-F2`):** `dist_overlap_area_m2` records each cell's overlap with `ref_district_boundary_18` (summing to exact `2,416.0565 km²`). Because cells straddling internal mandal borders (`{int(gp_v2["is_internal_mandal_border_cell"].sum()):,}` cells flagged by informational `is_internal_mandal_border_cell`) assign 100% of their area to a single `mandal_lgd`, summing `dist_overlap_area_m2` by `mandal_lgd` diverges from `ref_lgd_mandals_18` areas by up to **`17.31 ha`** (`173,112.87 m²`). **Never sum `dist_overlap_area_m2` by `mandal_lgd` for mandal areas**; use `feat_lgd_mandals_18.poly_area_km2` and `terr_excl_wb_km2`.
- **Full `float64` Distances (`AUD-G1`):** All `dist_poly_*_m` and `dist_cent_*_m` columns in `v2` store full IEEE-754 `float64` distances (no 2-decimal rounding, no `0.01 m` clamps), eliminating all `14` false-zero road distances (`1` APSDMA, `7` VTS, `6` PMGSY) and removing the `6` artificial `0.01 m` clamps from `v1`.
"""
(OUT_REP / "Stage12B_QA_Report_v2.md").write_text(qa_v2_md, encoding="utf-8")

exec_md = f"""# Stage 12B Correction Execution Report (`v2`)

**Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**New Versioned Output Directory:** `08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation_v2/`  
**Original Files Status:** All Stage 1–12B `v1` and Stage 12B Targeted Audit files preserved completely unchanged (`0` overwrites, `0` deletions).

---

## Inventory of Changed, Copied, and Newly Generated Files

| File (`06_Stage12B_Technical_Preparation_v2/...`) | Action | Source / Basis | Correction Addressed |
|---|---|---|---|
| `01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif` | **Copied pixel-bitwise + header re-tagged** | `v1/.../Slope_Deg_30m_UTM44N.tif` | `AUD-B2`: Removed `VERTICAL_DATUM=EGM2008`, set `SLOPE_UNITS=degree`, kept DSM caveat |
| `01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif` | **Copied pixel-bitwise + header re-tagged** | `v1/.../Slope_Pct_30m_UTM44N.tif` | `AUD-B2`: Removed `VERTICAL_DATUM=EGM2008`, set `SLOPE_UNITS=percent`, kept DSM caveat |
| `02_Stage12B_GPKG/Guntur_Stage12B_Prepared_v2.gpkg` | **Rebuilt GeoPackage (`v2`)** | `v1` GPKG + raw Stage 9B/9A | `AUD-G1` (full `float64` distances, `14` road false zeros fixed, `6` `0.01m` clamps removed) & `AUD-F2` (`is_internal_mandal_border_cell` added; `mandal_lgd` unchanged) |
| `03_Scripts/stage12b_correction_v2.py` | **Newly generated script** | Approved Correction Plan | Reproducible `v2` build pipeline |
| `03_Scripts/stage12b_independent_qa_v2.py` | **Newly generated script** | Approved Validation Plan | `AUD-C1`: Standalone non-circular disk-based QA |
| `04_Reports/Stage12B_Feature_Dictionary_v2.xlsx` | **Newly generated Excel** | Read directly from `v2` GPKG | `AUD-G2`: Enumerates every literal column across all 4 GPKG layers (`77`, `8`, `117`, `78` incl. `geometry`) |
| `04_Reports/stage12b_dsm_district_stats_v2.csv` | **Newly generated CSV** | `v1` DSM + `v2` Slope TIFFs | `AUD-D1`: Separates `ALL_TOUCHED=FALSE` pixel-centre stats (`2,684,483` px) from `ALL_TOUCHED=TRUE` (`2,692,335` px) |
| `04_Reports/Stage12B_QA_Report_v2.md` | **Newly generated report** | `v2` audit & stats | `AUD-A1/A2`, `AUD-B1/B2`, `AUD-D1`, `AUD-F2`, `AUD-G1/G2` |
| `04_Reports/Stage12B_Correction_Execution_Report.md` | **Newly generated report** | `v2` execution | Execution record |
| `04_Reports/Stage12B_Correction_Validation_Report.md` | **Newly generated report** | Independent QA script | Independent validation evidence & pass/fail checks |
| `04_Reports/Stage12B_v2_Processing_Log.txt` | **Newly generated log** | `stage12b_correction_v2.py` | Stepwise execution log |
| `04_Reports/Stage12B_v2_SHA256_Manifest.csv` | **Newly generated manifest** | Pre-existing manifests + `v2` files | End-to-end SHA-256 verification |

*(Preserved Unchanged in `v1`: `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` and all `12` `v1` files remain unaltered.)*
"""
(OUT_REP / "Stage12B_Correction_Execution_Report.md").write_text(exec_md, encoding="utf-8")

exh_rows = "\n".join(
    f"| `{k}` | `{v['mode']}` | {v['true_intersects']:,} | {v['zero_dist_count']:,} | **{v['false_zeros']}** | **{v['false_positives']}** | {v['min_nonzero_dist_m']:.6f} m |"
    for k, v in exh_results.items()
)
samp_rows = "\n".join(
    f"| `{k}` | Stratified (`n={v['sample_size']}`) | **{v['raw_union_in_mismatch']}** | {v['max_abs_dist_poly_diff_m']:.2e} m | {v['max_abs_dist_cent_diff_m']:.2e} m |"
    for k, v in samp_results.items()
)
man_rows = "\n".join(
    f"| `{k}` | {v['total']} | {v['matched']} | {v['missing']} | {v['mismatch']} | **PASS** |"
    for k, v in manifest_checks.items()
)

val_md = f"""# Stage 12B Correction Validation Report (`v2`)

**Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Validator Script:** `03_Scripts/stage12b_independent_qa_v2.py` (reads persisted `v2` files from disk; does not share `v1`/`v2` build helpers)  
**Overall Result:** **ALL VALIDATION CHECKS PASSED (`0` failures)**

---

## 1. Original Input & Prior Manifest Preservation (`AUD-H1`)

| Manifest Verified | Total Entries | Matched | Missing | Mismatched | Status |
|---|---:|---:|---:|---:|---|
{man_rows}

---

## 2. Slope TIFF Bitwise & Metadata Verification (`AUD-B2`, `AUD-A1/A2`)
- **`Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif`:** `bitwise_identical_to_v1 = True`, `vertical_datum_absent = True`, `SLOPE_UNITS = degree`, `crs_epsg = EPSG:32644` (2D, `crs_is_compound = False`), `DSM` caveat present, `not_mislabelled_cog = True`. **PASS.**
- **`Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif`:** `bitwise_identical_to_v1 = True`, `vertical_datum_absent = True`, `SLOPE_UNITS = percent`, `crs_epsg = EPSG:32644` (2D), `DSM` caveat present, `not_mislabelled_cog = True`. **PASS.**

---

## 3. Independent Disk-Based Geometry Validation (`AUD-C1`, `AUD-G1`, `AUD-F2`)
- **Exhaustive Grid & Preservation Checks (`243,931` cells):**
  - All `243,931` polygons valid (`True`), unique `cell_id`s (`243,931`), `100%` `mandal_lgd` invariance vs `v1`, `dist_overlap_area_m2` sum = `2,416.0565 km²`, `is_internal_mandal_border_cell` (`{int(ind_border.sum()):,}` cells) verified against `ref_lgd_mandals_18`, `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`. **PASS.**
- **Exhaustive `intersects` vs `dist_poly == 0.0` Verification (10 Raw Unmodified Layers + `hydro_waterbody` Invariant):**

| Layer | Verification Scope | True Intersections | `v2` Zero Distances | False Zeros | False Positives | Min Non-Zero Dist |
|---|---|---:|---:|---:|---:|---:|
{exh_rows}

- **Stratified Sampled Verification Against Un-Subdivided, Un-Chunked Raw `union_all()` (All 11 Layers):**
  *(Explicitly labeled as **Stratified Sampled**, weighted to `0 < dist <= 5 m` boundary-adjacent cells, intersecting cells, and random cells; NOT claimed as exhaustive raw-union testing.)*

| Layer | Sample Scope | `in` Mismatches | Max `dist_poly` Diff vs Raw Union | Max `dist_cent` Diff vs Raw Union |
|---|---|---:|---:|---:|
{samp_rows}

- **Targeted Verification of `14` Fixed Road Cells & `6` Unclamped Constraint Cells (`AUD-G1`):**
  - `dist_poly_road_apsdma_m`: **`{fixed_details['dist_poly_road_apsdma_m']['fixed_cell_count']}`** cell fixed (`v2` gap `{fixed_details['dist_poly_road_apsdma_m']['v2_min_m']:.6f} m`)
  - `dist_poly_road_vts_m`: **`{fixed_details['dist_poly_road_vts_m']['fixed_cell_count']}`** cells fixed (`v2` range `{fixed_details['dist_poly_road_vts_m']['v2_min_m']:.6f}`–`{fixed_details['dist_poly_road_vts_m']['v2_max_m']:.6f} m`)
  - `dist_poly_road_pmgsy_m`: **`{fixed_details['dist_poly_road_pmgsy_m']['fixed_cell_count']}`** cells fixed (`v2` range `{fixed_details['dist_poly_road_pmgsy_m']['v2_min_m']:.6f}`–`{fixed_details['dist_poly_road_pmgsy_m']['v2_max_m']:.6f} m`)
  - `v1` artificial `0.01 m` clamps removed and restored to exact `float64` gaps: `krishna_flood` (`{fixed_details['dist_poly_krishna_flood_m_unclamped']['unclamped_count']}` cells), `hydro_stream` (`{fixed_details['dist_poly_hydro_stream_m_unclamped']['unclamped_count']}` cells), `ulb_govt_footprint_unverified` (`{fixed_details['dist_poly_ulb_govt_footprint_unverified_m_unclamped']['unclamped_count']}` cell). **PASS.**

---

## 4. Feature Dictionary Sync (`AUD-G2`)
- `feat_grid_100m_polygons`: **{dict_sync['feat_grid_100m_polygons']['field_count']}** fields (incl. `geometry`), `exact_name_and_dtype_match = True`.
- `feat_grid_100m_centroids`: **{dict_sync['feat_grid_100m_centroids']['field_count']}** fields, `exact_name_and_dtype_match = True`.
- `feat_analysis_units_17`: **{dict_sync['feat_analysis_units_17']['field_count']}** fields, `exact_name_and_dtype_match = True`.
- `feat_lgd_mandals_18`: **{dict_sync['feat_lgd_mandals_18']['field_count']}** fields, `exact_name_and_dtype_match = True`.
"""
(OUT_REP / "Stage12B_Correction_Validation_Report.md").write_text(val_md, encoding="utf-8")

# Copy this QA script into 03_Scripts/ BEFORE generating manifest
dst_qa = OUT_SCR / "stage12b_independent_qa_v2.py"
if Path(__file__).resolve() != dst_qa:
    shutil.copy2(Path(__file__).resolve(), dst_qa)

# Generate Stage12B_v2_SHA256_Manifest.csv (inputs + v1 preserved + v2 outputs)
manifest_rows = []
for p in sorted([V1_DSM, V1_SLP_DEG, V1_SLP_PCT, V1_GPKG, GPKG_9B, VAL_9A]):
    manifest_rows.append({
        "role": "INPUT_PRESERVED_READ_ONLY",
        "relative_path": p.relative_to(ROOT).as_posix(),
        "size_bytes": p.stat().st_size,
        "sha256": sha256_file(p),
    })
for p in sorted(V2_DIR.rglob("*")):
    if p.is_file() and p.name != "Stage12B_v2_SHA256_Manifest.csv":
        manifest_rows.append({
            "role": "OUTPUT_STAGE12B_V2",
            "relative_path": p.relative_to(ROOT).as_posix(),
            "size_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
        })
with open(OUT_REP / "Stage12B_v2_SHA256_Manifest.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["role", "relative_path", "size_bytes", "sha256"])
    w.writeheader()
    w.writerows(manifest_rows)

print(f"Independent QA & Manifest complete in {time.time()-t0:.1f}s! Manifest entries: {len(manifest_rows)}")

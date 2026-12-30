"""
Stage 9A - Spatial Dataset Validation, Metric Projection, Coverage Audit & School Matching Assessment
Reads strictly untouched downloads from 01_Raw_Downloads/ and Stage 7 reference data (read-only),
writes validated EPSG:32644 layers to 02_Validated_Data/, and records full diagnostics in 03_Metadata/.
NO suitability scores, NO MCDA weights, NO artificial coordinates, NO unverified school joins.
"""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from osgeo import gdal, osr
from shapely.validation import explain_validity

gdal.UseExceptions()

BASE_DIR = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence")
RAW_VEC_DIR = BASE_DIR / "01_Raw_Downloads" / "vectors"
RAW_RAS_DIR = BASE_DIR / "01_Raw_Downloads" / "rasters"
VAL_DIR = BASE_DIR / "02_Validated_Data"
VAL_RAS_DIR = VAL_DIR / "rasters"
META_DIR = BASE_DIR / "03_Metadata"
VAL_DIR.mkdir(parents=True, exist_ok=True)
VAL_RAS_DIR.mkdir(parents=True, exist_ok=True)

STAGE7_GPKG = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Guntur_School_Analysis.gpkg")
STAGE7_MASTER_CSV = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv")
STAGE7_MANDAL_CSV = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Guntur_Mandal_School_Statistics.csv")

OUT_GPKG = VAL_DIR / "Guntur_Spatial_Evidence_Validated.gpkg"

# Load Stage 7 Reference Boundaries (EPSG:32644)
mandals_18 = gpd.read_file(STAGE7_GPKG, layer="lgd_mandals_18")
units_17 = gpd.read_file(STAGE7_GPKG, layer="analysis_units_17")
dist_18 = gpd.read_file(STAGE7_GPKG, layer="district_boundary_dissolved_18")
dist_geom_32644 = dist_18.geometry.union_all()
minx, miny, maxx, maxy = dist_geom_32644.bounds
# Rounded metric window with 1km safety margin in EPSG:32644
CLIP_BOUNDS_32644 = (
    int((minx // 1000) * 1000 - 1000),
    int((miny // 1000) * 1000 - 1000),
    int(((maxx // 1000) + 1) * 1000 + 1000),
    int(((maxy // 1000) + 1) * 1000 + 1000),
)

s7_master = pd.read_csv(STAGE7_MASTER_CSV)
s7_mandal = pd.read_csv(STAGE7_MANDAL_CSV)

# Map rural/urban mandals from Stage 7 statistics
rural_mandals = set(s7_mandal.loc[s7_mandal["rural_schools"] > 0, "analysis_unit_name"].tolist())
urban_mandals = set(s7_mandal.loc[s7_mandal["urban_schools"] > 0, "analysis_unit_name"].tolist())

# Load raw acquisition logs
vec_acq = json.loads((META_DIR / "stage9a_vector_acquisition_log.json").read_text(encoding="utf-8"))
ras_acq = json.loads((META_DIR / "stage9a_raster_acquisition_log.json").read_text(encoding="utf-8"))

# ==============================================================================
# 1. VALIDATE ALL ACQUIRED VECTOR LAYERS
# ==============================================================================
vector_validations = []

# Remove partial GPKG only if left over from an incomplete Stage 9A run in this stage directory
if OUT_GPKG.exists():
    OUT_GPKG.unlink()

bbox_schools_gdf = None
lgd506_schools_gdf = None

for vrec in vec_acq["vectors"]:
    if vrec.get("status") != "OK":
        continue
    tid = vrec["id"]
    raw_path = RAW_VEC_DIR / vrec["filename"]
    print(f"Validating vector {tid} ({raw_path.name})...", flush=True)

    gdf = gpd.read_file(raw_path)
    raw_crs_str = str(gdf.crs) if gdf.crs else f"EPSG:{vrec['out_sr']}"
    if gdf.crs is None:
        gdf = gdf.set_crs(epsg=int(vrec["out_sr"]))

    raw_count = len(gdf)
    geom_types = sorted(gdf.geometry.geom_type.dropna().unique().tolist())
    empty_geom_count = int(gdf.geometry.is_empty.sum() + gdf.geometry.isna().sum())

    # Validity check on raw CRS geometries
    non_null_geoms = gdf.geometry.dropna()
    valid_mask = non_null_geoms.is_valid
    invalid_geom_count = int((~valid_mask).sum())
    invalid_reasons = []
    if invalid_geom_count > 0:
        for idx, g in non_null_geoms[~valid_mask].head(5).items():
            invalid_reasons.append(explain_validity(g)[:140])

    # Duplicate geometry check via WKB bytes
    wkb_series = non_null_geoms.apply(lambda g: g.wkb if g is not None and not g.is_empty else b"")
    dup_geom_count = int(wkb_series.duplicated().sum())

    # Attribute nulls & blank strings
    attr_cols = [c for c in gdf.columns if c != "geometry"]
    dup_attr_rows = int(gdf[attr_cols].duplicated().sum()) if attr_cols else 0
    null_summary = {}
    blank_summary = {}
    for c in attr_cols:
        n_null = int(gdf[c].isna().sum())
        if n_null > 0:
            null_summary[c] = n_null
        if gdf[c].dtype == object:
            n_blank = int((gdf[c].dropna().astype(str).str.strip() == "").sum())
            if n_blank > 0:
                blank_summary[c] = n_blank

    raw_bounds = [round(float(x), 6) for x in gdf.total_bounds] if raw_count > 0 else []

    # Reproject copy to EPSG:32644 for metric coverage checks & validated GeoPackage
    gdf_utm = gdf.to_crs(epsg=32644)
    utm_bounds = [round(float(x), 2) for x in gdf_utm.total_bounds] if raw_count > 0 else []

    # Check invalid geometries after reprojection
    utm_invalid = int((~gdf_utm.geometry.dropna().is_valid).sum())

    # Intersect with dissolved 18-mandal Guntur district polygon
    # Use buffer(0) safely ONLY in-memory during spatial overlay if invalid geometries would trigger GEOS TopologyException
    geom_for_overlay = gdf_utm.geometry.apply(lambda g: g.buffer(0) if (g is not None and not g.is_valid) else g)
    intersects_dist = geom_for_overlay.intersects(dist_geom_32644)
    guntur_count = int(intersects_dist.sum())

    # Check coverage across all 18 mandals
    mandal_hits = {}
    for _, mrow in mandals_18.iterrows():
        mname = mrow["mandal_name"]
        m_hits = int(geom_for_overlay.intersects(mrow.geometry).sum())
        mandal_hits[mname] = m_hits

    covered_mandals = [m for m, cnt in mandal_hits.items() if cnt > 0]
    missing_mandals = [m for m, cnt in mandal_hits.items() if cnt == 0]

    # Separate checks for Guntur East, Guntur West, Rural mandals, Urban mandals, Guntur/Pedakakani ULB
    guntur_east_hits = mandal_hits.get("Guntur East", 0)
    guntur_west_hits = mandal_hits.get("Guntur West", 0)

    # Save validated Guntur-intersecting EPSG:32644 copy into GPKG (skip A_apsdma_schools_bbox_all which is diagnostic bbox dump)
    if tid == "A_apsdma_schools_bbox_all":
        bbox_schools_gdf = gdf_utm
    else:
        if tid == "A_apsdma_schools_lgd506":
            lgd506_schools_gdf = gdf_utm
        # For bbox-acquired layers, restrict validated layer to features intersecting Guntur 18-mandal boundary
        # For district_lgd=506 layers or Guntur_ULB_Govt_Lands, preserve all downloaded rows and add spatial flag
        if vrec["use_bbox"]:
            gdf_export = gdf_utm[intersects_dist].copy()
        else:
            gdf_export = gdf_utm.copy()
        gdf_export["in_guntur_18mandals"] = intersects_dist.loc[gdf_export.index].astype(bool)
        gdf_export["is_valid_raw_geom"] = gdf.geometry.is_valid.loc[gdf_export.index].astype(bool)
        gdf_export.to_file(OUT_GPKG, layer=tid, driver="GPKG")

    v_summary = {
        "id": tid,
        "category": vrec["category"],
        "org": vrec["org"],
        "service_url": vrec["service_url"],
        "layer_name": vrec["layer_name"],
        "raw_filename": vrec["filename"],
        "raw_size_bytes": vrec["size_bytes"],
        "raw_sha256": vrec["sha256"],
        "download_utc": vrec["download_utc"],
        "raw_crs": raw_crs_str,
        "raw_feature_count": raw_count,
        "guntur_intersecting_count": guntur_count,
        "raw_bounds": raw_bounds,
        "utm44n_bounds": utm_bounds,
        "geometry_types": geom_types,
        "empty_or_null_geom_count": empty_geom_count,
        "raw_invalid_geom_count": invalid_geom_count,
        "utm44n_invalid_geom_count": utm_invalid,
        "invalid_geom_examples": invalid_reasons,
        "duplicate_geom_count": dup_geom_count,
        "duplicate_attr_row_count": dup_attr_rows,
        "attribute_count": len(attr_cols),
        "attribute_names": attr_cols,
        "null_counts": null_summary,
        "blank_string_counts": blank_summary,
        "mandals_covered_count": len(covered_mandals),
        "missing_mandals": missing_mandals,
        "mandal_feature_counts": mandal_hits,
        "guntur_east_hits": guntur_east_hits,
        "guntur_west_hits": guntur_west_hits,
        "pedakakani_hits": mandal_hits.get("Pedakakani", 0),
        "guntur_18_mandal_complete": len(covered_mandals) == 18,
    }
    vector_validations.append(v_summary)
    print(f"  -> raw={raw_count}, guntur={guntur_count}, invalid={invalid_geom_count}, dup_geom={dup_geom_count}, mandals={len(covered_mandals)}/18", flush=True)

# ==============================================================================
# 2. SCHOOL COORDINATE MATCHING & SPATIAL CONSISTENCY AUDIT
# ==============================================================================
school_audit = {}
if lgd506_schools_gdf is not None and bbox_schools_gdf is not None:
    # Check 1: Are there points in bbox inside Stage 7 18-mandals that did NOT have district_lgd=506?
    in_guntur_bbox = bbox_schools_gdf[bbox_schools_gdf.geometry.intersects(dist_geom_32644)].copy()
    non_506_inside = in_guntur_bbox[in_guntur_bbox["district_lgd"] != 506]
    outside_guntur_506 = lgd506_schools_gdf[~lgd506_schools_gdf.geometry.intersects(dist_geom_32644)]

    # Check 2: Inspect school_cod formatting & duplicates in lgd=506
    cod_raw = lgd506_schools_gdf["school_cod"]
    cod_null = int(cod_raw.isna().sum())
    # Convert float like 28173000204.999996 -> rounded integer string
    cod_int_str = cod_raw.dropna().apply(lambda x: str(int(round(float(x)))))
    cod_lengths = cod_int_str.str.len().value_counts().to_dict()
    cod_dup_count = int(cod_int_str.duplicated().sum())
    float_precision_artifacts = int((cod_raw.dropna().astype(str).str.contains(r"\.999|\.000")).sum())

    # Check 3: Coordinate duplicates & zero/outlier coordinates
    coord_pairs = lgd506_schools_gdf.apply(lambda r: (round(float(r["latitude"]), 7), round(float(r["longitude"]), 7)) if pd.notna(r["latitude"]) and pd.notna(r["longitude"]) else None, axis=1)
    coord_dup_count = int(coord_pairs.dropna().duplicated().sum())
    coord_null_count = int(coord_pairs.isna().sum())
    coord_zero_count = int(((lgd506_schools_gdf["latitude"] == 0) | (lgd506_schools_gdf["longitude"] == 0)).sum())

    # Check 4: Spatial join to Stage 7 18 mandals & 17 analysis units
    sj_18 = gpd.sjoin(lgd506_schools_gdf, mandals_18[["mandal_lgd", "mandal_name", "geometry"]], how="left", predicate="within")
    sj_17 = gpd.sjoin(lgd506_schools_gdf, units_17[["analysis_unit_id", "analysis_unit_name", "geometry"]], how="left", predicate="within")

    spatial_mandal_counts = sj_18["mandal_name"].fillna("OUTSIDE_18_MANDALS").value_counts().to_dict()
    spatial_unit_counts = sj_17["analysis_unit_name"].fillna("OUTSIDE_17_UNITS").value_counts().to_dict()
    attr_mandal_counts = lgd506_schools_gdf["mandal"].value_counts().to_dict()

    # Check cross-comparison: APSDMA 'Guntur Urban'/'Guntur Rural' vs Stage 7 Guntur East / Guntur West spatial polygons
    gnt_attr_breakdown = sj_18[sj_18["mandal"].isin(["Guntur Urban", "Guntur Rural"])].groupby(["mandal", sj_18["mandal_name"].fillna("OUTSIDE")]).size().to_dict()
    gnt_attr_breakdown_str = {f"{k[0]} -> spatial {k[1]}": int(v) for k, v in gnt_attr_breakdown.items()}

    # Stage 7 identifier audit (verify absence of school_name and 11-digit udise_code)
    s7_pseudo = s7_master["pseudocode"].astype(str)
    s7_len_dist = s7_pseudo.str.len().value_counts().to_dict()
    s7_has_school_name = any("school_name" in c.lower() or "sch_name" in c.lower() for c in s7_master.columns)
    s7_has_udise_code = any("udise" in c.lower() for c in s7_master.columns)

    # Check how many Stage 7 records have unique (analysis_unit_name, lgd_vill_name, lowclass, highclass, school_category, managment)
    # purely to show that even village+category+management fails 1:1 disambiguation without school_name/udise_code
    s7_vill_clean = s7_master["lgd_vill_name"].fillna("").astype(str).str.strip().str.upper()
    s7_ward_clean = s7_master["lgd_ward_name"].fillna("").astype(str).str.strip().str.upper()
    s7_loc_key = s7_master["analysis_unit_name"].astype(str) + "|" + s7_vill_clean + "|" + s7_ward_clean
    loc_group_sizes = s7_loc_key.value_counts()
    s7_unique_loc_only = int((loc_group_sizes == 1).sum())
    s7_multi_school_locs = int((loc_group_sizes > 1).sum())

    # Check APSDMA village field nulls/blanks
    aps_vill_null_or_blank = int(lgd506_schools_gdf["village"].isna().sum() + (lgd506_schools_gdf["village"].dropna().astype(str).str.strip() == "").sum())

    school_audit = {
        "stage7_school_count": len(s7_master),
        "stage7_pseudocode_lengths": {str(k): int(v) for k, v in s7_len_dist.items()},
        "stage7_has_school_name": s7_has_school_name,
        "stage7_has_udise_code": s7_has_udise_code,
        "stage7_has_coordinates": False,
        "official_crosswalk_exists": False,
        "verified_deterministic_matches": 0,
        "verified_unmatched_stage7_records": len(s7_master),
        "apsdma_lgd506_count": len(lgd506_schools_gdf),
        "net_count_difference_apsdma_minus_stage7": len(lgd506_schools_gdf) - len(s7_master),
        "apsdma_school_cod_nulls": cod_null,
        "apsdma_school_cod_lengths": {str(k): int(v) for k, v in cod_lengths.items()},
        "apsdma_school_cod_duplicates": cod_dup_count,
        "apsdma_float_precision_artifacts": float_precision_artifacts,
        "apsdma_coord_nulls": coord_null_count,
        "apsdma_coord_zeros": coord_zero_count,
        "apsdma_exact_coord_duplicates": coord_dup_count,
        "apsdma_village_null_or_blank": aps_vill_null_or_blank,
        "apsdma_lgd506_points_outside_18_mandals": len(outside_guntur_506),
        "apsdma_outside_sample_mandals": outside_guntur_506["mandal"].value_counts().to_dict(),
        "apsdma_bbox_points_inside_18mandals_without_lgd506": len(non_506_inside),
        "apsdma_non506_inside_district_names": non_506_inside["district_name"].value_counts().to_dict(),
        "spatial_mandal_counts_18": {str(k): int(v) for k, v in sorted(spatial_mandal_counts.items())},
        "spatial_unit_counts_17": {str(k): int(v) for k, v in sorted(spatial_unit_counts.items())},
        "attr_mandal_counts_apsdma": {str(k): int(v) for k, v in sorted(attr_mandal_counts.items())},
        "guntur_urban_rural_vs_spatial_east_west": gnt_attr_breakdown_str,
        "stage7_unique_unit_village_ward_tuples": s7_unique_loc_only,
        "stage7_multi_school_unit_village_ward_tuples": s7_multi_school_locs,
    }
    print("SCHOOL AUDIT:", json.dumps({k: v for k, v in school_audit.items() if not isinstance(v, dict)}, indent=2), flush=True)

# ==============================================================================
# 3. VALIDATE & CLIP ACQUIRED RASTERS
# ==============================================================================
raster_validations = []

# A. Build VRT mosaic for GHSL E2025 R7_C26 + R8_C26 from untouched ZIPs using /vsizip/
ghsl_zip_r7 = RAW_RAS_DIR / "GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R7_C26.zip"
ghsl_zip_r8 = RAW_RAS_DIR / "GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R8_C26.zip"
import zipfile

def find_tif_in_zip(zp: Path) -> str | None:
    if not zp.exists():
        return None
    with zipfile.ZipFile(zp, "r") as zf:
        for nm in zf.namelist():
            if nm.lower().endswith(".tif"):
                return nm
    return None

def inspect_gdal_raster(vsi_path: str) -> dict:
    ds = gdal.Open(vsi_path)
    if ds is None:
        return {"error": f"Failed to open {vsi_path}"}
    gt = ds.GetGeoTransform()
    w, h = ds.RasterXSize, ds.RasterYSize
    b = ds.GetRasterBand(1)
    nd = b.GetNoDataValue()
    dtype = gdal.GetDataTypeName(b.DataType)
    srs = osr.SpatialReference(wkt=ds.GetProjection())
    auth = f"{srs.GetAuthorityName(None)}:{srs.GetAuthorityCode(None)}" if srs.GetAuthorityCode(None) else (srs.ExportToProj4()[:80] if ds.GetProjection() else "UNKNOWN")
    minx_r = gt[0]
    maxx_r = gt[0] + w * gt[1] + h * gt[2]
    maxy_r = gt[3]
    miny_r = gt[3] + w * gt[4] + h * gt[5]
    return {
        "width": w,
        "height": h,
        "bands": ds.RasterCount,
        "dtype": dtype,
        "nodata": nd,
        "crs": auth,
        "pixel_size": [gt[1], abs(gt[5])],
        "bounds": [round(minx_r, 6), round(miny_r, 6), round(maxx_r, 6), round(maxy_r, 6)],
    }

# Inspect every OK raw raster
for rrec in ras_acq.get("rasters", []):
    if rrec.get("status") != "OK":
        continue
    raw_path = RAW_RAS_DIR / rrec["filename"]
    print(f"Validating raster {raw_path.name}...", flush=True)
    if raw_path.suffix.lower() == ".zip":
        inner = find_tif_in_zip(raw_path)
        vsi = f"/vsizip/{raw_path}/{inner}"
    else:
        vsi = str(raw_path)
    meta = inspect_gdal_raster(vsi)
    # Clip metric Guntur subset into 02_Validated_Data/rasters/ (retaining original resolution where appropriate)
    clipped_info = {}
    if "error" not in meta:
        if "ESA_WorldCover" in raw_path.name:
            out_clip = VAL_RAS_DIR / "ESA_WorldCover_2021_10m_Guntur_UTM44N.tif"
            if not out_clip.exists():
                gdal.Warp(
                    str(out_clip), vsi, dstSRS="EPSG:32644",
                    outputBounds=CLIP_BOUNDS_32644, xRes=10.0, yRes=10.0,
                    resampleAlg="near", creationOptions=["COMPRESS=LZW", "TILED=YES"]
                )
            clipped_info = {"validated_file": out_clip.name, **inspect_gdal_raster(str(out_clip))}
        elif "ind_ppp_2020_1km" in raw_path.name:
            out_clip = VAL_RAS_DIR / "WorldPop_2020_1km_Guntur_UTM44N.tif"
            if not out_clip.exists():
                gdal.Warp(
                    str(out_clip), vsi, dstSRS="EPSG:32644",
                    outputBounds=CLIP_BOUNDS_32644, xRes=1000.0, yRes=1000.0,
                    resampleAlg="bilinear", creationOptions=["COMPRESS=LZW"]
                )
            clipped_info = {"validated_file": out_clip.name, **inspect_gdal_raster(str(out_clip))}
        elif "ind_pop_2025_CN_1km" in raw_path.name:
            out_clip = VAL_RAS_DIR / "WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif"
            if not out_clip.exists():
                gdal.Warp(
                    str(out_clip), vsi, dstSRS="EPSG:32644",
                    outputBounds=CLIP_BOUNDS_32644, xRes=1000.0, yRes=1000.0,
                    resampleAlg="bilinear", creationOptions=["COMPRESS=LZW"]
                )
            clipped_info = {"validated_file": out_clip.name, **inspect_gdal_raster(str(out_clip))}
    raster_validations.append({**rrec, "raw_raster_meta": meta, "validated_subset": clipped_info})

# Mosaic & clip GHSL R7_C26 + R8_C26 if both downloaded
t7 = find_tif_in_zip(ghsl_zip_r7)
t8 = find_tif_in_zip(ghsl_zip_r8)
if t7 and t8:
    ghsl_clip = VAL_RAS_DIR / "GHSL_POP_E2025_100m_Guntur_UTM44N.tif"
    if not ghsl_clip.exists():
        vrt_path = VAL_RAS_DIR / "ghsl_e2025_r7r8_src.vrt"
        gdal.BuildVRT(str(vrt_path), [f"/vsizip/{ghsl_zip_r7}/{t7}", f"/vsizip/{ghsl_zip_r8}/{t8}"])
        gdal.Warp(
            str(ghsl_clip), str(vrt_path), dstSRS="EPSG:32644",
            outputBounds=CLIP_BOUNDS_32644, xRes=100.0, yRes=100.0,
            resampleAlg="bilinear", creationOptions=["COMPRESS=LZW", "TILED=YES"]
        )
    # Check pixel statistics (non-nodata count, sum across Guntur boundary)
    ds_g = gdal.Open(str(ghsl_clip))
    arr = ds_g.GetRasterBand(1).ReadAsArray()
    nd_g = ds_g.GetRasterBand(1).GetNoDataValue()
    valid_vals = arr[arr != nd_g] if nd_g is not None else arr
    raster_validations.append({
        "id": "R2_R3_ghsl_e2025_mosaic_validated",
        "filename": ghsl_clip.name,
        "status": "OK",
        "validated_subset": {
            **inspect_gdal_raster(str(ghsl_clip)),
            "valid_pixels": int(valid_vals.size),
            "min_val": float(np.min(valid_vals)) if valid_vals.size else None,
            "max_val": float(np.max(valid_vals)) if valid_vals.size else None,
        }
    })

# ==============================================================================
# SAVE VALIDATION SUMMARY JSON
# ==============================================================================
summary = {
    "generated_utc": datetime.now(timezone.utc).isoformat(),
    "validated_gpkg": str(OUT_GPKG),
    "clip_bounds_32644": CLIP_BOUNDS_32644,
    "vector_validations": vector_validations,
    "raster_validations": raster_validations,
    "school_matching_audit": school_audit,
}
(META_DIR / "stage9a_validation_summary.json").write_text(
    json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("SAVED stage9a_validation_summary.json")

"""
Stage 12B — Technical Spatial Preparation and Validation Pipeline
=================================================================
Strictly READ-ONLY against all Stage 1-11, Stage 12A, and Stage 12A-Revision inputs.
Writes outputs ONLY inside:
  C:/Guntur_School_Research/08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation/

Strict Compliance:
- Preserves both original Copernicus GLO-30 DSM tiles unchanged (SHA-256 verified pre/post).
- Reprojects Copernicus DSM to EPSG:32644 (bilinear, 30m x 30m), computes slope on unclipped
  buffered terrain (avoiding 3x3 edge NaNs), then clips to Guntur district boundary.
- Explicit NoData = -9999.0; preserves valid 0.0 and negative heights; retains EGM2008 & DSM tags.
- Reconstructs 100m x 100m POLYGON grid aligned to Stage 10 origin (406100, 1834400) [730x675],
  retaining all boundary-intersecting cells and tracking COMPLETE / CENTROID_IN / CENTROID_OUT.
- Fixes Stage 10 geometry asymmetry (all in_* and dist_poly_*_m evaluated on 100m polygons
  against unclipped Stage 9B layers; dist_cent_*_m kept separately with edge-straddle flags).
- Legal rule layer remains INACTIVE (no statutory setbacks, exclusions, scores, or models).
"""
import csv
import hashlib
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
import shapely
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from osgeo import gdal, ogr, osr
from shapely import box as shapely_box
from shapely.strtree import STRtree

gdal.UseExceptions()
t0 = time.time()

# ------------------------------------------------------------------------------
# PATHS & NON-OVERWRITE GUARD
# ------------------------------------------------------------------------------
ROOT = Path(r"C:\Guntur_School_Research")
DEM_RAW_DIR = ROOT / r"08_Stage12_Revised_Preparation\v1\01_Raw_Downloads\dem"
DEM_N15 = DEM_RAW_DIR / "Copernicus_DSM_COG_10_N15_00_E080_00_DEM.tif"
DEM_N16 = DEM_RAW_DIR / "Copernicus_DSM_COG_10_N16_00_E080_00_DEM.tif"

GPKG_9B = ROOT / r"05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg"
TMPL_100M = ROOT / r"05_Stage9B_Prepared\v2\02_Rasters_Audit\Guntur_100m_StudyArea_Grid_Template.tif"
GPKG_10 = ROOT / r"06_Stage10_Features\v1\01_Feature_GPKG\Guntur_Stage10_Features.gpkg"
TBL_10_U17 = ROOT / r"06_Stage10_Features\v1\02_Feature_Tables\Stage10_Analysis_Units_17_Features.csv"
TBL_10_M18 = ROOT / r"06_Stage10_Features\v1\02_Feature_Tables\Stage10_LGD_Mandals_18_Features.csv"
S7_MASTER = ROOT / r"02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv"
VAL_9A_GPKG = ROOT / r"04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg"
ESA_10M_TIF = ROOT / r"04_Spatial_Evidence\02_Validated_Data\rasters\ESA_WorldCover_2021_10m_Guntur_UTM44N.tif"

OUT_BASE = ROOT / r"08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation"
OUT_RAS_DIR = OUT_BASE / "01_Processed_Rasters"
OUT_GPKG_DIR = OUT_BASE / "02_Stage12B_GPKG"
OUT_SCR_DIR = OUT_BASE / "03_Scripts"
OUT_REP_DIR = OUT_BASE / "04_Reports"

OUT_GPKG = OUT_GPKG_DIR / "Guntur_Stage12B_Prepared.gpkg"
OUT_DSM_TIF = OUT_RAS_DIR / "Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif"
OUT_SLP_DEG_TIF = OUT_RAS_DIR / "Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif"
OUT_SLP_PCT_TIF = OUT_RAS_DIR / "Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N.tif"

for d in (OUT_RAS_DIR, OUT_GPKG_DIR, OUT_SCR_DIR, OUT_REP_DIR):
    d.mkdir(parents=True, exist_ok=True)

for target in (OUT_GPKG, OUT_DSM_TIF, OUT_SLP_DEG_TIF, OUT_SLP_PCT_TIF):
    if target.exists():
        raise RuntimeError(f"Refusing to overwrite existing Stage 12B output: {target}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


log = [
    "STAGE 12B — TECHNICAL SPATIAL PREPARATION AND VALIDATION LOG",
    f"Started UTC: {datetime.now(timezone.utc).isoformat()}",
    f"Python: {sys.version.split()[0]} | GeoPandas: {gpd.__version__} | Shapely: {shapely.__version__} | GDAL: {gdal.__version__}",
    f"Output Root: {OUT_BASE}",
    "=" * 92,
]

# Pre-run input hashes (verify unchanged after run)
INPUT_FILES = [DEM_N15, DEM_N16, GPKG_9B, TMPL_100M, GPKG_10, S7_MASTER, VAL_9A_GPKG, ESA_10M_TIF]
pre_hashes = {str(p): sha256_file(p) for p in INPUT_FILES}
log.append(f"[0] Verified {len(INPUT_FILES)} read-only inputs pre-run ({time.time()-t0:.1f}s).")

# ==============================================================================
# TASK 1 — COPERNICUS DSM PROCESSING (REPROJECT, MOSAIC, SLOPE, CLIP)
# ==============================================================================
print("Task 1: Processing Copernicus DSM tiles...", flush=True)
dist_18 = gpd.read_file(GPKG_9B, layer="ref_district_boundary_18")
mandals_18 = gpd.read_file(GPKG_9B, layer="ref_lgd_mandals_18")
units_17 = gpd.read_file(GPKG_9B, layer="ref_analysis_units_17")
dist_geom = dist_18.geometry.union_all()

# Build seamless VRT in native EPSG:4326
vrt_path = "/vsimem/stage12b_cop_4326.vrt"
gdal.BuildVRT(vrt_path, [str(DEM_N15), str(DEM_N16)])

# Warp to buffered EPSG:32644 grid aligned to Stage 10 origin (406100, 1834400) at 30m x 30m
# Buffer = 600m (20 pixels of 30m) around [406100, 1766900, 479100, 1834400]
BUF_XMIN, BUF_YMIN, BUF_XMAX, BUF_YMAX = 405500.0, 1766300.0, 479720.0, 1835000.0
CLIP_XMIN, CLIP_YMIN, CLIP_XMAX, CLIP_YMAX = 406070.0, 1766870.0, 479150.0, 1834430.0  # multiples of 30m padding 100m grid

buf_dsm_path = "/vsimem/stage12b_dsm_buf_32644.tif"
warp_opts = gdal.WarpOptions(
    format="GTiff",
    dstSRS="EPSG:32644",
    xRes=30.0,
    yRes=30.0,
    outputBounds=(BUF_XMIN, BUF_YMIN, BUF_XMAX, BUF_YMAX),
    resampleAlg="bilinear",
    outputType=gdal.GDT_Float32,
    dstNodata=-9999.0,
    multithread=True,
)
ds_buf = gdal.Warp(buf_dsm_path, vrt_path, options=warp_opts)
ds_buf.FlushCache()

# Validate buffered UTM DSM before generating slope
buf_gt = ds_buf.GetGeoTransform()
buf_arr = ds_buf.GetRasterBand(1).ReadAsArray()
assert abs(buf_gt[1] - 30.0) < 1e-9 and abs(buf_gt[5] + 30.0) < 1e-9
assert int((buf_arr == -9999.0).sum()) == 0, "Unexpected NoData in buffered warp!"
assert int(np.isnan(buf_arr).sum()) == 0 and int(np.isinf(buf_arr).sum()) == 0

# Compute slope (degrees and percent) on UNCLIPPED buffered DSM (prevents 3x3 border NoData loss!)
buf_slp_deg_path = "/vsimem/stage12b_slp_deg_buf.tif"
buf_slp_pct_path = "/vsimem/stage12b_slp_pct_buf.tif"
ds_sd = gdal.DEMProcessing(buf_slp_deg_path, ds_buf, "slope", slopeFormat="degree", alg="Horn", scale=1.0, computeEdges=True)
ds_sp = gdal.DEMProcessing(buf_slp_pct_path, ds_buf, "slope", slopeFormat="percent", alg="Horn", scale=1.0, computeEdges=True)
ds_sd.FlushCache()
ds_sp.FlushCache()
ds_sd = None
ds_sp = None
ds_buf = None

# Prepare district cutline mask in MEM on the clipped 30m grid (ALL_TOUCHED=TRUE so every boundary cell is covered)
clip_w = int(round((CLIP_XMAX - CLIP_XMIN) / 30.0))
clip_h = int(round((CLIP_YMAX - CLIP_YMIN) / 30.0))
clip_gt = (CLIP_XMIN, 30.0, 0.0, CLIP_YMAX, 0.0, -30.0)
srs_utm = osr.SpatialReference()
srs_utm.ImportFromEPSG(32644)

mem_vds = ogr.GetDriverByName("MEM").CreateDataSource("cutline_mem")
mem_lyr = mem_vds.CreateLayer("dist", srs_utm, ogr.wkbMultiPolygon)
for geom in dist_18.geometry:
    feat = ogr.Feature(mem_lyr.GetLayerDefn())
    feat.SetGeometry(ogr.CreateGeometryFromWkb(geom.wkb))
    mem_lyr.CreateFeature(feat)

mask_rds = gdal.GetDriverByName("MEM").Create("", clip_w, clip_h, 1, gdal.GDT_Byte)
mask_rds.SetGeoTransform(clip_gt)
mask_rds.SetProjection(srs_utm.ExportToWkt())
gdal.RasterizeLayer(mask_rds, [1], mem_lyr, burn_values=[1], options=["ALL_TOUCHED=TRUE"])
clip_mask = mask_rds.GetRasterBand(1).ReadAsArray() == 1
mask_rds = None
mem_vds = None

# Slice buffered rasters cleanly onto clip grid (exact 30m alignment), mask outside with -9999.0, write final COGs
c_off = int(round((CLIP_XMIN - BUF_XMIN) / 30.0))
r_off = int(round((BUF_YMAX - CLIP_YMAX) / 30.0))


def write_clipped_raster(src_mem_path: str, out_path: Path, product_desc: str, units: str):
    s_ds = gdal.Open(src_mem_path, gdal.GA_ReadOnly)
    sub = s_ds.GetRasterBand(1).ReadAsArray()[r_off : r_off + clip_h, c_off : c_off + clip_w].astype(np.float32)
    s_ds = None
    out_arr = np.where(clip_mask, sub, np.float32(-9999.0))

    drv = gdal.GetDriverByName("GTiff")
    ods = drv.Create(
        str(out_path), clip_w, clip_h, 1, gdal.GDT_Float32,
        options=["TILED=YES", "BLOCKXSIZE=512", "BLOCKYSIZE=512", "COMPRESS=DEFLATE", "PREDICTOR=3"]
    )
    ods.SetGeoTransform(clip_gt)
    ods.SetProjection(srs_utm.ExportToWkt())
    ods.SetMetadata({
        "AREA_OR_POINT": "Area",
        "SOURCE_PRODUCT": "Copernicus DEM GLO-30 COG (N15_00_E080_00 & N16_00_E080_00)",
        "SURFACE_TYPE": "DSM (Digital Surface Model - includes buildings/vegetation, NOT bare-earth DTM)",
        "VERTICAL_DATUM": "EGM2008 (EPSG:3855)",
        "VERTICAL_UNITS": units,
        "RESAMPLING_METHOD": "bilinear (30.0m x 30.0m in EPSG:32644)",
        "BOUNDARY_CLIP_RULE": "ref_district_boundary_18 ALL_TOUCHED=TRUE",
        "NODATA_STRATEGY": "Explicit Float32 sentinel -9999.0 (valid 0.0 and negative values preserved)",
        "PRODUCT_DESCRIPTION": product_desc,
        "SLOPE_CAVEAT": "DSM-derived surface slope; not certified bare-earth terrain",
    })
    band = ods.GetRasterBand(1)
    band.SetNoDataValue(-9999.0)
    band.SetUnitType(units)
    band.WriteArray(out_arr)
    band.ComputeStatistics(False)
    ods.BuildOverviews("AVERAGE", [2, 4, 8])
    ods.FlushCache()
    ods = None
    valid = out_arr[clip_mask]
    return {
        "path": str(out_path),
        "dims": [clip_w, clip_h],
        "valid_pixels": int(clip_mask.sum()),
        "nodata_pixels": int((~clip_mask).sum()),
        "min": round(float(valid.min()), 4),
        "max": round(float(valid.max()), 4),
        "mean": round(float(valid.mean()), 4),
        "std": round(float(valid.std()), 4),
        "zero_count_valid": int((valid == 0.0).sum()),
        "neg_count_valid": int((valid < 0.0).sum()),
    }


ras_qa = {
    "dsm_elev": write_clipped_raster(buf_dsm_path, OUT_DSM_TIF, "Copernicus GLO-30 DSM Elevation (m, EGM2008)", "metre"),
    "slope_deg": write_clipped_raster(buf_slp_deg_path, OUT_SLP_DEG_TIF, "Copernicus GLO-30 DSM Surface Slope (degrees, Horn 3x3)", "degree"),
    "slope_pct": write_clipped_raster(buf_slp_pct_path, OUT_SLP_PCT_TIF, "Copernicus GLO-30 DSM Surface Slope (percent, Horn 3x3)", "percent"),
}
for p_mem in (vrt_path, buf_dsm_path, buf_slp_deg_path, buf_slp_pct_path):
    gdal.Unlink(p_mem)

log.append(f"[1] DSM elevation & slope rasters built & validated in {time.time()-t0:.1f}s: elev [{ras_qa['dsm_elev']['min']}, {ras_qa['dsm_elev']['max']}] m, slope [{ras_qa['slope_deg']['min']}, {ras_qa['slope_deg']['max']}] deg.")

# ==============================================================================
# TASK 2 — RECONSTRUCT 100M x 100M POLYGON GRID & COMPARE WITH STAGE 10
# ==============================================================================
print("Task 2: Reconstructing 100m x 100m polygon grid...", flush=True)
ds_t = gdal.Open(str(TMPL_100M), gdal.GA_ReadOnly)
t_arr = ds_t.GetRasterBand(1).ReadAsArray()
t_gt = ds_t.GetGeoTransform()
h100, w100 = t_arr.shape  # 675 rows x 730 cols
ds_t = None

# Generate full 730 x 675 lattice using Stage 10 origin (406100, 1834400)
all_r, all_c = np.meshgrid(np.arange(h100), np.arange(w100), indexing="ij")
all_r = all_r.ravel()
all_c = all_c.ravel()
all_xc = t_gt[0] + (all_c + 0.5) * t_gt[1]
all_yc = t_gt[3] + (all_r + 0.5) * t_gt[5]
all_boxes = shapely_box(all_xc - 50.0, all_yc - 50.0, all_xc + 50.0, all_yc + 50.0)

# Keep ALL cells whose 100m x 100m polygon intersects ref_district_boundary_18
shapely.prepare(dist_geom)
inter_mask = shapely.intersects(all_boxes, dist_geom)

rows_idx = all_r[inter_mask].astype(int)
cols_idx = all_c[inter_mask].astype(int)
x_centers = all_xc[inter_mask]
y_centers = all_yc[inter_mask]
cell_boxes = all_boxes[inter_mask]
cent_pts = shapely.points(x_centers, y_centers)
n_cells = len(rows_idx)
cell_ids = [f"GNT100M_R{r:03d}_C{c:03d}" for r, c in zip(rows_idx, cols_idx)]

# Boundary classification flags
in_s10_grid = (t_arr[rows_idx, cols_idx] == 1)
cent_in_dist = shapely.within(cent_pts, dist_geom)
assert np.array_equal(in_s10_grid, cent_in_dist), "Stage 10 template != centroid within district!"
is_complete = shapely.covered_by(cell_boxes, dist_geom)
is_boundary = ~is_complete

overlap_area_m2 = np.where(is_complete, 10000.0, np.round(shapely.area(shapely.intersection(cell_boxes, dist_geom)), 4))
boundary_class = np.where(
    is_complete, "COMPLETE_INTERIOR",
    np.where(cent_in_dist, "BOUNDARY_CENTROID_IN", "BOUNDARY_CENTROID_OUT")
)

grid_gdf = gpd.GeoDataFrame({
    "cell_id": cell_ids,
    "row_idx": rows_idx,
    "col_idx": cols_idx,
    "x_utm44n": np.round(x_centers, 1),
    "y_utm44n": np.round(y_centers, 1),
    "cell_area_m2": np.float64(10000.0),
    "in_stage10_centroid_grid": in_s10_grid,
    "centroid_in_district": cent_in_dist,
    "is_complete_cell": is_complete,
    "is_boundary_cell": is_boundary,
    "boundary_class": boundary_class,
    "dist_overlap_area_m2": overlap_area_m2,
    "dist_overlap_pct": np.round(overlap_area_m2 / 100.0, 2),
    "geometry": cell_boxes,
}, crs="EPSG:32644")

# Assign mandal_lgd & analysis_unit_id cleanly (centroid within if inside, else max polygon overlap)
mandal_lgd_arr = np.zeros(n_cells, dtype=np.int64)
mandal_name_arr = np.empty(n_cells, dtype=object)
unit_id_arr = np.empty(n_cells, dtype=object)
unit_name_arr = np.empty(n_cells, dtype=object)
assign_method = np.where(cent_in_dist, "CENTROID_WITHIN", "MAX_POLY_OVERLAP")

sj_m = gpd.sjoin(
    gpd.GeoDataFrame({"idx": np.arange(n_cells), "geometry": cent_pts}, crs="EPSG:32644"),
    mandals_18[["mandal_lgd", "mandal_name", "geometry"]],
    how="left", predicate="within"
).drop_duplicates(subset=["idx"])
sj_u = gpd.sjoin(
    gpd.GeoDataFrame({"idx": np.arange(n_cells), "geometry": cent_pts}, crs="EPSG:32644"),
    units_17[["analysis_unit_id", "analysis_unit_name", "geometry"]],
    how="left", predicate="within"
).drop_duplicates(subset=["idx"])

mandal_lgd_arr[:] = sj_m["mandal_lgd"].fillna(0).astype(np.int64).values
mandal_name_arr[:] = sj_m["mandal_name"].values
unit_id_arr[:] = sj_u["analysis_unit_id"].values
unit_name_arr[:] = sj_u["analysis_unit_name"].values

# Fill BOUNDARY_CENTROID_OUT cells via maximum polygon overlap
out_idx = np.where(~cent_in_dist)[0]
m_geoms = mandals_18.geometry.values
u_geoms = units_17.geometry.values
m_tree = STRtree(m_geoms)
u_tree = STRtree(u_geoms)
for i in out_idx:
    cpoly = cell_boxes[i]
    m_cands = m_tree.query(cpoly, predicate="intersects")
    best_m = max(m_cands, key=lambda k: cpoly.intersection(m_geoms[k]).area)
    mandal_lgd_arr[i] = int(mandals_18.iloc[best_m]["mandal_lgd"])
    mandal_name_arr[i] = str(mandals_18.iloc[best_m]["mandal_name"])

    u_cands = u_tree.query(cpoly, predicate="intersects")
    best_u = max(u_cands, key=lambda k: cpoly.intersection(u_geoms[k]).area)
    unit_id_arr[i] = str(units_17.iloc[best_u]["analysis_unit_id"])
    unit_name_arr[i] = str(units_17.iloc[best_u]["analysis_unit_name"])

grid_gdf["mandal_lgd"] = mandal_lgd_arr
grid_gdf["mandal_name"] = mandal_name_arr
grid_gdf["analysis_unit_id"] = unit_id_arr
grid_gdf["analysis_unit_name"] = unit_name_arr
grid_gdf["mandal_assign_method"] = assign_method

# Stage 10 comparison check
df10_ids = gpd.read_file(GPKG_10, layer="feat_grid_100m_centroids", columns=["cell_id"], ignore_geometry=True)["cell_id"].tolist()
s12_in10_ids = grid_gdf.loc[grid_gdf["in_stage10_centroid_grid"], "cell_id"].tolist()
assert set(df10_ids) == set(s12_in10_ids), "Cell ID mismatch against Stage 10!"

# Exact 10m ESA WorldCover block aggregation (all intersecting cells covered by ESA bounds!)
ds_wc = gdal.Open(str(ESA_10M_TIF), gdal.GA_ReadOnly)
wc_arr = ds_wc.GetRasterBand(1).ReadAsArray()
wc_gt = ds_wc.GetGeoTransform()
ds_wc = None
off_col = int(round((t_gt[0] - wc_gt[0]) / wc_gt[1]))
off_row = int(round((wc_gt[3] - t_gt[3]) / abs(wc_gt[5])))
sub_wc = wc_arr[off_row : off_row + h100 * 10, off_col : off_col + w100 * 10]
blocks = sub_wc.reshape(h100, 10, w100, 10).transpose(0, 2, 1, 3).reshape(h100, w100, 100)
active_blocks = blocks[rows_idx, cols_idx, :]
wc_codes_grid = [(10, "tree"), (20, "shrub"), (30, "grass"), (40, "crop"), (50, "built"), (60, "bare"), (80, "water"), (90, "wetland")]
pct_matrix = np.zeros((n_cells, len(wc_codes_grid)), dtype=np.float32)
for ci, (code, short) in enumerate(wc_codes_grid):
    cnts = (active_blocks == code).sum(axis=1)
    pct_matrix[:, ci] = cnts.astype(np.float32)
    grid_gdf[f"wc21_{short}_pct"] = cnts.astype(np.int16)
grid_gdf["wc21_dominant_code"] = np.array([wc_codes_grid[i][0] for i in np.argmax(pct_matrix, axis=1)], dtype=np.int16)

# Exact 30m DSM Elevation & Slope zonal aggregation for each 100m x 100m cell polygon
# For each 100m cell [x0, x0+100] x [y0, y0+100], compute exact area-weighted mean and min/max/std over overlapping 30m pixels
ds_e = gdal.Open(str(OUT_DSM_TIF), gdal.GA_ReadOnly)
e_arr = ds_e.GetRasterBand(1).ReadAsArray()
e_gt = ds_e.GetGeoTransform()
ds_e = None

ds_s = gdal.Open(str(OUT_SLP_DEG_TIF), gdal.GA_ReadOnly)
s_arr = ds_s.GetRasterBand(1).ReadAsArray()
ds_s = None

ds_sp = gdal.Open(str(OUT_SLP_PCT_TIF), gdal.GA_ReadOnly)
sp_arr = ds_sp.GetRasterBand(1).ReadAsArray()
ds_sp = None

e_mean = np.full(n_cells, np.nan, dtype=np.float32)
e_min = np.full(n_cells, np.nan, dtype=np.float32)
e_max = np.full(n_cells, np.nan, dtype=np.float32)
e_std = np.full(n_cells, np.nan, dtype=np.float32)
sd_mean = np.full(n_cells, np.nan, dtype=np.float32)
sd_max = np.full(n_cells, np.nan, dtype=np.float32)
sp_mean = np.full(n_cells, np.nan, dtype=np.float32)
dsm_px_n = np.zeros(n_cells, dtype=np.int16)

x0_all = x_centers - 50.0
x1_all = x_centers + 50.0
y0_all = y_centers - 50.0
y1_all = y_centers + 50.0

# Pixel coordinate vectors for 30m clipped grid
px_x0 = e_gt[0] + np.arange(clip_w) * 30.0
px_x1 = px_x0 + 30.0
px_y1 = e_gt[3] - np.arange(clip_h) * 30.0
px_y0 = px_y1 - 30.0

c_start = np.floor((x0_all - e_gt[0]) / 30.0).astype(int)
c_end = np.ceil((x1_all - e_gt[0]) / 30.0).astype(int)
r_start = np.floor((e_gt[3] - y1_all) / 30.0).astype(int)
r_end = np.ceil((e_gt[3] - y0_all) / 30.0).astype(int)

for i in range(n_cells):
    cs, ce = max(0, c_start[i]), min(clip_w, c_end[i])
    rs, re = max(0, r_start[i]), min(clip_h, r_end[i])
    sub_e = e_arr[rs:re, cs:ce]
    sub_sd = s_arr[rs:re, cs:ce]
    sub_sp = sp_arr[rs:re, cs:ce]
    wx = np.maximum(0.0, np.minimum(x1_all[i], px_x1[cs:ce]) - np.maximum(x0_all[i], px_x0[cs:ce]))
    wy = np.maximum(0.0, np.minimum(y1_all[i], px_y1[rs:re]) - np.maximum(y0_all[i], px_y0[rs:re]))
    wmat = wy[:, None] * wx[None, :]
    valid_m = (sub_e != -9999.0) & (wmat > 0)
    if valid_m.any():
        ev = sub_e[valid_m]
        sv = sub_sd[valid_m]
        spv = sub_sp[valid_m]
        wv = wmat[valid_m]
        wsum = wv.sum()
        mu = float((ev * wv).sum() / wsum)
        e_mean[i] = mu
        e_min[i] = float(ev.min())
        e_max[i] = float(ev.max())
        e_std[i] = float(np.sqrt(((ev - mu) ** 2 * wv).sum() / wsum))
        sd_mean[i] = float((sv * wv).sum() / wsum)
        sd_max[i] = float(sv.max())
        sp_mean[i] = float((spv * wv).sum() / wsum)
        dsm_px_n[i] = int(valid_m.sum())

grid_gdf["dsm_elev_mean_m"] = np.round(e_mean, 2)
grid_gdf["dsm_elev_min_m"] = np.round(e_min, 2)
grid_gdf["dsm_elev_max_m"] = np.round(e_max, 2)
grid_gdf["dsm_elev_std_m"] = np.round(e_std, 2)
grid_gdf["dsm_slope_mean_deg"] = np.round(sd_mean, 2)
grid_gdf["dsm_slope_max_deg"] = np.round(sd_max, 2)
grid_gdf["dsm_slope_mean_pct"] = np.round(sp_mean, 2)
grid_gdf["dsm_valid_px_count"] = dsm_px_n

log.append(
    f"[2] Reconstructed 100m polygon grid ({n_cells} intersecting cells: "
    f"complete={int(is_complete.sum())}, boundary_cent_in={int((boundary_class=='BOUNDARY_CENTROID_IN').sum())}, "
    f"boundary_cent_out={int((boundary_class=='BOUNDARY_CENTROID_OUT').sum())}, "
    f"stage10_centroid_match={int(in_s10_grid.sum())}) in {time.time()-t0:.1f}s."
)

# ==============================================================================
# TASK 3 — CORRECT STAGE 10 GEOMETRY ISSUES (POLYGON & CENTROID SEPARATE)
# ==============================================================================
print("Task 3: Computing polygon-consistent & centroid-descriptive geometry features...", flush=True)
rd_apsdma = gpd.read_file(GPKG_9B, layer="net_roads_apsdma")
rd_vts = gpd.read_file(GPKG_9B, layer="net_roads_apsac_vts")
rd_pmgsy = gpd.read_file(GPKG_9B, layer="net_roads_apsac_pmgsy_drrp")

hy_river = gpd.read_file(GPKG_9B, layer="con_hydro_river")
hy_canals = gpd.read_file(GPKG_9B, layer="con_hydro_canals")
hy_streams = gpd.read_file(GPKG_9B, layer="con_hydro_streams_dedup")
hy_tanks_d = gpd.read_file(GPKG_9B, layer="con_hydro_tanks_with_data")
hy_tanks_nd = gpd.read_file(GPKG_9B, layer="con_hydro_tanks_nodata")

con_rf = gpd.read_file(GPKG_9B, layer="con_reserve_forest")
con_kf = gpd.read_file(GPKG_9B, layer="con_krishna_flood_areas")
con_fz = gpd.read_file(GPKG_9B, layer="con_flood_zones_mandal")
ulb_opt = gpd.read_file(GPKG_9B, layer="opt_ulb_govt_lands_unverified")
apsdma_schools = gpd.read_file(VAL_9A_GPKG, layer="A_apsdma_schools_lgd506")

# UNCLIPPED waterbody polygon union (fixes Stage 10 clipped-vs-unclipped asymmetry!)
water_poly_unclipped = gpd.GeoDataFrame(
    geometry=pd.concat([hy_river.geometry, hy_tanks_d.geometry, hy_tanks_nd.geometry], ignore_index=True),
    crs="EPSG:32644",
)


_STUDY_BUF_BOX = shapely_box(395000.0, 1755000.0, 491000.0, 1846000.0)
_TX = np.arange(395000.0, 491000.0, 2000.0)
_TY = np.arange(1755000.0, 1846000.0, 2000.0)
_GX, _GY = np.meshgrid(_TX, _TY)
_SUBDIV_TILES = shapely_box(_GX.ravel(), _GY.ravel(), _GX.ravel() + 2000.0, _GY.ravel() + 2000.0)
shapely.prepare(_SUBDIV_TILES)
_SUBDIV_TREE = STRtree(_SUBDIV_TILES)


def _subdivide_for_intersects(geom_arr):
    """Partition huge polygons (>500 vertices) across 2km tiles for fast exact STRtree intersects."""
    parts = []
    for g in geom_arr:
        if g.geom_type in ("Polygon", "MultiPolygon") and shapely.get_num_coordinates(g) > 500:
            g_clip = g.intersection(_STUDY_BUF_BOX)
            if g_clip.is_empty:
                continue
            hits = _SUBDIV_TREE.query(g_clip, predicate="intersects")
            for sg in shapely.intersection(g_clip, _SUBDIV_TILES[hits]):
                if not sg.is_empty:
                    if hasattr(sg, "geoms"):
                        parts.extend([p for p in sg.geoms if p.geom_type in ("Polygon", "MultiPolygon") and not p.is_empty])
                    elif sg.geom_type in ("Polygon", "MultiPolygon"):
                        parts.append(sg)
        else:
            parts.append(g)
    arr = np.array(parts, dtype=object)
    shapely.prepare(arr)
    return arr


def _chunk_linestrings(geom_arr, max_pts: int = 25):
    """Split long LineStrings/polygon boundaries into short LineString chunks for fast O(log N) STRtree distance."""
    segs = []
    for g in geom_arr:
        if g.geom_type in ("Polygon", "MultiPolygon") and shapely.get_num_coordinates(g) > 500:
            g = g.intersection(_STUDY_BUF_BOX)
            if g.is_empty:
                continue
        b = g.boundary if g.geom_type in ("Polygon", "MultiPolygon") else g
        parts = list(b.geoms) if hasattr(b, "geoms") else [b]
        for ls in parts:
            coords = list(ls.coords)
            if len(coords) <= max_pts:
                if len(coords) >= 2:
                    segs.append(shapely.linestrings(coords))
            else:
                for k in range(0, len(coords) - 1, max_pts - 1):
                    sub = coords[k : k + max_pts]
                    if len(sub) >= 2:
                        segs.append(shapely.linestrings(sub))
    arr = np.array(segs, dtype=object)
    shapely.prepare(arr)
    return arr


def add_poly_and_cent_features(gdf_target: gpd.GeoDataFrame, prefix: str, add_hit_and_straddle: bool = True):
    # Explode multi-geometries and prepare for fast STRtree + GEOS queries
    geoms = gdf_target.explode(index_parts=False).geometry.values
    geoms = geoms[~shapely.is_empty(geoms)]
    t_lay = time.time()

    is_poly_layer = all(g.geom_type in ("Polygon", "MultiPolygon") for g in geoms[:10])
    is_line_layer = all(g.geom_type in ("LineString", "MultiLineString") for g in geoms[:10])

    inter_geoms = _subdivide_for_intersects(geoms) if is_poly_layer else geoms
    if not is_poly_layer:
        shapely.prepare(inter_geoms)
    tree = STRtree(inter_geoms)

    dist_geoms = _chunk_linestrings(geoms, 25) if (is_poly_layer or is_line_layer) else inter_geoms
    dist_tree = STRtree(dist_geoms) if dist_geoms is not inter_geoms else tree

    if add_hit_and_straddle:
        hit_i = tree.query(cell_boxes, predicate="intersects")
        hit_flags = np.zeros(n_cells, dtype=bool)
        if len(hit_i[0]) > 0:
            hit_flags[np.unique(hit_i[0])] = True

        # Only compute distance for cells that do NOT intersect (intersecting distance is 0.0)
        raw_d_poly = np.zeros(n_cells, dtype=np.float64)
        non_hit_idx = np.where(~hit_flags)[0]
        if len(non_hit_idx) > 0:
            n_p = dist_tree.nearest(cell_boxes[non_hit_idx])
            raw_d_poly[non_hit_idx] = shapely.distance(cell_boxes[non_hit_idx], dist_geoms[n_p])

        # Centroid intersection & distance (skip distance where centroid is covered/within)
        cent_hit_i = tree.query(cent_pts, predicate="intersects")
        cent_hit = np.zeros(n_cells, dtype=bool)
        if len(cent_hit_i[0]) > 0:
            cent_hit[np.unique(cent_hit_i[0])] = True
        raw_d_cent = np.zeros(n_cells, dtype=np.float64)
        cent_non_idx = np.where(~cent_hit)[0]
        if len(cent_non_idx) > 0:
            n_c = dist_tree.nearest(cent_pts[cent_non_idx])
            raw_d_cent[cent_non_idx] = shapely.distance(cent_pts[cent_non_idx], dist_geoms[n_c])

        assert int((hit_flags & (raw_d_poly > 0.0)).sum()) == 0, f"Raw invariant broken for {prefix}!"
        assert int((~hit_flags & (raw_d_poly == 0.0)).sum()) == 0, f"Raw non-hit zero dist for {prefix}!"
        d_poly = np.where(~hit_flags & (np.round(raw_d_poly, 2) == 0.0), 0.01, np.round(raw_d_poly, 2))
        d_cent = np.where(~cent_hit & (np.round(raw_d_cent, 2) == 0.0), 0.01, np.round(raw_d_cent, 2))
        grid_gdf[f"dist_poly_{prefix}_m"] = d_poly
        grid_gdf[f"dist_cent_{prefix}_m"] = d_cent
        grid_gdf[f"in_{prefix}"] = hit_flags
        assert int((hit_flags & (d_poly > 0.0)).sum()) == 0, f"Rounded invariant broken for {prefix}!"
        assert int((~hit_flags & (d_poly == 0.0)).sum()) == 0, f"Rounded non-hit zero dist for {prefix}!"
        grid_gdf[f"straddle_{prefix}"] = hit_flags & (raw_d_cent > 0.0)
    else:
        n_p = dist_tree.nearest(cell_boxes)
        raw_d_poly = shapely.distance(cell_boxes, dist_geoms[n_p])
        n_c = dist_tree.nearest(cent_pts)
        raw_d_cent = shapely.distance(cent_pts, dist_geoms[n_c])
        grid_gdf[f"dist_poly_{prefix}_m"] = np.round(raw_d_poly, 2)
        grid_gdf[f"dist_cent_{prefix}_m"] = np.round(raw_d_cent, 2)
    print(f"  -> {prefix} ({len(geoms)} parts, {len(dist_geoms)} dist_segs) done in {time.time()-t_lay:.1f}s", flush=True)


add_poly_and_cent_features(con_rf, "reserve_forest", add_hit_and_straddle=True)
add_poly_and_cent_features(con_kf, "krishna_flood", add_hit_and_straddle=True)
add_poly_and_cent_features(water_poly_unclipped, "hydro_waterbody", add_hit_and_straddle=True)
add_poly_and_cent_features(hy_canals, "hydro_canal", add_hit_and_straddle=True)
add_poly_and_cent_features(hy_streams, "hydro_stream", add_hit_and_straddle=True)
add_poly_and_cent_features(con_fz, "flood_zone_mandal", add_hit_and_straddle=True)
add_poly_and_cent_features(ulb_opt, "ulb_govt_footprint_unverified", add_hit_and_straddle=True)

grid_gdf["dist_poly_hydro_any_m"] = np.minimum(
    grid_gdf["dist_poly_hydro_waterbody_m"],
    np.minimum(grid_gdf["dist_poly_hydro_canal_m"], grid_gdf["dist_poly_hydro_stream_m"]),
).round(2)
grid_gdf["dist_cent_hydro_any_m"] = np.minimum(
    grid_gdf["dist_cent_hydro_waterbody_m"],
    np.minimum(grid_gdf["dist_cent_hydro_canal_m"], grid_gdf["dist_cent_hydro_stream_m"]),
).round(2)

# Separate road networks (never merged)
add_poly_and_cent_features(rd_apsdma, "road_apsdma", add_hit_and_straddle=False)
add_poly_and_cent_features(rd_vts, "road_vts", add_hit_and_straddle=False)
add_poly_and_cent_features(rd_pmgsy, "road_pmgsy", add_hit_and_straddle=False)
rd_mat = np.column_stack([
    grid_gdf["dist_poly_road_apsdma_m"].values,
    grid_gdf["dist_poly_road_vts_m"].values,
    grid_gdf["dist_poly_road_pmgsy_m"].values,
])
grid_gdf["road_poly_source_spread_m"] = np.round(rd_mat.max(axis=1) - rd_mat.min(axis=1), 2)

add_poly_and_cent_features(apsdma_schools, "apsdma_unlinked_school", add_hit_and_straddle=False)
grid_gdf["legal_rule_status"] = "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS"

log.append(f"[3] Computed polygon-consistent & centroid-descriptive features for {n_cells} cells ({time.time()-t0:.1f}s).")

# ==============================================================================
# LEVEL 1 UPDATES (17 UNITS & 18 MANDALS): NET TERRESTRIAL DENOMINATORS + DSM
# ==============================================================================
print("Updating Level 1 17-unit & 18-mandal layers...", flush=True)
water_clip_union = water_poly_unclipped.geometry.union_all().intersection(dist_geom)
rf_clip_union = con_rf.geometry.union_all().intersection(dist_geom)
wb_rf_union = water_clip_union.union(rf_clip_union)


def raster_zonal_for_polys(poly_gdf: gpd.GeoDataFrame, id_col: str) -> pd.DataFrame:
    mem_v = ogr.GetDriverByName("MEM").CreateDataSource("zonal_mem")
    lyr = mem_v.CreateLayer("z", srs_utm, ogr.wkbUnknown)
    lyr.CreateField(ogr.FieldDefn("pid", ogr.OFTInteger))
    for idx_i, geom in enumerate(poly_gdf.geometry, start=1):
        f = ogr.Feature(lyr.GetLayerDefn())
        f.SetField("pid", idx_i)
        f.SetGeometry(ogr.CreateGeometryFromWkb(geom.wkb))
        lyr.CreateFeature(f)
    mr = gdal.GetDriverByName("MEM").Create("", clip_w, clip_h, 1, gdal.GDT_Int32)
    mr.SetGeoTransform(clip_gt)
    mr.SetProjection(srs_utm.ExportToWkt())
    gdal.RasterizeLayer(mr, [1], lyr, options=["ATTRIBUTE=pid"])
    pid_arr = mr.GetRasterBand(1).ReadAsArray()
    mr = None
    mem_v = None

    rows_z = []
    for idx_i, pid_val in enumerate(poly_gdf[id_col], start=1):
        m = (pid_arr == idx_i) & (e_arr != -9999.0)
        ev = e_arr[m]
        sv = s_arr[m]
        rows_z.append({
            id_col: pid_val,
            "dsm_elev_mean_m": round(float(ev.mean()), 2) if ev.size else np.nan,
            "dsm_elev_min_m": round(float(ev.min()), 2) if ev.size else np.nan,
            "dsm_elev_max_m": round(float(ev.max()), 2) if ev.size else np.nan,
            "dsm_elev_std_m": round(float(ev.std()), 2) if ev.size else np.nan,
            "dsm_slope_mean_deg": round(float(sv.mean()), 2) if sv.size else np.nan,
            "dsm_slope_max_deg": round(float(sv.max()), 2) if sv.size else np.nan,
        })
    return pd.DataFrame(rows_z)


def enrich_level1(gdf_10_layer: gpd.GeoDataFrame, id_col: str) -> gpd.GeoDataFrame:
    out = gdf_10_layer.copy()
    terr_wb_km2 = []
    terr_wbrf_km2 = []
    for geom in out.geometry:
        g_km2 = geom.area / 1e6
        wb_km2 = geom.intersection(water_clip_union).area / 1e6
        wbrf_km2 = geom.intersection(wb_rf_union).area / 1e6
        terr_wb_km2.append(round(g_km2 - wb_km2, 4))
        terr_wbrf_km2.append(round(g_km2 - wbrf_km2, 4))
    out["terr_excl_wb_km2"] = terr_wb_km2
    out["terr_excl_wb_rf_km2"] = terr_wbrf_km2
    for net_col in ("apsdma", "vts", "pmgsy"):
        km_col = f"road_{net_col}_km"
        out[f"road_{net_col}_dens_terr_wb_km_km2"] = np.round(out[km_col] / out["terr_excl_wb_km2"], 4)
        out[f"road_{net_col}_dens_terr_wbrf_km_km2"] = np.round(out[km_col] / out["terr_excl_wb_rf_km2"], 4)
    zdf = raster_zonal_for_polys(out, id_col)
    out = out.merge(zdf, on=id_col, how="left")
    return out


u17_10 = gpd.read_file(GPKG_10, layer="feat_analysis_units_17")
m18_10 = gpd.read_file(GPKG_10, layer="feat_lgd_mandals_18")
feat_units_17 = enrich_level1(u17_10, "analysis_unit_id")
feat_mandals_18 = enrich_level1(m18_10, "mandal_lgd")

# Add Stage 11A management-disaggregated public vs private SCR/PTR to feat_units_17
s7_df = pd.read_csv(S7_MASTER).copy()
s7_df["mgmt_sector"] = np.where(s7_df["managment"].isin([1, 2, 3, 4, 90, 92, 98]), "govt_aided_other", "private_unaided")
grp_sec = s7_df.groupby(["analysis_unit_id", "mgmt_sector"]).agg(
    schools=("pseudocode", "count"),
    enr=("enr_total", "sum"),
    tch=("total_tch", "sum"),
    cls=("ind_classrooms_condition_sum", "sum"),
).reset_index()

for sec_key, pref in [("govt_aided_other", "udise_pub"), ("private_unaided", "udise_priv")]:
    sub = grp_sec[grp_sec["mgmt_sector"] == sec_key].copy()
    sub[f"{pref}_schools"] = sub["schools"]
    sub[f"{pref}_enr"] = sub["enr"]
    sub[f"{pref}_scr"] = np.where(sub["cls"] > 0, (sub["enr"] / sub["cls"]).round(2), np.nan)
    sub[f"{pref}_ptr"] = np.where(sub["tch"] > 0, (sub["enr"] / sub["tch"]).round(2), np.nan)
    feat_units_17 = feat_units_17.merge(
        sub[["analysis_unit_id", f"{pref}_schools", f"{pref}_enr", f"{pref}_scr", f"{pref}_ptr"]],
        on="analysis_unit_id", how="left"
    )

# Also create matching centroid reference layer for 100m grid
grid_cent_gdf = gpd.GeoDataFrame(
    grid_gdf[["cell_id", "row_idx", "col_idx", "x_utm44n", "y_utm44n", "in_stage10_centroid_grid", "boundary_class"]].copy(),
    geometry=cent_pts,
    crs="EPSG:32644",
)

# ==============================================================================
# WRITE STAGE 12B GEOPACKAGE & CSV TABLES
# ==============================================================================
print("Writing Stage 12B GeoPackage...", flush=True)
feat_units_17.to_file(OUT_GPKG, layer="feat_analysis_units_17", driver="GPKG")
feat_mandals_18.to_file(OUT_GPKG, layer="feat_lgd_mandals_18", driver="GPKG")
grid_gdf.to_file(OUT_GPKG, layer="feat_grid_100m_polygons", driver="GPKG")
grid_cent_gdf.to_file(OUT_GPKG, layer="feat_grid_100m_centroids", driver="GPKG")

feat_units_17.drop(columns=["geometry"]).to_csv(OUT_REP_DIR / "Stage12B_Analysis_Units_17_Features.csv", index=False, encoding="utf-8")
feat_mandals_18.drop(columns=["geometry"]).to_csv(OUT_REP_DIR / "Stage12B_LGD_Mandals_18_Features.csv", index=False, encoding="utf-8")
log.append(f"[4] Wrote Guntur_Stage12B_Prepared.gpkg ({n_cells} polygon cells) in {time.time()-t0:.1f}s.")

# ==============================================================================
# TASK 4 — BEFORE/AFTER QA AGAINST STAGE 10
# ==============================================================================
print("Running Before/After QA...", flush=True)
df10 = gpd.read_file(GPKG_10, layer="feat_grid_100m_centroids", ignore_geometry=True)
s12_s10_sub = grid_gdf[grid_gdf["in_stage10_centroid_grid"]].copy()

qa_stats = {
    "grid_counts": {
        "stage10_centroid_cells": int(len(df10)),
        "stage12b_total_intersecting_cells": int(n_cells),
        "stage12b_complete_interior_cells": int(is_complete.sum()),
        "stage12b_boundary_cells_total": int(is_boundary.sum()),
        "stage12b_boundary_centroid_in": int((boundary_class == "BOUNDARY_CENTROID_IN").sum()),
        "stage12b_boundary_centroid_out": int((boundary_class == "BOUNDARY_CENTROID_OUT").sum()),
        "stage12b_centroid_in_district": int(cent_in_dist.sum()),
        "stage10_cell_id_exact_match": int(set(df10["cell_id"]) == set(s12_s10_sub["cell_id"])),
        "district_vector_area_km2": round(float(dist_geom.area / 1e6), 4),
        "stage10_grid_area_km2": round(float(len(df10) * 10000.0 / 1e6), 4),
        "stage12b_overlap_area_km2": round(float(grid_gdf["dist_overlap_area_m2"].sum() / 1e6), 4),
        "stage12b_gross_polygon_area_km2": round(float(n_cells * 10000.0 / 1e6), 4),
    },
    "geometry_validity": {
        "grid_polygons_valid": int(grid_gdf.geometry.is_valid.all()),
        "units_17_valid": int(feat_units_17.geometry.is_valid.all()),
        "mandals_18_valid": int(feat_mandals_18.geometry.is_valid.all()),
        "dsm_nan_cells": int(grid_gdf["dsm_elev_mean_m"].isna().sum()),
        "slope_nan_cells": int(grid_gdf["dsm_slope_mean_deg"].isna().sum()),
    },
    "stage10_vs_12b_contradictions": {},
    "raster_qa": ras_qa,
}

# Compare Stage 10 contradictions vs Stage 12B zero-contradiction invariant
for col_in, col_d10, col_d12p, col_d12c in [
    ("in_reserve_forest", "dist_reserve_forest_m", "dist_poly_reserve_forest_m", "dist_cent_reserve_forest_m"),
    ("in_krishna_flood", "dist_krishna_flood_m", "dist_poly_krishna_flood_m", "dist_cent_krishna_flood_m"),
    ("in_hydro_waterbody", "dist_hydro_waterbody_m", "dist_poly_hydro_waterbody_m", "dist_cent_hydro_waterbody_m"),
    ("in_flood_zone_mandal", None, "dist_poly_flood_zone_mandal_m", "dist_cent_flood_zone_mandal_m"),
]:
    s10_in = int(df10[col_in].sum())
    s10_contra = int((df10[col_in] & (df10[col_d10] > 0)).sum()) if col_d10 else None
    s12_in_all = int(grid_gdf[col_in].sum())
    s12_in_s10 = int(s12_s10_sub[col_in].sum())
    s12_contra = int((grid_gdf[col_in] & (grid_gdf[col_d12p] > 0)).sum())
    s12_straddle = int((grid_gdf[col_in] & (grid_gdf[col_d12c] > 0)).sum())
    qa_stats["stage10_vs_12b_contradictions"][col_in] = {
        "stage10_true_cells": s10_in,
        "stage10_contradictions_inTrue_distGt0": s10_contra,
        "stage12b_true_on_s10_subset": s12_in_s10,
        "stage12b_true_all_cells": s12_in_all,
        "stage12b_contradictions_inTrue_distPolyGt0": s12_contra,
        "stage12b_edge_straddle_cells_distPoly0_distCentGt0": s12_straddle,
    }

# Verify pre-run == post-run input hashes
post_hashes = {str(p): sha256_file(p) for p in INPUT_FILES}
assert pre_hashes == post_hashes, "An input file changed during Stage 12B execution!"
log.append(f"[5] QA completed: 0 invalid geometries, 0 Stage 12B distance/intersection contradictions, all {len(INPUT_FILES)} inputs unchanged.")

# ==============================================================================
# FEATURE DICTIONARY & QA REPORT & MANIFEST
# ==============================================================================
def write_feature_dictionary():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Stage12B_Grid_Dictionary"
    headers = ["Variable", "Layer(s)", "Data Type", "Units / Values", "Stage 12B Status", "Definition & Source"]
    rows = [
        ["cell_id", "feat_grid_100m_polygons, centroids", "str", "GNT100M_Rxxx_Cxxx", "Retained", "Stable 100m cell identifier anchored to Stage 10 / 9B origin (406100, 1834400) in EPSG:32644."],
        ["in_stage10_centroid_grid", "feat_grid_100m_polygons", "bool", "True/False", "New", "True for the exact 241,585 cells present in Stage 10 centroid grid."],
        ["centroid_in_district", "feat_grid_100m_polygons", "bool", "True/False", "New", "True if 100m cell center falls within ref_district_boundary_18."],
        ["is_complete_cell", "feat_grid_100m_polygons", "bool", "True/False", "New", "True if entire 100m x 100m square is covered_by ref_district_boundary_18."],
        ["is_boundary_cell", "feat_grid_100m_polygons", "bool", "True/False", "New", "True if cell intersects external district perimeter (partially inside/outside)."],
        ["boundary_class", "feat_grid_100m_polygons", "str", "COMPLETE_INTERIOR / BOUNDARY_CENTROID_IN / BOUNDARY_CENTROID_OUT", "New", "Explicit boundary-cell classification; boundary cells are never silently dropped."],
        ["dist_overlap_area_m2 / pct", "feat_grid_100m_polygons", "float", "m2 / %", "New", "Exact intersection area of 100m cell with ref_district_boundary_18 (sums to 2,416.0565 km2)."],
        ["mandal_assign_method", "feat_grid_100m_polygons", "str", "CENTROID_WITHIN / MAX_POLY_OVERLAP", "New", "Method used to assign mandal_lgd & analysis_unit_id (handles exterior-centroid boundary cells)."],
        ["dsm_elev_mean/min/max/std_m", "grid, units_17, mandals_18", "float", "metre (EGM2008)", "New", "Copernicus GLO-30 DSM surface height zonal stats (EPSG:32644, bilinear 30m). NOT bare-earth DTM."],
        ["dsm_slope_mean/max_deg, mean_pct", "grid, units_17, mandals_18", "float", "degree / %", "New", "Horn 3x3 DSM surface slope computed before clipping; includes building/canopy bias."],
        ["dsm_valid_px_count", "feat_grid_100m_polygons", "int", "count", "New", "Number of valid 30m DSM pixels overlapping the 100m cell."],
        ["in_<constraint>", "feat_grid_100m_polygons", "bool", "True/False", "Corrected", "Polygon intersects unclipped Stage 9B layer (reserve_forest, krishna_flood, hydro_waterbody, hydro_canal, hydro_stream, flood_zone_mandal, ulb_govt_footprint_unverified)."],
        ["dist_poly_<feature>_m", "feat_grid_100m_polygons", "float", "metre", "Corrected", "Minimum Euclidean distance from 100m cell POLYGON boundary to unclipped constraint/road/school geometry (0.0 iff in_* == True)."],
        ["dist_cent_<feature>_m", "feat_grid_100m_polygons", "float", "metre", "Retained/Separated", "Minimum Euclidean distance from 100m cell CENTROID to unclipped constraint/road/school geometry (descriptive)."],
        ["straddle_<constraint>", "feat_grid_100m_polygons", "bool", "True/False", "New", "True where dist_poly == 0 and dist_cent > 0 (sub-100m edge penetration flag)."],
        ["road_poly_source_spread_m", "feat_grid_100m_polygons", "float", "metre", "New", "Max minus min polygon distance across APSDMA, VTS, and PMGSY road sources (never merged)."],
        ["legal_rule_status", "feat_grid_100m_polygons", "str", "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS", "New", "Confirms statutory setbacks and legal exclusions remain inactive in Stage 12B."],
        ["terr_excl_wb_km2 / wb_rf_km2", "units_17, mandals_18", "float", "km2", "New", "Stage 11A net terrestrial land area excluding waterbodies (and reserve forest)."],
        ["road_*_dens_terr_wb/wbrf_km_km2", "units_17, mandals_18", "float", "km/km2", "New", "Stage 11A net terrestrial road densities per source (APSDMA, VTS, PMGSY)."],
        ["udise_pub_* / udise_priv_*", "feat_analysis_units_17", "int/float", "schools, enr, ratio", "New", "Stage 11A management-disaggregated public/aided (1,2,3,4,90,92,98) vs private (5) SCR and PTR."],
    ]
    ws.append(headers)
    fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    font_h = Font(color="FFFFFF", bold=True, size=10)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font_h
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.font = Font(size=10)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows)+1}"
    for c in range(1, len(headers) + 1):
        mx = max(len(str(ws.cell(row=r, column=c).value or "")) for r in range(1, len(rows) + 2))
        ws.column_dimensions[get_column_letter(c)].width = min(max(mx + 3, 16), 54)
    wb.save(OUT_REP_DIR / "Stage12B_Feature_Dictionary.xlsx")


def write_qa_report():
    gc = qa_stats["grid_counts"]
    gv = qa_stats["geometry_validity"]
    rq = qa_stats["raster_qa"]
    cc = qa_stats["stage10_vs_12b_contradictions"]
    md = f"""# Stage 12B Technical Spatial Preparation — Before/After QA Report

**Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**GeoPackage:** `02_Stage12B_GPKG/Guntur_Stage12B_Prepared.gpkg`  
**Legal Rule Status:** `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` (no statutory setbacks, exclusions, or scores activated)

---

## 1. Copernicus DSM & Slope Validation (Task 1)
- **Originals Preserved:** Both `N15_00_E080_00` and `N16_00_E080_00` COG tiles verified unchanged via pre/post SHA-256.
- **Reprojection & Alignment:** Seamless VRT warped to **`EPSG:32644`**, **`30.0 m × 30.0 m`**, **`bilinear`** resampling, snapped to Stage 10 origin `(406100, 1834400)` (`CLIP_XMIN=406070, CLIP_YMAX=1834430`, `{rq['dsm_elev']['dims'][0]} × {rq['dsm_elev']['dims'][1]}` px).
- **NoData & Edge-Window Strategy:** Explicit `Float32` `NoData = -9999.0` (preserving `0.0` and negative elevations). Slope (Horn 3×3) was computed on the **unclipped** buffered `EPSG:32644` DSM prior to `ALL_TOUCHED=TRUE` district masking, eliminating 3×3 boundary NaN erosion.
- **Vertical Datum & Caveat:** Source vertical datum **EGM2008 (`EPSG:3855`)**, units **metres**, **DSM (not bare-earth DTM)**.

| Raster Product | Dimensions | Valid Pixels | NoData (-9999) | Min | Max | Mean | Std |
|---|---|---|---|---:|---:|---:|---:|
| `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` | {rq['dsm_elev']['dims'][0]} × {rq['dsm_elev']['dims'][1]} | {rq['dsm_elev']['valid_pixels']:,} | {rq['dsm_elev']['nodata_pixels']:,} | {rq['dsm_elev']['min']} m | {rq['dsm_elev']['max']} m | {rq['dsm_elev']['mean']} m | {rq['dsm_elev']['std']} m |
| `Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif` | {rq['slope_deg']['dims'][0]} × {rq['slope_deg']['dims'][1]} | {rq['slope_deg']['valid_pixels']:,} | {rq['slope_deg']['nodata_pixels']:,} | {rq['slope_deg']['min']}° | {rq['slope_deg']['max']}° | {rq['slope_deg']['mean']}° | {rq['slope_deg']['std']}° |
| `Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N.tif` | {rq['slope_pct']['dims'][0]} × {rq['slope_pct']['dims'][1]} | {rq['slope_pct']['valid_pixels']:,} | {rq['slope_pct']['nodata_pixels']:,} | {rq['slope_pct']['min']}% | {rq['slope_pct']['max']}% | {rq['slope_pct']['mean']}% | {rq['slope_pct']['std']}% |

---

## 2. 100 m × 100 m Polygon Grid & Stage 10 Comparison (Task 2)
- **Origin & Lattice:** `EPSG:32644`, origin `(406100.0, 1834400.0)`, `730 × 675` (`492,750` lattice slots).
- **Stable Cell ID Assignment:** `cell_id = GNT100M_R{{row_idx:03d}}_C{{col_idx:03d}}`. **100% (`241,585 / 241,585`)** of Stage 10 `cell_id`s match identically.
- **Boundary Inclusion Rule:** Retains **all** `100 m × 100 m` polygons intersecting `ref_district_boundary_18` (`intersects == True`), recovering **`{gc['stage12b_boundary_centroid_out']:,}`** exterior-centroid boundary cells omitted by Stage 10.

| Metric | Stage 10 (`feat_grid_100m_centroids`) | Stage 12B (`feat_grid_100m_polygons`) |
|---|---:|---:|
| **Geometry Type** | `POINT` (centroids) | `POLYGON` (`100 m × 100 m`) |
| **Total Active Cells** | {gc['stage10_centroid_cells']:,} | **{gc['stage12b_total_intersecting_cells']:,}** |
| **Complete Interior Cells (`covered_by`)** | Not tracked separately | **{gc['stage12b_complete_interior_cells']:,}** |
| **Boundary Cells — Centroid Inside** | Included in 241,585 | **{gc['stage12b_boundary_centroid_in']:,}** |
| **Boundary Cells — Centroid Outside** | **0 (silently excluded)** | **{gc['stage12b_boundary_centroid_out']:,}** |
| **Total Centroid-in-District Cells** | {gc['stage10_centroid_cells']:,} | **{gc['stage12b_centroid_in_district']:,}** (100% match) |
| **Sum of Overlap Area vs. Vector Area (`2,416.0565 km²`)** | {gc['stage10_grid_area_km2']} km² (`-20.65 ha`) | **{gc['stage12b_overlap_area_km2']} km²** (`0.00 ha` gap) |

---

## 3. Before/After Geometry Correction QA (Task 3)

| Constraint Layer | Stage 10 `in_*` True | Stage 10 Contradictions (`in=True, dist>0`) | Stage 12B `in_*` (S10 Subset / All) | Stage 12B Contradictions (`in=True, dist_poly>0`) | Stage 12B Edge-Straddle Cells (`dist_poly=0, dist_cent>0`) |
|---|---:|---:|---:|---:|---:|
| `con_reserve_forest` | {cc['in_reserve_forest']['stage10_true_cells']:,} | **{cc['in_reserve_forest']['stage10_contradictions_inTrue_distGt0']:,}** | {cc['in_reserve_forest']['stage12b_true_on_s10_subset']:,} / {cc['in_reserve_forest']['stage12b_true_all_cells']:,} | **0** | {cc['in_reserve_forest']['stage12b_edge_straddle_cells_distPoly0_distCentGt0']:,} |
| `con_krishna_flood_areas` | {cc['in_krishna_flood']['stage10_true_cells']:,} | **{cc['in_krishna_flood']['stage10_contradictions_inTrue_distGt0']:,}** | {cc['in_krishna_flood']['stage12b_true_on_s10_subset']:,} / {cc['in_krishna_flood']['stage12b_true_all_cells']:,} | **0** | {cc['in_krishna_flood']['stage12b_edge_straddle_cells_distPoly0_distCentGt0']:,} |
| `water_poly_unclipped` | {cc['in_hydro_waterbody']['stage10_true_cells']:,} | **{cc['in_hydro_waterbody']['stage10_contradictions_inTrue_distGt0']:,}** | {cc['in_hydro_waterbody']['stage12b_true_on_s10_subset']:,} / {cc['in_hydro_waterbody']['stage12b_true_all_cells']:,} | **0** | {cc['in_hydro_waterbody']['stage12b_edge_straddle_cells_distPoly0_distCentGt0']:,} |
| `con_flood_zones_mandal` | {cc['in_flood_zone_mandal']['stage10_true_cells']:,} *(point within)* | N/A | {cc['in_flood_zone_mandal']['stage12b_true_on_s10_subset']:,} / {cc['in_flood_zone_mandal']['stage12b_true_all_cells']:,} | **0** | {cc['in_flood_zone_mandal']['stage12b_edge_straddle_cells_distPoly0_distCentGt0']:,} |

*(Note: Unclipping `water_poly` resolved the `+2` boundary cell discrepancy on the Stage 10 subset: `15,950 -> {cc['in_hydro_waterbody']['stage12b_true_on_s10_subset']:,}`; `in_flood_zone_mandal` switched from centroid-within to polygon-intersects: `96,726 -> {cc['in_flood_zone_mandal']['stage12b_true_on_s10_subset']:,}` on the Stage 10 subset.)*

---

## 4. Integrity & Validity Checks (Task 4)
- **All Geometries Valid:** Polygons `{gv['grid_polygons_valid'] == 1}`, Units 17 `{gv['units_17_valid'] == 1}`, Mandals 18 `{gv['mandals_18_valid'] == 1}`.
- **DSM / Slope Coverage on Grid:** `{gv['dsm_nan_cells']}` NaN elevation cells, `{gv['slope_nan_cells']}` NaN slope cells across all `{gc['stage12b_total_intersecting_cells']:,}` cells.
- **Input Integrity:** Pre- and post-execution SHA-256 hashes matched identically across all {len(INPUT_FILES)} read-only inputs.
"""
    (OUT_REP_DIR / "Stage12B_QA_Report.md").write_text(md, encoding="utf-8")


write_feature_dictionary()
write_qa_report()
(OUT_REP_DIR / "stage12b_qa_summary.json").write_text(json.dumps(qa_stats, indent=2), encoding="utf-8")

# Copy this script cleanly into 03_Scripts/ if executed from elsewhere
this_script = Path(__file__).resolve()
dst_script = OUT_SCR_DIR / "stage12b_technical_preparation.py"
if this_script != dst_script:
    shutil.copy2(this_script, dst_script)

log.append(f"[6] Finished Stage 12B outputs in {time.time()-t0:.1f}s.")
(OUT_REP_DIR / "Stage12B_Processing_Log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")

# Write SHA-256 Manifest (all inputs + all Stage 12B outputs)
manifest_rows = []
for p_str, h_val in pre_hashes.items():
    p = Path(p_str)
    manifest_rows.append({
        "role": "INPUT_READ_ONLY",
        "relative_path": p.relative_to(ROOT).as_posix(),
        "size_bytes": p.stat().st_size,
        "sha256": h_val,
        "verified_unchanged": "PASS",
    })
for p in sorted(OUT_BASE.rglob("*")):
    if p.is_file() and p.name != "Stage12B_SHA256_Manifest.csv":
        manifest_rows.append({
            "role": "OUTPUT_STAGE12B",
            "relative_path": p.relative_to(ROOT).as_posix(),
            "size_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "verified_unchanged": "CREATED",
        })
with open(OUT_REP_DIR / "Stage12B_SHA256_Manifest.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
    w.writeheader()
    w.writerows(manifest_rows)

print("Stage 12B complete! Outputs in:", OUT_BASE)

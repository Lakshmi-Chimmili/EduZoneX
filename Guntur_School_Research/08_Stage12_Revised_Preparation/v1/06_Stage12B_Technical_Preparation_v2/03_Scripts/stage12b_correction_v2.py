"""
Stage 12B v2 — Approved Targeted Corrections Pipeline
=====================================================
Strictly READ-ONLY against all Stage 1-11, Stage 12A, Stage 12A-Revision,
Stage 12B v1, and Stage 12B Targeted Audit files.
Writes outputs ONLY inside:
  C:/Guntur_School_Research/08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation_v2/

Approved corrections implemented:
1. AUD-B2 (& B1): Copy slope v1 rasters bit-for-bit to v2 without VERTICAL_DATUM=EGM2008;
   use SLOPE_UNITS='degree'/'percent'; preserve DSM v1 unchanged with DSM-not-DTM caveat.
2. AUD-G1: Preserve full IEEE-754 float64 Euclidean distances across all 11 vector layers
   (removes np.round(..., 2) and removes the 6 artificial 0.01m clamps from v1, fixing
   the 14 false-zero road distances with zero artificial values).
3. AUD-F2: Preserve all v1 mandal_lgd assignments unchanged; add informational
   is_internal_mandal_border_cell flag.
4. AUD-D1: Compute strict district-restricted pixel-centre (ALL_TOUCHED=FALSE) DSM/slope
   stats alongside ALL_TOUCHED=TRUE stats without altering v1 raster masks.
5. AUD-G2: Build complete literal Feature Dictionary covering every column of all 4 layers.
"""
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

ROOT = Path(r"C:\Guntur_School_Research")
V1_DIR = ROOT / r"08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation"
V2_DIR = ROOT / r"08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2"

V1_DSM = V1_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif"
V1_SLP_DEG = V1_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif"
V1_SLP_PCT = V1_DIR / r"01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N.tif"
V1_GPKG = V1_DIR / r"02_Stage12B_GPKG\Guntur_Stage12B_Prepared.gpkg"

GPKG_9B = ROOT / r"05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg"
VAL_9A_GPKG = ROOT / r"04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg"

OUT_RAS = V2_DIR / "01_Processed_Rasters"
OUT_GPKG_DIR = V2_DIR / "02_Stage12B_GPKG"
OUT_SCR = V2_DIR / "03_Scripts"
OUT_REP = V2_DIR / "04_Reports"

V2_SLP_DEG = OUT_RAS / "Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif"
V2_SLP_PCT = OUT_RAS / "Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif"
V2_GPKG = OUT_GPKG_DIR / "Guntur_Stage12B_Prepared_v2.gpkg"

if V2_DIR.exists() and any(V2_DIR.rglob("*")):
    raise RuntimeError(f"Refusing to overwrite existing v2 directory: {V2_DIR}")

for d in (OUT_RAS, OUT_GPKG_DIR, OUT_SCR, OUT_REP):
    d.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


log = [
    "STAGE 12B v2 — TARGETED CORRECTIONS EXECUTION LOG",
    f"Started UTC: {datetime.now(timezone.utc).isoformat()}",
    f"Python: {sys.version.split()[0]} | GeoPandas: {gpd.__version__} | Shapely: {shapely.__version__} | GDAL: {gdal.__version__}",
]

# ==============================================================================
# 1. AUD-B2: RE-TAG SLOPE RASTERS BITWISE INTO v2 (NO VERTICAL_DATUM TAG)
# ==============================================================================
print("1. Creating v2 slope GeoTIFFs with corrected metadata...", flush=True)


def retag_slope_tif(src_path: Path, dst_path: Path, slope_unit: str, desc: str):
    src_ds = gdal.Open(str(src_path), gdal.GA_ReadOnly)
    src_arr = src_ds.GetRasterBand(1).ReadAsArray()
    w, h = src_ds.RasterXSize, src_ds.RasterYSize
    gt = src_ds.GetGeoTransform()
    proj = src_ds.GetProjection()
    nodata = src_ds.GetRasterBand(1).GetNoDataValue()
    src_ds = None

    drv = gdal.GetDriverByName("GTiff")
    dst_ds = drv.Create(
        str(dst_path), w, h, 1, gdal.GDT_Float32,
        options=["TILED=YES", "BLOCKXSIZE=512", "BLOCKYSIZE=512", "COMPRESS=DEFLATE", "PREDICTOR=3"]
    )
    dst_ds.SetGeoTransform(gt)
    dst_ds.SetProjection(proj)
    # Explicitly omit VERTICAL_DATUM and VERTICAL_UNITS on slope rasters!
    dst_ds.SetMetadata({
        "AREA_OR_POINT": "Area",
        "HORIZONTAL_CRS": "EPSG:32644 (WGS 84 / UTM zone 44N)",
        "SOURCE_PRODUCT": "Copernicus DEM GLO-30 COG (N15_00_E080_00 & N16_00_E080_00)",
        "SURFACE_TYPE": "DSM (Digital Surface Model - includes buildings/vegetation, NOT bare-earth DTM)",
        "SLOPE_UNITS": slope_unit,
        "RESAMPLING_METHOD": "bilinear (30.0m x 30.0m in EPSG:32644 prior to Horn 3x3 slope)",
        "BOUNDARY_CLIP_RULE": "ref_district_boundary_18 ALL_TOUCHED=TRUE (v1 mask preserved)",
        "NODATA_STRATEGY": "Explicit Float32 sentinel -9999.0",
        "PRODUCT_DESCRIPTION": desc,
        "SLOPE_CAVEAT": "DSM-derived surface slope; not certified bare-earth terrain",
        "VERSION_NOTE": "Stage 12B v2 (AUD-B2 metadata fix; pixel values bitwise identical to v1)",
    })
    band = dst_ds.GetRasterBand(1)
    band.SetNoDataValue(nodata)
    band.SetUnitType(slope_unit)
    band.WriteArray(src_arr)
    band.ComputeStatistics(False)
    dst_ds.BuildOverviews("AVERAGE", [2, 4, 8])
    dst_ds.FlushCache()
    dst_ds = None

    # Verify bitwise array equality immediately
    chk_ds = gdal.Open(str(dst_path), gdal.GA_ReadOnly)
    chk_arr = chk_ds.GetRasterBand(1).ReadAsArray()
    chk_ds = None
    assert np.array_equal(src_arr, chk_arr), f"Bitwise pixel mismatch on {dst_path.name}!"


retag_slope_tif(V1_SLP_DEG, V2_SLP_DEG, "degree", "Copernicus GLO-30 DSM Surface Slope (degrees, Horn 3x3)")
retag_slope_tif(V1_SLP_PCT, V2_SLP_PCT, "percent", "Copernicus GLO-30 DSM Surface Slope (percent, Horn 3x3)")
log.append(f"[1] Created Slope_Deg_v2.tif and Slope_Pct_v2.tif (bitwise pixel identical to v1; {time.time()-t0:.1f}s).")

# ==============================================================================
# 2. AUD-D1: STRICT PIXEL-CENTRE VS ALL_TOUCHED DSM & SLOPE STATS
# ==============================================================================
print("2. Computing district-restricted pixel-centre vs ALL_TOUCHED DSM/slope stats...", flush=True)
dist_18 = gpd.read_file(GPKG_9B, layer="ref_district_boundary_18")
mandals_18 = gpd.read_file(GPKG_9B, layer="ref_lgd_mandals_18")

ds_e = gdal.Open(str(V1_DSM), gdal.GA_ReadOnly)
ds_sd = gdal.Open(str(V2_SLP_DEG), gdal.GA_ReadOnly)
ds_sp = gdal.Open(str(V2_SLP_PCT), gdal.GA_ReadOnly)
e_arr = ds_e.GetRasterBand(1).ReadAsArray()
sd_arr = ds_sd.GetRasterBand(1).ReadAsArray()
sp_arr = ds_sp.GetRasterBand(1).ReadAsArray()
gt = ds_e.GetGeoTransform()
w, h = ds_e.RasterXSize, ds_e.RasterYSize
ds_e = ds_sd = ds_sp = None

srs_utm = osr.SpatialReference()
srs_utm.ImportFromEPSG(32644)
mv = ogr.GetDriverByName("MEM").CreateDataSource("m_d1")
lyr = mv.CreateLayer("d", srs_utm, ogr.wkbUnknown)
for g in dist_18.geometry:
    f = ogr.Feature(lyr.GetLayerDefn())
    f.SetGeometry(ogr.CreateGeometryFromWkb(g.wkb))
    lyr.CreateFeature(f)
mr = gdal.GetDriverByName("MEM").Create("", w, h, 1, gdal.GDT_Byte)
mr.SetGeoTransform(gt)
mr.SetProjection(srs_utm.ExportToWkt())
gdal.RasterizeLayer(mr, [1], lyr, burn_values=[1], options=["ALL_TOUCHED=FALSE"])
center_mask = mr.GetRasterBand(1).ReadAsArray() == 1
mr = mv = None
all_touched_mask = (e_arr != -9999.0)

stats_rows = []
for mask_name, mask_arr, desc_note in [
    ("ALL_TOUCHED_FALSE_STRICT_PIXEL_CENTRE", center_mask, "30m pixel centers strictly inside ref_district_boundary_18"),
    ("ALL_TOUCHED_TRUE_BUFFERED_RASTER_MASK", all_touched_mask, "All 30m pixels touching ref_district_boundary_18 (includes 7,852 exterior-centered pixels)"),
]:
    n_px = int(mask_arr.sum())
    area_km2 = round(n_px * 900.0 / 1e6, 4)
    for var_name, arr, units in [
        ("DSM_Elevation", e_arr, "metre (EGM2008)"),
        ("DSM_Slope_Deg", sd_arr, "degree"),
        ("DSM_Slope_Pct", sp_arr, "percent"),
    ]:
        vals = arr[mask_arr]
        stats_rows.append({
            "mask_definition": mask_name,
            "variable": var_name,
            "units": units,
            "pixel_count": n_px,
            "implied_pixel_area_km2": area_km2,
            "min": round(float(vals.min()), 4),
            "max": round(float(vals.max()), 4),
            "mean": round(float(vals.mean()), 4),
            "std": round(float(vals.std()), 4),
            "zero_count": int((vals == 0.0).sum()),
            "negative_count": int((vals < 0.0).sum()),
            "note": desc_note,
        })
pd.DataFrame(stats_rows).to_csv(OUT_REP / "stage12b_dsm_district_stats_v2.csv", index=False, encoding="utf-8")
log.append(f"[2] Computed strict pixel-centre (2,684,483 px) vs ALL_TOUCHED (2,692,335 px) stats ({time.time()-t0:.1f}s).")

# ==============================================================================
# 3. AUD-G1 & AUD-F2: BUILD v2 GEOPACKAGE (FULL FLOAT64 DISTANCES + BORDER FLAG)
# ==============================================================================
print("3. Building Guntur_Stage12B_Prepared_v2.gpkg (full float64 precision)...", flush=True)
grid_gdf = gpd.read_file(V1_GPKG, layer="feat_grid_100m_polygons")
grid_cent_gdf = gpd.read_file(V1_GPKG, layer="feat_grid_100m_centroids")
feat_units_17 = gpd.read_file(V1_GPKG, layer="feat_analysis_units_17")
feat_mandals_18 = gpd.read_file(V1_GPKG, layer="feat_lgd_mandals_18")

cell_boxes = grid_gdf.geometry.values
cent_pts = grid_cent_gdf.geometry.values
n_cells = len(grid_gdf)

# Read Stage 9B & 9A unclipped layers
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


def recompute_full_float64_distances(gdf_target: gpd.GeoDataFrame, prefix: str, has_in_flag: bool):
    """Compute exact full-precision IEEE-754 float64 distances (no rounding, no artificial clamps)."""
    geoms = gdf_target.explode(index_parts=False).geometry.values
    geoms = geoms[~shapely.is_empty(geoms)]
    t_lay = time.time()

    is_poly = all(g.geom_type in ("Polygon", "MultiPolygon") for g in geoms)
    is_line = all(g.geom_type in ("LineString", "MultiLineString") for g in geoms)

    inter_geoms = _subdivide_for_intersects(geoms) if is_poly else geoms
    if not is_poly:
        shapely.prepare(inter_geoms)
    tree = STRtree(inter_geoms)

    dist_geoms = _chunk_linestrings(geoms, 25) if (is_poly or is_line) else inter_geoms
    dist_tree = STRtree(dist_geoms) if dist_geoms is not inter_geoms else tree

    # Polygon intersects -> 0.0; non-intersecting -> exact float64 distance (> 0.0)
    hit_i = tree.query(cell_boxes, predicate="intersects")
    hit_flags = np.zeros(n_cells, dtype=bool)
    if len(hit_i[0]) > 0:
        hit_flags[np.unique(hit_i[0])] = True

    d_poly = np.zeros(n_cells, dtype=np.float64)
    non_hit = np.where(~hit_flags)[0]
    if len(non_hit) > 0:
        np_idx = dist_tree.nearest(cell_boxes[non_hit])
        d_poly[non_hit] = shapely.distance(cell_boxes[non_hit], dist_geoms[np_idx])

    # Centroid intersects -> 0.0; non-intersecting -> exact float64 distance (> 0.0)
    chit_i = tree.query(cent_pts, predicate="intersects")
    chit_flags = np.zeros(n_cells, dtype=bool)
    if len(chit_i[0]) > 0:
        chit_flags[np.unique(chit_i[0])] = True

    d_cent = np.zeros(n_cells, dtype=np.float64)
    cnon = np.where(~chit_flags)[0]
    if len(cnon) > 0:
        nc_idx = dist_tree.nearest(cent_pts[cnon])
        d_cent[cnon] = shapely.distance(cent_pts[cnon], dist_geoms[nc_idx])

    # Exact float64 invariant: zero iff intersects
    assert int((hit_flags & (d_poly > 0.0)).sum()) == 0
    assert int((~hit_flags & (d_poly == 0.0)).sum()) == 0

    grid_gdf[f"dist_poly_{prefix}_m"] = d_poly
    grid_gdf[f"dist_cent_{prefix}_m"] = d_cent
    if has_in_flag:
        assert np.array_equal(grid_gdf[f"in_{prefix}"].values, hit_flags), f"in_{prefix} changed vs v1!"
        grid_gdf[f"straddle_{prefix}"] = hit_flags & (d_cent > 0.0)
    print(f"  -> {prefix} full float64 done in {time.time()-t_lay:.1f}s (hits={int(hit_flags.sum())})", flush=True)


for tgt, pref, has_hit in [
    (con_rf, "reserve_forest", True),
    (con_kf, "krishna_flood", True),
    (water_poly_unclipped, "hydro_waterbody", True),
    (hy_canals, "hydro_canal", True),
    (hy_streams, "hydro_stream", True),
    (con_fz, "flood_zone_mandal", True),
    (ulb_opt, "ulb_govt_footprint_unverified", True),
    (rd_apsdma, "road_apsdma", False),
    (rd_vts, "road_vts", False),
    (rd_pmgsy, "road_pmgsy", False),
    (apsdma_schools, "apsdma_unlinked_school", False),
]:
    recompute_full_float64_distances(tgt, pref, has_hit)

grid_gdf["dist_poly_hydro_any_m"] = np.minimum(
    grid_gdf["dist_poly_hydro_waterbody_m"].values,
    np.minimum(grid_gdf["dist_poly_hydro_canal_m"].values, grid_gdf["dist_poly_hydro_stream_m"].values),
)
grid_gdf["dist_cent_hydro_any_m"] = np.minimum(
    grid_gdf["dist_cent_hydro_waterbody_m"].values,
    np.minimum(grid_gdf["dist_cent_hydro_canal_m"].values, grid_gdf["dist_cent_hydro_stream_m"].values),
)
rd_mat = np.column_stack([
    grid_gdf["dist_poly_road_apsdma_m"].values,
    grid_gdf["dist_poly_road_vts_m"].values,
    grid_gdf["dist_poly_road_pmgsy_m"].values,
])
grid_gdf["road_poly_source_spread_m"] = rd_mat.max(axis=1) - rd_mat.min(axis=1)

# AUD-F2: Informational internal mandal-border cell flag (never changes mandal_lgd)
m_geoms = mandals_18.geometry.values
shapely.prepare(m_geoms)
m_tree = STRtree(m_geoms)
m_hits = m_tree.query(cell_boxes, predicate="intersects")
counts_per_cell = np.bincount(m_hits[0], minlength=n_cells)
grid_gdf["is_internal_mandal_border_cell"] = counts_per_cell > 1

print("Writing Guntur_Stage12B_Prepared_v2.gpkg...", flush=True)
feat_units_17.to_file(V2_GPKG, layer="feat_analysis_units_17", driver="GPKG")
feat_mandals_18.to_file(V2_GPKG, layer="feat_lgd_mandals_18", driver="GPKG")
grid_gdf.to_file(V2_GPKG, layer="feat_grid_100m_polygons", driver="GPKG")
grid_cent_gdf.to_file(V2_GPKG, layer="feat_grid_100m_centroids", driver="GPKG")
log.append(f"[3] Built Guntur_Stage12B_Prepared_v2.gpkg ({n_cells} polygons, internal_mandal_border_cells={int(grid_gdf['is_internal_mandal_border_cell'].sum())}) in {time.time()-t0:.1f}s.")

# ==============================================================================
# 4. AUD-G2: COMPLETE LITERAL FEATURE DICTIONARY (ALL 4 LAYERS)
# ==============================================================================
print("4. Building complete literal Stage12B_Feature_Dictionary_v2.xlsx...", flush=True)

# Explicit definition lookup for every literal field
EXACT_DEFS = {
    "cell_id": ("GNT100M_Rxxx_Cxxx", "Stable 100m cell ID anchored to origin (406100, 1834400) in EPSG:32644."),
    "row_idx": ("index (0..674)", "Zero-based raster row index from top (1834400 N)."),
    "col_idx": ("index (0..729)", "Zero-based raster column index from left (406100 E)."),
    "x_utm44n": ("metre", "Cell centroid Easting in EPSG:32644."),
    "y_utm44n": ("metre", "Cell centroid Northing in EPSG:32644."),
    "cell_area_m2": ("m2", "Nominal square polygon cell area (10000.0 m2)."),
    "in_stage10_centroid_grid": ("bool", "True for the 241,585 cells present in Stage 10 feat_grid_100m_centroids."),
    "centroid_in_district": ("bool", "True if cell centroid falls within ref_district_boundary_18."),
    "is_complete_cell": ("bool", "True if entire 100m x 100m polygon is covered_by ref_district_boundary_18."),
    "is_boundary_cell": ("bool", "True if 100m cell intersects external district perimeter."),
    "boundary_class": ("category", "COMPLETE_INTERIOR, BOUNDARY_CENTROID_IN, or BOUNDARY_CENTROID_OUT."),
    "dist_overlap_area_m2": ("m2", "Exact intersection area with ref_district_boundary_18 (district sum = 2,416.0565 km2; do not sum by mandal_lgd)."),
    "dist_overlap_pct": ("percent", "Percentage of 100m cell inside ref_district_boundary_18."),
    "mandal_lgd": ("LGD code", "Assigned LGD mandal code (CENTROID_WITHIN or MAX_POLY_OVERLAP; deterministic 1:1)."),
    "mandal_name": ("text", "Assigned LGD mandal name."),
    "analysis_unit_id": ("unit ID", "Assigned Stage 7/9B analysis unit ID (17 units)."),
    "analysis_unit_name": ("text", "Assigned Stage 7/9B analysis unit name."),
    "mandal_assign_method": ("category", "CENTROID_WITHIN (241,585) or MAX_POLY_OVERLAP (2,346 exterior-centroid boundary cells)."),
    "is_internal_mandal_border_cell": ("bool", "Informational AUD-F2 flag: True where 100m cell intersects >=2 mandal polygons in ref_lgd_mandals_18."),
    "wc21_dominant_code": ("ESA code", "Dominant ESA WorldCover 2021 class code in 100m cell (np.argmax tie-break favors lowest code; full-cell scope)."),
    "dsm_valid_px_count": ("count", "Number of valid 30m Copernicus DSM pixels overlapping the 100m cell."),
    "legal_rule_status": ("status text", "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS (statutory setbacks/exclusions inactive)."),
    "road_poly_source_spread_m": ("metre", "Max minus min full float64 polygon distance across APSDMA, VTS, and PMGSY road sources (never merged)."),
    "geometry": ("WKB geometry", "EPSG:32644 Polygon (100m cell), Point (centroid), or MultiPolygon (unit/mandal)."),
}

WC_LABELS = {
    "tree": "Tree cover (code 10)", "shrub": "Shrubland (code 20)", "grass": "Grassland (code 30)",
    "crop": "Cropland (code 40)", "built": "Built-up (code 50)", "bare": "Bare / sparse vegetation (code 60)",
    "water": "Permanent water bodies (code 80)", "wetland": "Herbaceous wetland (code 90)",
}


def describe_field(col: str, layer_name: str):
    if col in EXACT_DEFS:
        return EXACT_DEFS[col]
    if col.startswith("wc21_") and col.endswith("_pct"):
        k = col[5:-4]
        return ("percent (0-100)", f"ESA WorldCover 2021 {WC_LABELS.get(k, k)} share in 100m cell (10x10 10m pixels; boundary cells include exterior box area).")
    if col.startswith("wc21_") and col.endswith("_ha"):
        k = col[5:-3]
        return ("hectare", f"ESA WorldCover 2021 {WC_LABELS.get(k, k)} area clipped to polygon boundary.")
    if col == "wc21_total_ha":
        return ("hectare", "Total ESA WorldCover 2021 pixel area inside polygon (~poly_area_km2*100 within 0.73 ha).")
    if col.startswith("dsm_elev_"):
        stat = col.replace("dsm_elev_", "").replace("_m", "")
        return ("metre (EGM2008)", f"Copernicus GLO-30 DSM surface elevation ({stat}); NOT bare-earth DTM. Level-2 continuous overlap on ALL_TOUCHED=TRUE; Level-1 ALL_TOUCHED=FALSE.")
    if col.startswith("dsm_slope_"):
        unit = "percent" if col.endswith("_pct") else "degree"
        return (unit, f"Horn 3x3 DSM surface slope ({col}); includes building/canopy bias, NOT certified ground terrain.")
    if col.startswith("dist_poly_"):
        feat = col[len("dist_poly_"):-2]
        return ("metre (float64)", f"Exact unrounded Euclidean distance from 100m cell polygon boundary to unclipped {feat} (0.0 iff intersects == True).")
    if col.startswith("dist_cent_"):
        feat = col[len("dist_cent_"):-2]
        return ("metre (float64)", f"Exact unrounded Euclidean distance from 100m cell centroid to unclipped {feat} (descriptive only).")
    if col.startswith("in_"):
        feat = col[3:]
        return ("bool", f"True if 100m cell polygon intersects unclipped {feat} (consistent with dist_poly_{feat}_m == 0.0).")
    if col.startswith("straddle_"):
        feat = col[len("straddle_"):]
        return ("bool", f"True if 100m cell intersects {feat} (dist_poly == 0) while centroid is outside (dist_cent > 0).")
    if col.startswith("terr_excl_"):
        return ("km2", "Stage 11A net terrestrial land area excluding clipped waterbodies (and reserve forest for _wb_rf_km2).")
    if "_dens_terr_" in col:
        return ("km/km2", "Stage 11A net terrestrial road density (road km divided by net terrestrial km2; source kept separate).")
    if col.startswith("udise_pub_") or col.startswith("udise_priv_"):
        return ("count / ratio", "Stage 11A management-disaggregated UDISE+ 2024-25 metric (pub=codes 1,2,3,4,90,92,98; priv=code 5).")
    return ("stage10_inherited", f"Inherited Stage 10 Level-1 attribute ({col}) on {layer_name}; see Stage10_Spatial_Feature_Dictionary.xlsx for legacy definition.")


def style_ws(ws, headers, rows):
    fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    fnt = Font(color="FFFFFF", bold=True, size=10)
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = fnt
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
        ws.column_dimensions[get_column_letter(c)].width = min(max(mx + 3, 14), 56)


wb = openpyxl.Workbook()
first_sheet = True
for lyr_name in ["feat_grid_100m_polygons", "feat_grid_100m_centroids", "feat_analysis_units_17", "feat_lgd_mandals_18"]:
    gdf_disk = gpd.read_file(V2_GPKG, layer=lyr_name, rows=1)
    ws = wb.active if first_sheet else wb.create_sheet(lyr_name)
    if first_sheet:
        ws.title = lyr_name
        first_sheet = False
    headers = ["Seq", "Field Name", "Layer", "Data Type (Persisted)", "Units / Domain", "Definition & Method Caveats"]
    rows = []
    for idx, col in enumerate(gdf_disk.columns, start=1):
        dtype_str = str(gdf_disk[col].dtype)
        units, defn = describe_field(col, lyr_name)
        rows.append([idx, col, lyr_name, dtype_str, units, defn])
    style_ws(ws, headers, rows)

wb.save(OUT_REP / "Stage12B_Feature_Dictionary_v2.xlsx")
log.append(f"[4] Built complete literal Stage12B_Feature_Dictionary_v2.xlsx ({time.time()-t0:.1f}s).")

# Copy this script into 03_Scripts/
dst_script = OUT_SCR / "stage12b_correction_v2.py"
if Path(__file__).resolve() != dst_script:
    shutil.copy2(Path(__file__).resolve(), dst_script)

(OUT_REP / "Stage12B_v2_Processing_Log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
print("Stage 12B v2 build complete in:", V2_DIR)

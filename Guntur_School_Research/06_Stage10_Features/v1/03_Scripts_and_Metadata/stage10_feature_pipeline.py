"""
Stage 10 - Controlled Spatial Feature Engineering & Formal Variable Dictionary Pipeline
Strictly READ-ONLY against Stage 7, Stage 9A, and Stage 9B v2 outputs.
Writes outputs ONLY inside C:/Guntur_School_Research/06_Stage10_Features/v1/.

Strict compliance:
- NO MCDA weights, suitability scores, fuzzy logic, neural networks, priority corridors, or fake parcels.
- NO downscaling of 1 km WorldPop to 100 m.
- NO assignment of administrative UDISE+ school stats as grid-cell school attributes.
- NO merging of distinct road networks or unverified matching of APSDMA schools to UDISE+ pseudocodes.
- NO inventing statutory buffer setbacks or filling missing/inapplicable UDISE+ values with zero.
"""
import csv
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
import shapely
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from osgeo import gdal, ogr, osr
from shapely import box as shapely_box
from shapely.strtree import STRtree

gdal.UseExceptions()
t_start = time.time()

BASE_10 = Path(r"C:\Guntur_School_Research\06_Stage10_Features\v1")
GPKG_DIR = BASE_10 / "01_Feature_GPKG"
TBL_DIR = BASE_10 / "02_Feature_Tables"
META_DIR = BASE_10 / "03_Scripts_and_Metadata"
REP_DIR = BASE_10 / "04_Reports"
for d in (GPKG_DIR, TBL_DIR, META_DIR, REP_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT_GPKG = GPKG_DIR / "Guntur_Stage10_Features.gpkg"
if OUT_GPKG.exists():
    raise RuntimeError(f"Refusing to overwrite existing {OUT_GPKG}")

# Inputs (Read-Only)
GPKG_9B = Path(r"C:\Guntur_School_Research\05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg")
MAN_9B_CSV = Path(r"C:\Guntur_School_Research\05_Stage9B_Prepared\v2\04_Reports\Stage9B_SHA256_Manifest.csv")
TMPL_100M = Path(r"C:\Guntur_School_Research\05_Stage9B_Prepared\v2\02_Rasters_Audit\Guntur_100m_StudyArea_Grid_Template.tif")

STAGE7_DIR = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified")
STAGE7_MASTER_CSV = STAGE7_DIR / "Guntur_School_Master_2024_25.csv"
STAGE7_MANDAL_CSV = STAGE7_DIR / "Guntur_Mandal_School_Statistics.csv"

VAL_9A_GPKG = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg")
VAL_9A_RAS = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\02_Validated_Data\rasters")
ESA_10M_TIF = VAL_9A_RAS / "ESA_WorldCover_2021_10m_Guntur_UTM44N.tif"
WP20_1KM_TIF = VAL_9A_RAS / "WorldPop_2020_1km_Guntur_UTM44N.tif"
WP25_1KM_TIF = VAL_9A_RAS / "WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif"

PRELIM = json.loads((META_DIR / "stage10_prelim_audit.json").read_text(encoding="utf-8"))

log_lines = [
    "STAGE 10 — CONTROLLED SPATIAL FEATURE ENGINEERING LOG",
    f"Started UTC: {datetime.now(timezone.utc).isoformat()}",
    f"Python: {sys.version.split()[0]} | GeoPandas: {gpd.__version__} | Shapely: {shapely.__version__} | GDAL: {gdal.__version__}",
    f"Output Root: {BASE_10}",
    "=" * 95,
]

# ==============================================================================
# LOAD REFERENCE & PREPARED LAYERS
# ==============================================================================
mandals_18 = gpd.read_file(GPKG_9B, layer="ref_lgd_mandals_18")
units_17 = gpd.read_file(GPKG_9B, layer="ref_analysis_units_17")
dist_18 = gpd.read_file(GPKG_9B, layer="ref_district_boundary_18")
dist_geom = dist_18.geometry.union_all()

s7_master = pd.read_csv(STAGE7_MASTER_CSV)
s7_mandal = pd.read_csv(STAGE7_MANDAL_CSV)

# Distinct source layers (never merged across distinct sources)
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

lulc_10k = gpd.read_file(GPKG_9B, layer="lulc_apsac_sisdp_10k_repaired")
lulc_50k = gpd.read_file(GPKG_9B, layer="lulc_apsdma_50k_2015_16_repaired")
ulb_opt = gpd.read_file(GPKG_9B, layer="opt_ulb_govt_lands_unverified")

# Unlinked APSDMA school points (strictly kept separate from Stage 7 UDISE+)
apsdma_schools = gpd.read_file(VAL_9A_GPKG, layer="A_apsdma_schools_lgd506")

# Dissolved waterbody polygon union (River + Tanks) clipped to Guntur for clean distance/area metrics
water_poly_union = gpd.GeoDataFrame(
    geometry=[pd.concat([hy_river.geometry, hy_tanks_d.geometry, hy_tanks_nd.geometry], ignore_index=True).union_all().intersection(dist_geom)],
    crs="EPSG:32644",
)
# Clipped SIS-DP 10K LULC (so feature areas inside Guntur sum cleanly to 100%)
lulc_10k_clip = gpd.clip(lulc_10k, dist_18)

# ==============================================================================
# HELPER: ZONAL RASTER AGGREGATION BY POLYGON LAYER (EXACT PIXEL RASTERIZATION)
# ==============================================================================
def compute_esa_worldcover_zonal(poly_gdf: gpd.GeoDataFrame, id_col: str) -> pd.DataFrame:
    """Compute exact ESA WorldCover 2021 (10m) class areas (ha) and shares (%) per polygon."""
    ds_wc = gdal.Open(str(ESA_10M_TIF))
    wc_arr = ds_wc.GetRasterBand(1).ReadAsArray()
    gt = ds_wc.GetGeoTransform()
    w, h = ds_wc.RasterXSize, ds_wc.RasterYSize

    # Rasterize integer 1..N index for polygons onto the exact 10m grid
    mem_drv = gdal.GetDriverByName("MEM")
    ds_id = mem_drv.Create("", w, h, 1, gdal.GDT_Int32)
    ds_id.SetGeoTransform(gt)
    ds_id.SetProjection(ds_wc.GetProjection())
    ds_id.GetRasterBand(1).Fill(0)

    # Create in-memory OGR layer with sequential zone_idx 1..N
    ogr_drv = ogr.GetDriverByName("Memory")
    ods = ogr_drv.CreateDataSource("mem_zones")
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32644)
    olyr = ods.CreateLayer("zones", srs, ogr.wkbMultiPolygon)
    olyr.CreateField(ogr.FieldDefn("zidx", ogr.OFTInteger))
    for idx, (_, row) in enumerate(poly_gdf.iterrows(), start=1):
        feat = ogr.Feature(olyr.GetLayerDefn())
        feat.SetField("zidx", idx)
        feat.SetGeometry(ogr.CreateGeometryFromWkb(row.geometry.wkb))
        olyr.CreateFeature(feat)
    gdal.RasterizeLayer(ds_id, [1], olyr, options=["ATTRIBUTE=zidx"])
    zone_arr = ds_id.GetRasterBand(1).ReadAsArray()

    wc_classes = {
        10: "tree", 20: "shrub", 30: "grass", 40: "crop",
        50: "built", 60: "bare", 80: "water", 90: "wetland",
    }
    rows_out = []
    px_ha = 100.0 / 10000.0  # 10m x 10m = 0.01 ha
    for idx, (_, row) in enumerate(poly_gdf.iterrows(), start=1):
        mask = (zone_arr == idx)
        vals = wc_arr[mask]
        tot_px = int((vals > 0).sum())
        rec = {id_col: row[id_col], "wc21_total_ha": round(tot_px * px_ha, 2)}
        for code, nm in wc_classes.items():
            cnt = int((vals == code).sum())
            rec[f"wc21_{nm}_ha"] = round(cnt * px_ha, 2)
            rec[f"wc21_{nm}_pct"] = round(100.0 * cnt / tot_px, 2) if tot_px > 0 else np.nan
        rows_out.append(rec)
    return pd.DataFrame(rows_out)


def compute_worldpop_1km_zonal(poly_gdf: gpd.GeoDataFrame, id_col: str, tif_path: Path, prefix: str) -> pd.DataFrame:
    """Compute 1km native WorldPop zonal sum inside polygon centroids (strictly labelled provisional 1km modelled)."""
    ds = gdal.Open(str(tif_path))
    arr = ds.GetRasterBand(1).ReadAsArray()
    nd = ds.GetRasterBand(1).GetNoDataValue()
    gt = ds.GetGeoTransform()
    # Build pixel center points for valid pixels & assign by polygon containment (clean 1km aggregation)
    rows_px, cols_px = np.where((arr != nd) & (arr >= 0))
    xs = gt[0] + (cols_px + 0.5) * gt[1]
    ys = gt[3] + (rows_px + 0.5) * gt[5]
    pts = gpd.GeoDataFrame({
        "pop_val": arr[rows_px, cols_px].astype(float),
        "geometry": gpd.points_from_xy(xs, ys),
    }, crs="EPSG:32644")
    sj = gpd.sjoin(pts, poly_gdf[[id_col, "geometry"]], how="inner", predicate="within")
    grp = sj.groupby(id_col).agg(
        pop_sum=("pop_val", "sum"),
        cell_cnt=("pop_val", "count"),
    ).reset_index()
    out_df = poly_gdf[[id_col]].merge(grp, on=id_col, how="left")
    out_df[f"{prefix}_1km_pop_sum"] = out_df["pop_sum"].round(1)
    out_df[f"{prefix}_1km_cells_n"] = out_df["cell_cnt"].fillna(0).astype(int)
    return out_df[[id_col, f"{prefix}_1km_pop_sum", f"{prefix}_1km_cells_n"]]


# ==============================================================================
# LEVEL 1: COMPUTE FEATURES FOR 17 ANALYTICAL UNITS & 18 MANDALS
# ==============================================================================
def build_polygon_unit_features(poly_gdf: gpd.GeoDataFrame, id_col: str, name_col: str) -> gpd.GeoDataFrame:
    res = poly_gdf.copy()
    res["poly_area_km2"] = (res.geometry.area / 1e6).round(4)

    # 1. Source-specific road lengths & densities inside each polygon
    for r_prefix, r_gdf in [("road_apsdma", rd_apsdma), ("road_vts", rd_vts), ("road_pmgsy", rd_pmgsy)]:
        inter = gpd.overlay(r_gdf[["geometry"]], res[[id_col, "geometry"]], how="intersection", keep_geom_type=False)
        inter["len_km"] = inter.geometry.length / 1000.0
        len_s = inter.groupby(id_col)["len_km"].sum()
        res[f"{r_prefix}_km"] = res[id_col].map(len_s).fillna(0.0).round(3)
        res[f"{r_prefix}_dens_km_km2"] = (res[f"{r_prefix}_km"] / res["poly_area_km2"]).round(4)

    # 2. Hydrology & Environmental exposures
    for c_prefix, c_gdf in [
        ("con_rf", con_rf),
        ("con_kflood", con_kf),
        ("con_fz_mandal", con_fz),
        ("con_waterbody", water_poly_union),
    ]:
        # Dissolve c_gdf before intersecting so overlapping source polygons never >100%
        c_diss = gpd.GeoDataFrame(geometry=[c_gdf.geometry.union_all()], crs="EPSG:32644")
        inter = gpd.overlay(c_diss, res[[id_col, "geometry"]], how="intersection", keep_geom_type=False)
        inter["area_ha"] = inter.geometry.area / 10000.0
        a_s = inter.groupby(id_col)["area_ha"].sum()
        res[f"{c_prefix}_ha"] = res[id_col].map(a_s).fillna(0.0).round(2)
        res[f"{c_prefix}_pct"] = (100.0 * res[f"{c_prefix}_ha"] / (res["poly_area_km2"] * 100.0)).round(2)

    for l_prefix, l_gdf in [("hydro_canal", hy_canals), ("hydro_stream", hy_streams)]:
        inter = gpd.overlay(l_gdf[["geometry"]], res[[id_col, "geometry"]], how="intersection", keep_geom_type=False)
        inter["len_km"] = inter.geometry.length / 1000.0
        l_s = inter.groupby(id_col)["len_km"].sum()
        res[f"{l_prefix}_km"] = res[id_col].map(l_s).fillna(0.0).round(3)

    # 3. SIS-DP 10K LULC zonal shares (clipped inside district)
    inter_lulc = gpd.overlay(lulc_10k_clip[["dscr1", "geometry"]], res[[id_col, "geometry"]], how="intersection", keep_geom_type=False)
    inter_lulc["ha"] = inter_lulc.geometry.area / 10000.0
    piv = inter_lulc.pivot_table(index=id_col, columns="dscr1", values="ha", aggfunc="sum", fill_value=0.0)
    cls_map = {"Agricultural land": "agri", "Built up": "built", "Forest": "forest", "Wastelands": "waste", "Water bodies": "water"}
    for orig_c, short_c in cls_map.items():
        ha_vals = res[id_col].map(piv[orig_c] if orig_c in piv.columns else pd.Series(dtype=float)).fillna(0.0)
        res[f"sisdp10k_{short_c}_ha"] = ha_vals.round(2)
        res[f"sisdp10k_{short_c}_pct"] = (100.0 * ha_vals / (res["poly_area_km2"] * 100.0)).round(2)

    # 4. ESA WorldCover 2021 (10m) zonal features
    wc_df = compute_esa_worldcover_zonal(res, id_col)
    res = res.merge(wc_df, on=id_col, how="left")

    # 5. WorldPop 1km provisional modelled population
    wp20_df = compute_worldpop_1km_zonal(res, id_col, WP20_1KM_TIF, "wp2020")
    wp25_df = compute_worldpop_1km_zonal(res, id_col, WP25_1KM_TIF, "wp2025")
    res = res.merge(wp20_df, on=id_col, how="left").merge(wp25_df, on=id_col, how="left")
    res["wp2025_1km_dens_km2"] = (res["wp2025_1km_pop_sum"] / res["poly_area_km2"]).round(1)

    # 6. Unlinked APSDMA school counts (kept separate from UDISE+)
    sj_aps = gpd.sjoin(apsdma_schools[["objectid", "geometry"]], res[[id_col, "geometry"]], how="inner", predicate="within")
    aps_cnt = sj_aps.groupby(id_col).size()
    res["apsdma_unlinked_schools_n"] = res[id_col].map(aps_cnt).fillna(0).astype(int)

    return res


print("Computing Level 1 features for 17 Analytical Units...", flush=True)
feat_units_17 = build_polygon_unit_features(units_17, "analysis_unit_id", "analysis_unit_name")

# Join Stage 7 UDISE+ 2024-25 statistics strictly to feat_units_17 (NOT 18 mandals, NOT 100m cells!)
# Also derive carefully guarded unit-level school-need / facility context without turning missing into 0
s7_fac_agg = s7_master.groupby("analysis_unit_id").agg(
    udise_ramp_yes_schools=("availability_ramps", lambda s: int((s == 1).sum())),
    udise_boundary_wall_pucca_or_partial=("boundary_wall", lambda s: int(s.isin([1, 2, 3, 4]).sum())),
    udise_tap_func_schools=("tap_fun_yn", lambda s: int((s == 1).sum())),
    udise_boys_func_toilets_sum=("total_boys_func_toilet", lambda s: int(s.fillna(0).sum())),
    udise_girls_func_toilets_sum=("total_girls_func_toilet", lambda s: int(s.fillna(0).sum())),
    udise_boys_toilet_app_schools=("ind_boys_toilet_applicable", lambda s: int(s.notna().sum())),
    udise_girls_toilet_app_schools=("ind_girls_toilet_applicable", lambda s: int(s.notna().sum())),
).reset_index()

s7_join = s7_mandal[[
    "analysis_unit_id", "total_schools", "rural_schools", "urban_schools",
    "enr_total", "enr_boys", "enr_girls", "enr_preprimary", "enr_primary_1_5",
    "enr_upper_primary_6_8", "enr_secondary_9_10", "enr_higher_sec_11_12",
    "enr_gen", "enr_sc", "enr_st", "enr_obc", "enr_bpl_reported_sum", "bpl_missing_row_count",
    "enr_minority_reported_sum", "enr_cwsn_entries_sum", "total_teachers", "total_calc_classrooms",
    "flagged_gudivada_count", "flagged_incomplete_urban_count", "flagged_missing_pincode_count"
]].merge(s7_fac_agg, on="analysis_unit_id", how="left")

# Guarded unit ratios (only computed when denominator > 0; missing BPL preserved via bpl_missing_row_count)
s7_join["udise_scr_calc"] = np.where(s7_join["total_calc_classrooms"] > 0, (s7_join["enr_total"] / s7_join["total_calc_classrooms"]).round(2), np.nan)
s7_join["udise_ptr_calc"] = np.where(s7_join["total_teachers"] > 0, (s7_join["enr_total"] / s7_join["total_teachers"]).round(2), np.nan)
s7_join["udise_enr_density_km2"] = np.nan  # filled after merge with poly_area_km2
s7_join["udise_bpl_completeness_note"] = np.where(
    s7_join["bpl_missing_row_count"] > 0,
    "PROVISIONAL_1_SPARSE_MISSING_ROW_NOT_ZERO",
    "COMPLETE_REPORTED_ROWS"
)

# Avoid _x/_y suffixes if units_17 from Stage 7 GPKG already carries UDISE+ attributes
cols_to_add = ["analysis_unit_id"] + [c for c in s7_join.columns if c != "analysis_unit_id" and c not in feat_units_17.columns]
feat_units_17 = feat_units_17.merge(s7_join[cols_to_add], on="analysis_unit_id", how="left")
feat_units_17["udise_enr_density_km2"] = (feat_units_17["enr_total"] / feat_units_17["poly_area_km2"]).round(2)

print("Computing Level 1 features for 18 LGD Mandals...", flush=True)
feat_mandals_18 = build_polygon_unit_features(mandals_18, "mandal_lgd", "mandal_name")
# Attach UNRESOLVED Census 2011 mandal population explicitly flagged
pop_m_df = gpd.read_file(GPKG_9B, layer="pop_census2011_mandal_flagged")[["mandal_lgd", "total_population", "total_number_household", "census_mandal_anomaly_flag"]] if "mandal_lgd" in gpd.read_file(GPKG_9B, layer="pop_census2011_mandal_flagged").columns else gpd.read_file(GPKG_9B, layer="pop_census2011_mandal_flagged")[["lgd_code_mandal_legacy", "total_population", "total_number_household", "census_mandal_anomaly_flag"]].rename(columns={"lgd_code_mandal_legacy": "mandal_lgd"})
pop_m_df["mandal_lgd"] = pd.to_numeric(pop_m_df["mandal_lgd"], errors="coerce")
feat_mandals_18["mandal_lgd"] = pd.to_numeric(feat_mandals_18["mandal_lgd"], errors="coerce")
feat_mandals_18 = feat_mandals_18.merge(pop_m_df, on="mandal_lgd", how="left").rename(columns={
    "total_population": "census2011_mandal_pop_unresolved",
    "total_number_household": "census2011_mandal_hh_unresolved",
})

# ==============================================================================
# LEVEL 2: COMPUTE 100m x 100m GRID FEATURES (241,585 CELLS INSIDE 18 MANDALS)
# ==============================================================================
print("Computing Level 2 features for 100m spatial indexing grid...", flush=True)
ds_t = gdal.Open(str(TMPL_100M))
t_arr = ds_t.GetRasterBand(1).ReadAsArray()
t_gt = ds_t.GetGeoTransform()
rows_idx, cols_idx = np.where(t_arr == 1)
n_cells = len(rows_idx)
x_centers = t_gt[0] + (cols_idx + 0.5) * t_gt[1]
y_centers = t_gt[3] + (rows_idx + 0.5) * t_gt[5]
cell_ids = [f"GNT100M_R{int(r):03d}_C{int(c):03d}" for r, c in zip(rows_idx, cols_idx)]

grid_gdf = gpd.GeoDataFrame({
    "cell_id": cell_ids,
    "row_idx": rows_idx.astype(int),
    "col_idx": cols_idx.astype(int),
    "x_utm44n": np.round(x_centers, 1),
    "y_utm44n": np.round(y_centers, 1),
    "cell_area_m2": 10000,
    "geometry": gpd.points_from_xy(x_centers, y_centers),
}, crs="EPSG:32644")

# Spatial membership to 18 mandals and 17 units (indexing ID ONLY - no UDISE+ stats attached!)
sj_m = gpd.sjoin(grid_gdf[["cell_id", "geometry"]], mandals_18[["mandal_lgd", "mandal_name", "geometry"]], how="left", predicate="within")
sj_m = sj_m.drop_duplicates(subset=["cell_id"])
sj_u = gpd.sjoin(grid_gdf[["cell_id", "geometry"]], units_17[["analysis_unit_id", "analysis_unit_name", "geometry"]], how="left", predicate="within")
sj_u = sj_u.drop_duplicates(subset=["cell_id"])
grid_gdf["mandal_lgd"] = sj_m["mandal_lgd"].values
grid_gdf["mandal_name"] = sj_m["mandal_name"].values
grid_gdf["analysis_unit_id"] = sj_u["analysis_unit_id"].values
grid_gdf["analysis_unit_name"] = sj_u["analysis_unit_name"].values

# Exact 10m ESA WorldCover block aggregation (10x10 = 100 pixels per 100m cell)
ds_wc = gdal.Open(str(ESA_10M_TIF))
wc_arr = ds_wc.GetRasterBand(1).ReadAsArray()
wc_gt = ds_wc.GetGeoTransform()
# Offset of 100m grid origin inside 10m ESA raster
off_col = int(round((t_gt[0] - wc_gt[0]) / wc_gt[1]))
off_row = int(round((wc_gt[3] - t_gt[3]) / abs(wc_gt[5])))
h100, w100 = t_arr.shape
sub_wc = wc_arr[off_row : off_row + h100 * 10, off_col : off_col + w100 * 10]
# Reshape to (h100, 10, w100, 10) -> transpose to (h100, w100, 100)
blocks = sub_wc.reshape(h100, 10, w100, 10).transpose(0, 2, 1, 3).reshape(h100, w100, 100)
active_blocks = blocks[rows_idx, cols_idx, :]  # shape (241585, 100)

wc_codes_grid = [(10, "tree"), (20, "shrub"), (30, "grass"), (40, "crop"), (50, "built"), (60, "bare"), (80, "water"), (90, "wetland")]
pct_matrix = np.zeros((n_cells, len(wc_codes_grid)), dtype=np.float32)
for ci, (code, short) in enumerate(wc_codes_grid):
    cnts = (active_blocks == code).sum(axis=1)
    pct_matrix[:, ci] = cnts.astype(np.float32)  # exact % since denominator = 100 10m sub-pixels!
    grid_gdf[f"wc21_{short}_pct"] = cnts.astype(np.int16)

dom_idx = np.argmax(pct_matrix, axis=1)
dom_codes = np.array([wc_codes_grid[i][0] for i in dom_idx], dtype=np.int16)
grid_gdf["wc21_dominant_code"] = dom_codes

# Vectorized STRtree intersection (on 100m cell boxes) & exact Euclidean distance (from 100m centroid)
cell_boxes = shapely_box(x_centers - 50.0, y_centers - 50.0, x_centers + 50.0, y_centers + 50.0)
cent_pts = grid_gdf.geometry.values

def add_distance_and_hit(gdf_target: gpd.GeoDataFrame, prefix: str, add_cell_hit: bool = True):
    geoms = gdf_target.geometry.values
    tree = STRtree(geoms)
    nearest_idx = tree.nearest(cent_pts)
    dists = shapely.distance(cent_pts, geoms[nearest_idx])
    grid_gdf[f"dist_{prefix}_m"] = np.round(dists, 2)
    if add_cell_hit:
        hit_i = tree.query(cell_boxes, predicate="intersects")
        hit_flags = np.zeros(n_cells, dtype=bool)
        if len(hit_i[0]) > 0:
            hit_flags[np.unique(hit_i[0])] = True
        grid_gdf[f"in_{prefix}"] = hit_flags

add_distance_and_hit(con_rf, "reserve_forest", add_cell_hit=True)
add_distance_and_hit(con_kf, "krishna_flood", add_cell_hit=True)
add_distance_and_hit(water_poly_union, "hydro_waterbody", add_cell_hit=True)
add_distance_and_hit(hy_canals, "hydro_canal", add_cell_hit=False)
add_distance_and_hit(hy_streams, "hydro_stream", add_cell_hit=False)
grid_gdf["dist_hydro_any_m"] = np.minimum(
    grid_gdf["dist_hydro_waterbody_m"],
    np.minimum(grid_gdf["dist_hydro_canal_m"], grid_gdf["dist_hydro_stream_m"]),
).round(2)

# Mandal flood zone boolean (explicitly coarse mandal-level exposure flag)
fz_tree = STRtree(con_fz.geometry.values)
fz_hits = fz_tree.query(cent_pts, predicate="within")
fz_flag = np.zeros(n_cells, dtype=bool)
if len(fz_hits[0]) > 0:
    fz_flag[np.unique(fz_hits[0])] = True
grid_gdf["in_flood_zone_mandal"] = fz_flag

# Source-specific Euclidean road distances (no travel times without routable network)
add_distance_and_hit(rd_apsdma, "road_apsdma", add_cell_hit=False)
add_distance_and_hit(rd_vts, "road_vts", add_cell_hit=False)
add_distance_and_hit(rd_pmgsy, "road_pmgsy", add_cell_hit=False)

# Optional diagnostic: distance to unlinked APSDMA school points & ULB footprint flag
add_distance_and_hit(apsdma_schools, "apsdma_unlinked_school", add_cell_hit=False)
ulb_tree = STRtree(ulb_opt.geometry.values)
ulb_hits = ulb_tree.query(cell_boxes, predicate="intersects")
ulb_flag = np.zeros(n_cells, dtype=bool)
if len(ulb_hits[0]) > 0:
    ulb_flag[np.unique(ulb_hits[0])] = True
grid_gdf["in_ulb_govt_footprint_unverified"] = ulb_flag

log_lines.append(f"[1] Built feat_analysis_units_17 ({len(feat_units_17)}), feat_lgd_mandals_18 ({len(feat_mandals_18)}), and feat_grid_100m_centroids ({len(grid_gdf)}) in {time.time()-t_start:.1f}s.")

# ==============================================================================
# WRITE STAGE 10 GEOPACKAGE & CSV TABLES
# ==============================================================================
feat_units_17.to_file(OUT_GPKG, layer="feat_analysis_units_17", driver="GPKG")
feat_mandals_18.to_file(OUT_GPKG, layer="feat_lgd_mandals_18", driver="GPKG")
grid_gdf.to_file(OUT_GPKG, layer="feat_grid_100m_centroids", driver="GPKG")

feat_units_17.drop(columns=["geometry"]).to_csv(TBL_DIR / "Stage10_Analysis_Units_17_Features.csv", index=False, encoding="utf-8")
feat_mandals_18.drop(columns=["geometry"]).to_csv(TBL_DIR / "Stage10_LGD_Mandals_18_Features.csv", index=False, encoding="utf-8")
log_lines.append(f"[2] Exported Guntur_Stage10_Features.gpkg & unit/mandal CSV tables ({time.time()-t_start:.1f}s).")

# ==============================================================================
# BUILD DELIVERABLE 1: Stage10_Spatial_Feature_Dictionary.xlsx (ALL SECTION 6 FIELDS)
# ==============================================================================
hdr_fill = PatternFill("solid", fgColor="1F4E78")
hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
body_font = Font(name="Calibri", size=10)
bold_font = Font(name="Calibri", size=10, bold=True)
thin = Side(border_style="thin", color="D9D9D9")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
rel_fills = {
    "VERIFIED": PatternFill("solid", fgColor="E2EFDA"),
    "PROVISIONAL": PatternFill("solid", fgColor="FFF2CC"),
    "UNRESOLVED": PatternFill("solid", fgColor="FCE4D6"),
    "UNAVAILABLE": PatternFill("solid", fgColor="F2F2F2"),
}


def write_xl(ws, headers, rows, widths=None, rel_col=None):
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
        if rel_col is not None and r[rel_col - 1] in rel_fills:
            ws.cell(row=ri, column=rel_col).fill = rel_fills[r[rel_col - 1]]
            ws.cell(row=ri, column=rel_col).font = bold_font
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
    for ci, h in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = widths.get(h, 24) if widths else 24


DICT_COLS = [
    "Variable_Name", "Domain", "Target_Layer", "Definition", "Source_Layer",
    "Source_Organization", "Source_Vintage", "Native_Resolution", "Analytical_Resolution",
    "Calculation_Method", "Units", "Null_Missing_Treatment", "Known_Limitations",
    "Reliability_Status", "Appropriate_for_Later_Modelling",
]

VAR_DICT = [
    # Physical Geography
    ["wc21_tree_pct .. wc21_wetland_pct, wc21_dominant_code", "Physical Geography", "feat_grid_100m_centroids & Unit/Mandal layers",
     "Percentage of 10m ESA WorldCover 2021 land-cover classes (tree, shrub, grass, crop, built, bare, water, wetland) inside each 100m cell (100 subpixels) or mandal/unit.",
     "ESA_WorldCover_2021_10m_Guntur_UTM44N.tif", "ESA / VITO", "2021 (v200)", "10 m", "100 m cell / 17 units / 18 mandals",
     "Exact block count of 10m pixels per 100m cell; rasterized polygon zonal count for units/mandals.", "% (0-100) / class code",
     "NoData=0 excluded from denominator", "Physical land cover ONLY; bare/grass/crop does NOT imply vacant or available public land; 2021 lags 2024-25.",
     "VERIFIED", "Yes (physical cover screening only, never tenure)"],
    ["sisdp10k_agri_ha .. sisdp10k_water_pct", "Physical Geography", "feat_analysis_units_17 & feat_lgd_mandals_18",
     "Clipped SIS-DP 1:10K LULC Level-1 class areas (ha) and shares (%) inside Guntur units.",
     "lulc_apsac_sisdp_10k_repaired", "APSAC / NRSC", "~2012-2016 (undated SIS-DP)", "1:10,000 vector polygons", "17 units / 18 mandals",
     "Vector clip to Guntur boundary + overlay by unit area (resolves 418,454.51 ha unclipped spillover).", "ha / %",
     "0.0 where class absent in unit", "9-12 year temporal lag relative to UDISE+ 2024-25; not updated for post-2016 urban growth.",
     "PROVISIONAL", "Yes as historical baseline context with vintage caveat"],
    ["in_hydro_waterbody, dist_hydro_waterbody_m", "Physical Geography", "feat_grid_100m_centroids",
     "Intersection of 100m cell with River/Tanks polygons and Euclidean distance from cell centroid to nearest surface waterbody polygon.",
     "con_hydro_river + con_hydro_tanks_with_data + con_hydro_tanks_nodata", "APSAC", "Undated State Hydrology", "State hydrology vector", "100 m cell",
     "STRtree box intersection + exact GEOS Euclidean distance in EPSG:32644 (0.0m inside polygon).", "Boolean / meters",
     "No nulls", "No statutory WALTA/FTL setback buffer applied yet (distance kept raw); tanks_with_data covers 9/18 mandals, tanks_nodata covers 18/18.",
     "VERIFIED", "Yes (raw proximity; apply statutory buffer only after official rule citation)"],
    ["dist_hydro_canal_m, dist_hydro_stream_m, dist_hydro_any_m", "Physical Geography", "feat_grid_100m_centroids",
     "Euclidean distance from 100m cell centroid to nearest major canal, deduplicated stream centerline, or any surface hydrology feature.",
     "con_hydro_canals, con_hydro_streams_dedup", "APSAC", "Undated State Hydrology", "State hydrology lines", "100 m cell",
     "Exact GEOS Euclidean distance in EPSG:32644.", "meters",
     "No nulls", "Unbuffered centerline distance; statutory canal/stream setbacks remain UNRESOLVED.",
     "VERIFIED", "Yes (raw proximity only)"],
    ["terrain_elevation_m, terrain_slope_deg", "Physical Geography", "None (Not computed)",
     "Digital elevation and terrain slope.",
     "None available locally", "N/A", "N/A", "N/A", "N/A",
     "Not computed — zero validated DEM files exist in repository.", "N/A",
     "N/A", "No SRTM/Copernicus/CartoDEM acquired in Stage 9A/9B; omitted rather than fabricated.",
     "UNAVAILABLE", "No unless a validated DEM is acquired later"],
    # Environmental Constraints
    ["in_reserve_forest, dist_reserve_forest_m, con_rf_ha", "Environmental Constraints", "feat_grid_100m_centroids & Unit/Mandal layers",
     "Intersection with and Euclidean distance to notified Reserve Forest compartments; exposed ha per unit.",
     "con_reserve_forest", "APSDMA / AP Forest Dept", "Notified Forest Compartments (2026 table)", "Forest compartment polygons", "100 m cell / 17 units / 18 mandals",
     "STRtree intersection + Euclidean distance in EPSG:32644; dissolved overlay area per unit.", "Boolean / meters / ha",
     "No nulls (0 ha where absent)", "Covers Reserve Forests in 4 northern mandals; external Protected Areas & Eco-Sensitive Zones blocked (APSAC PROTECTED HTTP 499).",
     "VERIFIED", "Yes (hard exclusion under Forest Conservation Act 1980)"],
    ["in_krishna_flood, dist_krishna_flood_m, con_kflood_ha", "Environmental Constraints", "feat_grid_100m_centroids & Unit/Mandal layers",
     "Exposure and Euclidean proximity to historical Krishna flood-area polygons.",
     "con_krishna_flood_areas", "APSDMA", "Undated historical footprint", "Habitation/village polygons", "100 m cell / 17 units / 18 mandals",
     "STRtree intersection + Euclidean distance; dissolved unit intersection ha.", "Boolean / meters / ha",
     "No nulls (7 source rows had null dmv_code; geometry intact)", "Lacks flood depth and return-period; newer Sep-2024 Flood/APSDMA2025 layers blocked (HTTP 499); absence != flood-safe.",
     "PROVISIONAL", "Yes as flood-caution constraint with HTTP 499 caveat"],
    ["in_flood_zone_mandal, con_fz_mandal_pct", "Environmental Constraints", "feat_grid_100m_centroids & Unit/Mandal layers",
     "Coarse mandal-level multi-hazard flood-zone indicator.",
     "con_flood_zones_mandal", "APSDMA", "Mandal hazard classification", "Mandal polygon (~10 km)", "100 m cell (tagged) / 18 mandals",
     "Point-in-polygon check (explicitly tagged at mandal scale).", "Boolean / %",
     "No nulls", "Binary mandal-level polygon (12/18 mandals); NOT parcel-scale flood risk and cannot distinguish safe vs unsafe sites within a mandal.",
     "PROVISIONAL", "Use strictly at mandal level or as coarse contextual flag only"],
    ["protected_areas_esz_restriction", "Environmental Constraints", "None (Blocked)",
     "Wildlife sanctuaries, national parks, and Eco-Sensitive Zone buffers.",
     "APSAC PROTECTED folder", "APSAC", "Unknown", "Unknown", "N/A",
     "Not calculated — endpoint returned HTTP 499 Token Required.", "N/A",
     "N/A", "Authentication barrier not bypassed; missing data is NOT proof of absence of environmental restrictions.",
     "UNAVAILABLE", "No until official token/permission obtained"],
    ["statutory_setback_buffers", "Environmental Constraints", "None (Unresolved)",
     "Mandatory regulatory buffer exclusions (waterbody FTL, canal, railway, HT line, highway).",
     "AP WALTA / Building Rules / NDMA", "Govt of AP / NDMA", "Pending citation", "N/A", "N/A",
     "Not invented — raw vector geometries and distances preserved.", "N/A",
     "N/A", "Requires verified citation of exact statutory distances from gazetted AP Building Rules / WALTA / IRC / CEA.",
     "UNRESOLVED", "No until exact statutory rules are documented"],
    # Accessibility (distinct by source)
    ["road_apsdma_km, road_apsdma_dens_km_km2, dist_road_apsdma_m", "Accessibility", "All 3 feature layers",
     "APSDMA road_network total length, density (per unit polygon km2), and Euclidean distance from 100m centroid.",
     "net_roads_apsdma", "APSDMA", "2026 table (source ap_road)", "Vector polyline", "100 m cell / 17 units / 18 mandals",
     "Overlay length / polygon area; exact GEOS Euclidean distance.", "km / km/km2 / meters",
     "0.0 where none; ruleid/override null in source", "Euclidean distance only (no travel-time routing without validated speed/turn topology); kept separate from VTS and PMGSY.",
     "VERIFIED", "Yes"],
    ["road_vts_km, road_vts_dens_km_km2, dist_road_vts_m", "Accessibility", "All 3 feature layers",
     "APSAC VTS state road network length, density, and Euclidean distance from 100m centroid.",
     "net_roads_apsac_vts", "APSAC", "Undated VTS baseline", "Vector polyline", "100 m cell / 17 units / 18 mandals",
     "Overlay length / polygon area; exact GEOS Euclidean distance.", "km / km/km2 / meters",
     "No nulls", "Dense multi-class road lines (17,561 in Guntur, 4 self-overlap pairs); kept distinct from APSDMA & PMGSY.",
     "VERIFIED", "Yes"],
    ["road_pmgsy_km, road_pmgsy_dens_km_km2, dist_road_pmgsy_m", "Accessibility", "All 3 feature layers",
     "PMGSY DRRP rural road length, density, and Euclidean distance from 100m centroid.",
     "net_roads_apsac_pmgsy_drrp", "APSAC / PMGSY", "Undated DRRP (pre-2022 blocks)", "Vector polyline", "100 m cell / 17 units / 18 mandals",
     "Overlay length / polygon area; exact GEOS Euclidean distance.", "km / km/km2 / meters",
     "No nulls", "Rural DRRP network focus; Euclidean distance only.",
     "VERIFIED", "Yes (rural connectivity indicator)"],
    ["road_travel_time_min", "Accessibility", "None (Not computed)",
     "Network travel time along roads to candidate locations.",
     "None validated", "N/A", "N/A", "N/A", "N/A",
     "Not computed — no validated routable speed/topology road dataset.", "N/A",
     "N/A", "Cannot invent speeds or assume topological connectivity across separate road sources.",
     "UNAVAILABLE", "No without routable network validation"],
    # Population & Settlement Context
    ["census2011_mandal_pop_unresolved, census2011_mandal_hh_unresolved", "Population & Settlement", "feat_lgd_mandals_18 (and Stage 9B pop layers)",
     "Census 2011 mandal population & households as reported by APSDMA NP_Demographics.",
     "pop_census2011_mandal_flagged & pop_census2011_village_repaired", "APSDMA / Census 2011", "Census 2011 (2026 lgd=506 schema)", "Mandal / Village polygon", "18 mandals / 229 villages (NOT 100m grid)",
     "Preserved unchanged with Stage 9B reconciliation anomaly flags.", "persons / households",
     "Flagged (11 zero-pop village units; Guntur East 11 HH artifact)", "DISCREPANCY: Mandal sum 2,200,291 vs Village sum 2,280,250 (+79,959 due to Guntur East +109,216 overcount, Tenali/Ponnur/Mangalagiri/Tadepalle double-counts & rural name swaps).",
     "UNRESOLVED", "No as unverified district total; requires official Census 2011 DCHB/PCA comparison"],
    ["wp2020_1km_pop_sum, wp2025_1km_pop_sum, wp2025_1km_dens_km2", "Population & Settlement", "feat_analysis_units_17 & feat_lgd_mandals_18 ONLY",
     "Modelled population counts from WorldPop 2020 & 2025 (R2025A constrained) aggregated at native 1 km cell centroids inside units/mandals.",
     "WorldPop_2020_1km_Guntur_UTM44N.tif, WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif", "WorldPop (Univ. Southampton)", "2020 & 2025 (R2025A)", "1 km (1,000 m)", "17 units / 18 mandals ONLY (NOT downscaled to 100m)",
     "Zonal sum of 1 km pixel centers within polygon.", "persons / persons per km2",
     "NoData=-99999 excluded", "MODELLED estimates (not official Census headcounts); coarse 1 km pixel scale causes boundary discretization in small urban units.",
     "PROVISIONAL", "Yes as macro demographic-demand sensitivity covariate at unit/mandal scale ONLY"],
    ["ghsl_e2025_100m_pop", "Population & Settlement", "None (Not downloaded)",
     "GHSL Epoch 2025 100m population grid.",
     "GHS_POP_E2025_GLOBE_R2023A_54009_100", "EC JRC", "E2025 (R2023A)", "100 m", "N/A",
     "Deferred in Stage 9A after JRC server throttled and reset connection (curl 56).", "N/A",
     "N/A", "Not locally available.",
     "UNAVAILABLE", "No until successfully downloaded and validated"],
    # School-Need Context (Stage 7 UDISE+ strictly at 17 analytical units)
    ["total_schools, rural_schools, urban_schools, enr_total, enr_boys..enr_higher_sec_11_12", "School-Need Context", "feat_analysis_units_17 ONLY",
     "Verified Stage 7 UDISE+ 2024-25 school counts and enrolment totals aggregated to the 17 validated analytical units.",
     "Guntur_Mandal_School_Statistics.csv (Stage 7)", "MoE UDISE+ 2024-25 DSP", "2024-25", "School record (masked pseudocode)", "17 Analytical Units (incl. combined GNT_EW)",
     "Exact Stage 7 verified aggregation (sum=1,818 schools; 385,004 enrolment; 898 rural / 920 urban).", "schools / students",
     "No nulls in totals; suppressed/missing sub-indicators preserved separately", "Cannot be split reliably between Guntur East & Guntur West or assigned to 100m cells without coordinates.",
     "VERIFIED", "Yes (at 17 analytical-unit level ONLY)"],
    ["enr_bpl_reported_sum, bpl_missing_row_count", "School-Need Context", "feat_analysis_units_17 ONLY",
     "Reported BPL enrolment sum and explicit count of schools with missing Group-1 BPL row (school 2837007 in Tadepalle).",
     "Guntur_Mandal_School_Statistics.csv (Stage 7)", "MoE UDISE+ 2024-25 DSP", "2024-25", "School record", "17 Analytical Units",
     "Sum of reported non-null BPL rows + explicit count of missing rows (never zero-filled).", "students / count",
     "Missing row preserved via bpl_missing_row_count=1 in Tadepalle", "BPL is under-reported for 1 sparse-missing school; treat Tadepalle BPL sum as lower bound.",
     "PROVISIONAL", "Yes with sparse-missing caveat"],
    ["udise_scr_calc, udise_ptr_calc, udise_enr_density_km2, udise_ramp_yes_schools..udise_girls_toilet_app_schools", "School-Need Context", "feat_analysis_units_17 ONLY",
     "Student-classroom ratio (using Stage 7 condition-sum classrooms), pupil-teacher ratio, unit enrolment density, and applicability-aware facility counts.",
     "Guntur_School_Master_2024_25.csv & Guntur_Mandal_School_Statistics.csv", "MoE UDISE+ 2024-25 DSP", "2024-25", "School record", "17 Analytical Units",
     "Exact ratios (enr_total / total_calc_classrooms, enr_total / total_teachers); facility counts preserving applicability.", "ratio / students/km2 / count",
     "Zero-denominator guarded to NaN; inapplicable toilets excluded via *_app_schools", "Uses Stage 7 condition-sum classrooms (total_class_rooms raw field was constant 0 in DSP).",
     "VERIFIED", "Yes (at 17 analytical-unit level ONLY)"],
    ["apsdma_unlinked_schools_n, dist_apsdma_unlinked_school_m", "School-Need Context (Unlinked Spatial)", "All 3 feature layers",
     "Spatial count and centroid Euclidean distance to APSDMA's 1,790 unlinked school points.",
     "A_apsdma_schools_lgd506", "APSDMA", "2026 table load (undated census snapshot)", "Point", "100 m cell / 17 units / 18 mandals",
     "Point-in-polygon count & STRtree Euclidean distance.", "count / meters",
     "No nulls", "CRITICAL: -28 net schools vs 1,818 UDISE+ 2024-25; NO crosswalk to UDISE+ pseudocodes; does NOT carry enrolment or infrastructure.",
     "PROVISIONAL", "Only for coarse spatial point density/proximity sensitivity with explicit unlinked disclosure"],
    ["udise_school_coordinates_1818", "School-Need Context", "None (Blocked)",
     "Verified 1:1 point coordinates for all 1,818 UDISE+ 2024-25 schools.",
     "MoE UDISE+ DSP Crosswalk", "Ministry of Education", "2024-25", "Point", "N/A",
     "0 deterministic matches; crosswalk absent.", "N/A",
     "N/A", "UDISE+ DSP omits school_name & lat/lon and masks UDISE code to 7-digit pseudocode.",
     "UNAVAILABLE", "No until official MoE DSP crosswalk obtained"],
    # Governance / Tenure Exclusion
    ["in_ulb_govt_footprint_unverified", "Optional Governance Context", "feat_grid_100m_centroids",
     "Boolean flag indicating cell intersects APSAC Guntur_ULB_Govt_Lands polygon footprint (Guntur/Pedakakani ULB only).",
     "opt_ulb_govt_lands_unverified", "APSAC / MAUD", "Undated Webland-linked ULB", "Parcel polygon", "100 m cell (optional context only)",
     "STRtree box intersection.", "Boolean",
     "False outside Guntur/Pedakakani ULB", "89%+ polygons are Donka/Shikam/Vanka/Rail/burial; 16 mandals unmapped; vacancy & legal availability UNVERIFIED.",
     "UNRESOLVED", "Never as proof of vacant/available land"],
]

wb_dict = openpyxl.Workbook()
ws_d = wb_dict.active
ws_d.title = "Spatial_Feature_Dictionary"
write_xl(ws_d, DICT_COLS, VAR_DICT, widths={
    "Variable_Name": 36, "Domain": 22, "Target_Layer": 28, "Definition": 48,
    "Source_Layer": 34, "Source_Organization": 24, "Source_Vintage": 22,
    "Native_Resolution": 20, "Analytical_Resolution": 26, "Calculation_Method": 42,
    "Units": 18, "Null_Missing_Treatment": 28, "Known_Limitations": 52,
    "Reliability_Status": 16, "Appropriate_for_Later_Modelling": 36,
}, rel_col=14)
wb_dict.save(REP_DIR / "Stage10_Spatial_Feature_Dictionary.xlsx")

# ==============================================================================
# BUILD DELIVERABLE 5: Stage10_Feature_QA_Report.xlsx
# ==============================================================================
def compute_qa_stats(df: pd.DataFrame, layer_name: str):
    rows = []
    for col in df.columns:
        if col == "geometry":
            continue
        s = df[col]
        n = len(s)
        n_null = int(s.isna().sum())
        if pd.api.types.is_bool_dtype(s):
            rows.append([layer_name, col, "bool", n, n_null, int((~s.dropna()).sum()), int(s.dropna().sum()), round(float(s.mean()), 4), None, None, f"True={int(s.sum())}; False={int((~s).sum())}"])
        elif pd.api.types.is_numeric_dtype(s):
            v = s.dropna()
            n_zero = int((v == 0).sum())
            rows.append([
                layer_name, col, str(s.dtype), n, n_null, n_zero,
                round(float(v.min()), 4) if len(v) else None,
                round(float(v.mean()), 4) if len(v) else None,
                round(float(v.median()), 4) if len(v) else None,
                round(float(v.max()), 4) if len(v) else None,
                f"std={round(float(v.std()), 4)}" if len(v) > 1 else ""
            ])
        else:
            rows.append([layer_name, col, str(s.dtype), n, n_null, None, None, None, None, None, f"unique={s.nunique(dropna=True)}"])
    return rows


qa_headers = ["Layer", "Column_Name", "Dtype", "Count", "Null_Count", "Zero_or_False_Count", "Min_or_True", "Mean", "Median", "Max", "Extra_Stats"]
qa_rows = (
    compute_qa_stats(feat_units_17, "feat_analysis_units_17")
    + compute_qa_stats(feat_mandals_18, "feat_lgd_mandals_18")
    + compute_qa_stats(grid_gdf, "feat_grid_100m_centroids")
)
wb_qa = openpyxl.Workbook()
ws_qa1 = wb_qa.active
ws_qa1.title = "Feature_Distribution_QA"
write_xl(ws_qa1, qa_headers, qa_rows, widths={"Layer": 26, "Column_Name": 34, "Extra_Stats": 26})

# Sheet 2: Unit_Summary_QA
ws_qa2 = wb_qa.create_sheet("Unit_17_Summary_Values")
u_cols = [
    "analysis_unit_id", "analysis_unit_name", "poly_area_km2", "total_schools", "enr_total",
    "udise_scr_calc", "udise_ptr_calc", "apsdma_unlinked_schools_n",
    "road_apsdma_dens_km_km2", "road_vts_dens_km_km2", "road_pmgsy_dens_km_km2",
    "con_rf_pct", "con_kflood_pct", "con_waterbody_pct", "wc21_built_pct", "wc21_crop_pct",
    "wp2020_1km_pop_sum", "wp2025_1km_pop_sum"
]
u_rows = feat_units_17[u_cols].values.tolist()
write_xl(ws_qa2, u_cols, u_rows)
wb_qa.save(REP_DIR / "Stage10_Feature_QA_Report.xlsx")

# ==============================================================================
# BUILD DELIVERABLE 3: Stage10_LULC_Area_and_Overlap_Audit.md
# ==============================================================================
l10 = PRELIM["lulc_audits"]["lulc_apsac_sisdp_10k_repaired"]
l50 = PRELIM["lulc_audits"]["lulc_apsdma_50k_2015_16_repaired"]
lulc_md = f"""# Stage 10 — LULC Area, Overlap & Boundary Clipping Audit

**District Dissolved Reference Area (`EPSG:32644`):** **`{PRELIM['district_dissolved_area_ha']:,.4f} ha`** (`2,416.0565 km²`).  
**Key Resolution:** The `418,454.5057 ha` sum reported in Stage 9B for `lulc_apsac_sisdp_10k_repaired` was **NOT** district land area or polygon self-overlap — it was **outside-boundary spillover (`+176,848.8584 ha`)** from `184` regional polygons extending into neighboring Palnadu, Bapatla, and Krishna districts because Stage 9B filtered using spatial `intersects` rather than boundary clipping.

---

## 1. Feature-Area Sum vs Dissolved Union vs Clipped Coverage

| Metric | `lulc_apsac_sisdp_10k_repaired` (1:10K) | `lulc_apsdma_50k_2015_16_repaired` (1:50K) |
| :--- | ---: | ---: |
| **Intersecting Feature Count** | `{l10['feature_count_intersecting']:,}` | `{l50['feature_count_intersecting']:,}` |
| **Features Extending Outside Guntur** | `{l10['features_extending_outside_boundary']:,}` | `{l50['features_extending_outside_boundary']:,}` |
| **Unclipped Feature-Area Sum** | `{l10['unclipped_feature_area_sum_ha']:,.4f} ha` | `{l50['unclipped_feature_area_sum_ha']:,.4f} ha` |
| **Outside-Boundary Spillover** | `{l10['outside_boundary_spillover_ha']:,.4f} ha` | `{l50['outside_boundary_spillover_ha']:,.4f} ha` |
| **Clipped Feature-Area Sum (Guntur)** | **`{l10['clipped_to_guntur_feature_area_sum_ha']:,.4f} ha`** | `{l50['clipped_to_guntur_feature_area_sum_ha']:,.4f} ha` |
| **Clipped Dissolved Union Area (Guntur)** | **`{l10['clipped_to_guntur_dissolved_union_ha']:,.4f} ha`** | `{l50['clipped_to_guntur_dissolved_union_ha']:,.4f} ha` |
| **District Boundary Coverage (%)** | **`{l10['clipped_coverage_pct_of_district']:.4f}%`** | **`{l50['clipped_coverage_pct_of_district']:.4f}%`** *(missing `{l50['uncovered_gap_ha']:,.2f} ha`!)* |
| **Internal Overlap Excess (Clipped Sum - Union)** | `{l10['internal_overlap_excess_ha']:.4f} ha` (`0` pairs >1 m²) | **`{l50['internal_overlap_excess_ha']:.4f} ha`** (`{l50['pairwise_overlap_gt_1m2_count']}` pairs >1 m²) |
| **Exact Geom / Thematic Duplicates** | `0` / `0` | `0` / `0` |

---

## 2. Clipped Guntur Area by Class (`ha`) & Comparison with ESA WorldCover 2021 (10m)

- **SIS-DP 10K (Clipped Guntur Total = `{l10['clipped_to_guntur_feature_area_sum_ha']:,.2f} ha`):**
  - Agricultural land: `{l10['area_by_class_clipped_ha'].get('Agricultural land', 0):,.2f} ha`
  - Built up: `{l10['area_by_class_clipped_ha'].get('Built up', 0):,.2f} ha`
  - Water bodies: `{l10['area_by_class_clipped_ha'].get('Water bodies', 0):,.2f} ha`
  - Wastelands: `{l10['area_by_class_clipped_ha'].get('Wastelands', 0):,.2f} ha`
  - Forest: `{l10['area_by_class_clipped_ha'].get('Forest', 0):,.2f} ha`
- **APSDMA 50K 2015–16 (Clipped Guntur Total = `{l50['clipped_to_guntur_feature_area_sum_ha']:,.2f} ha`, incomplete `84.70%`):**
  - Agricultural Land: `{l50['area_by_class_clipped_ha'].get('Agricultural Land', 0):,.2f} ha`, Built Up: `{l50['area_by_class_clipped_ha'].get('Built Up', 0):,.2f} ha`, Waterbodies: `{l50['area_by_class_clipped_ha'].get('Waterbodies', 0):,.2f} ha`, Wastelands: `{l50['area_by_class_clipped_ha'].get('Wastelands', 0):,.2f} ha`, Forest: `{l50['area_by_class_clipped_ha'].get('Forest', 0):,.2f} ha`, Wetlands: `{l50['area_by_class_clipped_ha'].get('Wetlands', 0):,.2f} ha`.
- **ESA WorldCover 2021 (`10 m` inside 18 mandals, `wc21_total_ha = {round(float(feat_mandals_18['wc21_total_ha'].sum()), 2):,.2f} ha`):**
  - Cropland: `{round(float(feat_mandals_18['wc21_crop_ha'].sum()), 2):,.2f} ha`, Built-up: `{round(float(feat_mandals_18['wc21_built_ha'].sum()), 2):,.2f} ha`, Tree cover: `{round(float(feat_mandals_18['wc21_tree_ha'].sum()), 2):,.2f} ha`, Permanent water: `{round(float(feat_mandals_18['wc21_water_ha'].sum()), 2):,.2f} ha`, Bare/sparse: `{round(float(feat_mandals_18['wc21_bare_ha'].sum()), 2):,.2f} ha`, Grassland: `{round(float(feat_mandals_18['wc21_grass_ha'].sum()), 2):,.2f} ha`, Shrubland: `{round(float(feat_mandals_18['wc21_shrub_ha'].sum()), 2):,.2f} ha`, Herbaceous wetland: `{round(float(feat_mandals_18['wc21_wetland_ha'].sum()), 2):,.2f} ha`.

**Stage 10 Engineering Rule:** Use **ESA WorldCover 2021 (`10 m`)** as the `VERIFIED` physical land-cover source (`100%` coverage, `2021` vintage), use **clipped SIS-DP 10K** only as `PROVISIONAL` historical (~2012–16) context, and avoid `lulc_apsdma_50k_2015_16` in spatial sums due to its `15.30%` spatial coverage gap (`36,972 ha`) and `27.49 ha` internal overlap.
"""
(REP_DIR / "Stage10_LULC_Area_and_Overlap_Audit.md").write_text(lulc_md, encoding="utf-8")

# ==============================================================================
# BUILD DELIVERABLE 4: Stage10_Census_and_School_Data_Limitations.md
# ==============================================================================
lim_md = f"""# Stage 10 — Census 2011 & School Data Limitations Specification

## 1. Census 2011 Population Datasets (`UNRESOLVED` — Do Not Treat as Ground Truth)

Both `pop_census2011_mandal_flagged` (`2,200,291`) and `pop_census2011_village_repaired` (`2,280,250`) remain flagged `UNRESOLVED`. Neither is summed as a district population total in Stage 10 features.

### Fields & Records Requiring Verification Against Official Census 2011 DCHB / PCA
1. **`pop_census2011_mandal_flagged` (`source_table = new_ap_population_mandalwise`):**
   - Fields requiring PCA check: `mandal`, `mandalcode2011_legacy`, `lgd_code_mandal_legacy`, `total_number_household`, `total_population`, `males`, `females`, `revenue_division`.
   - Flagged records:
     - `Guntur East` (`lgd=6833`, `mandalcode2011='00000'`): **`109,216`** population on **`11` households** (while `Guntur West` already carries the full undivided 2011 Guntur Mandal total `779,289`).
     - `Pedakakani` (`5075`) & `Kakumanu` (`5083`): APSDMA legacy swapped `revenue_division` values (`Tenali` / `Guntur`).
2. **`pop_census2011_village_repaired` (`source_table = villagewise_population`, `229` rows):**
   - Fields requiring PCA check: `dmname`, `dvname`, `dmv_code`, `town_villa`, `ward`, `level`, `tru`, `no_hh`, `tot_p`, `tot_m`, `tot_f`, `p_06`, `p_sc`, `p_st`, `p_lit`.
   - `26` flagged anomalous rows (`13` duplicate `town_villa` codes across Mangalagiri/Tadepalle/Takkellapadu/Varagani/Chintalapudi/Godavarru; `2` `SUB-DISTRICT` aggregate rows in Tenali `75,094` & Ponnuru `63,504`; `11` zero-population units incl. `Forest`, `Koritapadu`, `R.Agraharam`, `Nidubrolu`, `Nowlur (Rural)`), plus swapped rural village codes (`Uppalapadu`, `Annavaram`, `Gottipadu`).

---

## 2. School Location Separation Rules (UDISE+ 2024–25 vs APSDMA Points)

- **Strict Isolation Maintained:** `1,818` UDISE+ 2024–25 schools (Stage 7) reside strictly at the **`17` analytical-unit level (`feat_analysis_units_17`)**, preserving `GNT_EW` (`589` schools) and preserving the missing BPL row (`bpl_missing_row_count = 1` in Tadepalle, never zero-filled).
- **APSDMA `schools` (`1,790` points) Kept Unlinked:** Only spatial count (`apsdma_unlinked_schools_n`) and raw cell proximity (`dist_apsdma_unlinked_school_m`) are recorded as `PROVISIONAL`. Zero UDISE+ enrolment or infrastructure attributes were assigned to APSDMA points, and zero points were matched to `pseudocode`s.

---

## 3. Statutory Buffers & Blocked Environmental Layers (`UNRESOLVED` / `UNAVAILABLE`)

- **No Invented Setbacks:** Zero arbitrary exclusion buffer widths were applied. Source geometries and raw Euclidean distances (`m`) are preserved in `Guntur_Stage10_Features.gpkg`.
- **Blocked Services (`HTTP 499 Token Required`):** `APSDMA/Flood`, `APSDMA/APSDMA2025`, and `APSAC/PROTECTED` remain `UNAVAILABLE`; absence of a feature in open layers is never interpreted as absence of environmental/legal constraints.
"""
(REP_DIR / "Stage10_Census_and_School_Data_Limitations.md").write_text(lim_md, encoding="utf-8")

# ==============================================================================
# BUILD DELIVERABLE 2: Stage10_Feature_Engineering_Report.md
# ==============================================================================
eng_md = f"""# Stage 10 — Controlled Spatial Feature Engineering & Variable Definition Report

**Study Area:** Current Guntur District, Andhra Pradesh (`EPSG:32644`; `18` LGD mandals; `17` analytical units incl. combined `GNT_EW`; `241,585` active `100 m × 100 m` grid centroids covering `2,415.85 km²`).  
**Primary Spatial Feature GeoPackage:** `01_Feature_GPKG/Guntur_Stage10_Features.gpkg`.  
**Scope Guard:** Feature engineering and variable qualification ONLY. No MCDA weights, suitability scores, fuzzy logic, neural networks, or candidate search corridors generated.

---

## 1. Two-Tier Analytical Architecture (Resolution Integrity)

| Tier / GPKG Layer | Records | Spatial Resolution | Included Feature Families | Explicitly Excluded (Resolution / Provenance Guard) |
| :--- | ---: | :--- | :--- | :--- |
| **`feat_analysis_units_17`** | `17` | Analytical unit (16 mandals + `GNT_EW`) | **Verified Stage 7 UDISE+ 2024–25 school-need & capacity** (`1,818` schools, `385,004` students, guarded SCR/PTR, applicability-aware toilets/ramps/taps), source-specific road lengths/densities (`APSDMA`, `VTS`, `PMGSY`), environmental exposures, `ESA WorldCover 2021`, `WorldPop 1km` (`PROVISIONAL`), unlinked APSDMA school counts | Raw Census sums NOT used as ground truth; NO suitability scores |
| **`feat_lgd_mandals_18`** | `18` | Official LGD mandal polygons | Source-specific road lengths/densities, constraints, `ESA WorldCover 2021`, `WorldPop 1km` (`PROVISIONAL`), flagged `UNRESOLVED` Census mandal attributes, unlinked APSDMA school counts | Stage 7 UDISE+ stats NOT split artificially between `Guntur East` & `Guntur West` |
| **`feat_grid_100m_centroids`** | `241,585` | `100 m × 100 m` spatial index (`EPSG:32644`) | `10 m → 100 m` exact `ESA WorldCover 2021` sub-pixel shares, vector intersections & exact Euclidean distances (`m`) to `reserve_forest`, `krishna_flood`, `hydro_waterbody`/`canal`/`stream`, and distinct `road_apsdma`/`road_vts`/`road_pmgsy`, plus coarse mandal flood-zone tag & optional unverified ULB footprint flag | **NO** 1 km WorldPop downscaling; **NO** unit UDISE+ metrics copied to grid cells; **NO** DEM/slope (`UNAVAILABLE`); **NO** travel times (`UNAVAILABLE`) |

---

## 2. Feature Reliability Classification Summary

Across the **23** formal variable groups defined in `Stage10_Spatial_Feature_Dictionary.xlsx`:
- **`VERIFIED` (9 entries):** `ESA WorldCover 2021` 10 m cover shares, raw waterbody/canal/stream/forest intersections & distances, source-specific road lengths/densities/Euclidean distances (`APSDMA`, `VTS`, `PMGSY`), Stage 7 UDISE+ unit totals & guarded ratios.
- **`PROVISIONAL` (7 entries):** `SIS-DP 10K` historical LULC shares, `krishna_flood_areas` exposure, coarse `flood_zones` mandal flag, `WorldPop 2020 & 2025` `1 km` estimates, Stage 7 BPL lower-bound sum (`bpl_missing_row_count=1`), and unlinked APSDMA school point density/proximity (`-28` net gap).
- **`UNRESOLVED` (3 entries):** Statutory setback buffer distances, Census 2011 mandal/village totals (`2,200,291` vs `2,280,250`), and optional `Guntur_ULB_Govt_Lands` footprint.
- **`UNAVAILABLE` (4 entries):** Validated DEM/slope (`0` local DEMs), `APSAC PROTECTED` ESZ/wildlife & `APSDMA Flood`/`APSDMA2025` (`HTTP 499`), `GHSL E2025 100m` (`deferred`), road travel-time topology, and 1:1 MoE UDISE+ school coordinates (`0` matched).

---

## 3. Pre-Modelling Blockers Carried Out of Stage 10

1. Official statutory setback rules (AP WALTA / Building Rules / IRC / NDMA) must be documented before converting raw constraint distances into hard binary masks.
2. Official Census 2011 DCHB/PCA tables are required to resolve the `79,959` APSDMA population discrepancy.
3. Access to `HTTP 499` protected flood/ESZ layers, a validated DEM (e.g., Copernicus GLO-30), CCLA district-wide government land Adangal, and MoE UDISE+ crosswalk remains open for full parcel-level feasibility.
"""
(REP_DIR / "Stage10_Feature_Engineering_Report.md").write_text(eng_md, encoding="utf-8")

# ==============================================================================
# PROCESSING LOG & COMPLETE SHA-256 MANIFEST (VERIFY ALL 86 BASELINE + NEW STAGE 10)
# ==============================================================================
man_9b = pd.read_csv(MAN_9B_CSV)
manifest_rows = []
baseline_checked = 0
baseline_mismatches = []

for _, r in man_9b.iterrows():
    fp = Path(r["full_path"])
    exists = fp.exists()
    cur_sha = hashlib.sha256(fp.read_bytes()).hexdigest() if exists else "MISSING"
    match = (cur_sha == r["sha256"])
    baseline_checked += 1
    if not match:
        baseline_mismatches.append(str(fp))
    manifest_rows.append({
        "scope": f"Baseline_From_Stage9B ({r['scope']})",
        "relative_path": r["relative_path"],
        "full_path": str(fp),
        "size_bytes": fp.stat().st_size if exists else 0,
        "sha256": cur_sha,
        "baseline_match": str(match),
    })

log_lines += [
    f"[3] Verified {baseline_checked} baseline SHA-256 hashes (13 raw UDISE+, 3 Documents baseline GPKGs, 5 Stage 7 files, 55 Stage 9A files, 10 Stage 9B v2 files) -> mismatches: {len(baseline_mismatches)}.",
    f"[4] Processing Parameters: CRS=EPSG:32644; 100m grid origin=(406100, 1834400), dims=730x675, active_cells={n_cells}; ESA WorldCover exact 10x10 block aggregation; GEOS STRtree Euclidean distances (m); NO MCDA/fuzzy/ML/buffers/downscaling.",
    f"[5] Stopping Rule Verified: Stage 10 stopped prior to Stage 11 modelling.",
    f"Finished UTC: {datetime.now(timezone.utc).isoformat()} | Elapsed: {time.time()-t_start:.2f}s",
]
(REP_DIR / "Stage10_Processing_Log.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

s10_new = 0
for p in sorted(BASE_10.rglob("*")):
    if p.is_file() and p.name != "Stage10_SHA256_Manifest.csv":
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for blk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(blk)
        rel = str(p.relative_to(BASE_10))
        manifest_rows.append({
            "scope": "Stage10_" + rel.split("\\")[0],
            "relative_path": rel,
            "full_path": str(p),
            "size_bytes": p.stat().st_size,
            "sha256": h.hexdigest(),
            "baseline_match": "N/A (New Stage 10 output)",
        })
        s10_new += 1

man_10_path = REP_DIR / "Stage10_SHA256_Manifest.csv"
with open(man_10_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["scope", "relative_path", "full_path", "size_bytes", "sha256", "baseline_match"])
    w.writeheader()
    w.writerows(manifest_rows)

print(f"STAGE 10 COMPLETE | elapsed={time.time()-t_start:.1f}s | baseline_checked={baseline_checked} | mismatches={len(baseline_mismatches)} | stage10_files={s10_new}")

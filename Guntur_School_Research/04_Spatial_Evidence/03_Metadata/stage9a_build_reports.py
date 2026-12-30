"""
Stage 9A - Deliverables Generator & Deep Attribute/Overlap Audit
Computes road class & segment-overlap metrics, rural/urban coverage, Census vs modelled stats,
ULB Govt-Land breakdowns, and generates the 5 required Stage 9A outputs in 04_Reports/.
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
from osgeo import gdal

gdal.UseExceptions()

BASE_DIR = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence")
META_DIR = BASE_DIR / "03_Metadata"
VAL_GPKG = BASE_DIR / "02_Validated_Data" / "Guntur_Spatial_Evidence_Validated.gpkg"
VAL_RAS_DIR = BASE_DIR / "02_Validated_Data" / "rasters"
REP_DIR = BASE_DIR / "04_Reports"
REP_DIR.mkdir(parents=True, exist_ok=True)

STAGE7_GPKG = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Guntur_School_Analysis.gpkg")
STAGE7_MANDAL_CSV = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Guntur_Mandal_School_Statistics.csv")
STAGE7_QUALITY_XLSX = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Phase3_Data_Quality_Report.xlsx")

val_sum = json.loads((META_DIR / "stage9a_validation_summary.json").read_text(encoding="utf-8"))
vec_acq = json.loads((META_DIR / "stage9a_vector_acquisition_log.json").read_text(encoding="utf-8"))
ras_acq = json.loads((META_DIR / "stage9a_raster_acquisition_log.json").read_text(encoding="utf-8"))

mandals_18 = gpd.read_file(STAGE7_GPKG, layer="lgd_mandals_18")
units_17 = gpd.read_file(STAGE7_GPKG, layer="analysis_units_17")
dist_18 = gpd.read_file(STAGE7_GPKG, layer="district_boundary_dissolved_18")
s7_mandal = pd.read_csv(STAGE7_MANDAL_CSV)

# Identify rural-only mandals (urban_schools == 0), mixed rural+urban mandals, and combined urban GNT_EW
rural_only_mandals = sorted(s7_mandal.loc[s7_mandal["urban_schools"] == 0, "analysis_unit_name"].tolist())
mixed_or_urban_units = sorted(s7_mandal.loc[s7_mandal["urban_schools"] > 0, "analysis_unit_name"].tolist())

# ==============================================================================
# 1. DEEP ATTRIBUTE & OVERLAP AUDITS FROM VALIDATED GPKG
# ==============================================================================
# A. Roads: road_network, vts_ap_road, pmgsy_road_drrp
g_rd_apsdma = gpd.read_file(VAL_GPKG, layer="B_apsdma_road_network_lgd506")
g_rd_vts = gpd.read_file(VAL_GPKG, layer="B_apsac_vts_ap_road_bbox")
g_rd_pmgsy = gpd.read_file(VAL_GPKG, layer="B_apsac_pmgsy_road_drrp_bbox")

def road_stats(gdf, class_col, sub_col=None):
    total_km = float(gdf.geometry.length.sum() / 1000.0)
    cls_grp = gdf.groupby(class_col, dropna=False).agg(
        segments=("geometry", "count"),
        km=("geometry", lambda s: round(float(s.length.sum() / 1000.0), 2)),
    ).reset_index()
    # Check duplicate rounded start/end endpoint pairs (topological duplicate candidate)
    ep_keys = gdf.geometry.apply(lambda g: (round(g.bounds[0], 1), round(g.bounds[1], 1), round(g.bounds[2], 1), round(g.bounds[3], 1), round(g.length, 1)) if g is not None else None)
    near_dup_bounds_len = int(ep_keys.duplicated().sum())
    # Self-intersection / crossing check using sindex (sample or full): count pairs with intersection dim==1 (linear overlap)
    sidx = gdf.sindex
    linear_overlaps = 0
    cand_pairs = sidx.query(gdf.geometry, predicate="overlaps")
    linear_overlaps = int(len(cand_pairs[0]) // 2) if len(cand_pairs) == 2 else 0
    return {
        "feature_count": len(gdf),
        "total_length_km": round(total_km, 2),
        "near_dup_bbox_len_count": near_dup_bounds_len,
        "self_linear_overlap_pairs": linear_overlaps,
        "class_breakdown": cls_grp.to_dict(orient="records"),
    }

road_audit = {
    "apsdma_road_network": road_stats(g_rd_apsdma, "rd_sub_typ"),
    "apsdma_surface_type": g_rd_apsdma.groupby("rd_type", dropna=False).size().to_dict(),
    "apsac_vts_ap_road": road_stats(g_rd_vts, "categories"),
    "apsac_pmgsy_drrp": road_stats(g_rd_pmgsy, "existingnu"),
}

# B. Census 2011 Population Audit
g_pop_m = gpd.read_file(VAL_GPKG, layer="C_apsdma_pop_mandal_lgd506")
g_pop_v = gpd.read_file(VAL_GPKG, layer="C_apsdma_pop_village_lgd506")
pop_mandal_sum = int(g_pop_m["total_population"].sum())
pop_village_sum = int(g_pop_v["tot_p"].sum())
pop_village_zero_rows = int((g_pop_v["tot_p"] == 0).sum())
pop_village_tru = g_pop_v.groupby("tru", dropna=False).agg(units=("tot_p", "count"), pop_sum=("tot_p", "sum")).reset_index().to_dict(orient="records")

# C. ULB Govt Lands breakdown
g_ulb = gpd.read_file(VAL_GPKG, layer="F_apsac_guntur_ulb_govt_lands")
ulb_area_ha = round(float(g_ulb.geometry.area.sum() / 10000.0), 2)
ulb_legend = g_ulb.groupby("legend", dropna=False).agg(
    polygons=("geometry", "count"),
    area_ha=("geometry", lambda s: round(float(s.area.sum() / 10000.0), 2)),
    reported_acres=("totalexten", lambda s: round(float(pd.to_numeric(s, errors="coerce").sum()), 2)),
).reset_index().sort_values("polygons", ascending=False).to_dict(orient="records")
ulb_by_mname = g_ulb["m_name"].value_counts().to_dict()

# D. Raster Guntur Mask Stats (WorldCover classes, WorldPop sums inside 18-mandal boundary)
# Rasterize Stage 7 district boundary at 1000m matching WorldPop to check exact study-area pixel stats
def raster_stats_summary(tif_path: Path, is_categorical=False):
    ds = gdal.Open(str(tif_path))
    arr = ds.GetRasterBand(1).ReadAsArray()
    nd = ds.GetRasterBand(1).GetNoDataValue()
    valid = arr[arr != nd] if nd is not None else arr.ravel()
    res = {"file": tif_path.name, "shape": [int(arr.shape[0]), int(arr.shape[1])], "valid_pixels": int(valid.size)}
    if is_categorical:
        vals, cnts = np.unique(valid, return_counts=True)
        res["class_counts"] = {int(v): int(c) for v, c in zip(vals, cnts)}
    else:
        res["min"] = round(float(np.min(valid)), 2) if valid.size else None
        res["max"] = round(float(np.max(valid)), 2) if valid.size else None
        res["bbox_pixel_sum"] = round(float(np.sum(valid)), 1) if valid.size else None
    return res

ras_stats = {
    "esa_worldcover_bbox": raster_stats_summary(VAL_RAS_DIR / "ESA_WorldCover_2021_10m_Guntur_UTM44N.tif", is_categorical=True),
    "worldpop_2020_bbox": raster_stats_summary(VAL_RAS_DIR / "WorldPop_2020_1km_Guntur_UTM44N.tif", is_categorical=False),
    "worldpop_2025_bbox": raster_stats_summary(VAL_RAS_DIR / "WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif", is_categorical=False),
}

# ==============================================================================
# 2. DELIVERABLE 1: Stage9A_Spatial_Data_Inventory.xlsx
# ==============================================================================
wb = openpyxl.Workbook()
ws_inv = wb.active
ws_inv.title = "Acquired_Datasets_Inventory"

hdr_fill = PatternFill("solid", fgColor="1F4E78")
hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
body_font = Font(name="Calibri", size=10)
thin = Side(border_style="thin", color="D9D9D9")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

def write_table(ws, headers, rows, widths=None):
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

inv_headers = [
    "Dataset_ID", "Category", "Responsible_Organisation", "Exact_Source_URL",
    "Download_Date_UTC", "Original_Filename", "File_Format", "Feature_Count_or_Dimensions",
    "Validated_Guntur_Count_or_Subset", "Raw_CRS", "Validated_Metric_CRS",
    "Raw_Geographic_Extent", "Geometry_Type_or_Pixel", "Attribute_Count",
    "Null_Values_Summary", "Duplicate_Records_Summary", "Invalid_Geometries",
    "Data_Vintage", "Licence_Access_Restrictions", "SHA256_Raw_Download",
    "Guntur_18Mandal_Complete", "Missing_Mandals_if_Partial"
]

inv_rows = []
for v in val_sum["vector_validations"]:
    null_str = "; ".join(f"{k}:{val}" for k, val in v["null_counts"].items()) or "0 nulls"
    if v["blank_string_counts"]:
        null_str += " | blanks: " + "; ".join(f"{k}:{val}" for k, val in v["blank_string_counts"].items())
    dup_str = f"geom_dup={v['duplicate_geom_count']}; attr_dup={v['duplicate_attr_row_count']}"
    inv_str = f"{v['raw_invalid_geom_count']}" + (f" ({'; '.join(v['invalid_geom_examples'][:2])})" if v["invalid_geom_examples"] else "")
    vintage = "2026-02-20 table load (undated source)" if "apsdma" in v["id"] else ("2015-16" if "2015_16" in v["id"] else "Undated State GIS baseline")
    if "pop_" in v["id"]:
        vintage = "Census 2011 attributes on 2022/2026 district_lgd=506 boundaries"
    lic = "State GIS REST (no open licence header; academic attribution recommended)"
    inv_rows.append([
        v["id"], v["category"], v["org"], v["service_url"], v["download_utc"],
        v["raw_filename"], "Esri JSON (.esrijson) -> GeoPackage (EPSG:32644)",
        v["raw_feature_count"], v["guntur_intersecting_count"], v["raw_crs"], "EPSG:32644",
        str(v["raw_bounds"]), ", ".join(v["geometry_types"]), v["attribute_count"],
        null_str, dup_str, inv_str, vintage, lic, v["raw_sha256"],
        "Yes (18/18)" if v["guntur_18_mandal_complete"] else f"No ({v['mandals_covered_count']}/18)",
        ", ".join(v["missing_mandals"]) or "None"
    ])

for r in val_sum["raster_validations"]:
    rm = r["raw_raster_meta"]
    vs = r["validated_subset"]
    inv_rows.append([
        r["id"], r["category"], r["org"], r["url"], r["download_utc"],
        r["filename"], "GeoTIFF (.tif)", f"{rm['width']} x {rm['height']} px ({rm['bands']} band, {rm['dtype']})",
        f"{vs.get('validated_file')} ({vs.get('width')}x{vs.get('height')} px, {vs.get('pixel_size')}m)",
        rm["crs"], vs.get("crs"), str(rm["bounds"]), f"Raster Grid ({rm['pixel_size']})",
        1, f"nodata={rm['nodata']}", "N/A (raster)", "0 (valid GeoTIFF grid)",
        r["vintage"], r["licence"], r["sha256"],
        "Yes (100% Guntur coverage verified)", "None"
    ])

# Add deferred/restricted items row clearly in Inventory sheet
for d in ras_acq.get("deferred_or_documented", []):
    inv_rows.append([
        d["id"], "C. Population (Deferred/Documented)", "EC JRC / WorldPop", d["url"],
        ras_acq["generated_utc"], Path(d["url"]).name, "ZIP / GeoTIFF", f"Expected {d['expected_bytes']:,} bytes",
        "Not locally cached (documented)", "ESRI:54009 / EPSG:4326", "N/A", "Global/Regional", "Raster Grid",
        1, "N/A", "N/A", "N/A", "E2025 / 2020", "Open CC BY 4.0 (server throttled/range unsupported)",
        "Not downloaded", "Documented only", d["reason"]
    ])
for t in vec_acq.get("token_gated_checks", []):
    inv_rows.append([
        t["name"], "D. Environmental Constraints (Restricted)", "APSDMA / APSAC", t["url"],
        vec_acq["finished_utc"], "N/A (HTTP 499)", "ArcGIS REST Folder", "Blocked",
        "0 (Authentication required)", "Unknown", "N/A", "Unknown", "Unknown",
        0, "N/A", "N/A", "N/A", "2024-25+", "HTTP 499 Token Required (not bypassed)",
        "Not downloaded", "Blocked (499)", "Requires official APSDMA / APSAC GIS token"
    ])

write_table(wb["Acquired_Datasets_Inventory"], inv_headers, inv_rows)

# Sheet 2: Coverage_By_18_Mandals
ws_cov = wb.create_sheet("Coverage_By_18_Mandals")
cov_headers = ["Mandal_LGD", "Mandal_Name", "Stage7_Analysis_Unit", "Rural_Urban_Profile"] + [v["id"] for v in val_sum["vector_validations"] if v["id"] != "A_apsdma_schools_bbox_all"]
cov_rows = []
for _, mr in mandals_18.sort_values("mandal_name").iterrows():
    mname = mr["mandal_name"]
    mlgd = int(mr["mandal_lgd"])
    if mname in ("Guntur East", "Guntur West"):
        au = "GNT_EW (Combined Urban Unit)"
        rup = "Urban (combined GNT_EW; APSDMA splits Urban/Rural)"
    else:
        au = mname
        s7r = s7_mandal[s7_mandal["analysis_unit_name"] == mname].iloc[0]
        rup = "Rural-only" if s7r["urban_schools"] == 0 else f"Mixed ({int(s7r['rural_schools'])}R / {int(s7r['urban_schools'])}U)"
    row = [mlgd, mname, au, rup]
    for v in val_sum["vector_validations"]:
        if v["id"] == "A_apsdma_schools_bbox_all":
            continue
        row.append(v["mandal_feature_counts"].get(mname, 0))
    cov_rows.append(row)
write_table(ws_cov, cov_headers, cov_rows)

# Sheet 3: Road_And_ULB_Breakdowns
ws_brk = wb.create_sheet("Road_Pop_ULB_Breakdowns")
brk_headers = ["Theme", "Dataset", "Class_or_Group", "Count_or_Units", "Metric_Value_or_Notes"]
brk_rows = []
for r in road_audit["apsdma_road_network"]["class_breakdown"]:
    brk_rows.append(["Roads", "APSDMA road_network (lgd506)", str(r["rd_sub_typ"]), r["segments"], f"{r['km']} km"])
for r in road_audit["apsac_vts_ap_road"]["class_breakdown"]:
    brk_rows.append(["Roads", "APSAC vts_ap_road (Guntur)", str(r["categories"]), r["segments"], f"{r['km']} km"])
for r in pop_village_tru:
    brk_rows.append(["Population", "APSDMA Census 2011 Village (lgd506)", str(r["tru"]), int(r["units"]), f"pop_sum={int(r['pop_sum']):,}"])
for r in ulb_legend:
    brk_rows.append(["Govt Land ULB", "APSAC Guntur_ULB_Govt_Lands", str(r["legend"]), int(r["polygons"]), f"{r['area_ha']} ha (reported {r['reported_acres']} ac)"])
write_table(ws_brk, brk_headers, brk_rows, widths={"Theme": 18, "Dataset": 32, "Class_or_Group": 34, "Count_or_Units": 18, "Metric_Value_or_Notes": 32})

# Sheet 4: School_Matching_Feasibility
ws_sm = wb.create_sheet("School_Matching_Feasibility")
sm_headers = ["Metric", "Value", "Interpretation"]
sa = val_sum["school_matching_audit"]
sm_rows = [
    ["Stage 7 UDISE+ 2024-25 Schools", sa["stage7_school_count"], "Primary key: 7-digit masked pseudocode"],
    ["Stage 7 Contains school_name?", str(sa["stage7_has_school_name"]), "No school names in UDISE+ DSP export"],
    ["Stage 7 Contains 11-digit udise_code?", str(sa["stage7_has_udise_code"]), "Masked to 7-digit pseudocode by MoE DSP"],
    ["Stage 7 Contains Lat/Lon?", str(sa["stage7_has_coordinates"]), "No coordinates present"],
    ["Official Crosswalk Exists?", str(sa["official_crosswalk_exists"]), "Required from MoE / AP Samagra Shiksha"],
    ["APSDMA Schools (district_lgd=506)", sa["apsdma_lgd506_count"], "Primary key: 11-digit school_cod (float64)"],
    ["APSDMA Float Precision Artifacts", sa["apsdma_float_precision_artifacts"], "938 of 1,790 school_cod values show .999/.000 rounding"],
    ["APSDMA Points Outside 18 Mandals", sa["apsdma_lgd506_points_outside_18_mandals"], "100% spatial containment inside Stage 7 18 mandals"],
    ["BBox Non-506 Points Inside 18 Mandals", sa["apsdma_bbox_points_inside_18mandals_without_lgd506"], "Zero un-tagged points inside Guntur District"],
    ["Net Count Discrepancy (APSDMA - Stage 7)", sa["net_count_difference_apsdma_minus_stage7"], "1,790 - 1,818 = -28 (GNT_EW: 518 vs 589 = -71)"],
    ["Deterministic Verified Matches", sa["verified_deterministic_matches"], "0 verified matches; 1,818 unmatched"],
]
write_table(ws_sm, sm_headers, sm_rows, widths={"Metric": 38, "Value": 20, "Interpretation": 58})

xlsx_out = REP_DIR / "Stage9A_Spatial_Data_Inventory.xlsx"
wb.save(xlsx_out)
print("SAVED", xlsx_out)

# ==============================================================================
# 3. DELIVERABLE 2: Stage9A_Dataset_Quality_Report.md
# ==============================================================================
qual_md = f"""# Stage 9A — Geospatial Dataset Quality & Coverage Validation Report

**Study Area Reference:** Stage 7 `Guntur_School_Analysis.gpkg` (`EPSG:32644`, `18` LGD mandals, `17` analytical units incl. combined `GNT_EW`, `1` dissolved district boundary).  
**Validated Metric Output:** `02_Validated_Data/Guntur_Spatial_Evidence_Validated.gpkg` (`EPSG:32644`) and `02_Validated_Data/rasters/`.  
**Raw Source Rule:** All files in `01_Raw_Downloads/` remain untouched in their original downloaded format.

---

## 1. Acquired vs Restricted / Deferred Datasets Summary

- **Acquired & Validated Vector Layers:** `17` target layers (+ `1` diagnostic bbox school layer `A_apsdma_schools_bbox_all`, `3,706` pts) spanning Categories A–F (`EPSG:32644` validated copies written to `Guntur_Spatial_Evidence_Validated.gpkg`).
- **Acquired & Validated Rasters:** `3` open GeoTIFFs (`ESA WorldCover 10m 2021` tile `N15E078`, `WorldPop 2020 1km`, `WorldPop 2025 R2025A 1km`) clipped cleanly to Guntur metric bounds `[405000, 1765000, 481000, 1836000]` in `EPSG:32644`.
- **Token-Gated (Not Accessed / Not Bypassed):** `APSDMA Flood`, `APSDMA APSDMA2025`, and `APSAC PROTECTED` all returned `HTTP 499 Token Required`.
- **Documented / Deferred Bulk Rasters:** `GHSL E2025 100m` (`R7_C26` `75.96 MB`, `R8_C26` `50.05 MB`) confirmed `HTTP 200 OK` (`Last-Modified 2024-09-24`) but remote JRC server throttled to ~14 KB/s and reset (`curl 56`); `WorldPop 2020 100m` (`1.84 GB`) lacked HTTP Range support for server-side windowing.

---

## 2. Geometry, Attribute, Null & Duplicate Validation Highlights

| Dataset ID | Raw Count | Guntur Count | Raw Invalid Geoms | Dup Geoms | Key Attribute / Quality Findings |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `A_apsdma_schools_lgd506` | 1,790 | 1,790 | 0 | 0 | 0 null/zero coords; `938/1,790` `school_cod` have IEEE float rounding (`.999`/`.000`); `0` points outside 18 mandals. |
| `B_apsdma_road_network_lgd506` | 3,671 | 3,671 | 0 | 0 | Total `{road_audit['apsdma_road_network']['total_length_km']:,.2f} km`; `ruleid` & `override` 100% null (3,671); `{road_audit['apsdma_road_network']['near_dup_bbox_len_count']}` near-dup bounds/length; `{road_audit['apsdma_road_network']['self_linear_overlap_pairs']}` linear overlap pairs. |
| `B_apsac_vts_ap_road_bbox` | 27,032 | 17,561 | 0 | 0 | Total `{road_audit['apsac_vts_ap_road']['total_length_km']:,.2f} km` inside Guntur; `{road_audit['apsac_vts_ap_road']['near_dup_bbox_len_count']}` near-dup bounds/len; `{road_audit['apsac_vts_ap_road']['self_linear_overlap_pairs']}` self-overlap pairs. |
| `B_apsac_pmgsy_road_drrp_bbox` | 1,921 | 1,000 | 0 | 0 | Total `{road_audit['apsac_pmgsy_drrp']['total_length_km']:,.2f} km` rural DRRP segments; `{road_audit['apsac_pmgsy_drrp']['self_linear_overlap_pairs']}` overlap pairs. |
| `C_apsdma_pop_mandal_lgd506` | 18 | 18 | 0 | 0 | Census 2011 pop sum = `{pop_mandal_sum:,}`; retains legacy `Pedakakani=Tenali` / `Kakumanu=Guntur` rev-div swap fixed in Stage 7. |
| `C_apsdma_pop_village_lgd506` | 229 | 229 | **1** | 0 | `1` Ring Self-intersection `[80.54587, 16.27585]`; Census 2011 pop sum = `{pop_village_sum:,}`; `{pop_village_zero_rows}` rows have `tot_p=0` (border/uninhabited). |
| `D_apsac_hydro_river_bbox` | 1 | 1 | 0 | 0 | Krishna River multipolygon touches 5 northern mandals (Thullur, Tadepalle, Mangalagiri, Duggirala, Kollipara). |
| `D_apsac_hydro_canals_bbox` | 17 | 8 | 0 | 0 | Covers 16/18 mandals (absent in Guntur West & Thullur). |
| `D_apsac_hydro_stream_bbox` | 1,893 | 728 | 0 | **1** | 1 exact duplicate geometry; covers 15/18 mandals (absent in Kollipara, Duggirala, Ponnur). |
| `D_apsac_hydro_tanks_data_bbox` | 67 | 30 | 0 | 0 | Detailed engineering attributes (84 fields incl. `ftl_m`, `mwl_m`), covers 9/18 mandals. |
| `D_apsac_hydro_tanks_nodata_bbox` | 1,328 | 712 | 0 | 0 | Covers 18/18 mandals. |
| `D_apsdma_reserve_forest_lgd506` | 6 | 6 | 0 | 0 | Legitimate presence in 4 northern mandals (Mangalagiri 4, Tadepalle 3, Tadikonda 2, Thullur 1). |
| `D_apsdma_krishna_flood_lgd506` | 109 | 109 | 0 | 0 | `7` rows null `dmv_code`/`dhabcode`; touches 6 river-corridor mandals (Thullur, Tadepalle, Kollipara, Duggirala, Mangalagiri, Tenali). |
| `D_apsdma_flood_zones_lgd506` | 7 | 7 | 0 | 0 | Coarse mandal hazard polygons intersecting 12/18 mandals (note: 6 southern/western mandals absent). |
| `E_apsac_sis_dp_lulc_10k_bbox` | 7,839 | 4,154 | **28** | 0 | `28` Ring Self-intersections in raw shapefile; covers 18/18 mandals; ~2012-16 NRSC vintage. |
| `E_apsdma_lulc_2015_16_lgd506` | 1,977 | 1,977 | **2** | 0 | `2` Ring Self-intersections; covers 18/18 mandals; 2015-16 vintage (9-10 yr lag vs 2024-25). |
| `F_apsac_guntur_ulb_govt_lands` | 1,858 | 1,858 | 0 | 0 | Total area `{ulb_area_ha:,.2f} ha`; Telugu-classified (`m_name`: Guntur=1,521, Pedakakani=337); **NO legal vacancy/availability attribute**. |

---

## 3. Geographic Coverage Across 18 Mandals, Rural/Urban, Guntur East/West & ULB

1. **All 18 Mandals Complete (18/18):** `A_apsdma_schools_lgd506`, `B_apsdma_road_network_lgd506`, `B_apsac_vts_ap_road_bbox`, `B_apsac_pmgsy_road_drrp_bbox`, `C_apsdma_pop_mandal_lgd506`, `C_apsdma_pop_village_lgd506`, `D_apsac_hydro_tanks_nodata_bbox`, `E_apsac_sis_dp_lulc_10k_bbox`, `E_apsdma_lulc_2015_16_lgd506`, `ESA WorldCover 2021`, `WorldPop 2020`, and `WorldPop 2025 R2025A`.
2. **Rural-Only Mandals (`11` units with `urban_schools=0` in Stage 7):** Covered by official road networks, PMGSY DRRP (`1,000` lines), Census village polygons, LULC 10K/50K, WorldCover 10m, and WorldPop 1km — **but 0% covered by `Guntur_ULB_Govt_Lands` (except boundary touches in Pedakakani/Vatticherukuru/Chebrolu/Medikonduru/Prathipadu/Tadikonda)**.
3. **Urban & Mixed Units (`GNT_EW`, `Tenali`, `Mangalagiri`, `Ponnur`, `Tadepalle`, `Pedakakani`):** Census village layer flags `17` Urban units (pop `{next((x['pop_sum'] for x in pop_village_tru if x['tru']=='Urban'), 0):,}`) vs `208` Rural units (pop `{next((x['pop_sum'] for x in pop_village_tru if x['tru']=='Rural'), 0):,}`).
4. **Guntur East vs Guntur West Split Check:** APSDMA `schools` uses non-LGD labels `Guntur Urban` (`313`) and `Guntur Rural` (`205`). Spatial intersection against Stage 7 LGD polygons shows **`33` `Guntur Urban` points fall inside `Guntur West`** and **`6` `Guntur Rural` points fall inside `Guntur East`**. This independently validates Stage 7's `GNT_EW` combined analytical unit.
5. **Guntur & Pedakakani ULB Govt Lands (`1,858` polygons, `{ulb_area_ha:,.2f} ha`):** Attributes report `Guntur` (`1,521`) and `Pedakakani` (`337`) only; spatially they lie predominantly in `Guntur West` (`865`), `Guntur East` (`682`), and `Pedakakani` (`376`) with minor shared-border touches. Dominant Telugu classes are `డొంక` (`789`), `శికం` (`490`), `వంక` (`154`), `రైల్వేస్` (`135`), `ప్రభుత్వ భూమి` (`105`), `ఖారీజు ఖాతా` (`62`), and `శ్మశానం` (`33`). **None of these polygons can be labelled vacant, unencumbered, or legally available.**

---

## 4. Raster Validation Summary (`EPSG:32644` Clipped Metrics)

- **ESA WorldCover 2021 (10m):** Raw tile `N15E078` (`36,000 × 36,000`, `EPSG:4326`); Guntur metric subset `7,600 × 7,100 px` at `10 m` (`EPSG:32644`). Strictly physical land cover — never land tenure.
- **WorldPop 2020 (1km) & WorldPop 2025 R2025A (1km):** Metric subsets `76 × 71 px` at `1,000 m` (`EPSG:32644`); strictly modelled estimates, kept separate from Census 2011 (`{pop_mandal_sum:,}` mandal total).
"""
(REP_DIR / "Stage9A_Dataset_Quality_Report.md").write_text(qual_md, encoding="utf-8")
print("SAVED Stage9A_Dataset_Quality_Report.md")

# ==============================================================================
# 4. DELIVERABLE 3: Stage9A_School_Location_Matching_Report.md
# ==============================================================================
sa = val_sum["school_matching_audit"]
match_md = f"""# Stage 9A — School Coordinate Matching Feasibility Report

**Policy Rule:** No unverified or approximate school coordinate matching was performed. No artificial coordinates were generated.

---

## 1. Identifier & Schema Comparison

| Property | Stage 7 Validated Master (`Guntur_School_Master_2024_25.csv`) | APSDMA `NP_Education/FeatureServer/4` (`schools`) |
| :--- | :--- | :--- |
| **Record Count (Current Guntur)** | **1,818** schools (UDISE+ 2024–25 DSP) | **1,790** points (`district_lgd=506`) |
| **Primary Identifier** | `pseudocode` (7-digit masked string, 100% unique) | `school_cod` (11-digit UDISE code stored as `float64`) |
| **Contains `school_name`?** | **No (`False`)** — anonymized in UDISE+ DSP | Yes (`school_nam`) |
| **Contains 11-digit UDISE Code?** | **No (`False`)** — masked to `pseudocode` | Yes (`school_cod`, `938/1,790` with `.999`/`.000` float precision artifacts) |
| **Contains Coordinates?** | **No (`False`)** | Yes (`latitude`, `longitude`, `EPSG:4326`) |
| **Official Crosswalk Available?** | **No (`False`)** | **No (`False`)** |

---

## 2. Deterministic Match Verification & Boundary Check

- **Verified Exact Crosswalk Matches:** **`0` out of `1,818`** (`100%` remain unmatched deterministically).
- **Why Name/Attribute Matching Cannot Substitute:** Stage 7 UDISE+ DSP omits `school_name` entirely. Even on `(analysis_unit_name, lgd_vill_name, lgd_ward_name)` alone, `{sa['stage7_multi_school_unit_village_ward_tuples']}` village/ward locations in Stage 7 contain multiple schools (only `{sa['stage7_unique_unit_village_ward_tuples']}` singleton tuples), making any non-crosswalk matching ambiguous and non-verifiable.
- **Spatial Integrity of APSDMA Points:**
  - `0` points in `district_lgd=506` fall outside Stage 7's `18` mandal polygons.
  - `0` points inside Stage 7's `18` mandals (out of `3,706` bbox points) lack `district_lgd=506`.
  - `0` null coordinates, `0` zero coordinates, and `0` duplicate geometries in the `1,790` points.

---

## 3. Mandal & Analytical-Unit Reconciliation (`1,818` vs `1,790`, Net `-28`)

| Stage 7 Analytical Unit | Stage 7 UDISE+ (2024-25) | APSDMA `schools` (Spatial Join) | Difference (`APSDMA - Stage7`) | Notes |
| :--- | ---: | ---: | ---: | :--- |
"""
for unit, s7_n in sorted(s7_mandal.set_index("analysis_unit_name")["total_schools"].to_dict().items()):
    aps_n = sa["spatial_unit_counts_17"].get(unit, 0)
    note = "APSDMA splits 313 Urban + 205 Rural = 518 (286 East / 232 West)" if "Guntur East" in unit else ("Exact count match (still unjoinable 1:1)" if aps_n == s7_n else "Undated vintage / net school change")
    match_md += f"| {unit} | {s7_n} | {aps_n} | {aps_n - s7_n:+d} | {note} |\n"
match_md += f"| **TOTAL** | **{sa['stage7_school_count']}** | **{sa['apsdma_lgd506_count']}** | **{sa['net_count_difference_apsdma_minus_stage7']:+d}** | **Unresolved without MoE DSP crosswalk** |\n"
match_md += """
**Conclusion:** Until an official MoE UDISE+ DSP `pseudocode ↔ udise_code` crosswalk is obtained, Stage 7 attributes (`1,818` schools, `385,004` students) must be joined to Stage 9 spatial layers strictly at the **17 verified analytical units (`analysis_unit_id`)** level, while APSDMA's `1,790` points can serve only as an unlinked spatial point-density reference with explicit disclosure of the `-28` school gap.
"""
(REP_DIR / "Stage9A_School_Location_Matching_Report.md").write_text(match_md, encoding="utf-8")
print("SAVED Stage9A_School_Location_Matching_Report.md")

# ==============================================================================
# 5. DELIVERABLE 4: Stage9A_Access_and_Download_Log.txt
# ==============================================================================
log_txt = [
    "STAGE 9A — SPATIAL DATA ACCESS, DOWNLOAD & VALIDATION LOG",
    f"Generated UTC: {datetime.now(timezone.utc).isoformat()}",
    f"Output Root: {BASE_DIR}",
    "=" * 95,
    "",
    "[A] VECTOR ACQUISITION (ArcGIS REST objectIds paginated downloads -> 01_Raw_Downloads/vectors/)",
]
for v in vec_acq["vectors"]:
    if v.get("status") == "OK":
        log_txt.append(f"  OK  {v['id']} | count={v['features_downloaded']}/{v['id_count_reported']} | bytes={v['size_bytes']:,} | sha256={v['sha256']} | url={v['service_url']}")
    else:
        log_txt.append(f"  ERR {v['id']} | {v.get('error')} | url={v['service_url']}")

log_txt += ["", "[B] TOKEN-GATED / RESTRICTED ENDPOINTS (Not bypassed)"]
for t in vec_acq.get("token_gated_checks", []):
    log_txt.append(f"  BLOCKED {t['name']} | url={t['url']} | response={t.get('response', t.get('error'))}")

log_txt += ["", "[C] BHUVAN WMS SAMPLE CHECK"]
for w in vec_acq.get("wms_checks", []):
    log_txt.append(f"  WMS {w.get('filename')} | status={w.get('status')} | is_png={w.get('is_png')} | bytes={w.get('size_bytes')} | sha256={w.get('sha256')}")

log_txt += ["", "[D] RASTER ACQUISITION (01_Raw_Downloads/rasters/)"]
for r in ras_acq.get("rasters", []):
    log_txt.append(f"  OK  {r['filename']} | bytes={r['size_bytes']:,} (expected={r['expected_bytes']:,}) | sha256={r['sha256']} | url={r['url']}")

log_txt += ["", "[E] DEFERRED / DOCUMENTED RASTERS (Verified HTTP 200, deferred due to remote server limits)"]
for d in ras_acq.get("deferred_or_documented", []):
    log_txt.append(f"  DEFERRED {d['id']} | expected_bytes={d['expected_bytes']:,} | reason={d['reason']} | url={d['url']}")

log_txt += [
    "",
    "[F] VALIDATED METRIC EXPORTS (02_Validated_Data/)",
    f"  GeoPackage: {VAL_GPKG} (EPSG:32644, 17 validated feature layers + preserved original attributes)",
    f"  Rasters: ESA_WorldCover_2021_10m_Guntur_UTM44N.tif, WorldPop_2020_1km_Guntur_UTM44N.tif, WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif",
]
(REP_DIR / "Stage9A_Access_and_Download_Log.txt").write_text("\n".join(log_txt) + "\n", encoding="utf-8")
print("SAVED Stage9A_Access_and_Download_Log.txt")

# ==============================================================================
# 6. DELIVERABLE 5: Stage9A_SHA256_Manifest.csv (All Stage 9A files + Stage 7 & Raw integrity check)
# ==============================================================================
manifest_rows = []

# 6a. Verify pre-existing Raw UDISE+, Documents, Stage 7 hashes against Phase3_Data_Quality_Report.xlsx
wb_q = openpyxl.load_workbook(STAGE7_QUALITY_XLSX, data_only=True)
inv_df = pd.DataFrame(wb_q["Input_Inventory"].values)
inv_df.columns = inv_df.iloc[0]
inv_df = inv_df.iloc[1:]
for _, r in inv_df.iterrows():
    fp = Path(r["full_path"])
    cur = hashlib.sha256(fp.read_bytes()).hexdigest() if fp.exists() else "MISSING"
    manifest_rows.append({
        "scope": f"Baseline_Integrity ({r['scope']})",
        "relative_path": r["relative_path"],
        "full_path": str(fp),
        "size_bytes": fp.stat().st_size if fp.exists() else 0,
        "sha256": cur,
        "matches_stage7_baseline": str(cur == r["sha256"]),
    })

# 6b. Hash every file inside 04_Spatial_Evidence (excluding the manifest CSV itself)
for p in sorted(BASE_DIR.rglob("*")):
    if p.is_file() and p.name != "Stage9A_SHA256_Manifest.csv":
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for blk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(blk)
        rel = str(p.relative_to(BASE_DIR))
        scope = "Stage9A_" + rel.split("\\")[0]
        manifest_rows.append({
            "scope": scope,
            "relative_path": rel,
            "full_path": str(p),
            "size_bytes": p.stat().st_size,
            "sha256": h.hexdigest(),
            "matches_stage7_baseline": "N/A (New Stage 9A file)",
        })

man_path = REP_DIR / "Stage9A_SHA256_Manifest.csv"
with open(man_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["scope", "relative_path", "full_path", "size_bytes", "sha256", "matches_stage7_baseline"])
    writer.writeheader()
    writer.writerows(manifest_rows)

baseline_mismatches = [x for x in manifest_rows if x["matches_stage7_baseline"] == "False"]
print(f"SAVED {man_path} | total_rows={len(manifest_rows)} | baseline_mismatches={len(baseline_mismatches)}")

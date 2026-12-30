"""Compile read-only Web GIS datasets, EPSG:4326 overlays, raster PNGs, and SQLite spatial index."""

import csv
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())
import geopandas as gpd
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib

ROOT = Path(r"C:\Guntur_School_Research")
APP_DIR = ROOT / "13_WebGIS_App"
DATA_DIR = APP_DIR / "data"
S13 = ROOT / "10_Stage13_Execution" / "v1"
RES14 = ROOT / "14_Research_Outputs"
G12 = ROOT / "08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation_v2/02_Stage12B_GPKG/Guntur_Stage12B_Prepared_v2.gpkg"
GSP = ROOT / "04_Spatial_Evidence/02_Validated_Data/Guntur_Spatial_Evidence_Validated.gpkg"
G9B = ROOT / "05_Stage9B_Prepared/v2/01_Repaired_Constraints_GPKG/Guntur_Stage9B_Prepared.gpkg"
GUARDS_V16 = ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards"

sys.path.insert(0, str(GUARDS_V16))
import stage14_v16_runtime_guards as v16  # noqa: E402


def export_clean_geojson(gdf: gpd.GeoDataFrame, cols: list[str], out_path: Path, simplify_m: float = 0.0) -> None:
    sub = gdf[cols + ["geometry"]].copy()
    if simplify_m > 0:
        sub["geometry"] = sub.geometry.simplify(simplify_m, preserve_topology=True)
    sub_wgs = sub.to_crs(epsg=4326)
    sub_wgs.to_file(out_path, driver="GeoJSON")


def main() -> None:
    preflight = v16.verify_v16_preflight(ROOT)
    assert preflight["preflight_status"] == "PASSED"
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Boundaries joined strictly to CLEAN Stage 13 CSV metrics (no udise_pub_* / old gpkg cols)
    u_geom = gpd.read_file(G12, layer="feat_analysis_units_17")[["analysis_unit_id", "analysis_unit_name", "is_combined_analysis_unit", "mandal_lgd_list", "area_utm44n_km2", "geometry"]]
    m_geom = gpd.read_file(G12, layer="feat_lgd_mandals_18")[["mandal_lgd", "mandal_name", "analysis_unit_id", "area_utm44n_km2", "geometry"]]
    d_geom = gpd.read_file(G9B, layer="ref_district_boundary_18")[["geometry"]].copy()
    d_geom["district_name"] = "Guntur (18 Mandals, Post-2022)"

    q_u17 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_school_need_units_17.csv")
    q_env17 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_terrain_lulc_env_units_17.csv")
    q_acc17 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_road_accessibility_units_17.csv")
    s_u17 = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_units_17.csv")

    q_pop18 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_population_worldpop_mandals_18.csv")
    s_m18 = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_mandals_18.csv")
    b6_m18 = pd.read_csv(S13 / "04_Completeness/stage13_f04_f05_mandals_18.csv")

    u_full = (
        u_geom
        .merge(q_u17[["analysis_unit_id", "total_schools", "enr_total", "ind_a01_scr_all", "ind_a01_scr_govt_123", "ind_a01_scr_priv_5", "ind_a03_ptr_all", "ind_a03_ptr_govt_123", "ind_a03_ptr_priv_5", "ind_a05_cls_repair_pct", "ind_a07_bwall_deficit_pct", "ind_a08a_girls_cov_pct", "ind_a09_ramp_deficit_all_pct", "ind_a10a_no_func_water_pct", "ind_a11c_bpl_omit_n"]], on="analysis_unit_id", how="left")
        .merge(q_env17[["analysis_unit_id", "ind_d03_lvl1_open_pct", "ind_d04_lvl1_water_wet_pct", "hydro_cross_disagreement_rate", "mean_dsm_surface_cover_bias_pct", "dsm_slope_mean_deg", "con_rf_pct", "con_kflood_pct", "con_fz_mandal_pct"]], on="analysis_unit_id", how="left")
        .merge(q_acc17[["spatial_id", "road_apsdma_dens_terr_wbrf_km_km2", "road_vts_dens_terr_wbrf_km_km2", "road_pmgsy_dens_terr_wbrf_km_km2"]].rename(columns={"spatial_id": "analysis_unit_id"}), on="analysis_unit_id", how="left")
        .merge(s_u17[["analysis_unit_id", "total_cells_n", "n_priority_search_corridor", "pct_priority_search_corridor", "n_potential_search_area_additional_evidence_required", "pct_potential_search_area_additional_evidence_required", "n_constraint_affected_area", "pct_constraint_affected_area", "n_insufficient_evidence", "pct_insufficient_evidence"]], on="analysis_unit_id", how="left")
    )
    assert len(u_full) == 17 and int(u_full["total_schools"].sum()) == 1818

    m_full = (
        m_geom
        .merge(q_pop18[["spatial_id", "apsdma_unlinked_schools_n", "wp2020_1km_pop_sum", "wp2025_1km_pop_sum", "wp2025_1km_dens_km2", "ind_b02_wp_rel_change_pct", "apsdma_mandal_pop_unresolved", "ind_b04_census_gap_persons", "demand_use_prohibited"]].rename(columns={"spatial_id": "mandal_lgd"}), on="mandal_lgd", how="left")
        .merge(s_m18[["mandal_lgd", "total_cells_n", "n_priority_search_corridor", "pct_priority_search_corridor", "n_potential_search_area_additional_evidence_required", "pct_potential_search_area_additional_evidence_required", "n_constraint_affected_area", "pct_constraint_affected_area", "n_insufficient_evidence", "pct_insufficient_evidence"]], on="mandal_lgd", how="left")
        .merge(b6_m18[["mandal_lgd", "ev_n_verified", "ev_n_provisional", "ev_n_unresolved", "ev_n_unavailable", "ind_f05_gnt_ew_urban_split_unresolved", "census_mandal_anomaly_flag"]], on="mandal_lgd", how="left")
    )
    assert len(m_full) == 18 and int(m_full["apsdma_unlinked_schools_n"].sum()) == 1790

    export_clean_geojson(u_full, [c for c in u_full.columns if c != "geometry"], DATA_DIR / "units_17.geojson", simplify_m=30.0)
    export_clean_geojson(m_full, [c for c in m_full.columns if c != "geometry"], DATA_DIR / "mandals_18.geojson", simplify_m=25.0)
    export_clean_geojson(d_geom, ["district_name"], DATA_DIR / "district_boundary.geojson", simplify_m=30.0)

    # 2. Verified 1,790 APSDMA School Points (explicitly marked UNLINKED to UDISE+)
    sch = gpd.read_file(GSP, layer="A_apsdma_schools_lgd506")
    assert len(sch) == 1790
    sch["udise_linkage_status"] = "UNLINKED_TO_UDISE_1818_PROVISIONAL_SEPARATE_REGISTRY"
    export_clean_geojson(sch, ["school_cod", "school_nam", "school_cat", "school_man", "mandal", "village", "latitude", "longitude", "udise_linkage_status"], DATA_DIR / "apsdma_schools_1790.geojson", simplify_m=0.0)

    # 3. Separate unmerged roads + physical overlays (EPSG:4326 for display only)
    for lyr, fname, simp, cols in [
        ("net_roads_apsdma", "roads_apsdma.geojson", 25.0, ["source_org", "source_vintage"]),
        ("net_roads_apsac_vts", "roads_vts.geojson", 35.0, ["source_org", "source_vintage"]),
        ("net_roads_apsac_pmgsy_drrp", "roads_pmgsy.geojson", 25.0, ["source_org", "source_vintage"]),
        ("con_reserve_forest", "overlay_reserve_forest.geojson", 20.0, ["beat", "range", "mandal", "area_sqkm", "statutory_buffer_status"]),
        ("con_krishna_flood_areas", "overlay_krishna_flood.geojson", 25.0, ["dmname", "dvname", "statutory_buffer_status"]),
        ("con_flood_zones_mandal", "overlay_mandal_flood.geojson", 40.0, ["mandal_nam_legacy", "flood", "statutory_buffer_status", "layer_limitation_note"]),
        ("con_hydro_river", "overlay_hydro_river.geojson", 30.0, ["river_name", "statutory_buffer_status"]),
        ("con_hydro_tanks_with_data", "overlay_hydro_tanks.geojson", 20.0, ["tank_n", "dm_n", "ftl_m", "statutory_buffer_status"]),
    ]:
        g = gpd.read_file(G9B, layer=lyr)
        avail_cols = [c for c in cols if c in g.columns]
        if not avail_cols:
            g["layer_name"] = lyr
            avail_cols = ["layer_name"]
        export_clean_geojson(g, avail_cols, DATA_DIR / fname, simplify_m=simp)

    # 4. Build SQLite Grid DB + WGS84 PNG Overlays from 243,931 cells
    grid = pd.read_parquet(RES14 / "02_Symbolic_Screening/symbolic_screening_grid_243931.parquet")
    # Convert UTM44N centroids to WGS84 lon/lat vectorized via pyproj
    from pyproj import Transformer
    tf = Transformer.from_crs("EPSG:32644", "EPSG:4326", always_xy=True)
    lon, lat = tf.transform(grid["x_utm44n"].to_numpy(), grid["y_utm44n"].to_numpy())
    grid["lon"] = np.round(lon, 6)
    grid["lat"] = np.round(lat, 6)

    db_p = DATA_DIR / "grid_cells.sqlite"
    if db_p.exists():
        db_p.unlink()
    conn = sqlite3.connect(db_p)
    grid.to_sql("grid_cells", conn, if_exists="replace", index=False)
    conn.execute("CREATE INDEX idx_lat_lon ON grid_cells(lat, lon)")
    conn.execute("CREATE INDEX idx_mandal ON grid_cells(mandal_lgd)")
    conn.execute("CREATE INDEX idx_unit ON grid_cells(analysis_unit_id)")
    conn.execute("CREATE INDEX idx_class ON grid_cells(screening_class)")
    conn.commit()
    conn.close()

    # Render crisp WGS84 PNG overlays for Leaflet ImageOverlay
    lon_min, lon_max = float(lon.min() - 0.0005), float(lon.max() + 0.0005)
    lat_min, lat_max = float(lat.min() - 0.0005), float(lat.max() + 0.0005)
    W, H = 960, 860
    ix = np.clip(((lon - lon_min) / (lon_max - lon_min) * (W - 1)).astype(int), 0, W - 1)
    iy = np.clip(((lat_max - lat) / (lat_max - lat_min) * (H - 1)).astype(int), 0, H - 1)

    # 4A. Screening 5-class overlay PNG
    cls_colors = {
        "Priority Search Corridor": (16, 185, 129, 200),                        # Emerald
        "Potential Search Area — Additional Evidence Required": (245, 158, 11, 185), # Amber
        "Constraint-Affected Area": (239, 68, 68, 205),                         # Coral Red
        "Insufficient Evidence": (100, 116, 139, 195),                          # Slate
        "Excluded Area": (127, 29, 29, 220),                                    # Dark Crimson
    }
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    for cls_name, col in cls_colors.items():
        m = (grid["screening_class"] == cls_name).to_numpy()
        rgba[iy[m], ix[m]] = col
    Image.fromarray(rgba, mode="RGBA").save(DATA_DIR / "screening_5class_wgs84.png")

    # 4B. IND-D04 11,596 hydro disagreement cells PNG (two-tone directional split)
    rgba_d04 = np.zeros((H, W, 4), dtype=np.uint8)
    d04_csv = pd.read_csv(S13 / "03_Sensitivity/stage13_sens07_ind_d04_hydro_disagreement_11596.csv")[
        ["cell_id", "disagreement_direction"]
    ]
    d04_map = dict(zip(d04_csv["cell_id"], d04_csv["disagreement_direction"]))
    d04_dir_arr = grid["cell_id"].map(d04_map).fillna("")
    m_apsac_only = (d04_dir_arr == "WC21_WATER_WET_0_APSAC_POS").to_numpy()
    m_wc_only = (d04_dir_arr == "WC21_WATER_WET_POS_APSAC_0").to_numpy()
    rgba_d04[iy[m_apsac_only], ix[m_apsac_only]] = (249, 115, 22, 230)  # Orange: APSAC vector positive, optical=0 (10,094)
    rgba_d04[iy[m_wc_only], ix[m_wc_only]] = (6, 182, 212, 235)          # Cyan: WorldCover water/wet>0, APSAC=0 (1,502)
    Image.fromarray(rgba_d04, mode="RGBA").save(DATA_DIR / "ind_d04_disagree_wgs84.png")

    # 4C. DSM Bias PNG (amber -> purple gradient for non-zero bias deciles)
    rgba_bias = np.zeros((H, W, 4), dtype=np.uint8)
    bias = np.clip(grid["dsm_surface_cover_bias_pct"].to_numpy(), 0, 100) / 100.0
    nz = bias > 0
    rgba_bias[iy[nz], ix[nz], 0] = (140 + 115 * bias[nz]).astype(np.uint8)
    rgba_bias[iy[nz], ix[nz], 1] = (80 * (1 - bias[nz])).astype(np.uint8)
    rgba_bias[iy[nz], ix[nz], 2] = (200 * bias[nz]).astype(np.uint8)
    rgba_bias[iy[nz], ix[nz], 3] = 175
    Image.fromarray(rgba_bias, mode="RGBA").save(DATA_DIR / "dsm_bias_wgs84.png")

    # 5. Master dashboard_payload.json
    m6 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_management_strata_summary.csv")
    rules = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_rule_register.csv")
    sens_sym = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_sensitivity.csv")
    r06_alts = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv")
    scoring_cmp = pd.read_csv(RES14 / "03_Scoring_Methodology_Evaluation/scoring_methodology_comparison_matrix.csv")
    scoring_demo = pd.read_csv(RES14 / "03_Scoring_Methodology_Evaluation/experimental_synthetic_scoring_demo.csv")
    inv_df = pd.read_csv(ROOT / "12_Project_Completion_Program/PROJECT_DATA_INTEGRATION_INVENTORY.csv")
    s14_ev = pd.read_csv(ROOT / "12_Stage14_Execution/v1/03_QA_Reports/Activity_A_Closure_Reconciliation_01/S14_Updated_Consolidated_Evidence_Register.csv")
    s01_t1 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_mgmt_pooling_sensitivity_54.csv")
    s06_df = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_road_sensitivity_144.csv")
    b3_df = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_population_attend_wp_units_17.csv")

    all_row = m6.loc[m6["mgmt_stratum_5"] == "ALL_STRATA"].iloc[0]
    gov_row = m6.loc[m6["mgmt_stratum_5"] == "MGMT_1_GOVT_LOCAL"].iloc[0]
    prv_row = m6.loc[m6["mgmt_stratum_5"] == "MGMT_3_PRIVATE_UNAIDED"].iloc[0]

    payload = {
        "governance": {
            "authorization_id": "AUTH-S14-UI-DEV-01",
            "mode": "READ_ONLY_SCREENING_AND_EVIDENCE_VISUALIZATION_ONLY",
            "banner": "RESEARCH SCREENING & EVIDENCE DIAGNOSTICS ONLY — PARCEL TENURE, LEGAL RULES (INACTIVE), VACANCY & SITE SUITABILITY UNVERIFIED",
            "analysis_crs": "EPSG:32644",
            "display_crs": "EPSG:4326",
            "udise_apsdma_linked": False,
            "census_demand_prohibited": True,
            "downscaled_worldpop_1km_to_100m": False,
            "claims_dsm_is_dtm": False,
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "legal_status_banner": "LEGAL RULES: INACTIVE — PENDING OFFICIAL EVIDENCE AND APPROVAL",
            "parcel_execution_authorized": False,
            "raster_bounds_wgs84": [[lat_min, lon_min], [lat_max, lon_max]],
        },
        "kpis": {
            "udise_schools": int(all_row["n_schools"]),
            "udise_enrolment": int(all_row["enr_total"]),
            "apsdma_verified_points": 1790,
            "analysis_units": 17,
            "mandals": 18,
            "grid_cells_total": 243931,
            "interior_cells": 239287,
            "boundary_cells": 4644,
            "all_scr": round(float(all_row["ind_a01_scr"]), 2),
            "all_ptr": round(float(all_row["ind_a03_ptr"]), 2),
            "govt_scr": round(float(gov_row["ind_a01_scr"]), 2),
            "govt_ptr": round(float(gov_row["ind_a03_ptr"]), 2),
            "priv_scr": round(float(prv_row["ind_a01_scr"]), 2),
            "priv_ptr": round(float(prv_row["ind_a03_ptr"]), 2),
            "wp2020_pop": round(float(q_pop18["wp2020_1km_pop_sum"].sum()), 1),
            "wp2025_pop": round(float(q_pop18["wp2025_1km_pop_sum"].sum()), 1),
            "ind_d04_disagree_cells": 11596,
            "census_overcount_quarantined": 79959,
        },
        "management_strata": json.loads(m6.to_json(orient="records")),
        "units_17": json.loads(u_full.drop(columns="geometry").to_json(orient="records")),
        "mandals_18": json.loads(m_full.drop(columns="geometry").to_json(orient="records")),
        "symbolic_rules": json.loads(rules.to_json(orient="records")),
        "symbolic_sensitivity": json.loads(sens_sym.to_json(orient="records")),
        "symbolic_r06_alternatives": json.loads(r06_alts.to_json(orient="records")),
        "scoring_comparison": json.loads(scoring_cmp.to_json(orient="records")),
        "scoring_synthetic_demo": json.loads(scoring_demo.to_json(orient="records")),
        "sens01_summary_district": json.loads(s01_t1[s01_t1["tier_scope"] == "DISTRICT"].to_json(orient="records")),
        "sens06_summary_district": json.loads(s06_df[s06_df["tier_scope"] == "DISTRICT_18"].to_json(orient="records")),
        "b03_attend_wp": json.loads(b3_df.to_json(orient="records")),
        "data_inventory": json.loads(inv_df.to_json(orient="records")),
        "stage14_evidence_47": json.loads(s14_ev.fillna("").to_json(orient="records")),
        "ind_d04_breakdown": {
            "total_cells": 11596,
            "wc_0_apsac_pos": int(m_apsac_only.sum()),
            "wc_pos_apsac_0": int(m_wc_only.sum()),
            "by_unit": json.loads(pd.read_csv(RES14 / "04_Methodology_and_Governance/ind_d04_disagreement_by_unit.csv").to_json(orient="records")),
        },
        "lim_disclosures": {
            "ulb_govt_partial_layer": "opt_ulb_govt_lands_unverified covers ONLY 1,858 polygons (3,736.05 ha) in Guntur (1,521) & Pedakakani (337), including 789 Donka & 490 Sikam rows; zero verified tenure/vacancy (LIM-04).",
            "school_linkage_gap": "1,818 UDISE+ institutional records vs 1,790 unlinked APSDMA points (+28 net; +71 in GNT_EW); zero forced joins until REQ-S14-05 (LIM-10).",
        },
        "official_evidence_register": json.loads(pd.read_csv(ROOT / "15_Official_Evidence_Acquisition/MASTER_OFFICIAL_EVIDENCE_REGISTER.csv").fillna("").to_json(orient="records")),
        "legal_rule_register": json.loads(pd.read_csv(ROOT / "15_Official_Evidence_Acquisition/12_Legal_Review/LEGAL_RULE_STRUCTURED_REGISTER.csv").fillna("").to_json(orient="records")),
        "department_request_register": json.loads(pd.read_csv(ROOT / "15_Official_Evidence_Acquisition/DEPARTMENT_WISE_REQUEST_REGISTER.csv").fillna("").to_json(orient="records")),
    }
    v16.validate_ui_payload_governance(payload["governance"])
    (DATA_DIR / "dashboard_payload.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(json.dumps({
        "status": "WEBGIS_DATA_COMPILED",
        "files_in_data": sorted([p.name for p in DATA_DIR.iterdir()]),
        "sqlite_mb": round(db_p.stat().st_size / 1048576, 2),
        "bounds_wgs84": payload["governance"]["raster_bounds_wgs84"],
    }, indent=2))


if __name__ == "__main__":
    main()

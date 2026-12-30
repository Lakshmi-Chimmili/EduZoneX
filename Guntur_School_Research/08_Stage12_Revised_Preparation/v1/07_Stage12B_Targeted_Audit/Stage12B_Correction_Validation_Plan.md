# Stage 12B — Correction Validation Plan (No Execution)

**Plan Timestamp:** 2026-12-10 18:37:21  
**Scope:** Verification protocol to be executed **only after** supervisor approval and creation of `06_Stage12B_Technical_Preparation_v2/`.

---

## 1. Pre-Execution & Preservation Checks
1. Snapshot SHA-256 hashes of all `12` existing files in `06_Stage12B_Technical_Preparation/` (`v1`), `35` raw files in `01_Raw_Downloads/`, `4` Stage 12A files, `5` Stage 12A-Revision files, and `8` Stage 12B Targeted Audit files.
2. Assert **0 overwrites, 0 deletions, and 100% hash invariance** across all pre-existing files after `v2` runs.

---

## 2. Per-Correction Acceptance Tests

| Issue ID | Automated Test | Pass Criterion | Verification Mode |
|---|---|---|---|
| **AUD-B2 / B1** | Read `Slope_Deg_v2.tif`, `Slope_Pct_v2.tif`, and `DSM` via `gdal.Open(..., GA_ReadOnly)`. | `VERTICAL_DATUM` absent from both slope `v2` TIFs; `SLOPE_UNITS` = `degree`/`percent`; `DSM` retains `EGM2008 (EPSG:3855)` tag & `EPSG:32644` 2D WKT2; `np.array_equal(v1_arr, v2_arr) == True` on slope arrays. | **Exhaustive** (all pixels) |
| **AUD-A1 / A2** | Compare `gdalinfo` JSON fields against `Stage12B_QA_Report_v2.md`. | `geotransform = [406070.0, 30.0, 0.0, 1834430.0, 0.0, -30.0]`, `dims = [2436, 2252]`, `AREA_OR_POINT = Area`, `COMPRESSION = DEFLATE`, no `LAYOUT=COG` claim. | **Exhaustive** (header) |
| **AUD-D1** | Rasterize `ref_district_boundary_18` onto the `2436 × 2252` `30 m` grid with `ALL_TOUCHED=FALSE` and compare against `ALL_TOUCHED=TRUE` (`!= -9999.0`). | Strict pixel-centre count = `2,684,483` (`0` missing interior centers), `ALL_TOUCHED=TRUE` count = `2,692,335`, CSV & `QA_Report_v2.md` match both tables to 4 decimals. | **Exhaustive** (all 5.48M raster cells) |
| **AUD-G1** | Read `feat_grid_100m_polygons` from `Guntur_Stage12B_Prepared_v2.gpkg` on disk; test `intersects` & raw Euclidean distance on all `243,931` cells across all 7 constraint layers + 3 road layers + 1 school layer. | `0` false-zero cells (`dist_poly == 0.0 <=> intersects == True` holds for 100% of `243,931` cells across all 11 layers); the `14` previously rounded road cells (`1` APSDMA, `7` VTS, `6` PMGSY) now report exact non-zero gaps `> 0.0` (raw float64 or `0.01 m`). | **Exhaustive** (all 243,931 cells) |
| **AUD-C1** | Run standalone `stage12b_independent_qa_v2.py` reading `Guntur_Stage12B_Prepared_v2.gpkg` from disk against un-subdivided, un-chunked Stage 9B raw `union_all()` geometries. | (a) Exhaustive invariant & validity checks on `243,931` rows = `0` failures; (b) Stratified sample (`n >= 300`/layer, weighted to `0 < dist <= 5 m`) OR exhaustive prepared-union raw check = `0` `in_*` mismatches and `0.0000 m` raw distance diff; report explicitly tags each result as `Exhaustive` vs `Sampled`. | **Exhaustive** (invariants) + **Sampled / Exhaustive** (raw union, explicitly labeled) |
| **AUD-G2** | Parse `Stage12B_Feature_Dictionary_v2.xlsx` sheets against `pyogrio.read_info` / GeoPandas columns of all 4 `Guntur_Stage12B_Prepared_v2.gpkg` layers. | Exact 100% column-name and dtype match across all `75` literal non-geometry fields in `feat_grid_100m_polygons`, `7` in `feat_grid_100m_centroids`, `117` in `feat_analysis_units_17`, and `78` in `feat_lgd_mandals_18`. | **Exhaustive** (all columns) |
| **AUD-F2** | Compare `v2` `mandal_lgd` and `dist_overlap_area_m2` against `v1`. | `100%` `mandal_lgd` invariance across `243,931` cells; district overlap sum = `2,416.0565 km²`; documentation explicitly warns against mandal-grouped summing of `dist_overlap_area_m2`. | **Exhaustive** (all 243,931 cells) |

---

## 3. Literal Column Inventory Required in `Stage12B_Feature_Dictionary_v2.xlsx`
For `feat_grid_100m_polygons`, the updated dictionary must explicitly list all **`75` non-geometry columns** (plus `geometry`):  
`cell_id, row_idx, col_idx, x_utm44n, y_utm44n, cell_area_m2, in_stage10_centroid_grid, centroid_in_district, is_complete_cell, is_boundary_cell, boundary_class, dist_overlap_area_m2, dist_overlap_pct, mandal_lgd, mandal_name, analysis_unit_id, analysis_unit_name, mandal_assign_method, wc21_tree_pct, wc21_shrub_pct, wc21_grass_pct, wc21_crop_pct, wc21_built_pct, wc21_bare_pct, wc21_water_pct, wc21_wetland_pct, wc21_dominant_code, dsm_elev_mean_m, dsm_elev_min_m, dsm_elev_max_m, dsm_elev_std_m, dsm_slope_mean_deg, dsm_slope_max_deg, dsm_slope_mean_pct, dsm_valid_px_count, dist_poly_reserve_forest_m, dist_cent_reserve_forest_m, in_reserve_forest, straddle_reserve_forest, dist_poly_krishna_flood_m, dist_cent_krishna_flood_m, in_krishna_flood, straddle_krishna_flood, dist_poly_hydro_waterbody_m, dist_cent_hydro_waterbody_m, in_hydro_waterbody, straddle_hydro_waterbody, dist_poly_hydro_canal_m, dist_cent_hydro_canal_m, in_hydro_canal, straddle_hydro_canal, dist_poly_hydro_stream_m, dist_cent_hydro_stream_m, in_hydro_stream, straddle_hydro_stream, dist_poly_flood_zone_mandal_m, dist_cent_flood_zone_mandal_m, in_flood_zone_mandal, straddle_flood_zone_mandal, dist_poly_ulb_govt_footprint_unverified_m, dist_cent_ulb_govt_footprint_unverified_m, in_ulb_govt_footprint_unverified, straddle_ulb_govt_footprint_unverified, dist_poly_hydro_any_m, dist_cent_hydro_any_m, dist_poly_road_apsdma_m, dist_cent_road_apsdma_m, dist_poly_road_vts_m, dist_cent_road_vts_m, dist_poly_road_pmgsy_m, dist_cent_road_pmgsy_m, road_poly_source_spread_m, dist_poly_apsdma_unlinked_school_m, dist_cent_apsdma_unlinked_school_m, legal_rule_status`

---

## 4. Final Sign-Off Gate
1. Confirm `legal_rule_status == "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS"` on all `243,931` cells.
2. Confirm `Stage12B_v2_SHA256_Manifest.csv` matches 100% of inputs and `v2` outputs on disk (`0` missing, `0` mismatched).
3. Present `Stage12B_QA_Report_v2.md` and `Stage12B_v2_SHA256_Manifest.csv` to supervisor before unlocking Stage 13 or any legal/suitability modeling.

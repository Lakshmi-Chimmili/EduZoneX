# Stage 12B Correction Validation Report (`v2`)

**Timestamp:** 2026-12-10 18:48:27  
**Validator Script:** `03_Scripts/stage12b_independent_qa_v2.py` (reads persisted `v2` files from disk; does not share `v1`/`v2` build helpers)  
**Overall Result:** **ALL VALIDATION CHECKS PASSED (`0` failures)**

---

## 1. Original Input & Prior Manifest Preservation (`AUD-H1`)

| Manifest Verified | Total Entries | Matched | Missing | Mismatched | Status |
|---|---:|---:|---:|---:|---|
| `Stage9B` | 86 | 86 | 0 | 0 | **PASS** |
| `Stage10` | 98 | 98 | 0 | 0 | **PASS** |
| `Stage11` | 105 | 105 | 0 | 0 | **PASS** |
| `Stage11A` | 113 | 113 | 0 | 0 | **PASS** |
| `Stage12A` | 35 | 35 | 0 | 0 | **PASS** |
| `Stage12A_Revision` | 43 | 43 | 0 | 0 | **PASS** |
| `Stage12B_v1` | 19 | 19 | 0 | 0 | **PASS** |
| `Stage12B_Targeted_Audit` | 15 | 15 | 0 | 0 | **PASS** |

---

## 2. Slope TIFF Bitwise & Metadata Verification (`AUD-B2`, `AUD-A1/A2`)
- **`Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif`:** `bitwise_identical_to_v1 = True`, `vertical_datum_absent = True`, `SLOPE_UNITS = degree`, `crs_epsg = EPSG:32644` (2D, `crs_is_compound = False`), `DSM` caveat present, `not_mislabelled_cog = True`. **PASS.**
- **`Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif`:** `bitwise_identical_to_v1 = True`, `vertical_datum_absent = True`, `SLOPE_UNITS = percent`, `crs_epsg = EPSG:32644` (2D), `DSM` caveat present, `not_mislabelled_cog = True`. **PASS.**

---

## 3. Independent Disk-Based Geometry Validation (`AUD-C1`, `AUD-G1`, `AUD-F2`)
- **Exhaustive Grid & Preservation Checks (`243,931` cells):**
  - All `243,931` polygons valid (`True`), unique `cell_id`s (`243,931`), `100%` `mandal_lgd` invariance vs `v1`, `dist_overlap_area_m2` sum = `2,416.0565 km²`, `is_internal_mandal_border_cell` (`5,610` cells) verified against `ref_lgd_mandals_18`, `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`. **PASS.**
- **Exhaustive `intersects` vs `dist_poly == 0.0` Verification (10 Raw Unmodified Layers + `hydro_waterbody` Invariant):**

| Layer | Verification Scope | True Intersections | `v2` Zero Distances | False Zeros | False Positives | Min Non-Zero Dist |
|---|---|---:|---:|---:|---:|---:|
| `reserve_forest` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 1,229 | 1,229 | **0** | **0** | 0.120140 m |
| `krishna_flood` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 20,485 | 20,485 | **0** | **0** | 0.002084 m |
| `hydro_waterbody` | `EXHAUSTIVE_PERSISTED_INVARIANT_ONLY (raw union tested via stratified sample below)` | 16,423 | 16,423 | **0** | **0** | 0.031073 m |
| `hydro_canal` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 2,862 | 2,862 | **0** | **0** | 0.016674 m |
| `hydro_stream` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 13,060 | 13,060 | **0** | **0** | 0.006274 m |
| `flood_zone_mandal` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 98,114 | 98,114 | **0** | **0** | 0.192017 m |
| `ulb_govt_footprint_unverified` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 8,858 | 8,858 | **0** | **0** | 0.003942 m |
| `road_apsdma` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 38,550 | 38,550 | **0** | **0** | 0.001719 m |
| `road_vts` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 68,195 | 68,195 | **0** | **0** | 0.000277 m |
| `road_pmgsy` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 34,163 | 34,163 | **0** | **0** | 0.000277 m |
| `apsdma_unlinked_school` | `EXHAUSTIVE_ALL_243931_RAW_EXPLODED` | 1,625 | 1,625 | **0** | **0** | 0.005066 m |

- **Stratified Sampled Verification Against Un-Subdivided, Un-Chunked Raw `union_all()` (All 11 Layers):**
  *(Explicitly labeled as **Stratified Sampled**, weighted to `0 < dist <= 5 m` boundary-adjacent cells, intersecting cells, and random cells; NOT claimed as exhaustive raw-union testing.)*

| Layer | Sample Scope | `in` Mismatches | Max `dist_poly` Diff vs Raw Union | Max `dist_cent` Diff vs Raw Union |
|---|---|---:|---:|---:|
| `reserve_forest` | Stratified (`n=291`) | **0** | 0.00e+00 m | 0.00e+00 m |
| `krishna_flood` | Stratified (`n=356`) | **0** | 4.22e-11 m | 4.12e-11 m |
| `hydro_waterbody` | Stratified (`n=399`) | **0** | 3.41e-11 m | 6.34e-11 m |
| `hydro_canal` | Stratified (`n=400`) | **0** | 0.00e+00 m | 0.00e+00 m |
| `hydro_stream` | Stratified (`n=400`) | **0** | 1.98e-11 m | 3.69e-11 m |
| `flood_zone_mandal` | Stratified (`n=322`) | **0** | 0.00e+00 m | 0.00e+00 m |
| `ulb_govt_footprint_unverified` | Stratified (`n=400`) | **0** | 0.00e+00 m | 0.00e+00 m |
| `road_apsdma` | Stratified (`n=400`) | **0** | 3.55e-15 m | 1.42e-14 m |
| `road_vts` | Stratified (`n=400`) | **0** | 3.55e-15 m | 3.11e-15 m |
| `road_pmgsy` | Stratified (`n=400`) | **0** | 1.33e-15 m | 1.42e-14 m |
| `apsdma_unlinked_school` | Stratified (`n=400`) | **0** | 0.00e+00 m | 0.00e+00 m |

- **Targeted Verification of `14` Fixed Road Cells & `6` Unclamped Constraint Cells (`AUD-G1`):**
  - `dist_poly_road_apsdma_m`: **`1`** cell fixed (`v2` gap `0.001719 m`)
  - `dist_poly_road_vts_m`: **`7`** cells fixed (`v2` range `0.000277`–`0.004821 m`)
  - `dist_poly_road_pmgsy_m`: **`6`** cells fixed (`v2` range `0.000277`–`0.003634 m`)
  - `v1` artificial `0.01 m` clamps removed and restored to exact `float64` gaps: `krishna_flood` (`1` cells), `hydro_stream` (`0` cells), `ulb_govt_footprint_unverified` (`1` cell). **PASS.**

---

## 4. Feature Dictionary Sync (`AUD-G2`)
- `feat_grid_100m_polygons`: **77** fields (incl. `geometry`), `exact_name_and_dtype_match = True`.
- `feat_grid_100m_centroids`: **8** fields, `exact_name_and_dtype_match = True`.
- `feat_analysis_units_17`: **117** fields, `exact_name_and_dtype_match = True`.
- `feat_lgd_mandals_18`: **78** fields, `exact_name_and_dtype_match = True`.

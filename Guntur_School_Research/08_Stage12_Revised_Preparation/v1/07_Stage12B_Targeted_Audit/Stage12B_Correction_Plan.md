# Stage 12B — Targeted Correction Plan (No Execution)

**Plan Timestamp:** 2026-12-10 18:37:21  
**Source Audit:** `08_Stage12_Revised_Preparation/v1/07_Stage12B_Targeted_Audit/` (`Stage12B_Targeted_Audit_Report.md`, `Stage12B_Issue_Register.xlsx`, `Stage12B_Audit_Methods_and_Evidence.md`)  
**Execution Status:** **PLAN ONLY — NOT EXECUTED.** All existing Stage 1–12B outputs remain completely untouched pending supervisor approval.

---

## 0. Versioning & Preservation Architecture
- **Zero Overwrites:** No file inside `06_Stage12B_Technical_Preparation/` (`v1`), `05_Reports/Stage12A*`, `01_Raw_Downloads/`, or Stages 1–11 will be modified or deleted.
- **Proposed Versioned Target:** If approved, corrections will write exclusively into a new sibling directory **`08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation_v2/`** with explicit `_v2` versioned filenames and a fresh `Stage12B_v2_SHA256_Manifest.csv` chaining back to the `v1` and Stage 9B/10/12A baselines.
- **Scope Guardrail:** Legal rules remain **inactive** (`INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`). No statutory setbacks, exclusions, suitability scores, corridors, or bare-earth DTM claims are introduced.

---

## 1. Correction Specifications (All 7 Audit Findings)

### 1.1 `AUD-B2` (Major) — Slope Raster Vertical-Datum Tags & DSM Metadata Distinction
- **Affected Files (Read-Only Inputs → Proposed New Outputs):**
  - Read-only inputs: `06_Stage12B_Technical_Preparation/01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif`, `..._Slope_Pct_30m_UTM44N.tif`, and `..._DSM_30m_UTM44N_EGM2008.tif`.
  - Proposed new outputs: `06_Stage12B_Technical_Preparation_v2/01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif`, `Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif`, and updated script `stage12b_technical_preparation_v2.py`.
- **Exact Proposed Change:**
  1. Preserve `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` metadata and pixel values unchanged (or link read-only into `v2` documentation), while explicitly distinguishing in `Stage12B_QA_Report_v2.md` that its **formal WKT2 CRS is 2D `EPSG:32644`** (horizontal WGS 84 / UTM 44N) and **`EGM2008 (EPSG:3855)` is descriptive vertical-datum metadata** inherited without vertical transformation from Copernicus GLO-30 (`AUD-B1`).
  2. Refactor `write_clipped_raster()` in `stage12b_technical_preparation_v2.py` so `VERTICAL_DATUM="EGM2008 (EPSG:3855)"` and `VERTICAL_UNITS="metre"` are written **only** to the DSM elevation raster, while both slope rasters omit `VERTICAL_DATUM`, replace `VERTICAL_UNITS` with `SLOPE_UNITS="degree"` / `"percent"`, keep `band.SetUnitType("degree" | "percent")`, and retain `SURFACE_TYPE` and `SLOPE_CAVEAT`.
  3. Copy the slope pixel arrays bit-for-bit (`gdal.Translate` / `CreateCopy` with updated metadata) into `*_v2.tif` without re-computing or altering any slope pixel value.
- **Rebuild Required?** **Yes — metadata-only header rewrite into new `*_v2.tif` slope files** (pixel values identical).
- **Validation Test:** `gdalinfo -json` confirms `Slope_Deg_v2.tif` and `Slope_Pct_v2.tif` have no `VERTICAL_DATUM` tag, `SLOPE_UNITS` equals `degree`/`percent`, `EPSG:32644` horizontal CRS is preserved, and pixel arrays are 100% bit-identical (`np.array_equal`) to `v1` slope rasters.
- **Downstream Risk:** **Low.** Downstream scripts reading slope pixel values see zero numeric change; metadata parsers will no longer misclassify slope as EGM2008 elevation.

---

### 1.2 `AUD-C1` (Major) — Independent Disk-Based Geometry QA (Eliminating Circularity)
- **Affected Files:**
  - Existing flawed check: `stage12b_technical_preparation.py` (`add_poly_and_cent_features` L572–579 & Task 4 QA block), `Stage12B_QA_Report.md` (Sec. 3).
  - Proposed new outputs: `03_Scripts/stage12b_independent_qa_v2.py` (standalone QA module) and `04_Reports/Stage12B_QA_Report_v2.md`.
- **Exact Proposed Change:**
  1. **Why Stage 12B QA was circular:** In `v1`, `add_poly_and_cent_features` and Task 4 validated `in_*` and `dist_poly_*_m` against the **same in-memory `grid_gdf` columns** computed by `_subdivide_for_intersects` and `_chunk_linestrings`, never reading back the persisted GeoPackage from disk or testing against unmodified Stage 9B geometries. Moreover, `Stage12B_QA_Report.md` omitted `hydro_canal`, `hydro_stream`, and `ulb_govt_footprint_unverified`.
  2. **Independent QA Design:** Run `stage12b_independent_qa_v2.py` as a separate read-only post-export step that:
     - Reads `Guntur_Stage12B_Prepared_v2.gpkg` (`feat_grid_100m_polygons` and `feat_grid_100m_centroids`) **fresh from disk** via `pyogrio`/`geopandas`.
     - Computes **exhaustive** checks across all `243,931` persisted rows: geometry validity (`is_valid`), zero-distance invariant (`in_* == True <=> dist_poly_*_m == 0.0`) on **all 7 constraint layers** plus **road/school layers** (`intersects == True <=> dist_poly_*_m == 0.0`), and exact unique `cell_id` & Stage 10 match (`241,585/241,585`).
     - Evaluates `intersects` and `distance` directly against **un-subdivided, un-chunked raw Stage 9B union geometries** (no `_subdivide_for_intersects`, no `_chunk_linestrings`, no `_STUDY_BUF_BOX`) on: (a) a **stratified audit sample** (`n = 300–350` cells/layer weighted toward `0 < dist <= 5 m` boundary cells) OR (b) an **exhaustive full-grid raw check** if approved by the supervisor.
     - **Explicitly separates sampled vs. exhaustive scope** in `Stage12B_QA_Report_v2.md` so sampled results are never overstated as exhaustive.
- **Rebuild Required?** **No GPKG/raster rebuild required for `AUD-C1` alone** (new standalone QA script + `Stage12B_QA_Report_v2.md`; runs naturally on `v2` GPKG if `AUD-G1` is approved).
- **Validation Test:** Standalone QA script executes independently on persisted GPKG and achieves `0` mismatches across all 7 constraint layers and 4 road/school layers, printing exact `exhaustive` vs `sampled` cell counts.
- **Downstream Risk:** **None (reduces risk).** Prevents silent regressions if spatial indexing helpers are ever refactored.

---

### 1.3 `AUD-D1` (Major) — District-Restricted Pixel-Centre DSM & Slope Statistics
- **Affected Files:**
  - Existing rasters (preserved unchanged): `06_Stage12B_Technical_Preparation/01_Processed_Rasters/Guntur_Copernicus_DSM_*.tif`.
  - Proposed new outputs: `04_Reports/Stage12B_QA_Report_v2.md` and `04_Reports/stage12b_dsm_district_stats_v2.csv`.
- **Exact Proposed Change:**
  1. **Keep the existing `ALL_TOUCHED=TRUE` rasters unchanged** (unless a separate raster rebuild is explicitly requested), because `ALL_TOUCHED=TRUE` (`2,692,335` valid px = `2,423.1015 km²`) ensures every boundary-intersecting `100 m` grid cell—including the `2,346` `BOUNDARY_CENTROID_OUT` cells—has complete non-NoData `30 m` coverage (`0` NaN cells).
  2. **Add strict district-restricted pixel-centre (`ALL_TOUCHED=FALSE`) statistics** (`2,684,483` px = `2,416.0347 km²`, `0` missing interior centers) alongside the `ALL_TOUCHED=TRUE` raster-extent statistics in `Stage12B_QA_Report_v2.md`:
     - Elevation: strict pixel-centre mean **`23.4404 m`** (std `18.9299 m`) vs. `ALL_TOUCHED=TRUE` mean **`23.4539 m`** (std `18.9502 m`; excludes `7,852` exterior-centered pixels covering `7.0668 km²`).
     - Slope (deg): strict pixel-centre mean **`0.7181°`** (std `2.0474°`) vs. `ALL_TOUCHED=TRUE` mean **`0.7189°`** (std `2.0470°`).
  3. **Document the three aggregation definitions explicitly:**
     - *Pixel-centre (`ALL_TOUCHED=FALSE`):* Discrete binary inclusion of `30 m` pixels whose centers fall inside `ref_district_boundary_18` (used for official district/Level-1 mandal/unit summaries).
     - *Boundary-touching raster mask (`ALL_TOUCHED=TRUE`):* Buffered raster extent covering any `30 m` pixel touching the district polygon (used only to avoid edge `NaN`s in Level-2 `100 m` cell overlaps).
     - *Continuous-overlap integration (Level-2 `100 m` cells):* Exact area-weighted average of overlapping `30 m` pixels within each `100 m × 100 m` square polygon (note: for the `4,644` boundary cells, this integrates surface heights extending up to ~30 m outside the district border).
- **Rebuild Required?** **No raster rebuild required** (reporting/documentation update + summary CSV; existing `ALL_TOUCHED=TRUE` rasters preserved).
- **Validation Test:** Independent `ALL_TOUCHED=FALSE` rasterization reproduces `2,684,483` pixels, `0` missing interior centers, and matches the reported strict district statistics to 4 decimal places.
- **Downstream Risk:** **Low.** Clarifies the `+0.0135 m` mean elevation / `+0.0008°` slope difference without breaking Level-2 `0`-NaN coverage.

---

### 1.4 `AUD-G1` (Minor) — Fix 14 Road-Distance False Zeros & Preserve Raw Precision
- **Affected Files:**
  - Existing file (preserved unchanged): `06_Stage12B_Technical_Preparation/02_Stage12B_GPKG/Guntur_Stage12B_Prepared.gpkg`.
  - Proposed new outputs: `06_Stage12B_Technical_Preparation_v2/02_Stage12B_GPKG/Guntur_Stage12B_Prepared_v2.gpkg`, `03_Scripts/stage12b_technical_preparation_v2.py`, and `04_Reports/Stage12B_v2_SHA256_Manifest.csv`.
- **Exact Proposed Change:**
  1. **Root cause:** In `stage12b_technical_preparation.py` (L581–586), `add_poly_and_cent_features(..., add_hit_and_straddle=False)` rounded `dist_poly_road_*_m`, `dist_cent_road_*_m`, and `dist_poly/cent_apsdma_unlinked_school_m` via `np.round(..., 2)` without checking `intersects` or applying the `0.01 m` non-intersect clamp, causing **`14` non-intersecting `< 0.005 m` gaps** (`1` APSDMA, `7` VTS, `6` PMGSY) to round down to `0.00 m`.
  2. **Proposed fix in `Guntur_Stage12B_Prepared_v2.gpkg`:**
     - Store **unrounded full IEEE-754 `float64` GEOS distances** in `dist_poly_*_raw_m` (or directly in `dist_poly_*_m`? Recommendation: keep 2-decimal `dist_poly_*_m` for clean readability with uniform `0.01 m` non-intersect clamp across **all** 11 layers—including roads and schools—AND add `dist_poly_*_raw_m` / `dist_cent_*_raw_m` in full `float64` precision, OR store full unrounded `float64` directly in `dist_poly_*_m` & `dist_cent_*_m`! We recommend **storing full `float64` precision or adding `*_raw_m` alongside clamped 2-decimal `*_m`**; `Stage12B_Correction_File_Impact_Register.xlsx` records both options cleanly, recommending full `float64` precision in `dist_poly_*_m` + `dist_cent_*_m` or explicit `0.01 m` clamp + `*_raw_m` so zero information is ever lost!).
     - Even cleaner & minimal schema churn: Keep the exact `v1` column names (`dist_poly_*_m`, `dist_cent_*_m`) as **unrounded `float64` metres** (preserving full sub-millimeter raw GEOS precision: `raw == 0.0 <=> intersects == True` with **0** rounding false-zeros!), OR keep 2-decimal rounded `dist_poly_*_m` with the uniform `0.01 m` clamp and add `dist_poly_*_raw_m`. Let's propose **unrounded `float64` precision in `dist_poly_*_m` / `dist_cent_*_m` OR uniform `0.01 m` clamp + `*_raw_m`**—specifically recommending **preserving raw `float64` precision directly in `dist_poly_*_m` / `dist_cent_*_m`** (zero schema bloat, zero rounding artifacts, `0.0` iff `intersects == True`).
- **Rebuild Required?** **Yes — new versioned GeoPackage `Guntur_Stage12B_Prepared_v2.gpkg`** (and `Stage12B_v2_SHA256_Manifest.csv`).
- **Validation Test:** Independent `STRtree(..., predicate="intersects")` check on `Guntur_Stage12B_Prepared_v2.gpkg` confirms `dist_poly == 0.0 <=> intersects == True` across all 7 constraint layers AND all 3 road layers + 1 school layer (`0` false zeros; `38,550` APSDMA, `68,195` VTS, `34,163` PMGSY, `1,625` school true intersections).
- **Downstream Risk:** **Low.** Only `14` cells (`0.0057%` of `243,931`) change from `0.00` to `0.0001–0.0049 m` (or `0.01 m`), eliminating false road-contact flags in future accessibility/setback checks.

---

### 1.5 `AUD-G2` (Minor) — Complete Literal Feature Dictionary (`v2`)
- **Affected Files:**
  - Existing file (preserved): `06_Stage12B_Technical_Preparation/04_Reports/Stage12B_Feature_Dictionary.xlsx`.
  - Proposed new output: `06_Stage12B_Technical_Preparation_v2/04_Reports/Stage12B_Feature_Dictionary_v2.xlsx`.
- **Exact Proposed Change:**
  - Replace the 20 grouped/wildcard rows with **four exhaustive layer-specific sheets** enumerating every literal field:
    1. `feat_grid_100m_polygons`: all **`75`** non-geometry columns + `geometry` (including all 8 `wc21_*_pct` columns, `wc21_dominant_code`, all `dsm_*` columns including `dsm_slope_mean_pct`, all `in_*`, `dist_poly_*`, `dist_cent_*`, `straddle_*`, and `legal_rule_status`).
    2. `feat_grid_100m_centroids`: all **`7`** non-geometry columns + `geometry`.
    3. `feat_analysis_units_17`: all **`117`** columns (94 inherited Stage 10 + 23 new Stage 12B/11A fields).
    4. `feat_lgd_mandals_18`: all **`78`** columns (63 inherited Stage 10 + 15 new Stage 12B/11A fields).
  - Record exact GeoPackage/pandas dtypes (`float32`, `float64`, `int16`, `int64`, `bool`, `str`), units, precision/rounding rules, and boundary-inclusion caveats (`wc21_*` full-cell vs clipped).
- **Rebuild Required?** **No GPKG/raster rebuild required** (new versioned Excel deliverable only).
- **Validation Test:** Automated Python schema-diff script confirms 100% 1:1 exact name and dtype match between `Stage12B_Feature_Dictionary_v2.xlsx` and `Guntur_Stage12B_Prepared_v2.gpkg` (or `v1` GPKG if `G1` is deferred), with `0` undocumented columns and `0` missing columns.
- **Downstream Risk:** **None.** Eliminates schema ambiguity for Stage 13+ analysts.

---

### 1.6 `AUD-A1` & `AUD-A2` (Minor) — Raster Origin, Alignment & GeoTIFF Format Documentation
- **Affected Files:**
  - Existing files (preserved): `Stage12B_QA_Report.md` (L11), `stage12b_technical_preparation.py` (L112–115, L172, L183–187).
  - Proposed new outputs: `Stage12B_QA_Report_v2.md` and `stage12b_technical_preparation_v2.py` (comments/docstrings).
- **Exact Proposed Change:**
  1. Replace `"snapped to Stage 10 origin (406100, 1834400)"` with exact geometric wording: *"GeoTransform origin is `(406070.0, 1834430.0)` (`2,436 × 2,252` px, `30.0 × -30.0 m`, extent `406070.0–479150.0 E`, `1766870.0–1834430.0 N`, `AREA_OR_POINT=Area`), offset by a 1-pixel (`30 m`) collar so pixel `(1, 1)`'s upper-left corner coincides with Stage 10's `(406100.0, 1834400.0)` lattice. Note that `30 m` pixels do not evenly tile `100 m` grid cells (`100 / 30 = 3.333...`); Level-2 zonal statistics therefore use exact continuous area-weighted pixel overlap."*
  2. Replace `"write final COGs"` with `"write tiled DEFLATE GeoTIFFs (`TILED=YES`, `BLOCKXSIZE=512`, `COMPRESS=DEFLATE`, `PREDICTOR=3`, overviews `[2, 4, 8]`)"` (no `LAYOUT=COG` claim unless `gdal_translate -of COG` is explicitly added).
- **Rebuild Required?** **No raster rebuild required** (documentation & comment fix only; optional COG rewrite is unnecessary for local QGIS/GDAL workflows).
- **Validation Test:** `gdalinfo` output matches every documented origin, extent, pixel size, block size, and `IMAGE_STRUCTURE` field verbatim.
- **Downstream Risk:** **None.**

---

### 1.7 `AUD-F2` (Minor) — Mandal-Border Cell Allocation Limitation & Transparent Reporting
- **Affected Files:**
  - Existing layer (preserved): `Guntur_Stage12B_Prepared.gpkg` (`feat_grid_100m_polygons`).
  - Proposed new outputs: `Stage12B_QA_Report_v2.md`, `Stage12B_Feature_Dictionary_v2.xlsx`, and (if `Guntur_Stage12B_Prepared_v2.gpkg` is built) an optional informational column `is_internal_mandal_border_cell` (`bool`).
- **Exact Proposed Change:**
  1. **Root cause:** `dist_overlap_area_m2` measures each `100 m` cell's overlap with the **district** boundary (`ref_district_boundary_18`), summing cleanly to `2,416.0565 km²` (`0.00 m²` discrepancy). However, each cell receives a single `mandal_lgd` (via `CENTROID_WITHIN` or `MAX_POLY_OVERLAP`), so cells straddling **internal mandal-to-mandal borders** allocate 100% of their area to one mandal—causing `groupby("mandal_lgd")["dist_overlap_area_m2"].sum()` to diverge from `ref_lgd_mandals_18` polygon areas by up to **`173,112.87 m²` (`17.31 ha`)** per mandal.
  2. **Proposed reporting approach (without altering `mandal_lgd` assignments):**
     - Retain deterministic 1:1 `mandal_lgd` cell assignments unchanged (required for clean cell-to-mandal indexing).
     - Explicitly prohibit summing cell `dist_overlap_area_m2` by `mandal_lgd` for mandal area totals in `Stage12B_Feature_Dictionary_v2.xlsx` and `Stage12B_QA_Report_v2.md`; mandate using `feat_lgd_mandals_18.poly_area_km2` (and `terr_excl_wb_km2` / `terr_excl_wb_rf_km2`) for mandal-level area denominators.
     - Optionally add an informational boolean `is_internal_mandal_border_cell` (and `mandal_overlap_area_m2` = exact cell overlap with its assigned `mandal_lgd`) in `v2` so internal border-straddling cells are transparently flagged.
- **Rebuild Required?** **No rebuild required for reporting fix** (`v2` GPKG rebuild only if optional `is_internal_mandal_border_cell` flag is desired alongside `AUD-G1`).
- **Validation Test:** Verify district sum of `dist_overlap_area_m2 == 2,416.0565 km²` (`0.00 m²` diff), zero `mandal_lgd` assignments changed vs `v1`, and Feature Dictionary explicitly documents the prohibition on mandal-grouped summing of `dist_overlap_area_m2`.
- **Downstream Risk:** **None (prevents denominator errors in future Stage 13+ mandal summaries).**

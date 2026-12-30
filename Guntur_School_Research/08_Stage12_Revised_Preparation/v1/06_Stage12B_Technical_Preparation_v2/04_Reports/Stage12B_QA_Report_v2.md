# Stage 12B v2 Technical Spatial Preparation — QA & Methods Report

**Timestamp:** 2026-12-10 18:48:27  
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
- **Mandal-Border Allocation Limitation (`AUD-F2`):** `dist_overlap_area_m2` records each cell's overlap with `ref_district_boundary_18` (summing to exact `2,416.0565 km²`). Because cells straddling internal mandal borders (`5,610` cells flagged by informational `is_internal_mandal_border_cell`) assign 100% of their area to a single `mandal_lgd`, summing `dist_overlap_area_m2` by `mandal_lgd` diverges from `ref_lgd_mandals_18` areas by up to **`17.31 ha`** (`173,112.87 m²`). **Never sum `dist_overlap_area_m2` by `mandal_lgd` for mandal areas**; use `feat_lgd_mandals_18.poly_area_km2` and `terr_excl_wb_km2`.
- **Full `float64` Distances (`AUD-G1`):** All `dist_poly_*_m` and `dist_cent_*_m` columns in `v2` store full IEEE-754 `float64` distances (no 2-decimal rounding, no `0.01 m` clamps), eliminating all `14` false-zero road distances (`1` APSDMA, `7` VTS, `6` PMGSY) and removing the `6` artificial `0.01 m` clamps from `v1`.

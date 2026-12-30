# Stage 13 Batch 3 — Execution & Validation Report (`IND-D02`)

**Date:** 2026-12-10T18:25:57.804626+00:00  
**Authorization:** Supervisor Explicitly Authorized **Batch 3 ONLY (`IND-D02 — District-clipped ESA WorldCover 2021 (10 m)`)**  
**Prerequisites Verified:** `15/15` upstream manifests (`560` entries), `Batch 0` (`4/4`), `Batch 1` (`7/7`), `Batch 2` (`9/9`), `Batch 2 Independent Audit` (`6/6`, verdict **`ACCEPT BATCH 2 WITH CONDITIONS`**)  
**Harmonization Register:** Batch 2 minor findings **`AUD-B2-01`**, **`AUD-B2-02`**, and **`AUD-B2-03`** logged cleanly for downstream Batch 6/7 reporting; Batch 2 files remain bit-for-bit unchanged.  
**Batch 3 Status:** **`BATCH 3 COMPLETE — READY FOR INDEPENDENT AUDIT`**

---

## 1. Exact Formula, Denominator & Class Mapping

For each `100 m × 100 m` cell `i` (`N = 243,931`) in `EPSG:32644` overlaid against `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` (`7600 × 7100 px`, `gt = [405000, 10, 0, 1836000, 0, -10]`, `NoData = 0`) and `ref_district_boundary_18` (`2,416.056474 km²`):

- **Eight Approved Classes & Output Fields (`Catalogue v1.2` & `Execution Matrix`):**
  - `10`: Tree cover -> `wc21_tree_clip_pct`
  - `20`: Shrubland -> `wc21_shrub_clip_pct`
  - `30`: Grassland -> `wc21_grass_clip_pct`
  - `40`: Cropland -> `wc21_crop_clip_pct`
  - `50`: Built-up -> `wc21_built_clip_pct`
  - `60`: Bare / sparse vegetation -> `wc21_bare_clip_pct`
  - `80`: Permanent water bodies -> `wc21_water_clip_pct`
  - `90`: Herbaceous wetland -> `wc21_wetland_clip_pct`
  - Plus locked denominator/method fields: `wc21_clip_px_n` (`int32`, `0..100`) and `wc21_clip_method` (`str`).
- **Calculation Rules (Zero `<10 px` cutoff):**
  1. `INTERIOR_EXACT_100PX` (`239,287` cells where `boundary_class == 'COMPLETE_INTERIOR'`): `wc21_clip_px_n = 100`; `wc21_<cls>_clip_pct == 100.0 * N(i, c) / 100` (verified identical to `IND-D01`).
  2. `CLIPPED_10M_PIXEL_CENTERS` (`4,409` boundary cells with `wc21_clip_px_n` in `1..100`): `wc21_<cls>_clip_pct = 100.0 * N_in_dist(i, c) / wc21_clip_px_n(i)` using `ALL_TOUCHED=FALSE` `10 m` pixel centers strictly inside `ref_district_boundary_18`.
  3. `SUBPIXEL_VECTOR_FALLBACK` (`235` tiny `BOUNDARY_CENTROID_OUT` slivers with `wc21_clip_px_n == 0` and positive intersection area `1.95e-7` to `364.76 m²`): `wc21_<cls>_clip_pct = 100.0 * A_in_dist(i, c) / sum_c A_in_dist(i, c)` via exact intersection of `10 m` pixel squares with `cell_i ∩ ref_district_boundary_18`.

---

## 2. Border-Cell Treatment & Exhaustive Validation Results

| Metric / Check | Verification Scope | Observed Result |
|---|---|---|
| Total grid cells preserved | **EXHAUSTIVE** (`243,931`) | `243,931` cells matching `feat_grid_100m_polygons` & `stage13_tier3_base_grid_243931.parquet` `cell_id` 1:1; `0` NaNs |
| `INTERIOR_EXACT_100PX` parity vs `IND-D01` | **EXHAUSTIVE** (`239,287`) | Exact `wc21_clip_px_n == 100` and `max |clip - full| == 0.0` across all `8` classes on all `239,287` interior cells |
| Border cell partition (`4,644` cells) | **EXHAUSTIVE** (`4,644`) | `4,409` `CLIPPED_10M_PIXEL_CENTERS` (`px_n = 1..100`) + `235` `SUBPIXEL_VECTOR_FALLBACK` (`px_n = 0`) |
| GDAL vs Shapely pixel-center agreement | **EXHAUSTIVE** (`464,400` px) | `0` pixel differences across all `464,400` `10 m` pixel centers in the `4,644` boundary cells (`231,881` inside district) |
| Boundary cells changed vs `IND-D01` | **EXHAUSTIVE** (`4,644`) | `2,000` / `4,644` boundary cells differ from unclipped `IND-D01` (`max diff > 1e-9%`) |
| Clipped compositional sum | **EXHAUSTIVE** (`243,931`) | `sum(wc21_<cls>_clip_pct) == 100.0%` across `100%` of `243,931` cells (`max error = 1.42e-14%`) |
| Clipped pixel area reconciliation | **EXHAUSTIVE** (`24,160,581` px) | `24,160,581` valid `10 m` pixel centers = `241,605.81 ha` (`+0.16 ha` vs continuous district vector `241,605.6474 ha`) |
| Unclipped vs clipped isolation | **EXHAUSTIVE** | `stage13_tier3_base_grid_243931.parquet` untouched; new `stage13_ind_d02_wc21_clipped_243931.parquet` omits unclipped columns |
| Immutability of Batch 0, 1, 2 & Audits | **EXHAUSTIVE** | Batch 0 (`4/4`), Batch 1 (`7/7`), Batch 2 (`9/9`), Audit (`6/6`), and `15/15` upstream manifests unchanged |

**Stop Boundary Confirmation:** Execution stopped cleanly after Batch 3. Zero Batch 4–7 (`IND-B02/B03/C05/D03/D04/E02/E03/E05/F04/F05`) or sensitivity (`SENS-01..07`) calculations were executed.

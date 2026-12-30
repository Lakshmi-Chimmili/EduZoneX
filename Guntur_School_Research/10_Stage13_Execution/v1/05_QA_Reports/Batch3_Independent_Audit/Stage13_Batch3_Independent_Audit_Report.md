# Stage 13 Batch 3 — Independent Read-Only Audit Report (`IND-D02`)

**Audit Date:** 2026-12-10  
**Scope Audited:** Stage 13 Batch 3 (`IND-D02 — District-clipped ESA WorldCover 2021 (10 m)`) under `10_Stage13_Execution\v1\`  
**Highest-Priority Focus:** All `235` tiny `BOUNDARY_CENTROID_OUT` slivers processed under `SUBPIXEL_VECTOR_FALLBACK`

---

## 1. Executive Verdict

**FINAL VERDICT: `ACCEPT BATCH 3 WITH CONDITIONS`**

All **`243,931` cells** in `stage13_ind_d02_wc21_clipped_243931.parquet` (`239,287` interior cells, `4,409` pixel-center clipped border cells, and `235` `SUBPIXEL_VECTOR_FALLBACK` boundary slivers) were exhaustively reconstructed directly from raw `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif`, `ref_district_boundary_18`, and `feat_grid_100m_polygons`. Every single percentage across all `243,931 × 8 = 1,951,448` cell-class values reproduces to float64 machine precision (`<= 1.42e-14%`), with `0` CRITICAL, `0` MAJOR, and `0` MODERATE findings, `2 MINOR` findings (`AUD-B3-01`, `AUD-B3-02`), and `2 OBSERVATION` notes (`AUD-B3-03`, `AUD-B3-04`).

**Conditions for Acceptance:**
1. **`AUD-B3-01` (`MINOR`):** Treat companion field `wc21_clip_valid_area_m2` strictly as a **per-cell denominator matching `wc21_clip_method`** (`px_n × 100 m²` on pixel-center rows vs exact continuous vector area on fallback rows) and **prohibit summing it across the district** (which mixes the two denominators to `2,416.065356 km²`). Keep all `10` locked `Execution Matrix` fields primary in downstream Batch 4–6 joins.
2. **`AUD-B3-02` (`MINOR`):** Enforce Dependency `DEP-07` in Batch 5 (`SENS-05`) and Batch 6 (`IND-F04`): `ev_s4_wc21_cover_status` on the `4,644` border cells promotes formally to `VERIFIED` after both `batch_3_DONE.json` and `SENS-05` QA pass, while keeping `wc21_clip_px_n` discretization granularity visible.
3. **Prior Batch 2 Conditions Preserved:** Carry `AUD-B2-01` (`Evidence_Class`), `AUD-B2-02` (`IND-F02` overlap wording), and `AUD-B2-03` (`IND-A13a` pooled ratio wording) forward into Batch 6/7 reporting.

> **Stop Boundary:** This audit does **not** authorize Batch 4 or sensitivity calculations. Batch 4 requires separate explicit supervisor approval.

---

## 2. Integrity & Upstream Boundary Verification (Exhaustive)
- **Upstream Manifests (`verify_batch0_manifests`):** `15/15` manifests (`560/560` entries + `3/3` governance artifacts) = **PASS** (Stage 7, Stage 12B v2, Stage 13 Design v1.2 unmodified).
- **Prior Stage 13 Deliverables:** Batch 0 (`4/4`), Batch 1 (`7/7`), Batch 2 (`9/9`, including untouched `stage13_tier3_base_grid_243931.parquet`), and Batch 2 Independent Audit (`6/6`) match disk SHA-256 100%.
- **Batch 3 Deliverables & Stop Boundary:** Batch 3 Manifest (`5/5`), `_markers/batch_3_DONE.json`, and `stage13_runtime_guards.verify_batch3_d02_prerequisite('Batch 4', 'IND-D03')` pass cleanly (`DONE / True`); all `75` files in `10_Stage13_Execution\v1` scanned with `0` Batch 4–7 or `SENS` artifacts.

---

## 3. Special Exhaustive Audit: All `235` `SUBPIXEL_VECTOR_FALLBACK` Slivers

Every single one of the `235` slivers (`wc21_clip_px_n == 0`, all `BOUNDARY_CENTROID_OUT`) was independently intersected with `ref_district_boundary_18` and overlapping `10 m × 10 m` WorldCover pixel squares:

- **Methodological Authorization Verified:** `Stage13_Indicator_Catalogue_v1.2.xlsx` (Row 32), `Stage13_43_Indicator_Execution_Matrix.xlsx` (`IND-D02`), and `Stage13_Methodology_Design_v1.2.md` (`L24`) explicitly mandate falling back to exact `10 m` vector intersection overlap inside `cell_i ∩ ref_district_boundary_18` with method enum `SUBPIXEL_VECTOR_FALLBACK` when `wc21_clip_px_n == 0`, with zero `<10 px` or arbitrary minimum-area cutoffs.
- **Intersection Containment & Anti-Double-Counting:** `max |Σ A_in_dist(i, c) - (cell_i ∩ District).area| = 1.75e-9 m²` across all `235` cells (`0` external area leaked; `0` cross-cell/district double-counting; `0` NoData hits). Sliver areas span `1.9456e-7 m²` to `364.7619 m²` (`0` zero-area geometries).
- **Reconstructed Area & 8-Class Proportions (`1,880` values):** `max |recon_valid_area - wc21_clip_valid_area_m2| = 0.00e+00 m²`; `max |obs_pct - exp_pct| = 1.42e-14%` across all `235 × 8` values (`6/235` multi-class slivers; **`107/235`** differ from Batch 2 full-box `IND-D01`, proving zero copying from unclipped cells).
- **Why `wc21_clip_px_n = 0` & `sum = 100%` Is Valid:** `wc21_clip_px_n` strictly measures the integer count (`0..100`) of `10 m` pixel **centers** inside `cell_i ∩ District`, whereas `SUBPIXEL_VECTOR_FALLBACK` switches to continuous **area-weighted polygon intersection** normalized by `Σ A_in_dist(i, c) > 0`.

---

## 4. Exhaustive Reconstruction of Border (`4,409`) & Interior (`239,287`) Cells
- **`4,409` `CLIPPED_10M_PIXEL_CENTERS` Border Cells (`464,400` total border pixels):** `GDAL RasterizeLayer(ALL_TOUCHED=FALSE)` and independent `shapely.contains_xy` agree with **`0` pixel mismatches** (`231,881` inside-district pixel centers). All `4,409` cells match raw reconstructed percentages to `0.00e+00%`. Together with `107` changed slivers, **`2,000` of `4,644` boundary cells** differ from unclipped `IND-D01`.
- **`239,287` `COMPLETE_INTERIOR` Cells (`INTERIOR_EXACT_100PX`):** `shapely.within(cell, dist_geom)` matches `boundary_class == 'COMPLETE_INTERIOR'` with `0` mismatches; `100%` have `wc21_clip_px_n == 100`, `0.00e+00%` difference from raw `WC21`, and `0.00e+00%` difference from Batch 2 `IND-D01`.

---

## 5. District Area & Evidence/Schema Audit
- **Area Reconciliation (`OBSERVATION AUD-B3-03`):**
  - Continuous `ref_district_boundary_18` area == `sum(dist_overlap_area_m2)` = **`2,416,056,473.61 m²` (`2,416.056474 km²` / `241,605.6474 ha`)**.
  - Rasterized pixel-centre area = `24,160,581 px × 100 m²` = **`2,416,058,100.00 m²` (`2,416.058100 km²` / `241,605.81 ha`)**.
  - Difference = **`+1,626.39 m²` (`+0.1626 ha`)** due strictly to `ALL_TOUCHED=FALSE` `10 m` perimeter discretization; the rasterized total is distinct from continuous vector district area.
- **Mixed Companion Area Column (`MINOR AUD-B3-01`):** `sum(wc21_clip_valid_area_m2) = 2,416,065,355.81 m²` blends pixel-center area (`243,696` cells) and vector sliver area (`235` cells) and must never be summed district-wide.
- **Schema, Guardrails & `Evidence_Class` (`MINOR AUD-B3-02`):** `ind_d01_unclipped_separated = True`, `wc21_clip_method` taxonomy cleanly separates the three denominators, and `0` thresholds, legal rules, or suitability scores exist.

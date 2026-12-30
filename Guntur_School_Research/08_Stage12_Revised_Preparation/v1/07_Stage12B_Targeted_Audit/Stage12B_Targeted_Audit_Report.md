# Stage 12B Targeted Audit Report (Read-Only — Existing Outputs Only)

**Audit Timestamp:** 2026-12-10 18:33:28  
**Audited Folder:** `C:\Guntur_School_Research\08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation\`  
**Audit Mode:** Strictly read-only. Zero Stage 12B scripts were re-run, no outputs were rebuilt, and no statutory rules or scores were activated.

---

## Executive Acceptance Summary
- **Overall Technical Reliability:** **Conditionally Reliable (Accept with Targeted Metadata/Documentation Fixes or Minor Targeted Rebuild)** — zero Critical defects were found; all `243,931` polygon geometries, `241,585` Stage 10 cell ID matches, DSM/slope numeric rasters, ESA WorldCover aggregations, and SHA-256 integrity chains passed independent verification.
- **Confirmed Defects Found:** **3 Major** (`AUD-B2` erroneous `VERTICAL_DATUM=EGM2008` tag on slope rasters; `AUD-C1` circular in-memory geometry QA in original script; `AUD-D1` inconsistent `ALL_TOUCHED=TRUE` vs `FALSE` district DSM masking across levels) and **6 Minor** (`AUD-A1` misleading origin wording, `AUD-A2` missing `LAYOUT=COG`, `AUD-B1` 2D CRS vs custom EGM2008 tag, `AUD-F2` mandal-level sum pitfall on `dist_overlap_area_m2`, `AUD-G1` `14` false-zero road distances from `<0.005 m` rounding, `AUD-G2` incomplete literal rows in Feature Dictionary).
- **Outputs Requiring Rebuild Only If Corrected:** Only the **two slope GeoTIFF headers** (`AUD-B2`, metadata only) and optionally `Guntur_Stage12B_Prepared.gpkg` (`AUD-G1`, `14` road cells `<= 0.005 m` -> `0.01 m`) would require targeted updates upon supervisor approval.

---

## Findings by Mandatory Check (A–H)

| Check | Status | Defect Count | Key Findings |
|---|---|---|---|
| **A. Raster origin & alignment** | **Verified** | 2 Minor (`AUD-A1`, `AUD-A2`) | Actual GeoTransform origin is `(406070.0, 1834430.0)` (`2436 × 2252`, `30 m`), placing pixel `(1,1)` at Stage 10 origin `(406100, 1834400)`. Report wording claiming raster origin was snapped to `(406100, 1834400)` is imprecise. Files are tiled DEFLATE GeoTIFFs, not `LAYOUT=COG`. |
| **B. Vertical datum metadata** | **Verified** | 1 Major (`AUD-B2`), 1 Minor (`AUD-B1`), 1 Info (`AUD-B3`) | Formal WKT2 CRS is 2D `EPSG:32644` (`crs_is_compound=False`); `EGM2008 (EPSG:3855)` is stored only as custom string tags, and **no vertical datum transformation occurred**. Defect `AUD-B2`: slope rasters erroneously carry `VERTICAL_DATUM=EGM2008 (EPSG:3855)`. DSM-not-DTM caveat is preserved (`AUD-B3`). |
| **C. Geometry QA independence** | **Failed (orig QA) / Verified (indep)** | 1 Major (`AUD-C1`) | Original script QA (`stage12b_technical_preparation.py` L572–579, Task 4 QA block) was circular (checking variables created by the same subdivided/chunked pipeline) and omitted 3 layers in the QA table. Independent audit against persisted GPKG + raw un-chunked union geometries confirmed **`0` `in_*` mismatches** and **`0.0000 m` raw distance discrepancy** across all 7 constraint layers. |
| **D. District-restricted DSM stats** | **Verified** | 1 Major (`AUD-D1`) | `ALL_TOUCHED=TRUE` mask (`2,692,335` px = `2423.1015 km²`) includes **`7,852` exterior-centered pixels (`7.0668 km²`)** outside Guntur (`2416.0565 km²`), shifting mean elevation from `23.4404 m` (`ALL_TOUCHED=FALSE`: `2,684,483` px) to `23.4539 m` and mean slope from `0.7181°` to `0.7189°`. Level-1 units used `ALL_TOUCHED=FALSE` while Level-2 cells used `ALL_TOUCHED=TRUE`. |
| **E. ESA WorldCover consistency** | **Verified** | 1 Info (`AUD-E1`) | `EPSG:32644`, `10 m × -10 m`, origin `(405000, 1836000)`, `NoData=0`. Only the 8 valid classes occur (`0` NoData/other codes); all `243,931` cells sum to `100%`. Limitation: `4,644` boundary cell boxes include exterior land cover outside Guntur, whereas Level-1 units are clipped (`0.73 ha` rasterization diff). |
| **F. Grid & spatial assignment** | **Verified** | 1 Minor (`AUD-F2`), 1 Info (`AUD-F1`) | All `243,931` polygons are exact `100 × 100 m`, valid (`True`), unique `cell_id`s, `100%` match on `241,585` Stage 10 cells, `0` null mandals (`239,287` complete, `2,298` bdry-in, `2,346` bdry-out), district overlap area sum = `2,416.0565 km²`. Grouping `dist_overlap_area_m2` by `mandal_lgd` diverges up to `17.31 ha` per mandal due to unsplit internal border cells (`AUD-F2`). |
| **G. Precision & reproducibility** | **Verified** | 2 Minor (`AUD-G1`, `AUD-G2`), 1 Info (`AUD-G3`) | `14` false-zero road distances (`1` APSDMA, `7` VTS, `6` PMGSY) where `<0.005 m` non-intersecting gaps rounded to `0.00` because `0.01 m` clamp was omitted for `add_hit_and_straddle=False`. Feature Dictionary lacks explicit literal rows for 66 `feat_grid_100m_polygons` columns (`wc21_*`, etc.). |
| **H. Integrity & preservation** | **Verified** | 1 Info (`AUD-H1`) | **100% SHA-256 verified** (`0` missing, `0` mismatched) across Stage 12A (`35/35`), Stage 12A-Revision (`43/43`), Stage 12B (`19/19`), Stage 9B (`86/86`), Stage 10 (`98/98`), Stage 11 (`105/105`), and Stage 11A (`113/113`). |

---

## Recommended Supervisor Decision Options
1. **Accept Stage 12B outputs provisionally with documentation-only addenda (`AUD-A1/A2/B1/D1/E1/F2/G2`)**, OR
2. **Authorize a targeted Stage 12B-Patch** (upon approval only) to: (a) remove `VERTICAL_DATUM=EGM2008` from the two slope GeoTIFF headers (`AUD-B2`), (b) apply the `0.01 m` sub-cm clamp to road/school distances (`AUD-G1`), and (c) expand `Stage12B_Feature_Dictionary.xlsx` (`AUD-G2`) and `Stage12B_QA_Report.md` (`AUD-A1/C1/D1`).

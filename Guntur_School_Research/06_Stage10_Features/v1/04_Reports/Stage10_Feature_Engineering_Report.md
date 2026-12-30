# Stage 10 — Controlled Spatial Feature Engineering & Variable Definition Report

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

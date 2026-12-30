# SYM-R06 Methodology Decision Report — Audit Decomposition & Provisional Status

- **Generated (UTC):** `2026-12-11T19:29:27.360261+00:00`
- **Authorization Baseline:** `AUTH-S14-UI-DEV-01` (`WP14-03`–`WP14-09` PROHIBITED; Stage 13 `37/37` immutable; `VAR-A` preserved without silent replacement)
- **Authoritative Sources:** `stage13_tier3_base_grid_243931.parquet`, `stage13_ind_d02_wc21_clipped_243931.parquet`, `stage13_batch4_tier3_indicators_243931.parquet`, `stage13_f04_f05_grid_243931.parquet`
- **Core Decision:** **`RETAIN VAR-A UNCHANGED AS DIAGNOSTIC BASELINE; REJECT ARBITRARY CUTOFF REPLACEMENT; RENAME USER-FACING OUTPUT AS PROVISIONAL DIAGNOSTIC CANDIDATE POOL`**

---

## 1. Scientific Investigation of Current `SYM-R06` (`37,183` Cells, `VAR-A`)

Independent source inspection confirms that the current rule:
`SYM-R06 := (NOT SYM-R01..R05) AND (ind_d03_open_clip_pct > 0) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m == 0)`
reproduces exact deterministic assignment across `243,931` cells (`37,183` / `146,501` / `50,576` / `9,671` / `0`), yet suffers **four structural conflations** when interpreted as a priority school-site corridor:

1. **Agricultural Cropland Conflated with Non-Agricultural Open Land:**
   - Verified identity across all `243,931` cells (max float residual `1.42e-14`):
     `ind_d03_open_clip_pct = wc21_shrub_clip_pct + wc21_grass_clip_pct + wc21_bare_clip_pct + wc21_crop_clip_pct`, whereas `ind_d03_noncrop_open_clip_pct = wc21_shrub_clip_pct + wc21_grass_clip_pct + wc21_bare_clip_pct`.
   - Within `SYM-R06` (`37,183` cells): **`29,344` cells (`78.92%`) contain cropland only (`ind_d03_noncrop_open_clip_pct == 0%`)** (mean crop `80.15%`, mean non-crop open `2.82%`). Only `7,839` (`21.08%`) have any non-crop open land (`>0%`), and only `458` (`1.23%`) reach `>=50%` non-crop open cover.
   - Because `> 0%` admits tiny residual slivers, **`5,881` cells (`15.82%`) have `< 50%` open cover** (`1,810` `< 10%`), **`2,719` (`7.31%`) are `>= 50%` built-up (`1,183 >= 80%`)**, and **`2,370` are `>= 50%` tree canopy**.
2. **Road Proximity Conflated with Geometric Cell-Line Intersection:**
   - `ind_e02_d_min_m = min(ind_e01_dist_poly_apsdma_m, ind_e01_dist_poly_vts_m, ind_e01_dist_poly_pmgsy_m)` measures Euclidean polygon edge distance to three separate correlated road networks. Setting `ind_e02_d_min_m == 0` strictly selects **`100 m` cells intersected by a road line** (`19,035` hit `1` source [`3,595` APSDMA-only, `14,000` VTS-only, `1,440` PMGSY-only]; `9,346` hit `2` sources; **`8,802` hit all `3` sources simultaneously**), while excluding adjacent off-road buildable parcels (`0 < d_min <= 100 m` or `<= 250 m`) into `SYM-R05B`.
3. **Road Intersection Conflated with Legal Accessibility:**
   - `ind_e01_dist_poly_* == 0` only proves centerline intersection at `100 m` raster scale; it does **not** verify public Right-of-Way (`ROW`), carriageway width, divider restrictions, or legal access (`FMB` / revenue village maps unacquired).
4. **Potential Search Locations Conflated with Available Land:**
   - Every cell in `SYM-R06` (`37,183/37,183`) carries `TENURE_UNVERIFIED_DISTRICTWIDE = True`, `FLOOD2024_HTTP499_UNAVAILABLE = True`, `ESZ_HTTP499_UNAVAILABLE = True`, `BARE_EARTH_DTM_UNAVAILABLE = True`, and `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.

---

## 2. Seven Separated Diagnostic Variables Integrated into Outputs

Without mutating `VAR-A`, `symbolic_screening_grid_243931.parquet` and the Web GIS SQLite Cell Inspector now expose **seven explicit unblended diagnostic variables** on all `243,931` cells:

1. **Agricultural / cropland proportion:** `wc21_crop_clip_pct` (`%` of clipped `100 m` cell, Stage 13 Batch 3/4).
2. **Non-agricultural open-cover proportion:** `ind_d03_noncrop_open_clip_pct` (`shrub + grass + bare %`).
3. **Built-up proportion:** `wc21_built_clip_pct` (`%` urban/built cover; paired with `wc21_tree_clip_pct`).
4. **Road intersection by source:** `road_hit_apsdma`, `road_hit_vts`, `road_hit_pmgsy` (`(0, 1)`) and `road_hit_sources_n` (`0..3`).
5. **Road proximity by source:** `ind_e01_dist_poly_apsdma_m`, `ind_e01_dist_poly_vts_m`, `ind_e01_dist_poly_pmgsy_m` (`m`), plus `ind_e02_d_min_m`, `ind_e02_d_max_m`, `road_poly_source_spread_m`.
6. **Environmental constraint status:** `env_constraint_status` (`MAPPED_RF_FLOOD_OR_HYDRO_OVERLAP`, `IND_D04_OPTICAL_WATER_DISAGREEMENT_ONLY`, `COARSE_MANDAL_FLOOD_ZONE_ONLY`, `NO_MAPPED_LOCAL_OVERLAP_FLOOD2024_ESZ_MISSING`).
7. **Evidence completeness:** `ev_completeness_summary` (`V=2|P=2|U=1|X=1|NA=2`) + individual unresolved/unavailable gates (`FLOOD2024_HTTP499_UNAVAILABLE`, `ESZ_HTTP499_UNAVAILABLE`, `TENURE_UNVERIFIED_DISTRICTWIDE`, `BARE_EARTH_DTM_UNAVAILABLE`).

---

## 3. Alternative `SYM-R06` Formulations Evaluated (`symbolic_r06_alternative_comparison.csv`)

| Alt ID | Rule Summary | Resulting Cells | % Grid | Diff vs VAR-A | Crop-Only % | Built >=50% Cells | Decision |
|---|---|---:|---:|---:|---:|---:|---|
| `ALT-0` | VAR-A Baseline — Provisional Diagnostic Candidate Pool (Current Retained Baseline) | `37,183` | 15.24% | `+0` (+0.00%) | 78.92% | `2,719` | RETAINED AS VAR-A DIAGNOSTIC POOL (RENAMED IN USER UI; NOT A VERIFIED CORRIDOR) |
| `ALT-1` | Open Majority & Low Built-Up Filter (>=50% Open & <50% Built, d_min == 0) | `31,292` | 12.83% | `-5,891` (-15.84%) | 83.70% | `0` | DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED AS OPERATIONAL RULE (UNGROUNDED 50% CUTOFF) |
| `ALT-2` | Open Majority Excluding Built & Tree Canopy (>=50% Open & Built+Tree <50%, d_min == 0) | `31,196` | 12.79% | `-5,987` (-16.10%) | 83.79% | `0` | DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED (UNGROUNDED 50% CUTOFF) |
| `ALT-3` | Non-Crop Terrestrial Open Cover Only (noncrop_open > 0% & built < 50%, d_min == 0) | `6,351` | 2.60% | `-30,832` (-82.92%) | 0.00% | `0` | DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED (PREMATURE CROP EXCLUSION WITHOUT WEBLAND) |
| `ALT-4` | Substantial Non-Crop Open Cover (noncrop_open >= 25% & built < 50%, d_min == 0) | `1,174` | 0.48% | `-36,009` (-96.84%) | 0.00% | `0` | DIAGNOSTIC SENSITIVITY ONLY — REJECTED (UNJUSTIFIED 25% THRESHOLD & EXTREME SHRINKAGE) |
| `ALT-5` | Multi-Source Road Consensus (>=2 Road Sources at 0 m & Open>=50% & Built<50%) | `15,031` | 6.16% | `-22,152` (-59.58%) | 82.98% | `0` | DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED (PENALIZES RURAL SINGLE-SOURCE ROADS) |
| `ALT-6` | Road Proximity Band d_min <= 100 m (Open>=50% & Built<50%, Off-Flood) | `67,367` | 27.62% | `+30,184` (+81.18%) | 87.63% | `0` | DIAGNOSTIC SENSITIVITY ONLY — PROVISIONAL PROXIMITY BENCHMARK |
| `ALT-7` | Road Proximity Band d_min <= 250 m (Open>=50% & Built<50%, Off-Flood) | `97,614` | 40.02% | `+60,431` (+162.52%) | 89.65% | `0` | DIAGNOSTIC SENSITIVITY ONLY — PROVISIONAL PROXIMITY BENCHMARK |

---

## 4. Scientific Decision & User-Facing Governance Standard

1. **Why No New Hard Threshold Is Adopted Operational Yet:**
   - Selecting `>=50%` open (`ALT-1`, `31,292` cells) or `>=25%` non-crop open (`ALT-4`, `1,174` cells) or `100 m` / `250 m` Euclidean proximity (`ALT-6`, `67,367`; `ALT-7`, `97,614`) introduces **uncalibrated spatial thresholds** not derived from Andhra Pradesh Building Rules (`G.O.Ms.No.119`–`273`), UDISE+/Samagra Shiksha campus norms, `FMB` access widths, or `CCLA Webland` parcel boundaries.
   - Excluding all cropland (`ALT-3`, `6,351` cells) prematurely discards agricultural-fringe tracts that public land acquisition or alienated revenue land may legally occupy, while `10 m` ESA WorldCover confuses seasonal fallow with scrub.
2. **Formal Rule Status (`PROVISIONAL`):**
   - **Rule `SYM-R06` remains strictly `PROVISIONAL` and `VAR-A` (`37,183` cells) is preserved intact without silent replacement.**
   - All `ALT-1`–`ALT-7` diagnostics are published transparently alongside `VAR-A`.
   - Across user-facing Web GIS views, exports, and the IEEE manuscript, `Priority Search Corridor` is explicitly framed as **`Provisional Diagnostic Candidate Pool (Road-Intersected Open Cover)`** rather than a verified priority search corridor.

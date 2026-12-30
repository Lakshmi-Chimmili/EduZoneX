# Workstream B — Five-Category Quantitative-Symbolic Screening Architecture

- **Authorization Status:** **ARCHITECTURE & DIAGNOSTIC PARTITION COMPLETED** *(Zero legal rules activated; zero weights, arbitrary scores, cutoffs, or synthetic parcels created)*
- **Controlling Inputs:** `10_Stage13_Execution/v1/02_Tier3_Grid/stage13_tier3_base_grid_243931.parquet`, `stage13_batch4_tier3_indicators_243931.parquet`, `04_Completeness/stage13_f04_f05_grid_243931.parquet`, `01_Tier1_2_Tables/stage13_udise_5stratum_units_17.csv`, `stage13_tier2_base_spatial_units_mandals.csv`.

---

## 1. Non-Arbitrary Symbolic Design Principles

1. **Zero Invented Weights or Composite Scores:** Preserves Stage 13 `SEP-09` and `DEC-S14-ADD-05`. Every grid category is assigned deterministically via transparent first-order **boolean predicates** over audited Stage 13 indicators.
2. **Zero Inactive Statutory Activation:** `legal_rule_status` stays `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`. Physical forest/hydro/flood overlaps trigger factual physical screening categories rather than claiming active APBR statutory setbacks.
3. **Zero Silent Missing-Evidence Clearing:** Every cell in `stage13_f04_f05_grid_243931.parquet` (`243,931/243,931`) carries `FLOOD2024_HTTP499_UNAVAILABLE=True`, `ESZ_HTTP499_UNAVAILABLE=True`, `TENURE_UNVERIFIED_DISTRICTWIDE=True`, `BARE_EARTH_DTM_UNAVAILABLE=True`, and `LEGAL_6AMEND_INCOMPLETE=True`. Therefore, **even Priority Search Corridors strictly require downstream `WP14-03`–`WP14-08` verification and never assert parcel availability**.

---

## 2. Deterministic Five-Category Classification Predicates (`N = 243,931` Verified Exact Partition)

| Output Category | Deterministic Symbolic Predicate (No Invented Cutoffs) | Observed Grid Cells (`PROJECT_SCREENING_STRATA_DIAGNOSTIC.csv`) | Governance & User Caveat |
|---|---|---:|---|
| **5. Excluded Area** | Statutory legal/hazard final exclusion (`verified_reserve_forest_stat == 1` OR `certified_ftl_in == 1` OR `flood2024_in == 1` OR `verified_esz_in == 1`) **ONLY AFTER `WP14-03`/`WP14-06` authorization**. | **`0` in Track 1** *(unless supervisor explicitly authorizes provisional physical exclusion of `con_reserve_forest` [`1,229`], `con_hydro_waterbody` [`16,423`], or `con_krishna_flood` [`20,485`])* | Preserves Stage 13 prohibition against premature legal exclusions while clearly isolating affected cells in Category 3 below. |
| **3. Constraint-Affected Area** | (`in_reserve_forest == 1` OR `in_krishna_flood == 1` OR `in_hydro_waterbody == 1` OR `in_hydro_canal == 1` OR `in_hydro_stream == 1` OR `straddle_* == 1`) **OR** `ind_d04_hydro_disagree_flag == 1`. | **`50,576` cells (`20.73%`)** (`49,463` direct/straddle physical + `1,113` additional `IND-D04` optical water disagreement) | Non-compensatory physical/hydro flag; requires Irrigation FTL, Forest Sec. 4/20 & WALTA buffer verification. |
| **4. Insufficient Evidence** | Outside Category 3/5 where WorldCover open terrestrial cover `ind_d03_open_clip_pct == 0` (`3,966` dense built/tree inside coarse mandal flood + `5,705` dense built/tree outside flood; note missing `Flood2024`/`ESZ`/`DTM`/`tenure` also affects all cells globally). | **`9,671` zero-open cells (`3.96%`)** *(disclosed separately from `60,144` open coarse-flood cells)* | Explicitly flags zero open terrestrial cover plus missing Flood2024 (`HTTP 499`), ESZ (`HTTP 499`), bare-earth DTM (`DSM != DTM`), and cadastral tenure (`0%`). |
| **2. Potential Search Area — Additional Evidence Required** | Outside Cat 3/5, `ind_d03_open_clip_pct > 0`, AND (`ind_e02_d_min_m > 0` [`86,357`] OR `in_flood_zone_mandal == 1` [`60,144`]). Open terrestrial cells free of mapped primary hydro/forest polygons, still requiring Flood2024/ESZ/DTM, road ROW, and CCLA/IGRS tenure checks. | **`146,501` cells (`60.06%`)** | Requires Flood2024, ESZ, DTM, legal ROW & Webland/Sec. 22A verification prior to any parcel delineation. |
| **1. Priority Search Corridor** | Outside Cat 3/5 AND `in_flood_zone_mandal == 0` AND `ind_d03_open_clip_pct > 0` AND `ind_e02_d_min_m == 0` *(adjacent to >=1 mapped APSDMA/VTS/PMGSY road line)*, combined transparently at Analysis Unit tier with Tier-1/Tier-2 school-need & WorldPop demographic overlays (`zero fixed threshold`). | **`37,183` cells (`15.24%`)** base corridor pool | Strictly **Search Corridor Only — Not Available Land (`TENURE_UNVERIFIED_DISTRICTWIDE=True`, `dist_poly=0 != legal ROW`, Flood2024/ESZ/DTM pending)**. |
| **Total Verified Partition** | Mutually exclusive, collectively exhaustive across `stage13_f04_f05_grid_243931.parquet` (`STRAT-01`..`STRAT-06`). | **`243,931` (`100.00%`)** | Zero dropped cells; zero invented scores/weights. |

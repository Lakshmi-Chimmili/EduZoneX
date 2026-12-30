# Stage 13 Design `v1.2` — Quantitative–Symbolic Methodology & Data-Lineage Specification

**Date:** 2026-12-10  
**Version:** `v1.2` (Supervisor-Authorized Audit Closure of `AUD13-01`–`AUD13-05` under `D13-01`–`D13-07`)  
**Status:** Design Specification Complete (`43` active atomic indicators) — **Zero Calculations Executed**  
**Non-Parcel Scope Guard:** District-wide school-need & physical feasibility zone screening in current Guntur District (`18` LGD Mandals). Ownership, vacancy, encumbrance, legal clearance, and field engineering remain unverified.

---

## 1. Summary of Cumulative Revisions (`v1` -> `v1.1` -> `v1.2`)

- **Retained (`22`):** `IND-A04`, `A05`, `A06`, `A07`, `A09`, `A12`, `B01`, `B02`, `B04`, `C01`, `C02`, `C03`, `C04`, `D01`, `D04` (border-aligned + WorldCover raster/district lineage complete), `D05`, `E01`, `E02`, `E03`, `E04`, `F01` (with mandatory mandal-flood resolution guard), `F02`.
- **Rejected & Removed (`3`):** `IND-A02` (pooled SCR -> internal QA benchmark check only), `IND-B05` (obsolete 2011 child cohort), `IND-F03` (`2/18`-mandal unverified ULB poramboke footprint).
- **Revised & Atomized (`13` -> `21` active atomic rows):**
  - `IND-A01` & `IND-A03` (`D13-01` / `INC-01` / `AUD13-01`): Explicitly **prohibit** Stage 12B v2 pooled public-school fields (`udise_pub_*`, `udise_scr_calc`, `udise_ptr_calc`); compute strictly from `02_Processed_Data/v2_verified/Guntur_School_Master_2024_25.csv` across `5` clean `managment` strata (`{1,2,3}`, `{4}`, `{5}`, `{90,92}`, `{98}`) + `rural_urban` (`1/2`), with all stale `v1` comparison/correlation text removed.
  - `IND-A08` -> **`IND-A08a`**, **`A08b`**, **`A08c`**: Separate sex-applicable Toilet Coverage `%`, Pupil-to-Toilet Ratio, and universal CWSN Toilet Coverage `%` (locked `1,790`/`1,806` denominators).
  - `IND-A09` (`AUD13-04`): Persists strictly separate universal ramp metric **`ind_a09_ramp_deficit_all_pct`** (`N=1,818`) vs conditional handrail metric **`ind_a09_handrail_deficit_cond_pct`** (`n=1,678`; `n=140` `NOT_APPLICABLE` preserved) with explicit counts (`ind_a09_n_all`, `ind_a09_n_ramp_present`, `ind_a09_n_handrail_na`); never blended.
  - `IND-A10` -> **`IND-A10a`**, **`A10b`**, **`A10c`**, **`A10d`**: Separate Composite Functional Drinking Water/Handwash (`N=1,818`), ICT Lab & `26` contradictions (`N=1,818`), HS Physics Lab (`n=188`), and Playground (`AUD13-04`: strictly separate persisted outputs **`ind_a10d_no_pg_all_pct`** on `N=1,818` vs **`ind_a10d_no_alt_pg_cond_pct`** on conditional `n=108` with `n=1,710` `NOT_APPLICABLE` preserved).
  - `IND-A11` -> **`IND-A11a`**, **`A11b`**, **`A11c`**: Separate verified Management/Stage (`A11a`), Gender/Social (`A11b`), and provisional sparse BPL/Minority/CWSN diagnostics (`A11c`, zero-fill prohibited).
  - `IND-A12` (`AUD13-01` / `AUD13-05`): Terrestrial-normalized school & enrolment density strictly from Stage 7 CSV `5` strata; explicitly measures **concentrated institutional attendance (commuting-hub capacity pressure)**, NOT concentrated resident demand.
  - `IND-A13` -> **`IND-A13a`** (`Tier 2` point density) & **`IND-A13b`** (`Tier 3` cell proximity); strictly **unlinked** from UDISE+ `1,818` records.
  - `IND-B03` (`AUD13-01`): **`Institutional-Attendance-to-Modelled-Population Concentration Diagnostic`** (never Net Enrolment Rate or verified demand rate); linked cleanly to `IND-A11a` and `IND-B01`.
  - `IND-C05` (`D13-03`/`D13-07`): Pure continuous bivariate deciles & Spearman correlations (`0` regime cutoffs).
  - `IND-D02`, `IND-D03`, `IND-D04` (`D13-02`/`D13-07`/`INC-06`/`AUD13-02`): Uniformly locked clipped schema **`wc21_<cls>_clip_pct`**, **`wc21_clip_px_n`**, and **`wc21_clip_method`** (sub-pixel fallback when `px == 0`; zero arbitrary thresholds); `IND-D04` explicitly links `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif`, `ref_district_boundary_18`, and `IND-D02`.
  - `IND-E02` (`AUD13-03`/`D13-07`): Pure continuous `road_poly_source_spread_m` and empirical `243,931`-cell deciles (`> 700 m P90` cutoff removed permanently).
  - `IND-E05` (`INC-07`/`AUD13-02`): 3-regime weighted/interior proximity quantiles isolating `5,610` internal mandal-border cells (`Regime C` explicitly references `feat_lgd_mandals_18` & `ref_lgd_mandals_18`).
  - `IND-F04` (`INC-02`/`AUD13-05`) & `IND-F05` (`INC-03`/`D13-07`): Eight atomic single-status completeness columns (`ev_s1_udise_core_status`..`ev_s8_crit_unavail_status`) and five locked integer count columns (`ev_n_verified`..`ev_n_not_applicable`) summing strictly to `8` for every unit, mandal, and grid cell, auditing the `8` underlying evidence constructs (distinct from `43` active indicators), plus threshold-free blind-spot & continuous bias/spread covariates.

---

## 2. Three-Tier Scale-Isolation, Locked Output Schemas & Safeguards

1. **Tier 1 (`1,818` UDISE+ Schools) & Tier 2 (`17` Analysis Units / `18` Mandals):**
   - Clean 5-stratum UDISE+ metrics live strictly at Tier 1 and Tier 2 (`17` Analysis Units, `GNT_EW` combined). Never distribute unit rates to `100 m` grid cells or match `1,790` `A_apsdma_schools_lgd506` points to `pseudocode`s.
   - Conditional vs universal denominators (`IND-A09`: `ind_a09_ramp_deficit_all_pct` `N=1,818` vs `ind_a09_handrail_deficit_cond_pct` `n=1,678`; `IND-A10d`: `ind_a10d_no_pg_all_pct` `N=1,818` vs `ind_a10d_no_alt_pg_cond_pct` `n=108`) are persisted as separate columns with raw denominator counts and `NOT_APPLICABLE` rows (`n=140`, `n=1,710`) preserved intact.
   - `WorldPop 2020 & 2025 R2025A` (`1 km`) remains strictly at Tier 2 (`17` units / `18` mandals) as `[WP2020, WP2025]` (`0` `100 m` downscaling); `Census 2011` (`IND-B04`) stays quarantined.
2. **Tier 3 (`243,931` `100 m` Polygons, `EPSG:32644`):**
   - `ALL_TOUCHED=FALSE` Level-1 DSM (`2,684,483` px) stays separate from `ALL_TOUCHED=TRUE` Level-2 (`2,692,335` px); **DSM-not-DTM** disclosure stays mandatory (`Evidence_Class = VERIFIED` strictly as Copernicus GLO-30 DSM surface; ground-terrain caveat preserved in `Expected_Limitations`).
   - `ESA WorldCover 2021` boundary cells (`4,644`) use locked columns `wc21_<cls>_clip_pct`, `wc21_clip_px_n`, `wc21_clip_method` consistently across `IND-D02`, `IND-D03`, `IND-D04`, and `SENS-05`.
   - `APSDMA`, `APSAC VTS`, and `PMGSY DRRP` remain unmerged (`r = 0.45–0.54`), Euclidean only, continuous spread without cutoffs (`IND-E01`–`E05`).
   - **Mandal-Level Flood Provenance Guard (`IND-F01`):** `in_flood_zone_mandal` (`98,114` cells from `7` coarse binary mandal polygons covering `12/18` mandals) MUST preserve mandal-level attribution and MUST NEVER be mislabeled as verified `100 m` cell flood observation. `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.
3. **Locked `IND-F04` Persisted Completeness Schema & Zero-Blending Rule (`SEP-09`):**
   - Persisted slot fields: `ev_s1_udise_core_status`, `ev_s2_worldpop_1km_status`, `ev_s3_dsm_terrain_status`, `ev_s4_wc21_cover_status`, `ev_s5_roads_3src_status`, `ev_s6_phys_con_local_status`, `ev_s7_legal_apbr_status`, `ev_s8_crit_unavail_status`.
   - Persisted tally fields: `ev_n_verified`, `ev_n_provisional`, `ev_n_unresolved`, `ev_n_unavailable`, `ev_n_not_applicable` (`sum == 8`).
   - Stage 13 `v1.2` defines zero suitability scores, weights, MCDA/fuzzy/neural/DST models, or priority search corridors.

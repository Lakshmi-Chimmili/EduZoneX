# Stage 13 Design v1 — Complete Contents Extract (Read-Only Reference)

**Generated:** 2026-12-10  
**Source Folder:** `09_Stage13_Design/v1/` (preserved unchanged)

---

## PART 1 — `Stage13_Open_Decisions.md` (Complete Verbatim Contents)

# Stage 13 — Open Methodological Questions, Data Gaps & Supervisor Decisions

**Date:** 2026-12-10  
**Scope:** Issues identified during Stage 13 methodology and data-lineage design requiring explicit supervisor direction before Stage 13 indicator calculation / Stage 14 screening execution. Zero assumptions or invented thresholds have been substituted.

---

## 1. Decisions Requiring Supervisor Approval Before Executing Stage 13 Calculations

| Decision ID | Category | Issue / Methodological Question | Options Available | Design Recommendation (Pending Approval) |
|---|---|---|---|---|
| **D13-01** | **Management Group Granularity (School Need)** | Stage 12B v2 (`udise_pub_*`) pooled `managment` codes `{1,2,3,4,90,92,98}` (`1,088` schools) against Private Unaided `{5}` (`730` schools). However, `Govt-Aided {4}` (`90` schools, PTR `28.54`), `Govt/Local Body {1,2,3}` (`982` schools, SCR `19.45–26.49`, PTR `17.84–18.79`), `Central {90,92}` (`5` schools), and `Unrecognized Madarsa {98}` (`11` schools) behave very differently. | **Opt A:** Separate **5 strict groups** (`{1,2,3}` State/Local Body, `{4}` Govt-Aided, `{5}` Private Unaided, `{90,92}` Central/Social Welfare, `{98}` Unrecognized) plus `rural_urban` (`1/2`) and pooled benchmark.<br>**Opt B:** Retain Stage 12B v2 2-way split (`{1,2,3,4,90,92,98}` vs `{5}`). | **Opt A** (strict `{1,2,3}` Govt/Local Body separation gives clean public-investment diagnostics while retaining `{4}` Aided & `{5}` Private cleanly). |
| **D13-02** | **Boundary-Cell ESA WorldCover Clipping (`IND-D02`, `4,644` cells)** | Persisted `wc21_*_pct` in Stage 12B v2 (`feat_grid_100m_polygons`) covers all `100` `10 m` pixels in each `100 m × 100 m` cell, importing neighbor-district cover on `4,644` external border cells (`2,298` centroid-in + `2,346` centroid-out). | **Opt A:** Authorize computing **`wc21_*_clipped_pct`** strictly over `10 m` pixels inside `ref_district_boundary_18` alongside unclipped `IND-D01`.<br>**Opt B:** Mask border cells via `is_boundary_cell` and evaluate land cover strictly on `239,287` `COMPLETE_INTERIOR` cells only. | **Opt A** (retain both full-box `IND-D01` and clipped `IND-D02`, preserving `4,644` border cells without cross-district contamination). |
| **D13-03** | **DSM vs Bare-Earth DTM Screening Treatment (`IND-C05`)** | Copernicus GLO-30 is a `DSM` (buildings + canopy inflate heights/slopes), and bare-earth LiDAR DTM / `HEM` error masks are unavailable locally (`Stage12A_Revision_Raster_Validation.md`). | **Opt A:** Proceed using Copernicus GLO-30 strictly as **surface DSM** alongside the `IND-C05` built/tree artifact diagnostic (`wc21_built_pct`, `wc21_tree_pct`) and prohibit bare-earth steepness cutoffs.<br>**Opt B:** Acquire external bare-earth ground data / LiDAR before any terrain indicator execution. | **Opt A** for district-wide zone screening, deferring engineering earthwork grading to site survey. |
| **D13-04** | **18-Mandal UDISE+ Split (`GNT_EW`) & Level-2 Demand Attribution** | UDISE+ 2024–25 blocks `"GUNTUR"` and `"GUNTUR EAST"` cannot be split cleanly across LGD `Guntur West (5074)` and `Guntur East (6833)` (`17` Analysis Units vs `18` Mandals). Also Census 2011 (`79,959` diff) remains unresolved. | **Opt A:** Keep all UDISE+ metrics strictly at **`17` Analysis Units** (`GNT_EW` combined) and keep macro WorldPop (`[2020, 2025]`) at `17/18` units, with `0` downscaling to `100 m`.<br>**Opt B:** Attempt manual address/PIN verification of all `589` `GNT_EW` UDISE+ schools before execution. | **Opt A** now (preserve `GNT_EW` unity); treat `589`-school manual ward split (`Opt B`) only as a separate optional Stage 13B task if field ward maps exist. |
| **D13-05** | **Legal Setback Activation Gate (`AP Building Rules 2017–2026` & Jurisdiction)** | Six intermediate amendments (`G.O. 401`, `180`, `175`, `145`, `7`, `20`), OCR verification of `G.O. 4` & `G.O. 273` scanned tables, verified Irrigation FTL maps, and APCRDA vs GP boundary limits remain unresolved. | **Opt A (Keep Inactive):** Execute Stage 13 quantitatively using raw physical distances (`IND-F01`) and completeness flags (`IND-F04`/`F05`) with **zero invented setbacks**.<br>**Opt B (Pause for Legal Retrieval):** Acquire missing G.O.s (`20/2025` live on DTCP; `401, 180, 175, 145, 7` from TUDA/AP archives), verify OCR tables, and confirm CRDA boundary before next stage. | **Opt A** for Stage 13 indicator calculation execution; **Opt B** mandatory prior to any Stage 14 legal compliance / setback filtering. |
| **D13-06** | **Blocked Government Hazard & ESZ Services (`HTTP 499`)** | `APSAC/PROTECTED` (Wildlife/ESZ) and `APSDMA/Flood` + `APSDMA2025` (Sept 2024 Flood) require authentication tokens (`HTTP 499`). | **Opt A:** Proceed with Stage 13 indicator computation keeping `FLOOD2024_HTTP499_UNAVAILABLE` & `ESZ_HTTP499_UNAVAILABLE` permanently active on 100% of zones/cells.<br>**Opt B:** Supervisor provides authorized APSDMA/APSAC vector exports prior to zone screening. | Supervisor choice; **Opt A** maintains epistemic honesty; **Opt B** removes the two biggest environmental blind spots. |
| **D13-07** | **Stage 14 Screening Envelope & Empirical Quantile Policy (No Invented Cutoffs)** | Stage 11A `D11A-9` and Stage 13 strictly prohibit invented threshold cutoffs (`tau_theta`, `N_cells`, arbitrary slope/SCR thresholds). | Confirm whether Stage 13 outputs should strictly expose raw values, empirical district quantiles (`P10..P90`), and multi-source intervals (`IND-A`..`IND-F`), deferring any policy threshold or normative RTE/NEP benchmark selection to an explicit supervisor-approved Stage 14 decision. | **Recommended:** Compute zero policy cutoffs in Stage 13; present pure empirical metrics & uncertainty intervals first. |

---

## 2. Summary of Unresolved Local Data Gaps Limiting Stage 13 Scope

1. **Missing Statutory Texts & Jurisdiction Boundary:** `G.O.Ms.No.401 (2017)`, `180 (2020)`, `175 (2022)`, `145 (2023)`, `7 (2025)`, `20 (2025)`, verified `G.O.4`/`273` tables, certified Irrigation FTL maps (`tanks_with_data` exists in only `9/18` mandals), Forest Dept gazette boundaries, and APCRDA vs rural GP boundary polygon.
2. **Blocked Environmental APIs (`HTTP 499`):** `APSAC/PROTECTED` (ESZ) and `APSDMA/Flood` / `APSDMA2025` (2024 Flood).
3. **Unresolved Demographic Reconciliation:** Census 2011 `79,959` district gap (`2,280,250` vs `2,200,291`), `Guntur East` `109,216 / 11 HH` artifact, `26` anomalous village rows, and absent post-2011 verified resident `6–17` cohort data.
4. **Absent Land Tenure & District-Wide Cadastre:** `opt_ulb_govt_lands_unverified` covers only `2/18` mandals (`Guntur` & `Pedakakani`) with `>89%` non-transferable poramboke/water/railway headings; `16/18` mandals have `0` parcel data (`CCLA Webland / Adangal` absent).
5. **Unreconciled School Geolocation Crosswalk:** `1,818` UDISE+ 2024–25 school records (no XY) vs `1,790` unlinked APSDMA school points (`A_apsdma_schools_lgd506`).
6. **Absent Bare-Earth Elevation & Network Routing:** No LiDAR bare-earth DTM or Copernicus `HEM`/`WBM` masks; no road carriageway widths (`9 m`/`12 m`), speeds, turn topology, or travel-time verification across APSDMA/VTS/PMGSY.

---

## PART 2 — `Stage13_Methodology_Design.md` (Complete Verbatim Contents)

# Stage 13 — Quantitative–Symbolic Methodology and Multi-Scale Indicator Design

**Date:** 2026-12-10  
**Version:** Stage 13 Design `v1` (Design Specification Only — Zero Calculations Executed)  
**Primary Spatial Input:** `08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation_v2/02_Stage12B_GPKG/Guntur_Stage12B_Prepared_v2.gpkg`  
**Scope Statement:** *An Explainable, Constraint-Aware Quantitative–Symbolic Geospatial Framework for District-Wide School-Need Assessment and Spatial Feasibility Zone Screening in Current Guntur District (18 LGD Mandals), Andhra Pradesh.*  
**Non-Parcel Disclaimer:** This framework screens macro school-need pressure and grid-level physical/proximity/environmental evidence patterns. It does **NOT** evaluate cadastral parcel ownership, land vacancy, encumbrance, legal alienation eligibility, or site engineering readiness.

---

## 1. Epistemic Alignment with Stages 1–12B v2

1. **Methodological Positioning (Stage 11A `D11A-1`, `D11A-8`):** Zero neural networks are trained (`0` verified ground-truth parcel labels), and Dempster–Shafer numerical belief/plausibility masses (`m_k`) are retired in favor of **direct multi-source empirical intervals + non-compensatory multi-domain completeness vectors + explicit sensitivity toggles**, avoiding DST independence violations (`r = 0.45–0.54` across road sources; fluvial overlap across hydro/flood layers) and invented thresholds/weights.
2. **Stage 12B v2 Corrections Adopted:** All `100 m` vector proximities preserve unrounded IEEE-754 `float64` precision (`0` false-zero road distances); slope GeoTIFFs use corrected 2D `EPSG:32644` headers (`VERTICAL_DATUM` removed, `SLOPE_UNITS` set); Level-1 `ALL_TOUCHED=FALSE` DSM stats (`2,684,483` px) stay separated from Level-2 `ALL_TOUCHED=TRUE` (`2,692,335` px); `5,610` internal mandal-border cells are flagged (`is_internal_mandal_border_cell`) to prevent the `17.31 ha` area-summation fallacy.
3. **Legal Status (`Stage 12A` & `Stage 12A-Revision`):** Six intermediate AP Building Rules amendments (`G.O.Ms.No. 401`, `180`, `175`, `145`, `7`, `20`), OCR table verification on `G.O. 4`/`273`, APCRDA vs non-UDA Gram Panchayat boundary mapping, and Forest/FTL certifications remain incomplete. Therefore **`legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`** throughout Stage 13 (`0` statutory setback widths applied).

---

## 2. Three-Tier Spatial Analysis Architecture (Strict Scale Isolation)

| Spatial Tier | Spatial Unit & Schema Source | Valid Indicator Domains Assigned Here | Strict Aggregation / Downscaling Prohibition |
|---|---|---|---|
| **Tier 1 — School Level (`S`)** | `1,818` verified UDISE+ 2024–25 records (`Guntur_School_Master_2024_25.csv`, PK=`pseudocode`); strictly separated from `1,790` unlinked APSDMA points (`A_apsdma_schools_lgd506`). | `IND-A01`, `IND-A03`–`IND-A11` (SCR, PTR, contract teacher share, classroom repair, building status, boundary wall, sex-applicable & CWSN toilets, ramp/handrail, functional drinking water, ICT/HS labs, BPL/enrolment flags). | UDISE+ rows lack verified point XY coordinates; NEVER transfer UDISE+ attributes onto `A_apsdma_schools_lgd506` points (`1,790` vs `1,818`) or `100 m` cells. |
| **Tier 2 — Administrative Unit Level (`U` / `M`)** | **17 Analysis Units** (`feat_analysis_units_17`, combining `Guntur East` + `Guntur West` as `GNT_EW`) & **18 Official LGD Mandals** (`feat_lgd_mandals_18`). | **17 Units ONLY:** All management- and rural/urban-disaggregated UDISE+ rates (`IND-A01`–`IND-A12`) and `IND-B03` (`enr_total / WorldPop`).<br>**Both 17 Units & 18 Mandals:** WorldPop 1 km intervals & terrestrial densities (`IND-B01`–`IND-B02`), DSM `ALL_TOUCHED=FALSE` stats (`IND-C04`), clipped ESA WorldCover 2021 + provisional SIS-DP 10K (`IND-D05`), 3-source full & terrestrial road densities (`IND-E04`), unit road quantiles (`IND-E05`), quarantined Census audit (`IND-B04`), Level-1 Completeness Vector (`IND-F04`). | NEVER split `GNT_EW` UDISE+ enrolment/ratios across `Guntur East` (`6833`) and `Guntur West` (`5074`). NEVER distribute unit/mandal rates uniformly onto `100 m` cells. NEVER sum `100 m` cell `dist_overlap_area_m2` by `mandal_lgd`. |
| **Tier 3 — Micro-Cell Polygon Grid Level (`G`)** | **243,931** `100 m × 100 m` square polygons in `EPSG:32644` (`feat_grid_100m_polygons`: `239,287` complete interior, `2,298` `BOUNDARY_CENTROID_IN`, `2,346` `BOUNDARY_CENTROID_OUT`). | DSM surface elevation/relief/slope & artifact flag (`IND-C01`–`IND-C03`, `IND-C05`), ESA WorldCover 2021 full (`IND-D01`) & district-clipped (`IND-D02`), physical open/water shares (`IND-D03`, `IND-D04`), 3 unmerged road edge distances & envelope/straddle (`IND-E01`–`IND-E03`), unlinked APSDMA school proximity (`IND-A13`), inactive physical constraint distances & edge straddles (`IND-F01`), boundary metadata (`IND-F02`), optional ULB proximity note (`IND-F03` `2/18` mandals only), cell Completeness Vector & Blind-Spot Flags (`IND-F04`, `IND-F05`). | NEVER assign `1 km` WorldPop population, Census counts, UDISE+ SCR/PTR, or unverified CCLA land vacancy to `100 m` cells. |

---

## 3. Domain-by-Domain Indicator & Transformation Methodology

### Domain A — School-Need Indicators (`IND-A01` to `IND-A13`)
- **Mandatory Disaggregation (`managment` & `rural_urban`):** Private Unaided (`managment=5`, `730` schools) holds **`73.67%` (`283,626`)** of Guntur's `385,004` students with higher pooled PTR (`33.20`) and SCR (`26.10`) than Local Body schools (`managment=3`, `948` schools, `20.71%` enrolment, PTR `17.84`, SCR `19.45`), while public crowding spikes sharply in rapid-growth corridors (e.g., `Tadepalle` Local Body SCR `25.23`, `GNT_EW` Dept of Education `managment=1` SCR `34.20`). Moreover, Stage 12B v2's `udise_pub_*` grouped `{1,2,3,4,90,92,98}` together. Therefore Stage 13 **requires computing indicators across five explicit management groups**—**(i) Govt & Local Body `{1, 2, 3}`**, **(ii) Govt-Aided `{4}`**, **(iii) Private Unaided `{5}`**, **(iv) Central/Social Welfare `{90, 92}`**, **(v) Unrecognized/Madarsa `{98}`**—plus **`rural_urban` (`1` Rural `898` vs `2` Urban `920`)**, keeping pooled ratios (`IND-A02`) strictly as a bias-diagnosis benchmark.
- **Confirmed Classroom Denominator:** All SCR and repair formulas (`IND-A01`, `IND-A05`) use `ind_classrooms_condition_sum` (`= good + minor + major`, sum `= 15,878`, `min = 1`), NEVER `total_class_rooms` (suppressed `0` across all `1,818` rows).
- **Applicability-Conditioned Denominators:**
  - **Boys Toilets (`IND-A08`):** Evaluated strictly on `school_type IN {1, 3}` (`ind_boys_toilet_applicable IS NOT NULL`, `n = 1,790`, excluding `28` Girls-only schools).
  - **Girls Toilets (`IND-A08`):** Evaluated strictly on `school_type IN {2, 3}` (`ind_girls_toilet_applicable IS NOT NULL`, `n = 1,806`, excluding `12` Boys-only schools).
  - **Ramp Handrails (`IND-A09`):** Evaluated strictly on `availability_ramps == 1` (`ind_handrails_clean IS NOT NULL`, `n = 1,678`, excluding `140` no-ramp schools).
  - **Higher-Secondary Physics Lab (`IND-A10`):** Evaluated strictly on `highclass >= 11` (`n = 188`, excluding `1,630` lower-grade schools).
  - **Alternate Playground (`IND-A10`):** Evaluated strictly on `playground_available == 2` (`n = 108`).
- **Excluded Zero-Variance Fields:** `electricity_availability`, `library_availability`, `internet`, `approachable_road` (`100% == 1`) and `special_training` (`100% == 9`) are formally excluded.
- **Terrestrial Density Denominator (`IND-A12`):** Enrolment and school density use `terr_excl_wb_rf_km2` (and `terr_excl_wb_km2`) alongside `poly_area_km2` so water/forest mandals (`Tadepalle -30.8%`, `Kollipara -20.2%`, `Thullur -19.1%`) are not underestimated.

### Domain B — Population & Demand Proxies (`IND-B01` to `IND-B05`)
- **Census 2011 Quarantine (`IND-B04`, `IND-B05`):** `pop_census2011_mandal_flagged` (`2,200,291`, including `Guntur East` `109,216` on `11` households + undivided `Guntur West` `779,289`) and `pop_census2011_village_repaired` (`2,280,250`, including `26` flagged anomalous rows, `2` sub-district aggregate rows in Tenali `75,094` & Ponnuru `63,504`, and village code collisions in Gottipadu & Godavarru) diverge by **`79,959`**. Both district totals remain strictly **`UNRESOLVED`** and excluded from Stage 13 demand formulas until official Census 2011 DCHB/PCA reconciliation.
- **WorldPop Multi-Vintage Interval (`IND-B01`–`IND-B03`):** Both `WorldPop 2020` (unconstrained `1 km`) and `WorldPop 2025 R2025A` (settlement-constrained `1 km`) are reported as an empirical interval `[WP2020, WP2025]` with terrestrial densities strictly at Tier 2 (`17` units / `18` mandals). Temporal mismatch between `2024–25` institutional enrolment (shaped by commuting) and `2020`/`2025` modelled all-age resident population is explicitly flagged on `IND-B03`.

### Domain C — Terrain Indicators from Copernicus GLO-30 DSM (`IND-C01` to `IND-C05`)
- Uses preserved `v1` elevation (`Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif`) and re-tagged `v2` Horn `3×3` slope rasters (`...Slope_Deg_30m_UTM44N_v2.tif`, `...Slope_Pct_30m_UTM44N_v2.tif`, 2D `EPSG:32644`).
- **Mandatory Surface Caveat:** Every elevation, relief (`dsm_elev_max_m - dsm_elev_min_m`), `dsm_elev_std_m`, and slope output must retain the explicit **`DSM — NOT Bare-Earth DTM`** disclosure. `IND-C05` cross-tabulates slope/relief quantiles against `wc21_built_pct` and `wc21_tree_pct` so building walls and orchard canopies are separated from bare rock outcrops/hillocks.
- **Mask Isolation:** Level-1 uses `ALL_TOUCHED=FALSE` (`2,684,483` district pixels), while Level-2 `100 m` cells integrate continuous area overlap over `ALL_TOUCHED=TRUE` (`2,692,335` pixels, avoiding `NaN`s on `2,346` edge cells). Denominators are never mixed (`stage12b_dsm_district_stats_v2.csv`).

### Domain D — Land-Cover Indicators (`IND-D01` to `IND-D05`)
- **Three Distinct Spatial Scopes:**
  1. **Full `100 m` Cell (`IND-D01`):** `wc21_*_pct` across `10 × 10 = 100` `10 m` pixels (`feat_grid_100m_polygons`); exact inside `239,287` `COMPLETE_INTERIOR` cells, includes external pixels on `4,644` border cells.
  2. **District-Clipped `100 m` Cell (`IND-D02` — Required Transformation):** Computes `10 m` class shares strictly inside `(cell_i ∩ ref_district_boundary_18)` for the `4,644` boundary cells (`BOUNDARY_CENTROID_IN` `2,298` + `BOUNDARY_CENTROID_OUT` `2,346`) alongside interior pixel count and `dist_overlap_area_m2`.
  3. **Analysis-Unit & Mandal Clipped Summaries (`IND-D05`):** Uses Stage 10/12B v2 clipped `wc21_*_ha`/`_pct` and `PROVISIONAL` clipped `SIS-DP 10K` historical shift (`lulc_apsdma_50k_2015_16_repaired` permanently excluded due to `15.30%` / `36,972 ha` spatial missingness).
- **Physical-Only Rule:** Open-ground cover (`IND-D03`: crop + bare + grass + shrub, keeping `77.49%` cropland distinct) and water/wetland cover (`IND-D04`) describe physical surface reflectance only—zero statutory forest, agricultural-conversion, FTL, or government-vacancy claims are inferred.

### Domain E — Road Accessibility Indicators (`IND-E01` to `IND-E05`)
- **Strict Three-Source Separation:** `APSDMA`, `APSAC VTS`, and `PMGSY DRRP` remain permanently unmerged at both grid level (`dist_poly_road_apsdma_m`, `dist_poly_road_vts_m`, `dist_poly_road_pmgsy_m` in IEEE-754 `float64`) and unit level (`road_*_dens_km_km2`, `*_dens_terr_wb_km_km2`, `*_dens_terr_wbrf_km_km2`), supplemented by the multi-source envelope `[d_min, d_max]`, spread `road_poly_source_spread_m` (`IND-E02`), sub-cell straddle `[dist_poly, dist_cent]` (`IND-E03`), and unit cell quantiles `P10/P50/P90` (`IND-E05`).
- **No Travel-Time or Network Claims:** Outputs strictly represent straight-line Euclidean proximity to centerlines and linear centerline density—never travel time, walking/driving distance, carriageway width (`9 m`/`12 m`), or bridged canal crossing.

### Domain F — Environmental Context & Completeness (`IND-F01` to `IND-F05`)
- Retains full-precision Stage 12B v2 polygon & centroid constraint distances + `in_*` + `straddle_*` (`IND-F01`) with `legal_rule_status = INACTIVE`, grid boundary & `5,610` internal mandal-border metadata (`IND-F02`), optional `2/18`-mandal ULB diagnostic isolated (`IND-F03`), and binds all domains together through `EV_COMP_VECTOR` (`IND-F04`) and `EV_BLIND_SPOT_FLAGS` (`IND-F05`).

---

## 4. Correlation Governance, Sensitivity Design & Validation Protocol

- **Dependent Indicators Never Double-Counted:** `SCR` (`IND-A01`) & `PTR` (`IND-A03`) share `enr_total`; `WorldPop R2025A` correlates with `wc21_built_pct`; `dsm_slope_mean_deg` & `dsm_elev_std_m` correlate with `wc21_built_pct` / `wc21_tree_pct`; the three road sources share corridors (`r = 0.45–0.54`); and `hydro_*`, `krishna_flood`, `flood_zone_mandal`, and `wc21_water_pct` trace shared fluvial geometry. Stage 13 records every structural dependency explicitly in `Stage13_Indicator_Catalogue.xlsx` (`Dependence_and_Separation_Rules`) so downstream Stage 14 screening cannot misinterpret correlated proxies as independent corroboration.
- **No Invented Cutoffs:** Rather than guessing thresholds, weights, or suitability scores, Stage 13 execution will summarize distributions via **empirical quantiles (`P10, P25, P50, P75, P90`), interval endpoints (`[min, max]`), and seven structured sensitivity ablations (`SENS-01`–`SENS-07`)** (management pooling vs disaggregation; WorldPop vintage span; DSM mask & artifact split; WorldCover boundary clipping; road spread & terrestrial denominators; edge-straddle & coarse mandal-flood toggles).
- **Mandatory Implementation Validation Checks Before Release:**
  1. Reconcile UDISE+ stratum sums to exact District totals (`1,818` schools, `385,004` students, `13,927` teachers, `15,878` classrooms; Boys toilet `n=1,790`, Girls toilet `n=1,806`, Ramp handrails `n=1,678`, HS labs `n=188`).
  2. Confirm `0` division-by-zero errors and `0` downscaled `WorldPop` columns at `100 m`.
  3. Confirm boundary-clipped WorldCover (`IND-D02`) equals `IND-D01` on all `239,287` complete interior cells and adjusts cleanly on the `4,644` border cells.
  4. Verify `EV_COMP_VECTOR` slot tallies balance across 100% of entities and `legal_rule_status` stays `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.

---

## PART 3 — `Stage13_Evidence_Completeness_Framework.md` (Complete Verbatim Contents)

# Stage 13 — Evidence Completeness and Epistemic Uncertainty Framework

**Date:** 2026-12-10  
**Scope:** Multi-scale, non-compensatory epistemic evidence tracking across Guntur District's **18 LGD mandals**, **17 analysis units**, **243,931 100 m grid polygons**, and **1,818 verified UDISE+ schools**.  
**Strict Governance Rule:** Evidence completeness is tracked strictly alongside quantitative–symbolic indicators and **NEVER** combined with school-need metrics into a blended scalar suitability score. No Dempster–Shafer numerical belief/plausibility masses (`m_k`) are assigned.

---

## 1. Five Epistemic Evidence Categories

Every indicator (`IND-A01`–`IND-F05`), thematic domain, and spatial entity is classified using five mutually exclusive epistemic states (extending Stage 11A `Stage11A_Uncertainty_Method_Review.md`):

| Category | Formal Definition | Operational Examples in Current Guntur Archive | Mandatory Analytical Rule |
|---|---|---|---|
| **`VERIFIED`** | Source present on disk, schema-checked, internally reconciled, and methodologically valid for its exact defined construct and scale. | UDISE+ 2024–25 core enrolment, SCR/PTR, applicability-adjusted toilets/ramps; `ESA WorldCover 2021` (`10 m`) on interior cells; Stage 12B v2 `100 m` Euclidean geometries; Copernicus GLO-30 **strictly as physical DSM**. | Permitted directly in primary stratified summaries and sensitivity baselines while respecting its exact unit and construct scope. |
| **`PROVISIONAL`** | Source present and technically usable, but affected by model uncertainty, incomplete network coverage, uncertified legal boundaries, vintage lag, or boundary clipping gaps. | `WorldPop 2020 & 2025 R2025A` (`1 km`); unlinked `1,790` APSDMA school points; unmerged `APSDMA`/`VTS`/`PMGSY` road networks; clipped `SIS-DP 10K`; `con_flood_zones_mandal` (`12/18` coarse binary); `con_krishna_flood_areas` (undated); `con_hydro_*` (uncertified FTL); `con_reserve_forest` (un-gazetted boundary); Tadepalle BPL (`1` missing row); `4,644` border grid cells' unclipped `wc21_*_pct`; DSM **as proxy for ground terrain**. | Permitted only with explicit uncertainty intervals (e.g., `[WP2020, WP2025]`, `[d_min, d_max]`, `[dist_poly, dist_cent]`) and sensitivity toggles; cannot override verified vetoes. |
| **`UNRESOLVED`** | Conflicting local records, missing consolidated statutory text, or unverified jurisdictional/demographic boundaries exist where adopting a single number would distort truth. | Census 2011 `79,959` discrepancy (`2,200,291` vs `2,280,250`) & `Guntur East 109,216 / 11 HH`; UDISE+ urban split between `Guntur East` & `Guntur West`; APBR 2017–2026 numeric setbacks (missing `G.O. 401, 180, 175, 145, 7, 20` + scanned OCR verification + APCRDA vs GP boundary map); cadastral area gap (`2,443–2,447 km²` vs `2,416.06 km²`). | **Quarantined (`DO_NOT_ACTIVATE`).** Zero unresolved numbers may enter school-need denominators, statutory exclusion buffers, or ranking metrics. |
| **`UNAVAILABLE`** | Required authoritative dataset is absent locally, blocked by external access tokens (`HTTP 499`), or missing across entire mandals. | `APSAC/PROTECTED` ESZ (`HTTP 499`); `APSDMA/Flood` & `APSDMA2025` Sept-2024 flood (`HTTP 499`); district-wide CCLA Webland/Adangal tenure/vacancy (`16/18` mandals absent; `2/18` unverified poramboke only); bare-earth LiDAR DTM; Copernicus `WBM`/`HEM` masks; verified road widths & routing speeds; `GHSL 100 m`. | **Blind-Spot Disclosure (`EV_BLIND_SPOT_FLAGS`).** Missing evidence is **NEVER** treated as zero hazard, zero ESZ restriction, or available public land. |
| **`NOT_APPLICABLE`** | Attribute or test does not physically or logically apply to the sub-population or entity based on verified structural rules. | Boys toilets in Girls-only schools (`28` schools); Girls toilets in Boys-only schools (`12` schools); Ramp handrails where `availability_ramps == 2` (`140` schools); Alt playground where `playground_available == 1` (`1,710` schools); HS Physics lab where `highclass < 11` (`1,630` schools). | **Excluded from denominator (`NaN` / `NA`).** Never treated as `0` facility deficit or incomplete reporting. |

---

## 2. Structured Multi-Domain Completeness Representation (Zero Blended Scoring)

To replace scalar Dempster–Shafer ignorance (`Theta`) without losing granularity across levels, each **Analysis Unit (17)** and **100 m Polygon Cell (243,931)** carries a **Structured Eight-Slot Epistemic Completeness Tuple `E(x)`** (`IND-F04`) paired with explicit **Blind-Spot Flags `B(x)`** (`IND-F05`):

```text
E(x) = (
  E_School      [UDISE+ core SCR/PTR/toilets = VERIFIED; Tadepalle BPL = PROVISIONAL (1 missing row);
                 APSDMA 1,790 points = PROVISIONAL; Unit-level GNT_EW split = UNRESOLVED at 18-mandal tier],
  E_Population  [WorldPop 2020/2025 1 km = PROVISIONAL (17/18 units only; NOT_APPLICABLE at 100 m);
                 Census 2011 = UNRESOLVED (quarantined)],
  E_Terrain     [GLO-30 Elevation & Horn 3x3 Slope = VERIFIED_AS_DSM / PROVISIONAL_AS_BARE_EARTH;
                 Bare-earth DTM & Copernicus HEM = UNAVAILABLE],
  E_LandCover   [ESA WorldCover 2021 (10 m) = VERIFIED on 239,287 complete interior cells & Level-1 units;
                 PROVISIONAL on 4,644 border cells until IND-D02 clipping runs; Tenure = UNAVAILABLE],
  E_Road        [APSDMA, VTS, PMGSY Euclidean distances/densities = PROVISIONAL (3 unmerged networks);
                 Travel time / legal width / graph routing = UNAVAILABLE],
  E_HazardPhys  [Physical intersections (RF, hydro, kflood, fz_mandal) = PROVISIONAL (uncertified FTL/date);
                 2024 Flood Extent & Wildlife ESZ = UNAVAILABLE (HTTP 499)],
  E_LegalStat   [Statutory buffers & siting rules = UNRESOLVED / INACTIVE (6 missing APBR G.O.s + OCR + CRDA/GP map)],
  E_Tenure      [District-wide government land vacancy & encumbrance = UNAVAILABLE (2/18 ULB layer = PROVISIONAL_UNVERIFIED_TENURE)]
)
```

Alongside `E(x)`, report **unweighted domain tally counts** `(n_VERIFIED, n_PROVISIONAL, n_UNRESOLVED, n_UNAVAILABLE, n_NA)` purely as a descriptive governance audit badge — **never** divided or multiplied against SCR, PTR, road proximity, or elevation.

---

## 3. Strict Missing-Data & Anti-False-Certainty Rules

1. **Missing Hazard/ESZ != Safe Land:** Whenever `FLOOD2024_HTTP499_UNAVAILABLE == True` or `ESZ_HTTP499_UNAVAILABLE == True`, no cell in Guntur may be labeled *"Verified Flood-Free"* or *"Verified Outside Protected ESZ"*, even if `in_krishna_flood == False` and `in_reserve_forest == False`.
2. **Missing ULB Rural Footprint != Zero Govt Land & Presence != Availability:** `opt_ulb_govt_lands_unverified` exists only in `Guntur` and `Pedakakani` (`2/18` mandals) and consists of `>89%` non-transferable revenue headings (`shikam`, `vanka`, `donka`, `railways`, `burial`, `temple/waqf`, `house sites`, `DKT patta`). Never compare Guntur/Pedakakani against the other `16` mandals on this layer, and never label intersecting cells *"vacant govt land"*.
3. **Zero vs Missing vs Not Applicable in UDISE+:**
   - Single-sex sanitation nulls (`28` boys-inapplicable, `12` girls-inapplicable), no-ramp handrail nulls (`140`), playground-present alt nulls (`1,710`), and non-HS Physics lab nulls (`1,630`) are **`NOT_APPLICABLE`** — never `0` and never denominator-included.
   - True zeros inside applicable records (e.g., `68` boys-applicable schools with `0` boys toilets; `1,063` zero functional boys CWSN toilets) are **confirmed `0` deficits** (`VERIFIED`).
   - Sparse missing enrolment rows (`1` missing BPL row in Tadepalle; `390` omitted minority rows; `868` omitted CWSN rows) are flagged **`PROVISIONAL_ROW_OMITTED`** and **never zero-filled**.
   - Zero-variance constants (`electricity_availability=1`, `library_availability=1`, `internet=1`, `approachable_road=1`, `special_training=9`) carry **zero discriminatory information** and are excluded from need screening.
4. **Scale-Boundary Prohibition:**
   - **UDISE+ 2024–25** stays at `1,818` schools and `17` analysis units (`GNT_EW` combined). **Never** disaggregate `GNT_EW` arbitrarily into `Guntur East` vs `Guntur West`, and **never** copy unit-wide `SCR`/`PTR` down onto `100 m` grid cells as if measured per hectare.
   - **WorldPop 1 km** stays strictly at `17` units and `18` mandals (`IND-B01`–`IND-B03`). **Never** resample or disaggregate `1 km` population to `100 m`.
   - **100 m Grid `dist_overlap_area_m2`** sums strictly to district total (`2,416.0565 km²`) and is **never** summed by `mandal_lgd` (`5,610` internal border cells create up to `17.31 ha` divergence).
5. **Mask-Separation Prohibition:** Strict pixel-centre DSM statistics (`ALL_TOUCHED=FALSE`, `2,684,483` px) and buffered touching-mask statistics (`ALL_TOUCHED=TRUE`, `2,692,335` px) remain in separate tables/denominators (`stage12b_dsm_district_stats_v2.csv`).

---

## PART 4 — `Stage13_Indicator_Catalogue.xlsx` (All 4 Sheets, All 38 Indicators x 21 Columns)

### Sheet: `Catalogue_Summary` (`10` rows incl. header)

*Stage 13 Indicator Catalogue Summary (Design Phase Only - No Values Executed)*

| Metadata Item | Value | Verification Basis | Restriction Status |
| --- | --- | --- | --- |
| Project Scope | Guntur District School-Need & Spatial Feasibility Zone Screening | Stage 11A / Stage 13 Spec | NOT parcel availability assessment |
| Total Proposed Indicators | 38 | 38 indicators across Domains A-F | Zero weights/thresholds/scores computed |
| Domain A (School-Need & Infra) | 13 | UDISE+ 2024-25 + APSDMA (strictly isolated) | Management {1,2,3} vs {4} vs {5} vs {90,92} vs {98} disaggregated |
| Domain B (Population & Demand) | 5 | WorldPop 2020 & 2025 R2025A (1 km) + Census 2011 Quarantined | 79,959 Census conflict quarantined; zero 100 m WorldPop downscaling |
| Domain C (Terrain DSM) | 5 | Stage 12B v2 DSM Slope Deg/Pct & v1 EGM2008 DSM | DSM (not bare-earth DTM) caveat mandatory; ALL_TOUCHED=FALSE vs TRUE separate |
| Domain D (Land Cover) | 5 | ESA WorldCover 2021 (10 m) + Clipped SIS-DP 10K | Physical cover only; district-clipped boundary cells required; 50K LULC excluded |
| Domain E (Road Accessibility) | 5 | APSDMA, APSAC VTS, PMGSY DRRP kept strictly unmerged | Euclidean proximity only; zero travel-time or network-routing claims |
| Domain F (Completeness & Context) | 5 | Physical constraints (legal inactive) + Completeness Tuple | No blended score; missing evidence != zero risk; legal rules INACTIVE |

### Sheet: `Indicator_Catalogue` (`39` rows incl. header)

#### Complete 38-Indicator Metadata Cards (All 21 Columns Per Indicator)

##### `IND-A01` — Management-Disaggregated Student-Classroom Ratio (SCR_mgmt)
- **Indicator_ID:** IND-A01
- **Domain:** A_School_Need
- **Indicator_Name:** Management-Disaggregated Student-Classroom Ratio (SCR_mgmt)
- **Research_Purpose:** Measure classroom crowding and instructional-space pressure across public vs. aided vs. private school sub-sectors without masking public deficits behind high private enrolment.
- **Formula:** SCR(u, m) = sum_{s in u,m} enr_total(s) / sum_{s in u,m} ind_classrooms_condition_sum(s); also school-level enr_total / ind_classrooms_condition_sum.
- **Numerator:** enr_total (total Class PP-12 enrolment; District total = 385,004 across 1,818 schools)
- **Denominator:** ind_classrooms_condition_sum (= classrooms_in_good_condition + classrooms_needs_minor_repair + classrooms_needs_major_repair; District sum = 15,878; min=1, 0 zero-denominator schools)
- **Unit:** students per instructional classroom (ratio)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17, incl. combined GNT_EW); optionally split by rural_urban
- **Stratification_or_Disaggregation:** Strict managment strata: Govt/Local Body {1,2,3} (982 schools, 85,015 enr), Govt-Aided {4} (90 schools), Private Unaided {5} (730 schools, 73.67% enr), Central/Other {90,92} (5 schools), Unrecognized {98} (11 schools); plus Rural {1} vs Urban {2}. Contrast with Stage 12B v2 udise_pub_scr (which pools {1,2,3,4,90,92,98}).
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; enr_total; ind_classrooms_condition_sum; classrooms_in_good_condition; classrooms_needs_minor_repair; classrooms_needs_major_repair; udise_pub_scr; udise_priv_scr
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** Zero nulls in enr_total or ind_classrooms_condition_sum; min(ind_classrooms_condition_sum)=1 (no zero denominators). If any stratum in an analysis unit has 0 schools (e.g., rural private in some units), record NULL / NOT_APPLICABLE, never 0.0. Never use raw total_class_rooms (suppressed 0 for all 1,818 schools).
- **Applicable_Population_or_Group:** All 1,818 verified UDISE+ schools stratified by management and rural_urban; Guntur East & West combined into GNT_EW.
- **Expected_Limitations:** UDISE+ self-reported facility counts; classroom physical area (m2) and double-shift staggering (shift_school) are not standardized per seat; Stage 12B v2 udise_pub_* pools codes 1,2,3,4,90,92,98 whereas strict public-siting requires isolating codes {1,2,3}.
- **Need_or_Screening_Direction:** Higher value indicates greater classroom crowding / capacity need (within school-need domain; no threshold or weight imposed).
- **Validation_Procedure:** Verify stratum sums of enr_total and ind_classrooms_condition_sum reconcile exactly to District totals (385,004 and 15,878); cross-check pooled ratio = 24.25; confirm zero division-by-zero across all (unit, stratum) cells.
- **Correlations_and_Dependencies:** Shares enr_total numerator with IND-A02, IND-A03, IND-A12, IND-B03 (structural dependency; never treat as statistically independent). Strongly shaped by rural_urban and Private Unaided share (IND-A11).
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-A02 (pooled SCR_calc); IND-A03 (PTR shares numerator); Stage 12B v2 udise_pub_scr vs strict {1,2,3} public SCR; APSDMA school points (IND-A13).

##### `IND-A02` — Pooled Analysis-Unit Student-Classroom Ratio (SCR_pooled - Bias Context)
- **Indicator_ID:** IND-A02
- **Domain:** A_School_Need
- **Indicator_Name:** Pooled Analysis-Unit Student-Classroom Ratio (SCR_pooled - Bias Context)
- **Research_Purpose:** Baseline district-level benchmark documenting what pooled SCR reports compared to management-disaggregated SCR (IND-A01), explicitly revealing masking effects.
- **Formula:** SCR_pooled(u) = enr_total(u) / total_calc_classrooms(u) (equals persisted udise_scr_calc).
- **Numerator:** enr_total (Analysis unit sum of school enr_total)
- **Denominator:** total_calc_classrooms (Analysis unit sum of ind_classrooms_condition_sum)
- **Unit:** students per classroom
- **Spatial_Resolution:** Analysis Unit (17)
- **Stratification_or_Disaggregation:** Unstratified across management types (retained solely as bias-comparison reference).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** analysis_unit_id; enr_total; total_calc_classrooms; udise_scr_calc
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** 0 nulls across all 17 units.
- **Applicable_Population_or_Group:** All 1,818 schools aggregated per analytical unit.
- **Expected_Limitations:** Masks sharp divergence between Private Unaided (e.g., 73.67% of enrolment) and Local Body / Dept of Education schools; must NEVER be used as the sole need metric.
- **Need_or_Screening_Direction:** Informational benchmark only; pair with IND-A01 bounds [SCR_pub, SCR_pooled, SCR_priv].
- **Validation_Procedure:** Assert udise_scr_calc equals round(enr_total / total_calc_classrooms) across all 17 rows.
- **Correlations_and_Dependencies:** Weighted average of IND-A01 strata; shares enr_total and classrooms with IND-A01 and IND-A03.
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** Must remain visually paired with IND-A01 rather than replacing public-sector capacity indicators.

##### `IND-A03` — Management-Disaggregated Pupil-Teacher Ratio (PTR_mgmt)
- **Indicator_ID:** IND-A03
- **Domain:** A_School_Need
- **Indicator_Name:** Management-Disaggregated Pupil-Teacher Ratio (PTR_mgmt)
- **Research_Purpose:** Measure instructional staffing load across public, aided, and private schools while preventing high private PTR (district mean 33.20) from distorting public staffing diagnostics.
- **Formula:** PTR(u, m) = sum_{s in u,m} enr_total(s) / sum_{s in u,m} total_tch(s); plus unit pooled udise_ptr_calc benchmark.
- **Numerator:** enr_total (District total = 385,004)
- **Denominator:** total_tch (Total in-position teachers; District sum = 13,927; min=1, 0 zero-denominator schools)
- **Unit:** students per teacher (ratio)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17), split by managment & rural_urban
- **Stratification_or_Disaggregation:** Strict managment strata: {1,2,3}, {4}, {5}, {90,92}, {98}; plus Rural {1} vs Urban {2}; also retain udise_pub_ptr / udise_priv_ptr / udise_ptr_calc comparison.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; enr_total; total_tch; total_teachers; udise_pub_ptr; udise_priv_ptr; udise_ptr_calc
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** 0 nulls; min(total_tch)=1. Absent strata in a unit recorded as NULL / NOT_APPLICABLE (never 0.0).
- **Applicable_Population_or_Group:** All 1,818 UDISE+ schools stratified by management and rural_urban.
- **Expected_Limitations:** Measures headcount teachers rather than subject/grade-qualified FTE; para-teachers and non-teaching assignments (teacher_involve_non_training_assignment) require separate inspection via IND-A04.
- **Need_or_Screening_Direction:** Higher value indicates heavier student load per teacher / greater staffing need.
- **Validation_Procedure:** Check sum(total_tch)=13,927 and District pooled PTR = 27.64; verify Govt/Local Body {1,2,3} vs Private {5} match Stage 11A baseline (19.45 Local Body SCR / 17.84 PTR vs 33.20 Private PTR).
- **Correlations_and_Dependencies:** Shares numerator enr_total with IND-A01 (SCR) and IND-A12; correlated with IND-A04 (contract teacher share).
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-A01 (classroom physical space != teacher staffing); pooled udise_ptr_calc; IND-A04 (appointment stability).

##### `IND-A04` — Non-Regular (Contract & Part-Time) Teacher Share (TCH_NONREG_SHARE)
- **Indicator_ID:** IND-A04
- **Domain:** A_School_Need
- **Indicator_Name:** Non-Regular (Contract & Part-Time) Teacher Share (TCH_NONREG_SHARE)
- **Research_Purpose:** Distinguish stable regular faculty from temporary contract/part-time staffing reliance across management groups and rural/urban units.
- **Formula:** TCH_NONREG_SHARE(u, m) = 100 * sum_{s in u,m} (contract(s) + part_time(s)) / sum_{s in u,m} total_tch(s).
- **Numerator:** contract + part_time
- **Denominator:** total_tch (verified regular + contract + part_time reconciliation)
- **Unit:** percent (%)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** By managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban ({1}, {2}).
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; regular; contract; part_time; total_tch
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** 0 nulls; empty (unit, stratum) cells kept NULL.
- **Applicable_Population_or_Group:** All 1,818 UDISE+ schools stratified by management.
- **Expected_Limitations:** Cross-sectional snapshot; private unaided contracts follow different tenure norms than public contract vidya volunteers, requiring strict stratum isolation.
- **Need_or_Screening_Direction:** Higher share indicates greater reliance on non-regular staffing.
- **Validation_Procedure:** Assert regular + contract + part_time consistency against total_tch across all 1,818 records before aggregation.
- **Correlations_and_Dependencies:** Related to IND-A03 (PTR_mgmt); shares denominator total_tch.
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-A03 (headcount PTR vs contractual composition).

##### `IND-A05` — Classroom Physical Repair Deficit Rate & Major-Repair Share (CLS_REPAIR_SHARE)
- **Indicator_ID:** IND-A05
- **Domain:** A_School_Need
- **Indicator_Name:** Classroom Physical Repair Deficit Rate & Major-Repair Share (CLS_REPAIR_SHARE)
- **Research_Purpose:** Identify structural classroom deterioration requiring minor or major repair, exposing quality deficits even where nominal classroom count (SCR) looks adequate.
- **Formula:** CLS_REPAIR_SHARE = 100 * (sum classrooms_needs_minor_repair + sum classrooms_needs_major_repair) / sum ind_classrooms_condition_sum; Major sub-indicator = 100 * sum classrooms_needs_major_repair / sum ind_classrooms_condition_sum.
- **Numerator:** classrooms_needs_minor_repair + classrooms_needs_major_repair (District sums: 402 minor + 272 major = 674 of 15,878); major-only numerator = 272.
- **Denominator:** ind_classrooms_condition_sum (District sum = 15,878)
- **Unit:** percent (%)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** By managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban ({1}, {2}); minor vs. major repair reported separately as sub-rates.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; classrooms_in_good_condition; classrooms_needs_minor_repair; classrooms_needs_major_repair; ind_classrooms_condition_sum
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** 0 nulls; empty (unit, stratum) cells marked NULL.
- **Applicable_Population_or_Group:** All 1,818 UDISE+ schools stratified by management and urban/rural.
- **Expected_Limitations:** UDISE+ condition classification relies on school headmaster reporting rather than independent structural civil-engineering inspection.
- **Need_or_Screening_Direction:** Higher share indicates greater classroom physical rehabilitation / replacement need.
- **Validation_Procedure:** Verify good + minor + major == ind_classrooms_condition_sum == 15,878 across 100% of schools.
- **Correlations_and_Dependencies:** Shares denominator ind_classrooms_condition_sum with IND-A01 (SCR); conceptually complements IND-A06 (building ownership/status).
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-A01 (quantity capacity vs physical structural condition); keep major vs minor separate in reporting.

##### `IND-A06` — Non-Permanent / Vulnerable School Building Status Rate (BLDG_VULN_SHARE)
- **Indicator_ID:** IND-A06
- **Domain:** A_School_Need
- **Indicator_Name:** Non-Permanent / Vulnerable School Building Status Rate (BLDG_VULN_SHARE)
- **Research_Purpose:** Identify schools operating in rented, rent-free, or no-building premises rather than permanent government/owned buildings.
- **Formula:** BLDG_VULN_SHARE(u, m) = 100 * count(building_status IN {2, 4, 5}) / count(pseudocode); also track fac_flag_building_status_5 (No building, n=2) and building_status==2 (Rented, n=378) separately.
- **Numerator:** Count of schools where building_status == 2 (Rented, n=378), 4 (Govt in rent-free, n=11), or 5 (No building, n=2; also fac_flag_building_status_5 == True)
- **Denominator:** Count of schools in stratum (u, m)
- **Unit:** percent (%) and raw school counts
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** By managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban; code 2 vs 4 vs 5 tabulated separately so private rented schools do not distort public land-need screening.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; building_status; fac_flag_building_status_5; pucca_building_blocks
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** 0 nulls; empty (unit, stratum) cells marked NULL.
- **Applicable_Population_or_Group:** All 1,818 schools; public-sector (managment {1,2,3}) schools in codes {2,4,5} are the primary public-facility need group.
- **Expected_Limitations:** Private unaided schools commonly rent premises (building_status=2), so pooling across private & public overstates public facility shortage.
- **Need_or_Screening_Direction:** Higher public-stratum rate indicates greater permanent public building / campus need.
- **Validation_Procedure:** Verify distribution across all 6 observed codes {1:468, 2:378, 3:957, 4:11, 5:2, 6:2} sums to 1,818.
- **Correlations_and_Dependencies:** Structurally related to managment (private vs public) and urban density (wc21_built_pct).
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-A05 (classroom repair condition) and private vs govt strata (never pool building_status=2 across govt and private!).

##### `IND-A07` — Boundary Wall Deficit Rate (BWALL_DEFICIT_SHARE)
- **Indicator_ID:** IND-A07
- **Domain:** A_School_Need
- **Indicator_Name:** Boundary Wall Deficit Rate (BWALL_DEFICIT_SHARE)
- **Research_Purpose:** Measure perimeter safety and campus-enclosure deficit (schools with no boundary wall, broken wall, or partial enclosure).
- **Formula:** BWALL_DEFICIT_SHARE(u, m) = 100 * count(boundary_wall IN {2, 5, 7}) / count(pseudocode); strict no-wall sub-rate = count(boundary_wall == 5) / count(pseudocode).
- **Numerator:** Count of schools where boundary_wall in {2: Pucca broken (47), 5: No wall (120), 7: Partial (118)} (plus optional track of {3: Barbed wire (60), 4: Hedges (6), 6: Others (103), 8: Under const (22)})
- **Denominator:** Total schools in (u, m)
- **Unit:** percent (%)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** By managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban; preserve code-5 (no wall) separately from partial/broken/fencing.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; boundary_wall
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** 0 nulls; 100% coverage across 1,818 schools; keep unit/stratum NULL if 0 schools.
- **Applicable_Population_or_Group:** All 1,818 schools.
- **Expected_Limitations:** UDISE+ code 6 ('Others', n=103) and code 8 ('Under construction', n=22) are ambiguous; keep disaggregated rather than silently folding into deficit or adequate.
- **Need_or_Screening_Direction:** Higher deficit share indicates greater campus-enclosure infrastructure need.
- **Validation_Procedure:** Verify observed boundary_wall counts across codes {1..8} sum to 1,818.
- **Correlations_and_Dependencies:** Partially correlated with building_status (IND-A06) and rural/urban status.
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-A06 (building tenure vs perimeter boundary) and legacy Stage 10 udise_boundary_wall_pucca_or_partial (do not confound codes 1 vs 7).

##### `IND-A08` — Applicability-Adjusted Functional Toilet Coverage & Pupil-to-Toilet Load (TOILET_APP)
- **Indicator_ID:** IND-A08
- **Domain:** A_School_Need
- **Indicator_Name:** Applicability-Adjusted Functional Toilet Coverage & Pupil-to-Toilet Load (TOILET_APP)
- **Research_Purpose:** Assess boys, girls, and CWSN functional sanitation availability strictly on applicable school denominators (eliminating single-sex denominator bias).
- **Formula:** Boys Cov = 100 * count(school_type IN {1,3} & total_boys_func_toilet >= 1) / count(ind_boys_toilet_applicable IS NOT NULL); Boys Load = sum(enr_boys | app) / sum(total_boys_func_toilet | app). Analogous for Girls (school_type IN {2,3}, ind_girls_toilet_applicable) and CWSN (func_boys_cwsn_friendly >= 1; func_girls_cwsn_friendly >= 1).
- **Numerator:** Applicable schools with >=1 functional toilet (and gender enrolment sums for load)
- **Denominator:** Applicable schools count: Boys denominator = 1,790 (12 Boys-only + 1,778 Co-ed; 28 Girls-only EXCLUDED as NOT_APPLICABLE); Girls denominator = 1,806 (28 Girls-only + 1,778 Co-ed; 12 Boys-only EXCLUDED as NOT_APPLICABLE).
- **Unit:** percent (%) coverage; students per functional toilet (ratio)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** Separate Boys vs Girls vs Boys-CWSN vs Girls-CWSN; disaggregated by managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; school_type; enr_boys; enr_girls; total_boys_toilet; total_boys_func_toilet; total_girls_toilet; total_girls_func_toilet; ind_boys_toilet_applicable; ind_girls_toilet_applicable; func_boys_cwsn_friendly; func_girls_cwsn_friendly; udise_boys_toilet_app_schools; udise_girls_toilet_app_schools
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** Opposite-sex records on single-sex schools (28 null in ind_boys_toilet_applicable; 12 null in ind_girls_toilet_applicable) MUST be classified NOT_APPLICABLE and excluded from denominators. Note genuine zeros on applicable schools (68 zero boys toilets / 1,790; 21 zero girls toilets / 1,806; 1,063 zero func_boys_cwsn / 1,107 zero func_girls_cwsn) are retained as true deficits, not missing.
- **Applicable_Population_or_Group:** Boys-applicable schools (n=1,790); Girls-applicable schools (n=1,806).
- **Expected_Limitations:** CWSN toilet applicability uses same sex-applicable denominator here (or CWSN-enrolled subset) without physical doorway-width audit; pupil-to-toilet load can be undefined (NULL) if a unit/stratum has 0 functional toilets.
- **Need_or_Screening_Direction:** Lower functional coverage % / higher pupil-to-toilet load indicates greater sanitation deficit.
- **Validation_Procedure:** Verify boys denominator=1,790, girls denominator=1,806 district-wide; confirm no single-sex school is penalized for opposite-sex toilets.
- **Correlations_and_Dependencies:** Girls vs Boys toilet coverage are positively correlated within co-ed campuses; CWSN toilet coverage correlates with ramp/handrail accessibility (IND-A09).
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** Boys vs Girls vs CWSN sanitation metrics; NEVER use 1,818 as denominator!

##### `IND-A09` — Conditional Accessibility Infrastructure Deficit: Ramps & Handrails (ACC_RAMP_HANDRAIL)
- **Indicator_ID:** IND-A09
- **Domain:** A_School_Need
- **Indicator_Name:** Conditional Accessibility Infrastructure Deficit: Ramps & Handrails (ACC_RAMP_HANDRAIL)
- **Research_Purpose:** Assess barrier-free campus access while strictly conditioning handrail evaluation only on schools where a ramp exists (eliminating conditional-ask bias).
- **Formula:** Ramp Deficit = 100 * count(availability_ramps == 2) / count(pseudocode); Handrail Deficit (Conditional) = 100 * count(ind_handrails_clean == 2) / count(ind_handrails_clean IS NOT NULL).
- **Numerator:** No-ramp count (availability_ramps == 2, n=140); No-handrail-on-ramp count (ind_handrails_clean == 2, n=490)
- **Denominator:** All stratum schools (n=1,818 district) for ramps; ramp-present schools ONLY (availability_ramps == 1, n=1,678 district; 140 nulls = NOT_APPLICABLE) for handrails.
- **Unit:** percent (%)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** By managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; availability_ramps; availability_of_handrails; ind_handrails_clean; udise_ramp_yes_schools
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** For handrails, availability_ramps == 2 sets availability_of_handrails == 9 and ind_handrails_clean == NaN (n=140). Classify as NOT_APPLICABLE for handrail ratio, never 'missing handrail=True' inside the ramp-present rate.
- **Applicable_Population_or_Group:** All 1,818 schools (ramps); 1,678 ramp-present schools (handrails).
- **Expected_Limitations:** Indicates presence/absence of ramp and handrail only, not gradient compliance (e.g. 1:12 slope) or multi-storey upper-floor access.
- **Need_or_Screening_Direction:** Higher deficit share indicates greater barrier-free access infrastructure deficit.
- **Validation_Procedure:** Assert ind_handrails_clean.notna().sum() == (availability_ramps == 1).sum() == 1,678 across dataset.
- **Correlations_and_Dependencies:** Handrail applicability depends deterministically on availability_ramps == 1; keep separate from CWSN toilets (IND-A08).
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** Raw availability_of_handrails (contains sentinel code 9); CWSN toilet coverage (IND-A08).

##### `IND-A10` — Drinking Water, Hygiene & ICT/Lab Facility Deficits (WASH_ICT_DEFICIT)
- **Indicator_ID:** IND-A10
- **Domain:** A_School_Need
- **Indicator_Name:** Drinking Water, Hygiene & ICT/Lab Facility Deficits (WASH_ICT_DEFICIT)
- **Research_Purpose:** Capture functional WASH deficits and high-secondary / ICT infrastructure gaps while explicitly excluding zero-variance constant fields.
- **Formula:** No Func Drinking Water = 100 * count(NOT any *_fun_yn == 1) / N; ICT Lab Contradiction-Cleaned Availability = 100 * count(comp_ict_lab_yn == 1) / N; Conditional HS Physics Lab Deficit = 100 * count(ind_phy_lab_applicable == 4) / count(highclass >= 11).
- **Numerator:** Schools lacking functional drinking water; schools with/without comp_ict_lab_yn; HS schools with ind_phy_lab_applicable deficit
- **Denominator:** All stratum schools (N=1,818) for WASH/ICT; highclass >= 11 (n=188) for HS labs; playground_available == 2 (n=108) for ind_playground_alt_clean.
- **Unit:** percent (%)
- **Spatial_Resolution:** School (1,818 UDISE+) & Analysis Unit (17)
- **Stratification_or_Disaggregation:** By managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban; preserve fac_flag_comp_lab_contradiction (26 schools) and ind_digiboard_outlier_flag (133 schools) as audit covariates.
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; highclass; tap_fun_yn; hand_pump_fun_yn; well_prot_fun_yn; othsrc_fun_yn; pack_water_fun_yn; handwash_near_toilet; handwash_facility_for_meal; comp_ict_lab_yn; fac_flag_comp_lab_contradiction; ind_phy_lab_applicable; playground_available; ind_playground_alt_clean; udise_tap_func_schools
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** Schools with highclass < 11 (1,630 nulls) are NOT_APPLICABLE for ind_phy_lab_applicable. Schools with playground_available == 1 (1,710 nulls) are NOT_APPLICABLE for ind_playground_alt_clean. Zero-variance constants (electricity_availability=1, library_availability=1, internet=1, approachable_road=1, special_training=9) are EXCLUDED.
- **Applicable_Population_or_Group:** All schools for WASH/ICT; Higher Secondary (highclass >= 11, n=188) for HS labs; playground-absent (n=108) for alt playground.
- **Expected_Limitations:** 26 schools exhibit comp_lab_cond in {1,2,3} despite comp_ict_lab_yn == 2; tap water may exclude schools relying on packaged/handpump water unless composite functional check is used.
- **Need_or_Screening_Direction:** Higher deficit % indicates greater WASH / digital / laboratory infrastructure need.
- **Validation_Procedure:** Verify union of 5 *_fun_yn fields vs tap_fun_yn alone; verify 0 constant fields enter screening tables.
- **Correlations_and_Dependencies:** Conditional variables depend on school grade span (highclass) and playground availability; exclude constant fields.
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** Raw tap-only indicator (udise_tap_func_schools); constant fields (electricity/library/internet/approachable_road); ICT contradicted records flagged explicitly.

##### `IND-A11` — Management Enrolment Share, Grade-Level Structure & Flagged Equity Shares (ENR_MGMT_STAGE)
- **Indicator_ID:** IND-A11
- **Domain:** A_School_Need
- **Indicator_Name:** Management Enrolment Share, Grade-Level Structure & Flagged Equity Shares (ENR_MGMT_STAGE)
- **Research_Purpose:** Contextualize public vs. private market dominance (e.g., 73.67% private share) and vulnerable-group representation across urban/rural units.
- **Formula:** Share_m = 100 * sum_{s in u,m} enr_total / enr_total(u); Stage shares = 100 * enr_{primary|up|sec|hs} / enr_total; Girls share = 100 * enr_girls / enr_total; SC/ST share = 100 * (enr_sc + enr_st) / enr_total; BPL share (PROVISIONAL) = 100 * enr_bpl / enr_total.
- **Numerator:** Management/stage/gender/social/BPL enrolment sums
- **Denominator:** enr_total (unit or district total)
- **Unit:** percent (%)
- **Spatial_Resolution:** Analysis Unit (17) & School (1,818)
- **Stratification_or_Disaggregation:** Disaggregate by managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban; separately flag BPL (enr_bpl_row_present), Minority (390 absent rows), and CWSN (868 absent rows).
- **Input_Dataset:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]
- **Exact_Source_Fields:** pseudocode; analysis_unit_id; managment; rural_urban; enr_total; enr_boys; enr_girls; enr_preprimary; enr_primary_1_5; enr_upper_primary_6_8; enr_secondary_9_10; enr_higher_sec_11_12; enr_gen; enr_sc; enr_st; enr_obc; enr_bpl; enr_bpl_row_present; bpl_missing_row_count; udise_bpl_completeness_note; enr_minority_total; enr_minority_row_present; enr_cwsn_entries_total; enr_cwsn_row_present; udise_pub_enr; udise_priv_enr
- **Source_Year:** 2024-25 (UDISE+)
- **Missing_Data_Treatment:** Sparse subsets (enr_bpl: 1 missing row in Tadepalle; enr_minority_total: 390 missing rows; enr_cwsn_entries_total: 868 missing rows) MUST NEVER be zero-filled as confirmed zero; retain presence booleans and udise_bpl_completeness_note (PROVISIONAL in Tadepalle).
- **Applicable_Population_or_Group:** All 1,818 schools (core totals); reported-row subsets for sparse tags.
- **Expected_Limitations:** Tadepalle has bpl_missing_row_count=1; absence of a CWSN/Minority sub-table row in UDISE+ can reflect either 0 students or omitted reporting.
- **Need_or_Screening_Direction:** Descriptive / contextual stratification (high public enrolment share + high public SCR signals public-sector pressure).
- **Validation_Procedure:** Assert enr_boys + enr_girls == enr_total and enr_gen+enr_sc+enr_st+enr_obc == enr_total across all 1,818 rows; verify bpl_missing_row_count == 1 in Tadepalle.
- **Correlations_and_Dependencies:** Shares enr_total with IND-A01..A03, IND-A12, IND-B03; strongly negatively correlated between Public share and Private share (compositional sum = 100%).
- **Evidence_Class:** VERIFIED (core) / PROVISIONAL (BPL in Tadepalle, Minority, CWSN)
- **Keep_Separate_From:** Sparse BPL/CWSN/Minority counts vs complete enr_total; never sum or impute missing sparse rows as 0.

##### `IND-A12` — Terrestrial-Normalized School & Enrolment Spatial Density (SCH_TERR_DENS)
- **Indicator_ID:** IND-A12
- **Domain:** A_School_Need
- **Indicator_Name:** Terrestrial-Normalized School & Enrolment Spatial Density (SCH_TERR_DENS)
- **Research_Purpose:** Compare institutional enrolment and school concentration across units without penalizing riparian/forest units (Tadepalle, Thullur, Kollipara) for waterbody/forest area.
- **Formula:** Enr_Terr_Dens(u, m) = enr_total(u, m) / terr_excl_wb_rf_km2(u); School_Terr_Dens(u, m) = n_schools(u, m) / terr_excl_wb_rf_km2(u); alongside full-area udise_enr_density_km2.
- **Numerator:** enr_total (or udise_pub_enr / strict {1,2,3} enr) and school count
- **Denominator:** terr_excl_wb_rf_km2 (and terr_excl_wb_km2 / poly_area_km2 sensitivity variants)
- **Unit:** students per km2; schools per km2
- **Spatial_Resolution:** Analysis Unit (17)
- **Stratification_or_Disaggregation:** Stratify numerator by managment ({1,2,3}, {4}, {5}) and report under both full poly_area_km2 and terrestrial terr_excl_wb_rf_km2.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]; 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** analysis_unit_id; poly_area_km2; terr_excl_wb_km2; terr_excl_wb_rf_km2; enr_total; total_schools; udise_enr_density_km2; udise_pub_enr; udise_priv_enr; managment
- **Source_Year:** 2024-25 (UDISE+) / Stage 9B-12B GIS
- **Missing_Data_Treatment:** 0 nulls; positive areas across all 17 units.
- **Applicable_Population_or_Group:** All 17 analytical units (GNT_EW combines Guntur East & West).
- **Expected_Limitations:** Cross-mandal commuting concentrates students into urban hubs (GNT_EW, Tenali, Mangalagiri), so enrolment density measures institutional attendance density, NOT resident child density.
- **Need_or_Screening_Direction:** Higher enrolment per terrestrial km2 with higher public SCR signals concentrated demand.
- **Validation_Procedure:** Check consistency with terr_excl_wb_km2 >= terr_excl_wb_rf_km2; verify Tadepalle shifts (+44.4% under terr_excl_wb_rf_km2).
- **Correlations_and_Dependencies:** Shares terrestrial area denominators with IND-B01 and IND-E04; shares enr_total with IND-A01..A03.
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** IND-B01 (WorldPop resident population density); IND-A13 (unlinked APSDMA point density).

##### `IND-A13` — Unlinked APSDMA School Spatial Density & Proximity (APSDMA_SCH_PROX - Isolated)
- **Indicator_ID:** IND-A13
- **Domain:** A_School_Need
- **Indicator_Name:** Unlinked APSDMA School Spatial Density & Proximity (APSDMA_SCH_PROX - Isolated)
- **Research_Purpose:** Track purely geographic point distribution and grid-cell distance to legacy APSDMA school locations without conflating them with UDISE+ 2024-25 school records.
- **Formula:** Unit/Mandal density = apsdma_unlinked_schools_n / terr_excl_wb_rf_km2 (and / poly_area_km2); Grid proximity = dist_poly_apsdma_unlinked_school_m & dist_cent_apsdma_unlinked_school_m.
- **Numerator:** apsdma_unlinked_schools_n (Level 1 sum = 1,790); Euclidean distance to point (Level 2)
- **Denominator:** terr_excl_wb_rf_km2 / poly_area_km2 (Level 1); N/A (Level 2 metres)
- **Unit:** points per km2 (Level 1); metres (Level 2)
- **Spatial_Resolution:** Analysis Unit (17), LGD Mandal (18), & 100 m Polygon Grid (243,931)
- **Stratification_or_Disaggregation:** Descriptive inspection of APSDMA school_cat / school_man allowed strictly within A_apsdma_schools_lgd506; NEVER joined to UDISE+ attributes.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18, feat_grid_100m_polygons]; 04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg [layer: A_apsdma_schools_lgd506]
- **Exact_Source_Fields:** apsdma_unlinked_schools_n; terr_excl_wb_rf_km2; poly_area_km2; dist_poly_apsdma_unlinked_school_m; dist_cent_apsdma_unlinked_school_m; school_cod; school_nam; school_cat; school_man; in_guntur_18mandals
- **Source_Year:** APSDMA 2026 portal table (undated field survey)
- **Missing_Data_Treatment:** 0 nulls; points outside 18 mandals excluded in Stage 9A. Zero linkage to UDISE+ pseudocodes.
- **Applicable_Population_or_Group:** 1,790 unlinked APSDMA school points only (NOT the 1,818 UDISE+ schools).
- **Expected_Limitations:** Count mismatch (1,790 APSDMA vs 1,818 UDISE+ schools), vintage lag, and unverified GPS precision; cannot tell whether nearest point is public/private or functional in 2024-25.
- **Need_or_Screening_Direction:** Informational spatial context / potential service-gap proximity check (greater distance = farther from mapped APSDMA point, provisional only).
- **Validation_Procedure:** Verify sum(apsdma_unlinked_schools_n) == 1,790 across both 17 units and 18 mandals; verify dist_poly <= dist_cent across all 243,931 cells.
- **Correlations_and_Dependencies:** Correlated with urban settlement cover (wc21_built_pct) and road networks (IND-E01).
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** ALL UDISE+ indicators (IND-A01..A12); NEVER merge or impute UDISE+ SCR/PTR onto APSDMA points!

##### `IND-B01` — WorldPop 2020-2025 Modelled Population Interval & Terrestrial Density (WP_INTERVAL_DENS)
- **Indicator_ID:** IND-B01
- **Domain:** B_Population_Demand
- **Indicator_Name:** WorldPop 2020-2025 Modelled Population Interval & Terrestrial Density (WP_INTERVAL_DENS)
- **Research_Purpose:** Provide unit-level and mandal-level macro population scale and density intervals across two WorldPop releases without falsely treating 1 km estimates as Census counts or downscaling to 100 m.
- **Formula:** Interval = [wp2020_1km_pop_sum, wp2025_1km_pop_sum]; Net Terr Density = wp2025_1km_pop_sum / terr_excl_wb_km2 (and / terr_excl_wb_rf_km2), paired with full-area wp2025_1km_dens_km2.
- **Numerator:** wp2020_1km_pop_sum (unconstrained top-down 2020) and wp2025_1km_pop_sum (R2025A constrained 2025)
- **Denominator:** terr_excl_wb_km2; terr_excl_wb_rf_km2; poly_area_km2
- **Unit:** persons (modelled sum) and persons per km2
- **Spatial_Resolution:** Analysis Unit (17) & LGD Mandal (18) ONLY (strictly prohibited at 100 m cell level)
- **Stratification_or_Disaggregation:** Compare 2020 vs 2025 R2025A release and full-area vs terrestrial denominators across 17 units and 18 mandals.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18]; 04_Spatial_Evidence\02_Validated_Data\rasters\WorldPop_2020_1km_Guntur_UTM44N.tif; WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; wp2020_1km_pop_sum; wp2020_1km_cells_n; wp2025_1km_pop_sum; wp2025_1km_cells_n; wp2025_1km_dens_km2; poly_area_km2; terr_excl_wb_km2; terr_excl_wb_rf_km2
- **Source_Year:** 2020 and 2025 (R2025A)
- **Missing_Data_Treatment:** Raster NoData=-99999.0 excluded from zonal sums; keep wp2020_1km_cells_n vs wp2025_1km_cells_n explicit (constrained 2025 masks uninhabited cells so cells_n differs from 2020). Zero 100 m resampling.
- **Applicable_Population_or_Group:** Total modelled all-age resident population at 1 km resolution (NOT school-age 6-17 cohort).
- **Expected_Limitations:** 1 km coarse footprint straddles mandal boundaries; R2025A uses settlement-constrained allocation whereas 2020 uses unconstrained covariates (so 2025-2020 difference partly reflects methodological model change, not purely demographic change); NOT an official Census count.
- **Need_or_Screening_Direction:** Higher population density indicates greater macro demographic concentration (macro demand context only).
- **Validation_Procedure:** Verify zonal sum reconciliation across 18 mandals and 17 units; confirm zero 100 m columns hold downscaled WorldPop.
- **Correlations_and_Dependencies:** R2025A covariates correlate with built-up cover (wc21_built_pct); shares area denominators with IND-A12 and IND-E04.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Census 2011 tables (IND-B04); NEVER combine or average 2020 unconstrained with 2025 R2025A as a single verified value—report interval [min, max].

##### `IND-B02` — WorldPop 2020 to 2025 R2025A Relative Shift Diagnostic (WP_REL_CHANGE)
- **Indicator_ID:** IND-B02
- **Domain:** B_Population_Demand
- **Indicator_Name:** WorldPop 2020 to 2025 R2025A Relative Shift Diagnostic (WP_REL_CHANGE)
- **Research_Purpose:** Capture sensitivity of modelled population distribution between the 2020 unconstrained and 2025 R2025A constrained products across mandals/units.
- **Formula:** WP_REL_CHANGE(u) = 100 * (wp2025_1km_pop_sum(u) - wp2020_1km_pop_sum(u)) / wp2020_1km_pop_sum(u).
- **Numerator:** wp2025_1km_pop_sum - wp2020_1km_pop_sum
- **Denominator:** wp2020_1km_pop_sum
- **Unit:** percent (%)
- **Spatial_Resolution:** Analysis Unit (17) & LGD Mandal (18)
- **Stratification_or_Disaggregation:** Urban/peri-urban corridor mandals (GNT_EW, Mangalagiri, Tadepalle) vs rural mandals; inspect cell-count shift (wp2025_1km_cells_n vs wp2020_1km_cells_n).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18]
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; wp2020_1km_pop_sum; wp2020_1km_cells_n; wp2025_1km_pop_sum; wp2025_1km_cells_n
- **Source_Year:** 2020 & 2025 (R2025A)
- **Missing_Data_Treatment:** 0 nulls; positive wp2020_1km_pop_sum across all units.
- **Applicable_Population_or_Group:** 17 analytical units and 18 LGD mandals.
- **Expected_Limitations:** Conflates demographic change with WorldPop methodological shift from unconstrained (2020) to settlement-constrained R2025A (2025) and 1 km border clipping; MUST NOT be interpreted as official intercensal growth.
- **Need_or_Screening_Direction:** Informational sensitivity / uncertainty width diagnostic only.
- **Validation_Procedure:** Check consistency between unit sums and Guntur East + West sum.
- **Correlations_and_Dependencies:** Directly derived from IND-B01 endpoints.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Official Census 2011 comparisons (IND-B04); do not equate to true demographic growth.

##### `IND-B03` — School Enrolment-to-Modelled-Population Pressure Interval (ENR_WP_RATIO)
- **Indicator_ID:** IND-B03
- **Domain:** B_Population_Demand
- **Indicator_Name:** School Enrolment-to-Modelled-Population Pressure Interval (ENR_WP_RATIO)
- **Research_Purpose:** Examine macro ratio between 2024-25 enrolled students and modelled resident population bounds, highlighting units where institutional demand exceeds or lags local resident scale.
- **Formula:** Interval = [enr_total / max(wp2020_1km_pop_sum, wp2025_1km_pop_sum), enr_total / min(wp2020_1km_pop_sum, wp2025_1km_pop_sum)]; plus Public-sector sub-ratio (sum enr_{1,2,3} / wp2025_1km_pop_sum).
- **Numerator:** enr_total (2024-25 UDISE+ total) and public sub-sum (managment in {1,2,3})
- **Denominator:** wp2020_1km_pop_sum and wp2025_1km_pop_sum (all-age modelled population)
- **Unit:** enrolled students per modelled resident (ratio / %)
- **Spatial_Resolution:** Analysis Unit (17) ONLY (cannot evaluate at 18 mandals because GNT_EW UDISE+ is combined)
- **Stratification_or_Disaggregation:** Total enrolment vs Govt/Local Body {1,2,3} enrolment vs Private {5} enrolment against WorldPop interval.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_analysis_units_17]; 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** analysis_unit_id; enr_total; managment; wp2020_1km_pop_sum; wp2025_1km_pop_sum
- **Source_Year:** 2024-25 (UDISE+) / 2020 & 2025 (WorldPop)
- **Missing_Data_Treatment:** Keep both vintage denominators explicit as an interval; never replace WorldPop with unresolved Census 2011 totals.
- **Applicable_Population_or_Group:** 17 analytical units.
- **Expected_Limitations:** Combines two distinct concepts and vintages: institutional school-attendance place (2024-25, shaped by cross-mandal commuting) divided by all-age modelled resident population (2020/2025), NOT net enrolment rate of school-age residents.
- **Need_or_Screening_Direction:** Informational macro context / commuting-hub vs low-enrolment-coverage diagnostic; interpret alongside SCR (IND-A01) and urban share.
- **Validation_Procedure:** Verify interval containment min <= max across all 17 units; check sensitivity to 2020 vs 2025 endpoints.
- **Correlations_and_Dependencies:** Couples IND-A11 (enr_total) with IND-B01 (WorldPop interval); highly sensitive to cross-mandal student inflows.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Verified UDISE+ internal ratios (IND-A01..A03); must NEVER be misinterpreted as Net Enrolment Rate (NER).

##### `IND-B04` — Census 2011 Mandal-vs-Village Population Discrepancy Audit (CENSUS_AUDIT_GAP - Quarantined)
- **Indicator_ID:** IND-B04
- **Domain:** B_Population_Demand
- **Indicator_Name:** Census 2011 Mandal-vs-Village Population Discrepancy Audit (CENSUS_AUDIT_GAP - Quarantined)
- **Research_Purpose:** Explicitly quantify and quarantine the unresolved 79,959 population conflict (2,280,250 village sum vs 2,200,291 mandal sum) and Guntur East artifact (109,216 pop on 11 HH) until DCHB/PCA reconciliation.
- **Formula:** Census_Gap(m) = sum_{v in m} tot_p(v) - total_population(m); District gap = 2,280,250 - 2,200,291 = +79,959.
- **Numerator:** Village sum tot_p minus Mandal total_population
- **Denominator:** total_population (audit base; N/A for district demand scaling)
- **Unit:** persons (discrepancy count) and % divergence
- **Spatial_Resolution:** LGD Mandal (18) & Census Village/Town Polygon (229 rows)
- **Stratification_or_Disaggregation:** Quarantined into clean vs flagged rows via census_mandal_anomaly_flag and census_row_anomaly_flag (26 flagged village rows; 2 sub-district aggregate duplicates in Tenali 75,094 & Ponnuru 63,504; Gottipadu & Godavarru code collisions).
- **Input_Dataset:** 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg [layers: pop_census2011_mandal_flagged, pop_census2011_village_repaired]; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_lgd_mandals_18]
- **Exact_Source_Fields:** mandal; mandal_lgd; total_population; total_number_household; census_mandal_anomaly_flag; census2011_mandal_pop_unresolved; census2011_mandal_hh_unresolved; dvname; town_villa; level; tot_p; no_hh; census_row_anomaly_flag; census_district_total_status
- **Source_Year:** 2011 (packaged in APSDMA 2026 schema)
- **Missing_Data_Treatment:** STRICT QUARANTINE: Neither 2,200,291 nor 2,280,250 is permitted in downstream suitability, school-demand denominators, or population weighting.
- **Applicable_Population_or_Group:** Census 2011 APSDMA attribute tables across 18 mandals / 229 village polygons.
- **Expected_Limitations:** Unresolved legacy join errors, sub-district double-counting, undivided Guntur West (779,289) overlapping Guntur East (109,216 on 11 HH), and 15+ year temporal lag from 2011 to 2024-25.
- **Need_or_Screening_Direction:** UNRESOLVED Data-Quality Audit Guard only (zero screening or need direction).
- **Validation_Procedure:** Reconcile raw sums (2,200,291 and 2,280,250) and verify Stage9B_Census_Population_Reconciliation.xlsx decomposition (+79,959).
- **Correlations_and_Dependencies:** Directly governs Evidence Completeness Census status (IND-F04 / IND-F05).
- **Evidence_Class:** UNRESOLVED
- **Keep_Separate_From:** IND-B01..B03 (WorldPop proxies); NEVER mix Census 2011 unverified totals into Stage 13 demand denominators.

##### `IND-B05` — Unflagged Rural Census 2011 Young-Child Cohort Share (CENSUS_06_SHARE - Sub-Sample Only)
- **Indicator_ID:** IND-B05
- **Domain:** B_Population_Demand
- **Indicator_Name:** Unflagged Rural Census 2011 Young-Child Cohort Share (CENSUS_06_SHARE - Sub-Sample Only)
- **Research_Purpose:** Inspect historical 0-6 age-group share ONLY on unflagged rural Census 2011 records where village-to-mandal sums reconcile 1:1 (audit-safe historical reference), explicitly withholding District/Urban totals.
- **Formula:** CENSUS_06_SHARE(v) = 100 * p_06(v) / tot_p(v), evaluated strictly where census_row_anomaly_flag == 'NONE' AND tot_p > 0 AND mandal reconciles cleanly.
- **Numerator:** p_06 (0-6 years population in 2011)
- **Denominator:** tot_p (2011 village population; evaluated ONLY on unflagged rural rows)
- **Unit:** percent (%)
- **Spatial_Resolution:** Unflagged Census Village Polygons (subset of 229 rows) / Reconciled Rural Mandals only
- **Stratification_or_Disaggregation:** Restricted strictly to census_row_anomaly_flag == 'NONE' and tru == 'Rural' in reconciled mandals.
- **Input_Dataset:** 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg [layer: pop_census2011_village_repaired]
- **Exact_Source_Fields:** dmname; dvname; level; tru; tot_p; p_06; p_sc; p_st; p_lit; census_row_anomaly_flag; census_district_total_status
- **Source_Year:** 2011
- **Missing_Data_Treatment:** All 26 flagged rows (incl. 11 zero-pop rows, 2 sub-district rows, 13 duplicates) and all unreconciled mandals marked UNRESOLVED and excluded from calculation.
- **Applicable_Population_or_Group:** Unflagged, reconciled Census 2011 rural village subset ONLY.
- **Expected_Limitations:** 2011 demographic age structure is 13-15 years older than 2024-25 UDISE+ enrolment and omits Tenali/Ponnuru/Guntur urban wards cleanly.
- **Need_or_Screening_Direction:** Informational historical demographic note only; excluded from active Stage 13 demand calculations unless supervisor approves reconciled PCA upload.
- **Validation_Procedure:** Assert zero flagged rows (census_row_anomaly_flag != 'NONE') and zero zero-population rows appear in subset output.
- **Correlations_and_Dependencies:** Subset of IND-B04 table; temporally disconnected from 2024-25 UDISE+.
- **Evidence_Class:** UNRESOLVED
- **Keep_Separate_From:** District totals, WorldPop 2020/2025, and UDISE+ 2024-25 enrolment.

##### `IND-C01` — 100 m Cell Copernicus GLO-30 DSM Surface Elevation Distribution (DSM_ELEV_CELL)
- **Indicator_ID:** IND-C01
- **Domain:** C_Terrain_DSM
- **Indicator_Name:** 100 m Cell Copernicus GLO-30 DSM Surface Elevation Distribution (DSM_ELEV_CELL)
- **Research_Purpose:** Characterize local surface height (low-lying delta plain vs elevated ridges/hillocks) per 100 m grid cell while retaining DSM surface definition (EGM2008 vertical datum).
- **Formula:** Continuous area-weighted zonal mean, min, and max over intersecting 30 m pixels in Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif per 100 m polygon box (already pre-computed in v2 GPKG).
- **Numerator:** Area-weighted sum (or min/max) of overlapping 30 m pixel heights (m, EGM2008)
- **Denominator:** Overlapping valid 30 m pixel area inside 100 m x 100 m cell box (dsm_valid_px_count recorded; 0 NaN cells)
- **Unit:** metre (EGM2008 orthometric surface height)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Report alongside boundary_class (COMPLETE_INTERIOR vs BOUNDARY_CENTROID_IN vs BOUNDARY_CENTROID_OUT) and valid pixel count (dsm_valid_px_count).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation\01_Processed_Rasters\Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif
- **Exact_Source_Fields:** cell_id; dsm_elev_mean_m; dsm_elev_min_m; dsm_elev_max_m; dsm_valid_px_count; boundary_class
- **Source_Year:** Copernicus DEM GLO-30 (TanDEM-X acquisition ~2011-2015; processed Stage 12B)
- **Missing_Data_Treatment:** NoData = -9999.0 excluded; valid 0.0 and negative coastal heights preserved in pipeline, with 0 zero/negative pixels inside Guntur (observed range +1.0 to +256.28 m). ALL_TOUCHED=TRUE raster mask avoids NaNs on edge cells.
- **Applicable_Population_or_Group:** All 243,931 100 m polygon cells.
- **Expected_Limitations:** DIGITAL SURFACE MODEL (DSM), NOT BARE-EARTH DTM: Radar heights include buildings, trees, and elevated infrastructure (~10-20+ m bias in urban/forest cells); 30 m spacing omits sub-30 m micro-embankments.
- **Need_or_Screening_Direction:** Physical elevation screening descriptor (low elevation must be cross-checked with Krishna flood/hydrology IND-F01 rather than treated alone as flood hazard; high elevation/hillocks flag earthwork complexity).
- **Validation_Procedure:** Verify dsm_elev_min_m <= dsm_elev_mean_m <= dsm_elev_max_m and 0 NaNs across all 243,931 cells; confirm v1 DSM raster SHA-256 unchanged.
- **Correlations_and_Dependencies:** Correlated with wc21_built_pct / wc21_tree_pct (canopy/building DSM inflation) and lowland vs upland mandals (con_krishna_flood_areas).
- **Evidence_Class:** VERIFIED (as DSM) / PROVISIONAL (as proxy for bare-earth terrain)
- **Keep_Separate_From:** Must NEVER be labeled DTM or bare-earth elevation; Level-2 ALL_TOUCHED=TRUE cell averages must not be summed as strict pixel-centre district stats (IND-C04).

##### `IND-C02` — 100 m Cell Within-Cell DSM Surface Relief & Height Variability (DSM_RELIEF_CELL)
- **Indicator_ID:** IND-C02
- **Domain:** C_Terrain_DSM
- **Indicator_Name:** 100 m Cell Within-Cell DSM Surface Relief & Height Variability (DSM_RELIEF_CELL)
- **Research_Purpose:** Quantify local vertical roughness / surface heterogeneity within each 1 ha grid cell using range and standard deviation across overlapping 30 m DSM pixels.
- **Formula:** Relief(i) = dsm_elev_max_m(i) - dsm_elev_min_m(i); Variability(i) = dsm_elev_std_m(i).
- **Numerator:** Area-weighted within-cell DSM height spread / std deviation (m)
- **Denominator:** Overlapping valid 30 m DSM pixel area inside cell i
- **Unit:** metre (m)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Cross-tabulate high relief against wc21_built_pct and wc21_tree_pct (IND-C05) vs wc21_bare_pct/wc21_crop_pct (rock outcrops/quarries/bunds).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** cell_id; dsm_elev_min_m; dsm_elev_max_m; dsm_elev_std_m; dsm_valid_px_count; wc21_built_pct; wc21_tree_pct
- **Source_Year:** Copernicus DEM GLO-30 (Stage 12B v2)
- **Missing_Data_Treatment:** 0 NaNs; dsm_valid_px_count >= 1 across all 243,931 cells.
- **Applicable_Population_or_Group:** All 243,931 100 m polygon cells.
- **Expected_Limitations:** Sharp height discontinuities between adjacent building rooftops, tree canopies, and open ground create high DSM relief and std even on completely flat ground.
- **Need_or_Screening_Direction:** Higher DSM relief signals vertical surface irregularity / potential earthwork or canopy-urban obstruction (requires IND-C05 artifact screen).
- **Validation_Procedure:** Assert dsm_elev_max_m - dsm_elev_min_m >= 0 and dsm_elev_std_m >= 0 across 100% of cells.
- **Correlations_and_Dependencies:** Strongly correlated with dsm_slope_mean_deg / dsm_slope_max_deg (IND-C03) and urban/tree land cover (IND-D01).
- **Evidence_Class:** VERIFIED (as DSM variability) / PROVISIONAL (as bare-earth relief)
- **Keep_Separate_From:** IND-C01 (absolute height above EGM2008) and bare-earth topographic ruggedness claims.

##### `IND-C03` — 100 m Cell DSM Surface Slope Mean & Peak (DSM_SLOPE_CELL)
- **Indicator_ID:** IND-C03
- **Domain:** C_Terrain_DSM
- **Indicator_Name:** 100 m Cell DSM Surface Slope Mean & Peak (DSM_SLOPE_CELL)
- **Research_Purpose:** Screen local steep surface gradients (e.g., Kondaveedu / Mangalagiri hillocks, quarry edges, or vertical canopy/building steps) using Stage 12B v2 Horn 3x3 slope GeoTIFFs.
- **Formula:** Continuous area-weighted zonal mean/max of Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif (deg) and ..._Slope_Pct_30m_UTM44N_v2.tif (%), pre-persisted on feat_grid_100m_polygons.
- **Numerator:** Area-weighted sum (or max) of Horn 3x3 30 m DSM surface slope
- **Denominator:** Overlapping valid 30 m slope pixel area inside 100 m cell i
- **Unit:** degree (dsm_slope_mean_deg, dsm_slope_max_deg) and percent (dsm_slope_mean_pct)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Keep degree and percent clearly distinguished (never confuse 100% = 45 deg); inspect alongside IND-C05 built/canopy artifact flag.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif; Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif
- **Exact_Source_Fields:** cell_id; dsm_slope_mean_deg; dsm_slope_max_deg; dsm_slope_mean_pct; dsm_valid_px_count
- **Source_Year:** Copernicus DEM GLO-30 (Horn 3x3 slope in Stage 12B v2)
- **Missing_Data_Treatment:** NoData=-9999.0; 0 NaN cells across 243,931 cells; v2 slope TIFFs are 2D EPSG:32644 (erroneous VERTICAL_DATUM=EGM2008 removed, SLOPE_UNITS set).
- **Applicable_Population_or_Group:** All 243,931 100 m polygon cells.
- **Expected_Limitations:** DSM-DERIVED SURFACE SLOPE ONLY (NOT certified ground slope): Building walls and tall tree crowns generate high artificial Horn 3x3 slopes at 30 m resolution.
- **Need_or_Screening_Direction:** Higher DSM slope flags physical gradient/roughness caution (cannot trigger automatic steep-slope exclusion without DTM/field verification or supervisor threshold).
- **Validation_Procedure:** Verify 0 <= dsm_slope_mean_deg <= dsm_slope_max_deg and tan(mean_deg) vs mean_pct monotonicity; confirm v2 TIFF bitwise parity with v1.
- **Correlations_and_Dependencies:** Non-linearly correlated with IND-C02 (within-cell DSM relief) and heavily confounded with wc21_built_pct & wc21_tree_pct (IND-C05).
- **Evidence_Class:** VERIFIED (as DSM surface slope) / PROVISIONAL (as bare-earth terrain slope)
- **Keep_Separate_From:** Do NOT mix degree and percent; do NOT mix Level-2 ALL_TOUCHED=TRUE cell averages with Level-1 ALL_TOUCHED=FALSE statistics (IND-C04).

##### `IND-C04` — Unit, Mandal & District Strict Pixel-Centre DSM Summary (DSM_UNIT_CENTRE)
- **Indicator_ID:** IND-C04
- **Domain:** C_Terrain_DSM
- **Indicator_Name:** Unit, Mandal & District Strict Pixel-Centre DSM Summary (DSM_UNIT_CENTRE)
- **Research_Purpose:** Report macro terrain profiles strictly inside official district, mandal, and analysis-unit boundaries without importing the 7,852 exterior-centered pixels from ALL_TOUCHED=TRUE rasters.
- **Formula:** Zonal mean, min, max, std of v1 DSM and mean/max of v2 Slope Deg across 30 m pixel centers strictly covered by polygon (ALL_TOUCHED=FALSE; district baseline n = 2,684,483 pixels = 2,416.0347 km2).
- **Numerator:** Sum / stats over strictly interior 30 m pixel centers
- **Denominator:** Interior 30 m pixel count strictly inside unit/mandal/district polygon
- **Unit:** metre (elevation EGM2008) and degree (slope)
- **Spatial_Resolution:** Analysis Unit (17), LGD Mandal (18), & District Reference Table
- **Stratification_or_Disaggregation:** Explicitly keep ALL_TOUCHED_FALSE_STRICT_PIXEL_CENTRE (2,684,483 px; mean 23.4404 m, 0.7181 deg) separate from ALL_TOUCHED_TRUE_BUFFERED_RASTER_MASK (2,692,335 px; mean 23.4539 m, 0.7189 deg).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18]; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\04_Reports\stage12b_dsm_district_stats_v2.csv
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; dsm_elev_mean_m; dsm_elev_min_m; dsm_elev_max_m; dsm_elev_std_m; dsm_slope_mean_deg; dsm_slope_max_deg; mask_definition; variable; pixel_count; mean; std
- **Source_Year:** Copernicus DEM GLO-30 (Stage 12B v2)
- **Missing_Data_Treatment:** 0 NaNs across all 17 units and 18 mandals; separate denominators enforced in stage12b_dsm_district_stats_v2.csv.
- **Applicable_Population_or_Group:** 17 analytical units, 18 LGD mandals, and District boundary.
- **Expected_Limitations:** Mandals with extensive urban core (GNT_EW, Tenali) or orchards exhibit elevated macro DSM slope/std unrelated to bare ground gradient.
- **Need_or_Screening_Direction:** Descriptive macro terrain profile; never mixed into Level-2 denominators.
- **Validation_Procedure:** Check Level-1 stats against stage12b_dsm_district_stats_v2.csv strict pixel-centre row (2,684,483 pixels).
- **Correlations_and_Dependencies:** Aggregates the same source rasters as IND-C01..C03 but under strict ALL_TOUCHED=FALSE sampling.
- **Evidence_Class:** VERIFIED (as DSM) / PROVISIONAL (as ground terrain)
- **Keep_Separate_From:** ALL_TOUCHED=TRUE statistics (never mix 2,684,483 and 2,692,335 denominators in one calculation).

##### `IND-C05` — DSM Canopy & Built-Up Surface-Bias Diagnostic Flag (DSM_ARTIFACT_BIAS_FLAG)
- **Indicator_ID:** IND-C05
- **Domain:** C_Terrain_DSM
- **Indicator_Name:** DSM Canopy & Built-Up Surface-Bias Diagnostic Flag (DSM_ARTIFACT_BIAS_FLAG)
- **Research_Purpose:** Distinguish elevated DSM slope/relief driven by urban structures or tree canopy from elevated relief over bare/agricultural/hillock terrain so surface artifacts are never mistaken for steep ground.
- **Formula:** Categorical regime partition combining DSM gradient/relief strata with (wc21_built_pct + wc21_tree_pct) vs (wc21_bare_pct + wc21_crop_pct + wc21_shrub_pct) (exact numeric cutoff NOT invented—reported via empirical bivariate quantiles / domain pairs).
- **Numerator:** Co-occurrence of DSM relief/slope quantiles with ESA WorldCover built/tree cover
- **Denominator:** All 243,931 cells (bivariate empirical distribution)
- **Unit:** categorical regime / empirical percentile pair
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Distinguish Built-Influenced Relief (wc21_built_pct dominated) vs Canopy-Influenced Relief (wc21_tree_pct dominated) vs Open-Surface Relief (bare/shrub/crop dominated).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** cell_id; dsm_slope_mean_deg; dsm_slope_max_deg; dsm_elev_std_m; wc21_built_pct; wc21_tree_pct; wc21_bare_pct; wc21_shrub_pct; wc21_crop_pct
- **Source_Year:** 2021 (WorldCover) + GLO-30 (DSM)
- **Missing_Data_Treatment:** 0 nulls in persisted fields; note 2021 WorldCover vs ~2011-15 TanDEM-X acquisition epoch gap for newly built edges.
- **Applicable_Population_or_Group:** All 243,931 100 m cells.
- **Expected_Limitations:** New post-2015 buildings appear in WorldCover 2021 (built_pct) without always appearing in earlier TanDEM-X DSM radar surface, and vice versa.
- **Need_or_Screening_Direction:** Uncertainty / sensitivity modifier only (prevents misclassifying flat urban/orchard cells as steep terrain).
- **Validation_Procedure:** Test sensitivity by checking correlation Spearman rho(dsm_slope_mean_deg, wc21_built_pct) inside flat delta vs Kondaveedu hillock zones.
- **Correlations_and_Dependencies:** Explicitly models the mechanical correlation between IND-C02/C03 and IND-D01.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Do not convert into a bare-earth correction factor (empirical LiDAR calibration missing).

##### `IND-D01` — Full 100 m Cell ESA WorldCover 2021 Physical Class Proportions (WC21_CELL_FULL)
- **Indicator_ID:** IND-D01
- **Domain:** D_Land_Cover
- **Indicator_Name:** Full 100 m Cell ESA WorldCover 2021 Physical Class Proportions (WC21_CELL_FULL)
- **Research_Purpose:** Characterize physical surface cover composition across every full 100 m x 100 m cell using exact 10 m pixel shares (100 pixels per cell).
- **Formula:** wc21_<cls>_pct(i) = 100 * N_10m_pixels(class == code in full_box_i) / 100; classes: {10:tree, 20:shrub, 30:grass, 40:crop, 50:built, 60:bare, 80:water, 90:wetland}; wc21_dominant_code = argmax.
- **Numerator:** Count of 10 m WorldCover pixels in class code inside 100 m box
- **Denominator:** 100 total 10 m pixels per full 100 m x 100 m polygon (exact integer denominator=100)
- **Unit:** percent (%) integer 0-100; class code (10..90)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells, derived from 10 m raster)
- **Stratification_or_Disaggregation:** 8 distinct classes preserved separately + dominant code; strictly flag is_complete_cell vs is_boundary_cell (4,644 boundary cells include exterior pixels outside Guntur).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]; 04_Spatial_Evidence\02_Validated_Data\rasters\ESA_WorldCover_2021_10m_Guntur_UTM44N.tif
- **Exact_Source_Fields:** cell_id; is_complete_cell; is_boundary_cell; wc21_tree_pct; wc21_shrub_pct; wc21_grass_pct; wc21_crop_pct; wc21_built_pct; wc21_bare_pct; wc21_water_pct; wc21_wetland_pct; wc21_dominant_code
- **Source_Year:** 2021 (ESA WorldCover V2.0.0)
- **Missing_Data_Treatment:** 0 NoData pixels across all 243,931 cells (0, 70, 95, 100 classes absent in Guntur; sum == 100% for all 243,931 cells). On 4,644 boundary cells, unclipped shares reflect whole box rather than district-clipped fragment (addressed by IND-D02).
- **Applicable_Population_or_Group:** All 243,931 100 m cells (strictly physical cover only).
- **Expected_Limitations:** 2021 snapshot (pre-2026 peri-urban conversion omitted); physical land cover does NOT indicate land tenure, public ownership, crop/agricultural conversion permission, or statutory forest status; np.argmax tie-break favors lowest code.
- **Need_or_Screening_Direction:** Physical landscape context only (NEVER equate forest/crop/water cover directly to legal status).
- **Validation_Procedure:** Assert sum of the 8 wc21_*_pct fields == 100 for 100% of 243,931 cells; verify no undefined class codes.
- **Correlations_and_Dependencies:** Compositional constraint (8 classes sum to 100%); wc21_tree_pct & wc21_built_pct influence DSM height/slope (IND-C05); wc21_water_pct correlates with hydro layers (IND-F01).
- **Evidence_Class:** VERIFIED (physical 2021 cover on interior cells) / PROVISIONAL (on 4,644 unclipped boundary cells)
- **Keep_Separate_From:** IND-D02 (district-clipped boundary cells); IND-D05 (unit-level clipped summaries); reserve_forest / con_hydro_* (statutory layers).

##### `IND-D02` — District-Clipped 100 m Cell ESA WorldCover Proportions (WC21_CELL_CLIPPED - Transformation Required)
- **Indicator_ID:** IND-D02
- **Domain:** D_Land_Cover
- **Indicator_Name:** District-Clipped 100 m Cell ESA WorldCover Proportions (WC21_CELL_CLIPPED - Transformation Required)
- **Research_Purpose:** Prevent external-district 10 m pixels (in Palnadu/Bapatla/Krishna) from contaminating land-cover proportions on the 4,644 district-border 100 m cells.
- **Formula:** For each cell i: evaluate 10 m pixels from ESA_WorldCover_2021_10m_Guntur_UTM44N.tif whose 10 m pixel center lies strictly inside (cell_i intersection ref_district_boundary_18); share_clipped(i, c) = 100 * N_in_dist(i, c) / N_in_dist_total(i) (when N_in_dist_total > 0; report raw N_in_dist_total alongside dist_overlap_area_m2).
- **Numerator:** Count of 10 m pixels in class c inside both cell i and ref_district_boundary_18
- **Denominator:** Total count of 10 m pixels strictly inside (cell_i intersection ref_district_boundary_18); ranges 1-100 on boundary slivers, 100 on complete interior cells
- **Unit:** percent (%) and interior 10 m pixel count (0-100)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells, differing from IND-D01 on the 4,644 boundary cells)
- **Stratification_or_Disaggregation:** Compare IND-D01 vs IND-D02 across the 2,298 BOUNDARY_CENTROID_IN and 2,346 BOUNDARY_CENTROID_OUT cells; flag tiny sliver cells where N_in_dist_total < 10 (e.g. dist_overlap_pct < 10%).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]; 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg [layer: ref_district_boundary_18]; 04_Spatial_Evidence\02_Validated_Data\rasters\ESA_WorldCover_2021_10m_Guntur_UTM44N.tif
- **Exact_Source_Fields:** cell_id; is_boundary_cell; boundary_class; dist_overlap_area_m2; dist_overlap_pct; wc21_tree_pct; wc21_crop_pct; wc21_built_pct; wc21_water_pct (plus raw raster grid)
- **Source_Year:** 2021 (ESA WorldCover V2.0.0)
- **Missing_Data_Treatment:** Transformation REQUIRED in Stage 13 Execution (field not yet persisted in Stage 12B v2 GPKG). If a tiny sliver cell (<100 m2 overlap, <1 pixel center) contains 0 interior 10 m pixel centers, compute sub-pixel area overlap or flag SLIVER_SUBPIXEL_OVERLAP.
- **Applicable_Population_or_Group:** All 243,931 cells (identical to IND-D01 for 239,287 COMPLETE_INTERIOR cells; corrected for 4,644 boundary cells).
- **Expected_Limitations:** Small boundary slivers have small pixel denominators (e.g., 5 pixels = 20% quantization step); sub-pixel vector intersection of 10 m grid vs polygon is preferable to pixel-center check on tiny slivers.
- **Need_or_Screening_Direction:** Physical landscape context strictly confined to current Guntur district jurisdiction.
- **Validation_Procedure:** Confirm exact equality between IND-D01 and IND-D02 on all 239,287 COMPLETE_INTERIOR cells, and verify district-wide sum of clipped class areas matches ref_district_boundary_18 area (~241,605.65 ha within 10 m quantization).
- **Correlations_and_Dependencies:** Direct district-clipped refinement of IND-D01; preserves 100% compositional sum inside district.
- **Evidence_Class:** PROVISIONAL (pending Stage 13 computation script execution)
- **Keep_Separate_From:** IND-D01 (full unclipped 100 m cell shares); IND-F02 (do not sum border cells by mandal_lgd without clipping to mandal polygon!).

##### `IND-D03` — Physical Non-Built / Non-Water Open-Ground Cover Share (WC21_PHYS_OPEN_SHARE - Descriptive Only)
- **Indicator_ID:** IND-D03
- **Domain:** D_Land_Cover
- **Indicator_Name:** Physical Non-Built / Non-Water Open-Ground Cover Share (WC21_PHYS_OPEN_SHARE - Descriptive Only)
- **Research_Purpose:** Measure physical open/non-built land-cover share (cropland + bare/sparse + grassland + shrubland) as surface-character context ONLY, never as available school land.
- **Formula:** Level 2 = wc21_crop_pct + wc21_bare_pct + wc21_grass_pct + wc21_shrub_pct (both full-cell IND-D01 and clipped IND-D02 forms); Level 1 = 100 * (wc21_crop_ha + wc21_bare_ha + wc21_grass_ha + wc21_shrub_ha) / wc21_total_ha; also track bare/shrub subset (excluding crop/tree/built/water) separately.
- **Numerator:** Sum of crop + bare + grass + shrub proportions (and sub-sum bare + shrub + grass excluding active cropland)
- **Denominator:** 100% (or N_in_dist_total for clipped cell; wc21_total_ha for Level 1)
- **Unit:** percent (%)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931), Analysis Unit (17), & LGD Mandal (18)
- **Stratification_or_Disaggregation:** Explicitly keep wc21_crop_pct (active agricultural land, 77.49% of Guntur in Stage 10) separate from bare/grass/shrub so cropland conversion assumptions are never hidden.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_grid_100m_polygons, feat_analysis_units_17, feat_lgd_mandals_18]
- **Exact_Source_Fields:** cell_id; analysis_unit_id; mandal_lgd; wc21_crop_pct; wc21_bare_pct; wc21_grass_pct; wc21_shrub_pct; wc21_crop_ha; wc21_bare_ha; wc21_grass_ha; wc21_shrub_ha; wc21_total_ha
- **Source_Year:** 2021 (ESA WorldCover)
- **Missing_Data_Treatment:** 0 nulls; full-cell vs clipped variant kept separate on boundary cells.
- **Applicable_Population_or_Group:** All 243,931 cells, 17 units, 18 mandals.
- **Expected_Limitations:** CRITICAL GUARD: Over 77% of Guntur is private or cultivated cropland (wc21_crop_pct). High open-ground cover does NOT mean vacant, government-owned, agriculturally convertible, or flood-free land.
- **Need_or_Screening_Direction:** Descriptive physical surface indicator only (high value != parcel availability; must never bypass land tenure or NALA conversion rules).
- **Validation_Procedure:** Assert 0 <= open_share <= 100 and open_share + built_pct + tree_pct + water_pct + wetland_pct == 100.
- **Correlations_and_Dependencies:** Algebraic linear combination of IND-D01/D02 components; negatively correlated with wc21_built_pct and wc21_tree_pct.
- **Evidence_Class:** VERIFIED (physical cover arithmetic only; TENURE = UNAVAILABLE)
- **Keep_Separate_From:** Land availability/vacancy (UNAVAILABLE); separate cropland (wc21_crop_pct) from bare/shrub/grass sub-share.

##### `IND-D04` — Physical Water & Wetland Cover Share (WC21_WATER_WETLAND_SHARE)
- **Indicator_ID:** IND-D04
- **Domain:** D_Land_Cover
- **Indicator_Name:** Physical Water & Wetland Cover Share (WC21_WATER_WETLAND_SHARE)
- **Research_Purpose:** Quantify remotely sensed 2021 surface water and herbaceous wetland cover per 100 m cell and unit to cross-verify undated APSAC hydrology polygons without equating either to certified FTL boundaries.
- **Formula:** Level 2 = wc21_water_pct + wc21_wetland_pct (plus clipped variant); Level 1 = 100 * (wc21_water_ha + wc21_wetland_ha) / wc21_total_ha.
- **Numerator:** wc21_water + wc21_wetland
- **Denominator:** 100% (cell) / wc21_total_ha (unit/mandal)
- **Unit:** percent (%)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931), Analysis Unit (17), & LGD Mandal (18)
- **Stratification_or_Disaggregation:** Keep wc21_water_pct (code 80) and wc21_wetland_pct (code 90) separate alongside cross-check against in_hydro_waterbody.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_grid_100m_polygons, feat_analysis_units_17, feat_lgd_mandals_18]
- **Exact_Source_Fields:** cell_id; analysis_unit_id; mandal_lgd; wc21_water_pct; wc21_wetland_pct; wc21_water_ha; wc21_wetland_ha; wc21_total_ha; in_hydro_waterbody
- **Source_Year:** 2021 (ESA WorldCover)
- **Missing_Data_Treatment:** 0 nulls.
- **Applicable_Population_or_Group:** All 243,931 cells, 17 units, 18 mandals.
- **Expected_Limitations:** Dry-season or ephemeral tanks/streams may register as cropland/bare/shrub in 2021 Sentinel imagery while still falling inside legal Shikam/FTL beds; conversely, flooded paddy can mimic wetland.
- **Need_or_Screening_Direction:** Physical surface water/wetland presence screen (higher value indicates higher physical water surface presence; NOT legal FTL boundary).
- **Validation_Procedure:** Cross-check disagreement rate between (wc21_water_pct + wc21_wetland_pct > 0) and APSAC in_hydro_waterbody across 243,931 cells.
- **Correlations_and_Dependencies:** Correlated with con_hydro_river / tanks (IND-F01) and con_krishna_flood_areas.
- **Evidence_Class:** VERIFIED (2021 surface water cover) / PROVISIONAL (for legal FTL screening)
- **Keep_Separate_From:** APSAC con_hydro_* vector layers (IND-F01); never treat wc21_water_pct == 0 as absence of legal tank-bed/FTL encumbrance.

##### `IND-D05` — Unit/Mandal Land-Cover Summary & Historical SIS-DP 10K Built-Up Shift (WC21_UNIT_PROFILE)
- **Indicator_ID:** IND-D05
- **Domain:** D_Land_Cover
- **Indicator_Name:** Unit/Mandal Land-Cover Summary & Historical SIS-DP 10K Built-Up Shift (WC21_UNIT_PROFILE)
- **Research_Purpose:** Summarize clipped unit/mandal physical cover (ESA WorldCover 2021) and provide historical (~2012-16 vs 2021) built-up/agricultural divergence context using Stage 9B/10 clipped SIS-DP 10K.
- **Formula:** Primary: wc21_<cls>_pct = 100 * wc21_<cls>_ha / wc21_total_ha; Historical Diagnostic: delta_built_pct = wc21_built_pct - sisdp10k_built_pct (provisional multi-source taxonomy check).
- **Numerator:** wc21_<cls>_ha (and sisdp10k_*_ha comparison)
- **Denominator:** wc21_total_ha (and poly_area_km2 * 100 for clipped SIS-DP 10K; ~241,605.65 ha)
- **Unit:** hectares (ha) and percent (%)
- **Spatial_Resolution:** Analysis Unit (17) & LGD Mandal (18)
- **Stratification_or_Disaggregation:** Keep ESA WorldCover 2021 (VERIFIED) strictly distinct from clipped SIS-DP 10K (PROVISIONAL). Explicitly EXCLUDE lulc_apsdma_50k_2015_16_repaired (incomplete 84.70% district coverage, missing 36,972 ha).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18]
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; wc21_total_ha; wc21_tree_ha; wc21_tree_pct; wc21_shrub_ha; wc21_shrub_pct; wc21_grass_ha; wc21_grass_pct; wc21_crop_ha; wc21_crop_pct; wc21_built_ha; wc21_built_pct; wc21_bare_ha; wc21_bare_pct; wc21_water_ha; wc21_water_pct; wc21_wetland_ha; wc21_wetland_pct; sisdp10k_agri_pct; sisdp10k_built_pct; sisdp10k_forest_pct; sisdp10k_waste_pct; sisdp10k_water_pct
- **Source_Year:** 2021 (WorldCover) vs ~2012-2016 (SIS-DP 10K undated baseline)
- **Missing_Data_Treatment:** 0 nulls; sisdp10k_waste_pct vs wc21 classes differ in ontology (1:10K polygon mapping vs 10 m pixel classification), so divergence is partly taxonomic as well as temporal.
- **Applicable_Population_or_Group:** 17 analytical units and 18 LGD mandals.
- **Expected_Limitations:** SIS-DP 10K uses Indian LULC taxonomy (built-up parcels incl. homesteads/institutions) whereas WorldCover maps 10 m impervious built surfaces; cannot treat raw delta solely as physical expansion.
- **Need_or_Screening_Direction:** Descriptive macro urbanization & physical landscape context only.
- **Validation_Procedure:** Verify wc21_total_ha sum = 241,605.81 ha and clipped sisdp10k_* sum = 100% per unit/mandal.
- **Correlations_and_Dependencies:** wc21_built_pct strongly correlates with school density (IND-A12), WorldPop R2025A (IND-B01), and VTS road density (IND-E04).
- **Evidence_Class:** VERIFIED (WorldCover 2021) / PROVISIONAL (SIS-DP 10K delta)
- **Keep_Separate_From:** lulc_apsdma_50k_2015_16_repaired (MUST EXCLUDE); statutory forest/water classifications.

##### `IND-E01` — Source-Specific Nearest-Road Polygon Distance (ROAD_EDGE_DIST_3SRC)
- **Indicator_ID:** IND-E01
- **Domain:** E_Road_Accessibility
- **Indicator_Name:** Source-Specific Nearest-Road Polygon Distance (ROAD_EDGE_DIST_3SRC)
- **Research_Purpose:** Measure straight-line proximity from every 100 m grid cell boundary to each of the 3 unmerged road datasets independently, respecting Stage 11A source-separation and Stage 12B v2 full float64 precision.
- **Formula:** Three distinct vectors per cell i: d_apsdma(i) = dist_poly_road_apsdma_m(i), d_vts(i) = dist_poly_road_vts_m(i), d_pmgsy(i) = dist_poly_road_pmgsy_m(i).
- **Numerator:** Exact unrounded IEEE-754 float64 Euclidean distance from 100 m polygon boundary to nearest road feature in EPSG:32644
- **Denominator:** N/A (linear metric distance in m)
- **Unit:** metre (m, float64)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** STRICTLY SEPARATE columns for APSDMA, APSAC VTS, and PMGSY DRRP (never blended into one composite distance); cross-tabulate rural vs urban cells via analysis_unit_id / wc21_built_pct.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** cell_id; dist_poly_road_apsdma_m; dist_poly_road_vts_m; dist_poly_road_pmgsy_m
- **Source_Year:** APSDMA 2026 table / APSAC VTS undated / PMGSY DRRP pre-2022
- **Missing_Data_Treatment:** 0 nulls; Stage 12B v2 eliminated all 14 false-zero gaps (1 APSDMA, 7 VTS, 6 PMGSY) caused by v1 2-decimal rounding. Values == 0.0 correspond strictly to actual road intersections.
- **Applicable_Population_or_Group:** All 243,931 100 m cells (bearing PMGSY's rural DRRP bias in urban cores like GNT_EW).
- **Expected_Limitations:** Euclidean straight-line proximity ONLY — NOT network-routed distance, NOT travel time, NOT walkability, and does NOT measure road width (e.g., 9 m vs 12 m statutory APBR access road), surface pavement, or missing connectivity across canals/railways.
- **Need_or_Screening_Direction:** In cell-access screening, smaller distance indicates closer proximity to a mapped road centerline; must NEVER be interpreted as verified legal site frontage or travel time.
- **Validation_Procedure:** Confirm 0 negative values, 0 NaNs, and 0 false zeros (exhaustive intersects == (dist == 0.0) passed in Stage 12B v2 QA).
- **Correlations_and_Dependencies:** Moderate empirical correlation across the 3 sources (r = 0.4496 to 0.5443 across 241,585 cells) proves they are neither identical nor independent; PMGSY omits many urban municipal streets.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** APSDMA vs VTS vs PMGSY MUST NEVER be averaged or merged; keep separate from road width/travel time claims.

##### `IND-E02` — Multi-Source Road Proximity Envelope & Inter-Source Spread (ROAD_ENVELOPE_SPREAD)
- **Indicator_ID:** IND-E02
- **Domain:** E_Road_Accessibility
- **Indicator_Name:** Multi-Source Road Proximity Envelope & Inter-Source Spread (ROAD_ENVELOPE_SPREAD)
- **Research_Purpose:** Capture empirical best-case vs worst-case proximity bounds and spatial disagreement across the 3 incomplete road datasets without hiding disagreement inside a single merged distance.
- **Formula:** d_min(i) = min(d_apsdma, d_vts, d_pmgsy); d_max(i) = max(d_apsdma, d_vts, d_pmgsy); Spread Delta_road(i) = d_max(i) - d_min(i) (persisted as road_poly_source_spread_m).
- **Numerator:** Min, Max, and Max-Min Range (m) over the 3 unmerged road distance columns
- **Denominator:** N/A (linear metres)
- **Unit:** metre (m, float64)
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Separate urban (where PMGSY gaps drive large Delta_road) from rural agricultural/delta zones (where missing APSDMA/VTS feeder tracks drive Delta_road).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** cell_id; dist_poly_road_apsdma_m; dist_poly_road_vts_m; dist_poly_road_pmgsy_m; road_poly_source_spread_m
- **Source_Year:** APSDMA 2026 / VTS undated / PMGSY pre-2022
- **Missing_Data_Treatment:** 0 nulls; high Delta_road (> 700 m P90) explicitly flags source-omission uncertainty requiring field/satellite road verification (NEVER assume d_min proves access or d_max proves isolation).
- **Applicable_Population_or_Group:** All 243,931 100 m cells.
- **Expected_Limitations:** PMGSY DRRP intentionally focuses on rural core connectivity rather than municipal ward streets, elevating Delta_road inside urban ULBs; VTS includes cart-tracks/kutcha paths (TPKF) alongside highways.
- **Need_or_Screening_Direction:** Interval [d_min, d_max] expresses accessibility uncertainty; high road_poly_source_spread_m indicates high cross-source disagreement (uncertainty width).
- **Validation_Procedure:** Assert road_poly_source_spread_m == max(3) - min(3) across all 243,931 cells within float64 epsilon.
- **Correlations_and_Dependencies:** Deterministic function of IND-E01; never treat as an independent fourth road variable!
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Must accompany (never replace) the 3 individual source columns in IND-E01.

##### `IND-E03` — Sub-Grid Road Edge-vs-Centroid Proximity Interval (ROAD_SUBGRID_INTERVAL)
- **Indicator_ID:** IND-E03
- **Domain:** E_Road_Accessibility
- **Indicator_Name:** Sub-Grid Road Edge-vs-Centroid Proximity Interval (ROAD_SUBGRID_INTERVAL)
- **Research_Purpose:** Measure intra-hectare spatial ambiguity for each road source between nearest 100 m cell edge and cell centroid.
- **Formula:** For each s in {apsdma, vts, pmgsy}: Interval_s(i) = [dist_poly_road_s_m(i), dist_cent_road_s_m(i)]; Sub-grid straddle flag = (dist_poly_road_s_m == 0.0) AND (dist_cent_road_s_m > 0.0).
- **Numerator:** Edge-to-road vs centroid-to-road distance (m)
- **Denominator:** N/A
- **Unit:** metre (m) & boolean straddle indicator
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Evaluated per road source s in {apsdma, vts, pmgsy}.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** cell_id; dist_poly_road_apsdma_m; dist_cent_road_apsdma_m; dist_poly_road_vts_m; dist_cent_road_vts_m; dist_poly_road_pmgsy_m; dist_cent_road_pmgsy_m
- **Source_Year:** APSDMA 2026 / VTS undated / PMGSY pre-2022
- **Missing_Data_Treatment:** 0 nulls; full float64 precision in Stage 12B v2.
- **Applicable_Population_or_Group:** All 243,931 100 m cells.
- **Expected_Limitations:** Bounded geometrically by <= 70.71 m (half-diagonal of 100 m square); reflects 100 m grid discretization vs line centerline, not road carriageway width.
- **Need_or_Screening_Direction:** Spatial-resolution sensitivity interval only.
- **Validation_Procedure:** Assert dist_poly_road_s_m <= dist_cent_road_s_m across all 243,931 cells for all 3 sources.
- **Correlations_and_Dependencies:** Bounded geometric pair on IND-E01.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Do not treat edge intersection (dist_poly == 0) as verified legal road frontage.

##### `IND-E04` — Source-Specific Unit & Mandal Road Density: Full vs. Net Terrestrial (ROAD_DENS_3SRC_DENOM)
- **Indicator_ID:** IND-E04
- **Domain:** E_Road_Accessibility
- **Indicator_Name:** Source-Specific Unit & Mandal Road Density: Full vs. Net Terrestrial (ROAD_DENS_3SRC_DENOM)
- **Research_Purpose:** Compare unit/mandal road density across all 3 unmerged networks while isolating riparian/forest denominator distortion (e.g. Tadepalle +44.4% shift).
- **Formula:** For each s in {apsdma, vts, pmgsy}: Full = road_s_km / poly_area_km2; Net_WB = road_s_km / terr_excl_wb_km2; Net_WBRF = road_s_km / terr_excl_wb_rf_km2; Denominator Shift Ratio = Net_WBRF / Full.
- **Numerator:** road_apsdma_km; road_vts_km; road_pmgsy_km (clipped road line lengths inside unit/mandal)
- **Denominator:** poly_area_km2; terr_excl_wb_km2; terr_excl_wb_rf_km2
- **Unit:** km per km2 (km/km2) and dimensionless shift ratio
- **Spatial_Resolution:** Analysis Unit (17) & LGD Mandal (18)
- **Stratification_or_Disaggregation:** 3 separate networks x 3 denominators = 9 persisted density columns (+ ratio diagnostic).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18]
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; poly_area_km2; terr_excl_wb_km2; terr_excl_wb_rf_km2; road_apsdma_km; road_apsdma_dens_km_km2; road_apsdma_dens_terr_wb_km_km2; road_apsdma_dens_terr_wbrf_km_km2; road_vts_km; road_vts_dens_km_km2; road_vts_dens_terr_wb_km_km2; road_vts_dens_terr_wbrf_km_km2; road_pmgsy_km; road_pmgsy_dens_km_km2; road_pmgsy_dens_terr_wb_km_km2; road_pmgsy_dens_terr_wbrf_km_km2
- **Source_Year:** APSDMA 2026 / VTS undated / PMGSY pre-2022
- **Missing_Data_Treatment:** 0 nulls; VTS includes 5 minor self-overlapping pairs totaling 205.603 m (0.0027% of VTS length; negligible but documented).
- **Applicable_Population_or_Group:** 17 analytical units and 18 LGD mandals.
- **Expected_Limitations:** Centerline length density ignores lane width, divided carriageways (multi-lane corridors double-count length), surface quality, and public-transit access; zero travel time.
- **Need_or_Screening_Direction:** Lower terrestrial road density indicates sparser mapped road network (provisional infrastructure context).
- **Validation_Procedure:** Verify road_s_dens_km_km2 <= road_s_dens_terr_wb_km_km2 <= road_s_dens_terr_wbrf_km_km2 across all 17 units and 18 mandals.
- **Correlations_and_Dependencies:** Shares terrestrial denominators with IND-A12 and IND-B01; cross-network length densities reflect source completeness differences.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** Keep all 3 networks and all 3 denominators distinct; never average across APSDMA/VTS/PMGSY.

##### `IND-E05` — Unit-Level Multi-Source Road Proximity Quantile Summary (ROAD_UNIT_QUANTILES)
- **Indicator_ID:** IND-E05
- **Domain:** E_Road_Accessibility
- **Indicator_Name:** Unit-Level Multi-Source Road Proximity Quantile Summary (ROAD_UNIT_QUANTILES)
- **Research_Purpose:** Aggregate cell-level nearest-road proximity distributions (P10, Median P50, P90) to each analysis unit/mandal for sensitivity comparison against line-density averages (IND-E04).
- **Formula:** For each unit u and source s in {apsdma, vts, pmgsy, spread}: Quantiles Q_q({dist_poly_road_s_m(i) | unit(i)==u}), q in {0.10, 0.50, 0.90}; optionally evaluate over interior-centroid subset (centroid_in_district == True).
- **Numerator:** Cell distance distribution per unit/mandal
- **Denominator:** Grid cell count in unit/mandal (feat_grid_100m_polygons)
- **Unit:** metre (m)
- **Spatial_Resolution:** Analysis Unit (17) & LGD Mandal (18) summarized from 100 m Grid
- **Stratification_or_Disaggregation:** Source-specific quantiles + spread quantiles; test sensitivity with vs without BOUNDARY_CENTROID_OUT cells.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; centroid_in_district; dist_poly_road_apsdma_m; dist_poly_road_vts_m; dist_poly_road_pmgsy_m; road_poly_source_spread_m
- **Source_Year:** APSDMA 2026 / VTS undated / PMGSY pre-2022
- **Missing_Data_Treatment:** Requires computation in Stage 13 execution; zero missing cells.
- **Applicable_Population_or_Group:** 17 analytical units and 18 mandals.
- **Expected_Limitations:** Unit quantiles summarize spatial cells uniformly (including uninhabited floodplain/farm cells), NOT population-weighted travel distance or network travel time.
- **Need_or_Screening_Direction:** Higher P50/P90 distance indicates larger tail of spatially remote cells in that unit.
- **Validation_Procedure:** Verify P10 <= P50 <= P90 for every (unit, source); check boundary-cell sensitivity (< 2 m expected).
- **Correlations_and_Dependencies:** Inversely related to IND-E04 road density but sensitive to spatial clustering vs uniform road spacing.
- **Evidence_Class:** PROVISIONAL
- **Keep_Separate_From:** IND-E04 (line length per km2 vs cell-level distance quantiles); never claim travel time.

##### `IND-F01` — Unactivated Physical Constraint Proximity & Edge-Straddle Flags (CON_PHYS_PROX)
- **Indicator_ID:** IND-F01
- **Domain:** F_Evidence_Completeness_and_Spatial_Context
- **Indicator_Name:** Unactivated Physical Constraint Proximity & Edge-Straddle Flags (CON_PHYS_PROX)
- **Research_Purpose:** Expose exact polygon-edge distance, centroid distance, intersection, and edge-straddle uncertainty across reserve forest, hydrology, and flood footprints while keeping all statutory setbacks/exclusions strictly INACTIVE.
- **Formula:** Direct reporting of raw Euclidean dist_poly_<L>_m, dist_cent_<L>_m, in_<L> (bool), and straddle_<L> (= (dist_poly==0) & (dist_cent>0)) across 7 layers plus dist_poly_hydro_any_m; legal_rule_status = 'INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS'.
- **Numerator:** Polygon-edge distance (m), boolean intersection, and straddle flag
- **Denominator:** N/A (Level 2); area_ha & pct on feat_analysis_units_17 / feat_lgd_mandals_18
- **Unit:** metre (m, float64), boolean, and % unit area
- **Spatial_Resolution:** 100 m Polygon Grid (243,931), Analysis Unit (17), & LGD Mandal (18)
- **Stratification_or_Disaggregation:** Keep each hazard/environmental layer separate: reserve_forest (statutory FCA prior-approval hold), hydro_waterbody / hydro_canal / hydro_stream (uncertified FTL/WALTA caution), krishna_flood (undated footprint), flood_zone_mandal (coarse 12/18 binary mandal zone).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_grid_100m_polygons, feat_analysis_units_17, feat_lgd_mandals_18]
- **Exact_Source_Fields:** cell_id; dist_poly_reserve_forest_m; dist_cent_reserve_forest_m; in_reserve_forest; straddle_reserve_forest; dist_poly_krishna_flood_m; dist_cent_krishna_flood_m; in_krishna_flood; straddle_krishna_flood; dist_poly_hydro_waterbody_m; dist_cent_hydro_waterbody_m; in_hydro_waterbody; straddle_hydro_waterbody; dist_poly_hydro_canal_m; dist_cent_hydro_canal_m; in_hydro_canal; straddle_hydro_canal; dist_poly_hydro_stream_m; dist_cent_hydro_stream_m; in_hydro_stream; straddle_hydro_stream; dist_poly_flood_zone_mandal_m; dist_cent_flood_zone_mandal_m; in_flood_zone_mandal; straddle_flood_zone_mandal; dist_poly_hydro_any_m; dist_cent_hydro_any_m; legal_rule_status; con_rf_pct; con_kflood_pct; con_fz_mandal_pct; con_waterbody_pct
- **Source_Year:** APSDMA 2026 / APSAC undated hydrology
- **Missing_Data_Treatment:** LEGAL RULES INACTIVE: No statutory buffer (0 m invented setbacks). Absence of feature in in_krishna_flood or in_flood_zone_mandal does NOT indicate flood-free safety (2024 flood HTTP 499 unavailable; ESZ HTTP 499 unavailable).
- **Applicable_Population_or_Group:** All 243,931 cells; all 17 units / 18 mandals.
- **Expected_Limitations:** All APSAC waterbodies lack Irrigation/Revenue FTL certification; tanks_with_data covers only 9/18 mandals; APSDMA reserve_forest lacks gazette notification verification; krishna_flood lacks return-period/depth; 6 APBR amendments [401,180,175,145,7,20] missing.
- **Need_or_Screening_Direction:** Non-compensatory physical hazard/constraint proximity & resolution-straddle disclosure (legal exclusions inactive pending Stage 12A legal completion + FTL/ESZ/Flood2024 acquisition).
- **Validation_Procedure:** Verify legal_rule_status == 'INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS' on 100% of 243,931 cells; verify exhaustive intersects == (dist_poly == 0.0).
- **Correlations_and_Dependencies:** Fluvial correlation across hydro_waterbody, krishna_flood, flood_zone_mandal, and wc21_water_pct; RF correlates with wc21_tree_pct and slope.
- **Evidence_Class:** PROVISIONAL (geometry verified; legal thresholds UNRESOLVED; Flood2024 & ESZ UNAVAILABLE)
- **Keep_Separate_From:** Legal setback compliance (UNRESOLVED/INACTIVE); never equate physical intersection distance to statutory setback clearance.

##### `IND-F02` — Grid Boundary Inclusion & Internal Mandal-Border Artifact Metadata (GRID_BOUNDARY_META)
- **Indicator_ID:** IND-F02
- **Domain:** F_Evidence_Completeness_and_Spatial_Context
- **Indicator_Name:** Grid Boundary Inclusion & Internal Mandal-Border Artifact Metadata (GRID_BOUNDARY_META)
- **Research_Purpose:** Control district-perimeter inclusion ambiguity (239,287 complete vs 2,298 boundary-in vs 2,346 boundary-out cells) and prevent the 17.31 ha mandal-area summation fallacy.
- **Formula:** Categorical flags: boundary_class, centroid_in_district, is_complete_cell, is_boundary_cell, dist_overlap_area_m2, dist_overlap_pct, mandal_assign_method, is_internal_mandal_border_cell.
- **Numerator:** Cell-district overlap area (m2) / boolean flags
- **Denominator:** cell_area_m2 (10,000.0 m2 nominal)
- **Unit:** m2, percent (%), boolean, category
- **Spatial_Resolution:** 100 m Polygon Grid (243,931 cells)
- **Stratification_or_Disaggregation:** Permits sensitivity runs: Core Interior Only (239,287), Stage-10 Centroid-In (241,585), vs Full District-Touching (243,931).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]
- **Exact_Source_Fields:** cell_id; cell_area_m2; in_stage10_centroid_grid; centroid_in_district; is_complete_cell; is_boundary_cell; boundary_class; dist_overlap_area_m2; dist_overlap_pct; mandal_lgd; mandal_assign_method; is_internal_mandal_border_cell
- **Source_Year:** Stage 12B v2 (EPSG:32644)
- **Missing_Data_Treatment:** 0 nulls; 100% deterministic.
- **Applicable_Population_or_Group:** All 243,931 cells (5,610 internal mandal border cells flagged).
- **Expected_Limitations:** Summing dist_overlap_area_m2 grouped by mandal_lgd diverges up to 17.31 ha per mandal from true mandal polygon areas because 5,610 internal border cells are assigned 100% to one mandal.
- **Need_or_Screening_Direction:** Geometric QA & sensitivity-testing control metadata only (no suitability direction).
- **Validation_Procedure:** Confirm sum(dist_overlap_area_m2) == 2,416.0565 km2 district-wide; enforce prohibition on groupby(mandal_lgd).sum(dist_overlap_area_m2).
- **Correlations_and_Dependencies:** Governs boundary sensitivity of IND-D01/D02, IND-C01..C03, and IND-E05.
- **Evidence_Class:** VERIFIED
- **Keep_Separate_From:** Do not treat dist_overlap_area_m2 as mandal overlap area on internal border cells.

##### `IND-F03` — Optional Unverified ULB Government-Land Spatial Proximity Context (OPT_ULB_FOOTPRINT - Guntur & Pedakakani Only)
- **Indicator_ID:** IND-F03
- **Domain:** F_Evidence_Completeness_and_Spatial_Context
- **Indicator_Name:** Optional Unverified ULB Government-Land Spatial Proximity Context (OPT_ULB_FOOTPRINT - Guntur & Pedakakani Only)
- **Research_Purpose:** Record spatial proximity to unverified ULB polygons ONLY as an isolated auxiliary informational note in 2/18 mandals, preserving the prohibition against vacancy or availability claims.
- **Formula:** dist_poly_ulb_govt_footprint_unverified_m, dist_cent_ulb_govt_footprint_unverified_m, in_ulb_govt_footprint_unverified, straddle_ulb_govt_footprint_unverified.
- **Numerator:** Euclidean distance / boolean overlap to opt_ulb_govt_lands_unverified
- **Denominator:** N/A
- **Unit:** metre (m, float64) & boolean
- **Spatial_Resolution:** 100 m Polygon Grid (ONLY valid as spatial context inside Guntur E/W & Pedakakani; UNAVAILABLE across 16/18 other mandals!)
- **Stratification_or_Disaggregation:** Must NEVER be applied across all 18 mandals as a screening comparator (16/18 mandals = UNAVAILABLE); in Guntur & Pedakakani, 89%+ of records carry shikam/vanka/donka/railway/burial/hillock headings.
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layer: feat_grid_100m_polygons]; 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg [layer: opt_ulb_govt_lands_unverified]
- **Exact_Source_Fields:** cell_id; mandal_lgd; dist_poly_ulb_govt_footprint_unverified_m; dist_cent_ulb_govt_footprint_unverified_m; in_ulb_govt_footprint_unverified; straddle_ulb_govt_footprint_unverified; legend; tenure_uncertainty_status
- **Source_Year:** APSAC ULB footprint (undated; Guntur & Pedakakani only)
- **Missing_Data_Treatment:** 16/18 mandals have ZERO coverage -> state = UNAVAILABLE (never interpret as 0 government land in rural mandals). Stage 12B v2 removed the artificial 0.01 m clamp.
- **Applicable_Population_or_Group:** Restricted solely to Guntur East/West and Pedakakani ULB footprints (2 of 18 mandals); NOT APPLICABLE / UNAVAILABLE as district screening criterion.
- **Expected_Limitations:** Zero district-wide completeness; majority of polygons are non-assignable poramboke/water/railway/endowment/waqf/burial; Collectorate/CCLA Webland/Adangal verification required.
- **Need_or_Screening_Direction:** Informational isolation layer ONLY (strictly excluded from any screening favorability/availability metric).
- **Validation_Procedure:** Confirm 16 rural/other mandals are never penalized or rewarded via this layer; confirm all records carry tenure_uncertainty_status.
- **Correlations_and_Dependencies:** Heavily overlaps waterways/tanks (Shikam/Vanka) and railways inside Guntur & Pedakakani.
- **Evidence_Class:** UNAVAILABLE (16/18 mandals) / PROVISIONAL_UNVERIFIED_TENURE (2/18 mandals)
- **Keep_Separate_From:** District-wide physical/need screening; NEVER call a cell intersecting opt_ulb_govt_lands_unverified 'vacant' or 'available'.

##### `IND-F04` — Multi-Domain Epistemic Evidence Completeness Vector (EV_COMP_VECTOR)
- **Indicator_ID:** IND-F04
- **Domain:** F_Evidence_Completeness_and_Spatial_Context
- **Indicator_Name:** Multi-Domain Epistemic Evidence Completeness Vector (EV_COMP_VECTOR)
- **Research_Purpose:** Track verified, provisional, unresolved, unavailable, and not-applicable evidence independently per domain for every analysis unit, mandal, and 100 m cell without collapsing uncertainty into a blended suitability number.
- **Formula:** Vector E(x) = (E_school, E_pop, E_terrain, E_landcover, E_road, E_hazard_phys, E_legal_stat, E_tenure) where each slot in {VERIFIED, PROVISIONAL, UNRESOLVED, UNAVAILABLE, NOT_APPLICABLE}; Summary profile = 5-tuple counts (n_VER, n_PROV, n_UNRES, n_UNAVAIL, n_NA) across applicable slots.
- **Numerator:** Count of active indicator/domain slots in each epistemic category
- **Denominator:** Total evaluated domain slots (8 at cell/unit level, or applicable sub-slots)
- **Unit:** categorical vector + 5 integer counts (no scalar composite score)
- **Spatial_Resolution:** School (1,818), Analysis Unit (17), LGD Mandal (18), & 100 m Polygon Grid (243,931)
- **Stratification_or_Disaggregation:** Separately track: (1) Non-spatial school completeness (e.g. Tadepalle BPL flag), (2) Unit demographic completeness (WorldPop Provisional vs Census Unresolved), (3) Boundary cell WorldCover clipping status, (4) Blocked service & legal-gap blind spots.
- **Input_Dataset:** 09_Stage13_Design\v1\Stage13_Evidence_Completeness_Framework.md; 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_lgd_mandals_18, feat_grid_100m_polygons]; 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Exact_Source_Fields:** analysis_unit_id; mandal_lgd; cell_id; is_boundary_cell; boundary_class; bpl_missing_row_count; udise_bpl_completeness_note; road_poly_source_spread_m; straddle_reserve_forest; straddle_krishna_flood; straddle_hydro_waterbody; legal_rule_status; census_mandal_anomaly_flag
- **Source_Year:** Stage 12B v2 / Stage 13 Design (2026)
- **Missing_Data_Treatment:** Non-compensatory rule: if any critical slot is UNAVAILABLE or UNRESOLVED (e.g. Legal Setbacks, Flood 2024, ESZ, Land Tenure), NO unit or cell may be promoted to 'verified available' or 'confirmed flood-free'. Missingness never combines algebraically with school-need indices.
- **Applicable_Population_or_Group:** All spatial units (17 units, 18 mandals, 243,931 cells) and 1,818 schools.
- **Expected_Limitations:** Requires Stage 13/14 software implementation; reflects current local archive boundaries until Stage 12A legal PDFs and HTTP 499 endpoints are resolved.
- **Need_or_Screening_Direction:** Epistemic governance / transparency profile only (NON-COMPENSATORY; zero school-need or suitability direction).
- **Validation_Procedure:** Verify n_VER + n_PROV + n_UNRES + n_UNAVAIL + n_NA == N_slots for 100% of entities; verify zero algebraic fusion with Domain A/B metrics.
- **Correlations_and_Dependencies:** Audits data quality across all indicators IND-A01..F03.
- **Evidence_Class:** VERIFIED (epistemic metadata audit architecture)
- **Keep_Separate_From:** STRICT PROHIBITION: Must NEVER be multiplied or added into a numeric school-need or suitability score.

##### `IND-F05` — Blocked Service, Legal-Gap & Sub-Grid Ambiguity Blind-Spot Flags (EV_BLIND_SPOT_FLAGS)
- **Indicator_ID:** IND-F05
- **Domain:** F_Evidence_Completeness_and_Spatial_Context
- **Indicator_Name:** Blocked Service, Legal-Gap & Sub-Grid Ambiguity Blind-Spot Flags (EV_BLIND_SPOT_FLAGS)
- **Research_Purpose:** Attach explicit machine-readable blind-spot flags to every unit and cell so consumers cannot overlook missing Flood-2024, missing ESZ, missing APBR amendments, Census discrepancy, or edge straddling.
- **Formula:** Structured boolean/enum tuple: [FLOOD2024_HTTP499_UNAVAILABLE=True, ESZ_HTTP499_UNAVAILABLE=True, CENSUS_79959_UNRESOLVED=True, LEGAL_6AMEND_INCOMPLETE=True, TENURE_UNVERIFIED_DISTRICTWIDE=True, CELL_EDGE_BOUNDARY=(is_boundary_cell), CELL_DSM_SURFACE_BIAS=(wc21_built_pct + wc21_tree_pct), CELL_ROAD_SPREAD_HIGH=(road_poly_source_spread_m quantile), UNIT_BPL_SPARSE_MISSING=(bpl_missing_row_count > 0)].
- **Numerator:** Entity-level & district-wide blind-spot states
- **Denominator:** N/A
- **Unit:** boolean / enum flags
- **Spatial_Resolution:** District-wide, Analysis Unit (17), LGD Mandal (18), & 100 m Grid (243,931)
- **Stratification_or_Disaggregation:** Distinguish district-wide systemic gaps (Flood2024, ESZ, 6 G.O. amendments, CCLA tenure) from unit-specific gaps (Tadepalle BPL, GNT_EW urban split) and cell-specific ambiguities (boundary sliver, edge straddle, high road spread).
- **Input_Dataset:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg [layers: feat_analysis_units_17, feat_grid_100m_polygons]; 08_Stage12_Revised_Preparation\v1\05_Reports\Stage12A_Revision\Stage12A_Revision_Open_Issues.md
- **Exact_Source_Fields:** analysis_unit_id; cell_id; bpl_missing_row_count; is_combined_analysis_unit; is_boundary_cell; straddle_reserve_forest; straddle_krishna_flood; straddle_hydro_waterbody; straddle_hydro_canal; straddle_hydro_stream; straddle_flood_zone_mandal; road_poly_source_spread_m; legal_rule_status; wc21_built_pct; wc21_tree_pct
- **Source_Year:** Stage 12A-Revision / Stage 12B v2 / Stage 13 Design (2026)
- **Missing_Data_Treatment:** Permanent conservative guard: whenever FLOOD2024_HTTP499_UNAVAILABLE == True or ESZ_HTTP499_UNAVAILABLE == True, downstream screening MUST emit 'Verification Required (Missing Hazard/ESZ Layer)' regardless of low constraint intersection.
- **Applicable_Population_or_Group:** 100% of units, mandals, and 100 m cells.
- **Expected_Limitations:** Flags structural blind spots transparently; resolution requires external agency data (APSDMA/APSAC token services, DTCP/TUDA archive PDFs, DCHB PCA, CCLA Webland).
- **Need_or_Screening_Direction:** Anti-false-certainty epistemic guard only (no positive suitability contribution).
- **Validation_Procedure:** Assert systemic gaps evaluate True across 100% of units/cells while entity-level flags match Stage 12B v2 persisted fields.
- **Correlations_and_Dependencies:** Feeds directly into IND-F04 completeness counts and sensitivity toggles.
- **Evidence_Class:** VERIFIED (blind-spot audit status) targeting UNAVAILABLE/UNRESOLVED sources
- **Keep_Separate_From:** Physical constraint intersections (IND-F01); never interpret False in in_krishna_flood as False risk while FLOOD2024_HTTP499_UNAVAILABLE is True.

### Sheet: `Dependence_and_Separation_Rules` (`10` rows incl. header)

| Rule_ID | Related_Indicators_or_Sources | Nature_of_Dependency_or_Conflict | Mandatory_Separation_or_Handling_Rule |
| --- | --- | --- | --- |
| SEP-01 | IND-A01 (SCR_mgmt), IND-A03 (PTR_mgmt), IND-A11, IND-A12, IND-B03 | Shared numerator enr_total and inverse compositional relation between public vs private share. | Never treat SCR, PTR, and enrolment density as independent evidence sources; report management-specific bounds separately. |
| SEP-02 | IND-A01 (Public {1,2,3} vs Aided {4} vs Private {5}) vs Stage 12B v2 udise_pub_* ({1,2,3,4,90,92,98}) | Stage 12B v2 pooled Government + Aided + Unrecognized Madarsa into udise_pub_*, whereas Private Unaided holds 73.67% of total enrolment. | Stage 13 execution MUST compute clean {1,2,3} Govt/Local Body indicators separately alongside {4} Aided and {5} Private Unaided. |
| SEP-03 | UDISE+ 2024-25 (1,818 schools) vs A_apsdma_schools_lgd506 (1,790 points, IND-A13) | Different record counts, years, and lack of verified pseudocode-to-school_cod matching. | Never transfer UDISE+ SCR/PTR/facilities onto APSDMA geometries or distribute mandal stats to 100 m grid cells. |
| SEP-04 | APSDMA roads vs APSAC VTS vs PMGSY DRRP (IND-E01..E05) | Moderate cell correlation (r = 0.4496 to 0.5443) + PMGSY urban omission + VTS 5 self-overlapping pairs. | Keep all 3 networks strictly separate; report [d_min, d_max] and road_poly_source_spread_m alongside individual columns. |
| SEP-05 | WorldPop 2020 vs WorldPop 2025 R2025A (IND-B01..B03) vs Census 2011 (IND-B04) | WorldPop 2020 (unconstrained) vs 2025 (constrained R2025A) differ algorithmically; Census 2011 has unresolved 79,959 conflict & 109,216/11 HH artifact. | Keep WorldPop strictly at 17-unit / 18-mandal interval level; NEVER downscale to 100 m; QUARANTINE unresolved Census 2011 totals. |
| SEP-06 | Copernicus DSM Elevation/Slope (IND-C01..C04) vs ESA WorldCover built/tree (IND-C05, IND-D01) | Copernicus GLO-30 includes canopy & rooftop heights, creating false steep slopes in urban/orchard cells. | Preserve DSM-not-DTM disclosure; separate ALL_TOUCHED=FALSE (Level 1) from ALL_TOUCHED=TRUE (Level 2). |
| SEP-07 | Hydrology / Flood layers (con_hydro_*, con_krishna_flood_areas, con_flood_zones_mandal) vs wc21_water_pct (IND-D04, IND-F01) | Shared fluvial physical structure along Krishna River & canals; none carry Irrigation FTL certification or Sept-2024 flood depth. | Do not combine via DST or independence assumptions; retain legal rules INACTIVE. |
| SEP-08 | IND-F02 (100 m Grid internal mandal border cells, n=5,610) vs feat_lgd_mandals_18 areas | Assigning border cells 100% to one mandal_lgd shifts summed dist_overlap_area_m2 up to 17.31 ha per mandal. | Never compute mandal land areas or mandal WorldCover totals by summing 100 m cell rows; use clipped Level-1 tables. |
| SEP-09 | IND-F04 / IND-F05 (Evidence Completeness) vs Domains A-E (School-Need / Physical Indicators) | Epistemic reliability / missingness belongs to governance uncertainty, not demand or physical slope. | NEVER combine Evidence Completeness counts algebraically with School-Need values into one blended numerical index. |

### Sheet: `Uncertainty_Sensitivity_Plan` (`8` rows incl. header)

| Test_ID | Target_Domain_or_Indicator | Uncertainty_Source | Interval_or_Sensitivity_Design_NO_INVENTED_WEIGHTS |
| --- | --- | --- | --- |
| SENS-01 | IND-A01 & IND-A03 (SCR / PTR) | Management pooling & GNT_EW urban split | Compare [Govt/LocalBody {1,2,3}, Govt-Aided {4}, Private {5}, Pooled Total] across all 17 units and rural/urban strata; check rank stability (Spearman rho) across units. |
| SENS-02 | IND-A08, A09, A10 (Sanitation, Handrails, WASH) | Denominator scope & sparse reporting | Compare sex-applicable denominators (1,790 / 1,806) vs unadjusted (1,818) to prove single-sex misclassification eliminated; compare Tadepalle BPL excluding vs flagging 1 missing row. |
| SENS-03 | IND-B01..B03 (WorldPop 1 km Demand Proxies) | Model release (unconstrained 2020 vs constrained 2025 R2025A) & border clipping | Report multi-vintage interval [WP2020, WP2025] and both full-area & terrestrial (terr_excl_wb_km2) densities; evaluate rank-order changes across the 17 units. |
| SENS-04 | IND-C01..C05 (Copernicus GLO-30 DSM) | Canopy/building surface bias & pixel inclusion mask | Compare ALL_TOUCHED=FALSE vs ALL_TOUCHED=TRUE district/boundary stats; partition cells by wc21_built_pct and wc21_tree_pct to quantify how much high-slope area sits inside built/tree cover vs open hillocks. |
| SENS-05 | IND-D01 vs IND-D02 (Boundary Cell Land Cover) | External-district pixels inside 4,644 border cells | Compare full-box wc21_*_pct vs district-clipped wc21_*_clipped_pct across the 2,298 BOUNDARY_CENTROID_IN and 2,346 BOUNDARY_CENTROID_OUT cells; compare COMPLETE_INTERIOR (239,287) vs FULL (243,931). |
| SENS-06 | IND-E01..E05 (Road Proximity & Density) | 3 incomplete networks + area denominators + edge straddling | Track [d_min, d_max] & Delta_road across all 243,931 cells; compare [dist_poly, dist_cent] edge straddling; compare full-area vs terr_excl_wb vs terr_excl_wb_rf road densities across 17 units. |
| SENS-07 | IND-F01 (Inactive Hazard & Constraint Layers) | Coarse mandal flood zone vs krishna_flood + sub-grid straddle | Evaluate transition matrix & Jaccard overlap under toggles: (a) centroid vs polygon intersection, (b) excluding vs including coarse con_flood_zones_mandal, while keeping Flood-2024/ESZ blind spots visible. |

---

## PART 5 — `Stage13_Data_Lineage_Register.xlsx` (Both Sheets Complete)

### Sheet: `Local_Data_Lineage` (`13` entries)

#### `SRC-L01` — UDISE+ 2024-25 Guntur School Master (Verified)
- **Source_ID:** SRC-L01
- **Dataset_Name:** UDISE+ 2024-25 Guntur School Master (Verified)
- **Exact_File_Path:** 02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv
- **Layer_or_Table_Name:** CSV Table (pseudocode PK)
- **Geometry_or_Format:** CSV (tabular, linked via analysis_unit_id / mandal_lgd; zero school XY coords)
- **Source_Stage:** Stage 7 (v2_verified from Stage 1-2 raw UDISE+)
- **Source_Organization:** MoE UDISE+ 2024-25 DCF / Stage 7 QA pipeline
- **Source_Year_or_Vintage:** 2024-25
- **Spatial_Resolution_or_Scale:** School record (1,818 rows) aggregated to 17 Analysis Units
- **CRS_and_Vertical_Datum:** N/A (tabular; crosswalked to LGD / EPSG:32644 units)
- **Row_or_Pixel_Count:** 1,818 rows x 216 cols
- **Referenced_Source_Fields:** pseudocode, analysis_unit_id, analysis_unit_name, mandal_lgd, rural_urban, managment, school_category, school_type, highclass, enr_total, enr_boys, enr_girls, enr_preprimary, enr_primary_1_5, enr_upper_primary_6_8, enr_secondary_9_10, enr_higher_sec_11_12, enr_gen, enr_sc, enr_st, enr_obc, enr_bpl, enr_bpl_row_present, enr_minority_total, enr_minority_row_present, enr_cwsn_entries_total, enr_cwsn_row_present, total_tch, regular, contract, part_time, ind_classrooms_condition_sum, classrooms_in_good_condition, classrooms_needs_minor_repair, classrooms_needs_major_repair, building_status, fac_flag_building_status_5, boundary_wall, tap_fun_yn, hand_pump_fun_yn, well_prot_fun_yn, othsrc_fun_yn, pack_water_fun_yn, handwash_near_toilet, handwash_facility_for_meal, availability_ramps, ind_handrails_clean, playground_available, ind_playground_alt_clean, comp_ict_lab_yn, fac_flag_comp_lab_contradiction, ind_phy_lab_applicable, ind_digiboard_outlier_flag, ind_boys_toilet_applicable, ind_girls_toilet_applicable, total_boys_func_toilet, total_girls_func_toilet, func_boys_cwsn_friendly, func_girls_cwsn_friendly
- **Transformation_Required_for_Stage13:** Aggregate to 17 Analysis Units disaggregated strictly by managment ({1,2,3}, {4}, {5}, {90,92}, {98}) and rural_urban ({1}, {2}); compute applicability-filtered toilet, handrail, HS-lab, and functional drinking-water rates.
- **Known_Limitations:** No verified school lat/long; Guntur East vs Guntur West urban split unresolved (combined into GNT_EW); total_class_rooms suppressed (0 for all); 1 missing BPL row in Tadepalle; 26 comp_lab contradictions; 133 digiboard outliers; 4 constant facility columns (electricity, library, internet, approachable_road = 1).
- **Evidence_Status:** VERIFIED

#### `SRC-L02` — Stage 12B v2 Prepared GeoPackage - Analysis Units (17)
- **Source_ID:** SRC-L02
- **Dataset_Name:** Stage 12B v2 Prepared GeoPackage - Analysis Units (17)
- **Exact_File_Path:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg
- **Layer_or_Table_Name:** feat_analysis_units_17
- **Geometry_or_Format:** GPKG MultiPolygon
- **Source_Stage:** Stage 12B v2 (built on Stage 7, 9B v2, 10)
- **Source_Organization:** Stage 12B v2 Pipeline / LGD & UDISE+ 2024-25
- **Source_Year_or_Vintage:** 2024-25 / Stage 12B v2 (2026)
- **Spatial_Resolution_or_Scale:** 17 Analytical Units (Guntur E+W combined)
- **CRS_and_Vertical_Datum:** EPSG:32644 (2D UTM 44N) / DSM values carry EGM2008 metadata caveat
- **Row_or_Pixel_Count:** 17 features x 118 cols
- **Referenced_Source_Fields:** analysis_unit_id, analysis_unit_name, is_combined_analysis_unit, poly_area_km2, terr_excl_wb_km2, terr_excl_wb_rf_km2, total_schools, rural_schools, urban_schools, enr_total, bpl_missing_row_count, udise_bpl_completeness_note, total_teachers, total_calc_classrooms, udise_scr_calc, udise_ptr_calc, udise_enr_density_km2, udise_pub_schools, udise_pub_enr, udise_pub_scr, udise_pub_ptr, udise_priv_schools, udise_priv_enr, udise_priv_scr, udise_priv_ptr, udise_boys_toilet_app_schools, udise_girls_toilet_app_schools, udise_ramp_yes_schools, udise_tap_func_schools, wp2020_1km_pop_sum, wp2020_1km_cells_n, wp2025_1km_pop_sum, wp2025_1km_cells_n, wp2025_1km_dens_km2, apsdma_unlinked_schools_n, road_apsdma_km, road_apsdma_dens_km_km2, road_apsdma_dens_terr_wb_km_km2, road_apsdma_dens_terr_wbrf_km_km2, road_vts_km, road_vts_dens_km_km2, road_vts_dens_terr_wb_km_km2, road_vts_dens_terr_wbrf_km_km2, road_pmgsy_km, road_pmgsy_dens_km_km2, road_pmgsy_dens_terr_wb_km_km2, road_pmgsy_dens_terr_wbrf_km_km2, wc21_total_ha, wc21_tree_ha, wc21_tree_pct, wc21_shrub_ha, wc21_shrub_pct, wc21_grass_ha, wc21_grass_pct, wc21_crop_ha, wc21_crop_pct, wc21_built_ha, wc21_built_pct, wc21_bare_ha, wc21_bare_pct, wc21_water_ha, wc21_water_pct, wc21_wetland_ha, wc21_wetland_pct, sisdp10k_built_pct, con_rf_pct, con_kflood_pct, con_fz_mandal_pct, con_waterbody_pct, dsm_elev_mean_m, dsm_elev_min_m, dsm_elev_max_m, dsm_elev_std_m, dsm_slope_mean_deg, dsm_slope_max_deg
- **Transformation_Required_for_Stage13:** Join newly computed {1,2,3}, {4}, {5}, {90,92}, {98} disaggregated UDISE+ stats, Level-2 road quantiles, WorldPop interval/terrestrial densities, and Level-1 Completeness Vector onto feat_analysis_units_17.
- **Known_Limitations:** udise_pub_* pools codes {1,2,3,4,90,92,98}; official cadastral area discrepancy (2,443-2,447 km2 vs 2,416.06 km2 GIS) unresolved; DSM uses ALL_TOUCHED=FALSE.
- **Evidence_Status:** VERIFIED

#### `SRC-L03` — Stage 12B v2 Prepared GeoPackage - LGD Mandals (18)
- **Source_ID:** SRC-L03
- **Dataset_Name:** Stage 12B v2 Prepared GeoPackage - LGD Mandals (18)
- **Exact_File_Path:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg
- **Layer_or_Table_Name:** feat_lgd_mandals_18
- **Geometry_or_Format:** GPKG MultiPolygon
- **Source_Stage:** Stage 12B v2
- **Source_Organization:** Stage 12B v2 Pipeline / AP LGD
- **Source_Year_or_Vintage:** Stage 12B v2 (2026)
- **Spatial_Resolution_or_Scale:** 18 Official LGD Mandals
- **CRS_and_Vertical_Datum:** EPSG:32644 (2D UTM 44N)
- **Row_or_Pixel_Count:** 18 features x 79 cols
- **Referenced_Source_Fields:** mandal_lgd, mandal_name, analysis_unit_id, poly_area_km2, terr_excl_wb_km2, terr_excl_wb_rf_km2, road_apsdma_km, road_apsdma_dens_km_km2, road_apsdma_dens_terr_wb_km_km2, road_apsdma_dens_terr_wbrf_km_km2, road_vts_km, road_vts_dens_km_km2, road_vts_dens_terr_wb_km_km2, road_vts_dens_terr_wbrf_km_km2, road_pmgsy_km, road_pmgsy_dens_km_km2, road_pmgsy_dens_terr_wb_km_km2, road_pmgsy_dens_terr_wbrf_km_km2, wc21_total_ha, wc21_tree_pct, wc21_shrub_pct, wc21_grass_pct, wc21_crop_pct, wc21_built_pct, wc21_bare_pct, wc21_water_pct, wc21_wetland_pct, sisdp10k_built_pct, wp2020_1km_pop_sum, wp2020_1km_cells_n, wp2025_1km_pop_sum, wp2025_1km_cells_n, wp2025_1km_dens_km2, apsdma_unlinked_schools_n, census2011_mandal_pop_unresolved, census2011_mandal_hh_unresolved, census_mandal_anomaly_flag, dsm_elev_mean_m, dsm_elev_min_m, dsm_elev_max_m, dsm_elev_std_m, dsm_slope_mean_deg, dsm_slope_max_deg
- **Transformation_Required_for_Stage13:** Use strictly for physical land cover, DSM terrain, road density, APSDMA unlinked points, and WorldPop 18-mandal profiles; NEVER attach UDISE+ totals split artificially across Guntur East/West.
- **Known_Limitations:** UDISE+ urban split unresolved between Guntur East (6833) and Guntur West (5074); Census fields are UNRESOLVED.
- **Evidence_Status:** VERIFIED (physical/GIS) / UNRESOLVED (Census cols)

#### `SRC-L04` — Stage 12B v2 Prepared GeoPackage - 100 m Polygon Grid (243,931)
- **Source_ID:** SRC-L04
- **Dataset_Name:** Stage 12B v2 Prepared GeoPackage - 100 m Polygon Grid (243,931)
- **Exact_File_Path:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\02_Stage12B_GPKG\Guntur_Stage12B_Prepared_v2.gpkg
- **Layer_or_Table_Name:** feat_grid_100m_polygons
- **Geometry_or_Format:** GPKG Polygon (exact 100 m x 100 m lattice anchored at Stage 10 origin 406100 E, 1834400 N)
- **Source_Stage:** Stage 12B v2
- **Source_Organization:** Stage 12B v2 Pipeline
- **Source_Year_or_Vintage:** Stage 12B v2 (2026)
- **Spatial_Resolution_or_Scale:** 100 m x 100 m cell (1.0 ha)
- **CRS_and_Vertical_Datum:** EPSG:32644 (2D UTM 44N)
- **Row_or_Pixel_Count:** 243,931 cells x 78 cols
- **Referenced_Source_Fields:** cell_id, row_idx, col_idx, x_utm44n, y_utm44n, cell_area_m2, in_stage10_centroid_grid, centroid_in_district, is_complete_cell, is_boundary_cell, boundary_class, dist_overlap_area_m2, dist_overlap_pct, mandal_lgd, mandal_name, analysis_unit_id, analysis_unit_name, mandal_assign_method, is_internal_mandal_border_cell, wc21_tree_pct, wc21_shrub_pct, wc21_grass_pct, wc21_crop_pct, wc21_built_pct, wc21_bare_pct, wc21_water_pct, wc21_wetland_pct, wc21_dominant_code, dsm_elev_mean_m, dsm_elev_min_m, dsm_elev_max_m, dsm_elev_std_m, dsm_slope_mean_deg, dsm_slope_max_deg, dsm_slope_mean_pct, dsm_valid_px_count, dist_poly_reserve_forest_m, dist_cent_reserve_forest_m, in_reserve_forest, straddle_reserve_forest, dist_poly_krishna_flood_m, dist_cent_krishna_flood_m, in_krishna_flood, straddle_krishna_flood, dist_poly_hydro_waterbody_m, dist_cent_hydro_waterbody_m, in_hydro_waterbody, straddle_hydro_waterbody, dist_poly_hydro_canal_m, dist_cent_hydro_canal_m, in_hydro_canal, straddle_hydro_canal, dist_poly_hydro_stream_m, dist_cent_hydro_stream_m, in_hydro_stream, straddle_hydro_stream, dist_poly_flood_zone_mandal_m, dist_cent_flood_zone_mandal_m, in_flood_zone_mandal, straddle_flood_zone_mandal, dist_poly_ulb_govt_footprint_unverified_m, dist_cent_ulb_govt_footprint_unverified_m, in_ulb_govt_footprint_unverified, straddle_ulb_govt_footprint_unverified, dist_poly_hydro_any_m, dist_cent_hydro_any_m, dist_poly_road_apsdma_m, dist_cent_road_apsdma_m, dist_poly_road_vts_m, dist_cent_road_vts_m, dist_poly_road_pmgsy_m, dist_cent_road_pmgsy_m, road_poly_source_spread_m, dist_poly_apsdma_unlinked_school_m, dist_cent_apsdma_unlinked_school_m, legal_rule_status
- **Transformation_Required_for_Stage13:** Add district-clipped WorldCover shares (wc21_*_clipped_pct) for the 4,644 boundary cells; add derived physical open-ground / water-wetland composite shares, min/max road bounds, DSM relief & artifact regime, and per-cell Completeness Vector & Blind-Spot flags.
- **Known_Limitations:** Summing dist_overlap_area_m2 by mandal_lgd diverges up to 17.31 ha (5,610 internal border cells); persisted wc21_*_pct covers full 100 m box on 4,644 boundary cells; legal_rule_status = INACTIVE; full float64 distances restored in v2.
- **Evidence_Status:** VERIFIED (geometry/terrain/LC) / PROVISIONAL (roads/unverified constraints)

#### `SRC-L05` — Stage 12B v1 Preserved Copernicus GLO-30 DSM Elevation Raster
- **Source_ID:** SRC-L05
- **Dataset_Name:** Stage 12B v1 Preserved Copernicus GLO-30 DSM Elevation Raster
- **Exact_File_Path:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation\01_Processed_Rasters\Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif
- **Layer_or_Table_Name:** Band 1 Elevation (m)
- **Geometry_or_Format:** Tiled DEFLATE GeoTIFF (Float32, NoData=-9999.0, 2436x2252, gt=[406070, 30, 0, 1834430, 0, -30])
- **Source_Stage:** Stage 12B v1 (preserved unchanged in v2)
- **Source_Organization:** ESA / Copernicus GLO-30 (N15_00_E080_00 & N16_00_E080_00)
- **Source_Year_or_Vintage:** TanDEM-X ~2011-2015 / COG_10
- **Spatial_Resolution_or_Scale:** 30 m x 30 m (bilinear reprojected from 1 arc-sec EPSG:4326 Point)
- **CRS_and_Vertical_Datum:** EPSG:32644 (2D); EGM2008 (EPSG:3855) stored as descriptive metadata only
- **Row_or_Pixel_Count:** 2,436 x 2,252 px (2,684,483 strict interior / 2,692,335 ALL_TOUCHED=TRUE)
- **Referenced_Source_Fields:** Band 1 float32 elevation; metadata SURFACE_TYPE, VERTICAL_DATUM, BOUNDARY_CLIP_RULE
- **Transformation_Required_for_Stage13:** NONE (read-only audit reference; already aggregated into v2 GPKG and stage12b_dsm_district_stats_v2.csv).
- **Known_Limitations:** DSM (includes rooftops & tree canopy), NOT bare-earth DTM; local Copernicus HEM/WBM auxiliary masks absent; 1-pixel (-30m, +30m) collar shifts origin to (406070, 1834430).
- **Evidence_Status:** VERIFIED (as DSM) / PROVISIONAL (as ground elevation proxy)

#### `SRC-L06` — Stage 12B v2 Re-Tagged Copernicus DSM Slope Rasters (Deg & Pct)
- **Source_ID:** SRC-L06
- **Dataset_Name:** Stage 12B v2 Re-Tagged Copernicus DSM Slope Rasters (Deg & Pct)
- **Exact_File_Path:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\01_Processed_Rasters\Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif; Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif
- **Layer_or_Table_Name:** Band 1 Horn 3x3 Surface Slope
- **Geometry_or_Format:** Tiled DEFLATE GeoTIFF (Float32, NoData=-9999.0, 2436x2252, gt=[406070, 30, 0, 1834430, 0, -30])
- **Source_Stage:** Stage 12B v2 (AUD-B2 metadata fix; pixel arrays bitwise identical to v1)
- **Source_Organization:** Derived from Copernicus GLO-30 DSM (Stage 12B v2)
- **Source_Year_or_Vintage:** Stage 12B v2 (2026) from GLO-30
- **Spatial_Resolution_or_Scale:** 30 m x 30 m
- **CRS_and_Vertical_Datum:** EPSG:32644 (2D); SLOPE_UNITS=degree / percent (no VERTICAL_DATUM tag)
- **Row_or_Pixel_Count:** 2,436 x 2,252 px
- **Referenced_Source_Fields:** Band 1 slope deg / pct; metadata SLOPE_UNITS, SLOPE_CAVEAT, SURFACE_TYPE, HORIZONTAL_CRS
- **Transformation_Required_for_Stage13:** NONE (already integrated into Stage 12B v2 GPKG and stage12b_dsm_district_stats_v2.csv).
- **Known_Limitations:** Horn 3x3 slope on DSM surface reflects building walls/canopy steps; not certified ground terrain.
- **Evidence_Status:** VERIFIED (as DSM surface slope) / PROVISIONAL (as bare-earth slope)

#### `SRC-L07` — Stage 12B v2 District DSM & Slope Statistics CSV
- **Source_ID:** SRC-L07
- **Dataset_Name:** Stage 12B v2 District DSM & Slope Statistics CSV
- **Exact_File_Path:** 08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\04_Reports\stage12b_dsm_district_stats_v2.csv
- **Layer_or_Table_Name:** CSV Table
- **Geometry_or_Format:** CSV
- **Source_Stage:** Stage 12B v2 (AUD-D1 fix)
- **Source_Organization:** Stage 12B v2 Independent QA & Correction Pipeline
- **Source_Year_or_Vintage:** Stage 12B v2 (2026)
- **Spatial_Resolution_or_Scale:** District Summary (strict interior vs ALL_TOUCHED=TRUE comparison)
- **CRS_and_Vertical_Datum:** EPSG:32644 / EGM2008 DSM
- **Row_or_Pixel_Count:** 6 rows x 12 cols
- **Referenced_Source_Fields:** mask_definition, variable, units, pixel_count, implied_pixel_area_km2, min, max, mean, std, zero_count, negative_count, note
- **Transformation_Required_for_Stage13:** NONE (reference baseline separating ALL_TOUCHED_FALSE 2,684,483 px from ALL_TOUCHED_TRUE 2,692,335 px).
- **Known_Limitations:** Must never sum both mask rows into a single denominator.
- **Evidence_Status:** VERIFIED

#### `SRC-L08` — ESA WorldCover 2021 V2.0.0 Guntur 10 m GeoTIFF
- **Source_ID:** SRC-L08
- **Dataset_Name:** ESA WorldCover 2021 V2.0.0 Guntur 10 m GeoTIFF
- **Exact_File_Path:** 04_Spatial_Evidence\02_Validated_Data\rasters\ESA_WorldCover_2021_10m_Guntur_UTM44N.tif
- **Layer_or_Table_Name:** Band 1 Land Cover Class Code (10..90)
- **Geometry_or_Format:** GeoTIFF (Byte, NoData=0, 7600x7100, gt=[405000, 10, 0, 1836000, 0, -10])
- **Source_Stage:** Stage 9A
- **Source_Organization:** ESA WorldCover Consortium (V2.0.0, tile N15E078)
- **Source_Year_or_Vintage:** 2021 (Jan-Dec 2021)
- **Spatial_Resolution_or_Scale:** 10 m x 10 m (100 pixels per 100 m grid cell)
- **CRS_and_Vertical_Datum:** EPSG:32644 (AREA_OR_POINT=Area)
- **Row_or_Pixel_Count:** 7,600 x 7,100 px
- **Referenced_Source_Fields:** Band 1 (class codes 10:Tree; 20:Shrub; 30:Grass; 40:Crop; 50:Built-up; 60:Bare/sparse; 80:Water; 90:Wetland)
- **Transformation_Required_for_Stage13:** Mask with ref_district_boundary_18 to compute IND-D02 (district-clipped 10 m pixel shares for the 4,644 boundary 100 m cells).
- **Known_Limitations:** Physical surface cover only (not tenure/legal exclusion); 2021 baseline predates 2022-2026 peri-urban conversion.
- **Evidence_Status:** VERIFIED

#### `SRC-L09` — WorldPop 2020 & 2025 R2025A 1 km Rasters
- **Source_ID:** SRC-L09
- **Dataset_Name:** WorldPop 2020 & 2025 R2025A 1 km Rasters
- **Exact_File_Path:** 04_Spatial_Evidence\02_Validated_Data\rasters\WorldPop_2020_1km_Guntur_UTM44N.tif; WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif
- **Layer_or_Table_Name:** Band 1 Population Count per 1 km cell
- **Geometry_or_Format:** GeoTIFF (Float32, NoData=-99999.0, 76x71, gt=[405000, 1000, 0, 1836000, 0, -1000])
- **Source_Stage:** Stage 9A
- **Source_Organization:** WorldPop (School of Geography & Environmental Science, Univ. of Southampton)
- **Source_Year_or_Vintage:** 2020 (unconstrained) & 2025 R2025A (constrained)
- **Spatial_Resolution_or_Scale:** 1,000 m x 1,000 m (STRICTLY PROHIBITED at 100 m level)
- **CRS_and_Vertical_Datum:** EPSG:32644
- **Row_or_Pixel_Count:** 76 x 71 px
- **Referenced_Source_Fields:** Band 1 Float32 cell population estimates (aggregated into feat_analysis_units_17 & feat_lgd_mandals_18)
- **Transformation_Required_for_Stage13:** Compute multi-vintage interval [WP2020, WP2025], relative delta, and terrestrial densities solely at 17 Analysis Units & 18 Mandals.
- **Known_Limitations:** Dasymetric satellite models (NOT verified Census counts); 2020 unconstrained vs 2025 constrained R2025A methodology difference; 1 km pixels cross mandal boundaries.
- **Evidence_Status:** PROVISIONAL

#### `SRC-L10` — APSDMA Unlinked School Points (1,790)
- **Source_ID:** SRC-L10
- **Dataset_Name:** APSDMA Unlinked School Points (1,790)
- **Exact_File_Path:** 04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg
- **Layer_or_Table_Name:** A_apsdma_schools_lgd506
- **Geometry_or_Format:** GPKG Point (EPSG:4326 or validated geometry -> projected to EPSG:32644 in Stage 10/12B)
- **Source_Stage:** Stage 9A (count/distance summarized in Stage 12B v2 GPKG)
- **Source_Organization:** APSDMA
- **Source_Year_or_Vintage:** APSDMA 2026 portal table (undated field survey)
- **Spatial_Resolution_or_Scale:** Point (1,790 schools inside current 18 Guntur mandals)
- **CRS_and_Vertical_Datum:** Validated CRS (reprojected to EPSG:32644 in Stage 10/12B v2)
- **Row_or_Pixel_Count:** 1,790 features x 29 cols
- **Referenced_Source_Fields:** school_cod, school_nam, school_cat, school_man, in_guntur_18mandals, is_valid_raw_geom (+ Stage 12B v2 dist_poly_apsdma_unlinked_school_m & apsdma_unlinked_schools_n)
- **Transformation_Required_for_Stage13:** Keep strictly isolated from UDISE+ 2024-25; normalize existing unit counts by terr_excl_wb_rf_km2.
- **Known_Limitations:** Unreconciled count mismatch (1,790 vs 1,818 UDISE+ schools); no verified crosswalk to pseudocode; GPS location precision unverified.
- **Evidence_Status:** PROVISIONAL

#### `SRC-L11` — Three Unmerged Road Networks (APSDMA, APSAC VTS, PMGSY DRRP)
- **Source_ID:** SRC-L11
- **Dataset_Name:** Three Unmerged Road Networks (APSDMA, APSAC VTS, PMGSY DRRP)
- **Exact_File_Path:** 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg
- **Layer_or_Table_Name:** net_roads_apsdma; net_roads_apsac_vts; net_roads_apsac_pmgsy_drrp
- **Geometry_or_Format:** GPKG MultiLineString
- **Source_Stage:** Stage 9B v2 (distances/densities in Stage 12B v2 GPKG)
- **Source_Organization:** APSDMA / APSAC / NRRDA-PMGSY
- **Source_Year_or_Vintage:** APSDMA 2026 table; VTS undated; PMGSY pre-2022 blocks
- **Spatial_Resolution_or_Scale:** Regional road centerlines
- **CRS_and_Vertical_Datum:** EPSG:32644
- **Row_or_Pixel_Count:** APSDMA 3,671; VTS 17,561; PMGSY 1,000 features
- **Referenced_Source_Fields:** rd_code, rd_type, rd_sub_typ (APSDMA); fea_code, type, status (VTS); drrp_name, roadname (PMGSY) (+ Stage 12B v2 dist_poly_road_*_m, road_*_dens_*)
- **Transformation_Required_for_Stage13:** Compute unit-level proximity quantiles (P10, P50, P90) & spread summaries from feat_grid_100m_polygons keeping all 3 sources unmerged.
- **Known_Limitations:** Correlated (r = 0.45-0.54) yet disagree strongly locally (median spread 143.65 m, max 3,062.66 m); PMGSY under-represents urban roads; VTS has 5 self-overlapping pairs (205.6 m); zero verified routing/speed/travel-time attributes.
- **Evidence_Status:** PROVISIONAL

#### `SRC-L12` — Census 2011 Quarantined Population Layers (Mandal & Village)
- **Source_ID:** SRC-L12
- **Dataset_Name:** Census 2011 Quarantined Population Layers (Mandal & Village)
- **Exact_File_Path:** 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg
- **Layer_or_Table_Name:** pop_census2011_mandal_flagged; pop_census2011_village_repaired
- **Geometry_or_Format:** GPKG Polygon
- **Source_Stage:** Stage 9B v2
- **Source_Organization:** APSDMA / Census 2011 legacy tables
- **Source_Year_or_Vintage:** 2011
- **Spatial_Resolution_or_Scale:** 18 Mandals / 229 Village/Town Polygons
- **CRS_and_Vertical_Datum:** EPSG:32644
- **Row_or_Pixel_Count:** 18 rows x 31 cols; 229 rows x 116 cols
- **Referenced_Source_Fields:** mandal, mandal_lgd, total_population, total_number_household, census_mandal_anomaly_flag, dvname, town_villa, level, tru, tot_p, no_hh, p_06, p_sc, p_st, p_lit, census_row_anomaly_flag, census_district_total_status
- **Transformation_Required_for_Stage13:** Quarantine audit only (IND-B04); strictly excluded from primary demand indicators until official DCHB/PCA tables reconcile the 79,959 gap.
- **Known_Limitations:** 79,959 district gap (2,280,250 vs 2,200,291); Guntur East 109,216 pop on 11 HH artifact; Guntur West undivided 779,289; 26 flagged village rows incl. sub-district duplicates & join collisions.
- **Evidence_Status:** UNRESOLVED

#### `SRC-L13` — Environmental, Hydrology, Flood & Reference Boundaries (Stage 9B v2)
- **Source_ID:** SRC-L13
- **Dataset_Name:** Environmental, Hydrology, Flood & Reference Boundaries (Stage 9B v2)
- **Exact_File_Path:** 05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg
- **Layer_or_Table_Name:** ref_district_boundary_18; ref_lgd_mandals_18; ref_analysis_units_17; con_reserve_forest; con_krishna_flood_areas; con_flood_zones_mandal; con_hydro_river; con_hydro_canals; con_hydro_streams_dedup; con_hydro_tanks_with_data; con_hydro_tanks_nodata; lulc_apsac_sisdp_10k_repaired; opt_ulb_govt_lands_unverified
- **Geometry_or_Format:** GPKG Polygon / MultiPolygon / LineString
- **Source_Stage:** Stage 9B v2
- **Source_Organization:** APSAC / APSDMA / AP LGD
- **Source_Year_or_Vintage:** LGD current; RF 2026 table; Flood undated; Hydrology undated; SIS-DP ~2012-16
- **Spatial_Resolution_or_Scale:** 1:10K (SIS-DP/tanks) to Mandal-level (con_flood_zones_mandal)
- **CRS_and_Vertical_Datum:** EPSG:32644
- **Row_or_Pixel_Count:** RF 6; KFlood 109; FZ 7; River 1; Canals 8; Streams 728; TanksD 30; TanksND 712; SIS-DP 4,154; ULB 1,858
- **Referenced_Source_Fields:** statutory_buffer_status, layer_limitation_note, tenure_uncertainty_status, legend, sisdp10k_* (+ Stage 12B v2 grid distances & intersections)
- **Transformation_Required_for_Stage13:** Use ref_district_boundary_18 to clip WorldCover 10 m for IND-D02; keep legal setbacks INACTIVE; isolate opt_ulb_govt_lands_unverified as informational in 2/18 mandals only.
- **Known_Limitations:** Uncertified FTL water polygons (tanks_with_data 9/18 mandals only); coarse mandal flood zones; undated krishna_flood; un-gazetted RF polygons; 176,848.86 ha unclipped SIS-DP spillover handled via clipping in Stage 10; ULB land layer missing in 16/18 mandals.
- **Evidence_Status:** PROVISIONAL (geometry) / UNRESOLVED (statutory & tenure)

### Sheet: `Unavailable_and_Unresolved` (`9` entries)

#### `UNAV-01` — APSAC / PROTECTED Wildlife Sanctuaries & Eco-Sensitive Zones (ESZ)
- **Gap_ID:** UNAV-01
- **Missing_or_Unresolved_Source:** APSAC / PROTECTED Wildlife Sanctuaries & Eco-Sensitive Zones (ESZ)
- **Evidence_Location_or_Error:** HTTP 499 Token Required (Stage 9A/9B/10/11A)
- **Epistemic_Status:** UNAVAILABLE
- **Required_Attributes_Missing:** Protected Area / ESZ polygons & buffers
- **Mandatory_Stage13_Design_Guard:** Triggers EV_BLIND_SPOT_FLAGS ESZ_HTTP499_UNAVAILABLE across 100% of cells; absence in con_reserve_forest never proves absence of ESZ restriction.

#### `UNAV-02` — APSDMA / Flood & APSDMA / APSDMA2025 (Sept 2024 Flood Inundation)
- **Gap_ID:** UNAV-02
- **Missing_or_Unresolved_Source:** APSDMA / Flood & APSDMA / APSDMA2025 (Sept 2024 Flood Inundation)
- **Evidence_Location_or_Error:** HTTP 499 Token Required (Stage 9A/9B/10/11A)
- **Epistemic_Status:** UNAVAILABLE
- **Required_Attributes_Missing:** 2024 Krishna/Budameru/Vagu inundation depth & extent
- **Mandatory_Stage13_Design_Guard:** Triggers FLOOD2024_HTTP499_UNAVAILABLE across 100% of cells; absence in con_krishna_flood_areas or con_flood_zones_mandal NEVER proves flood safety.

#### `UNAV-03` — Missing Intermediate AP Building Rules Amendments (G.O.Ms.No. 401, 180, 175, 145, 7, 20)
- **Gap_ID:** UNAV-03
- **Missing_or_Unresolved_Source:** Missing Intermediate AP Building Rules Amendments (G.O.Ms.No. 401, 180, 175, 145, 7, 20)
- **Evidence_Location_or_Error:** 08_Stage12_Revised_Preparation\v1\05_Reports\Stage12A_Revision\Stage12A_Revision_Legal_Amendment_Register.xlsx
- **Epistemic_Status:** UNRESOLVED
- **Required_Attributes_Missing:** 6 intermediate MA&UD (M) G.O.s cited in G.O.114/273/161 (plus OCR table audit & APCRDA vs GP boundary map)
- **Mandatory_Stage13_Design_Guard:** Keeps all numerical statutory setbacks & exclusion buffers INACTIVE (legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS).

#### `UNAV-04` — District-Wide CCLA / Webland / Adangal Government-Land Vacancy & Encumbrance Parcels
- **Gap_ID:** UNAV-04
- **Missing_or_Unresolved_Source:** District-Wide CCLA / Webland / Adangal Government-Land Vacancy & Encumbrance Parcels
- **Evidence_Location_or_Error:** Absent for 16/18 mandals; opt_ulb_govt_lands_unverified covers Guntur & Pedakakani only (89%+ non-assignable classes)
- **Epistemic_Status:** UNAVAILABLE
- **Required_Attributes_Missing:** Verified survey-number ownership, vacancy, alienation status, litigation/encumbrance
- **Mandatory_Stage13_Design_Guard:** Prohibits any parcel-availability or vacant-govt-land claim anywhere in Guntur District.

#### `UNAV-05` — Bare-Earth LiDAR DTM & Copernicus WBM / HEM Auxiliary Error Masks
- **Gap_ID:** UNAV-05
- **Missing_or_Unresolved_Source:** Bare-Earth LiDAR DTM & Copernicus WBM / HEM Auxiliary Error Masks
- **Evidence_Location_or_Error:** Not in 01_Raw_Downloads\dem\ (Stage 12A-Revision Raster Validation)
- **Epistemic_Status:** UNAVAILABLE
- **Required_Attributes_Missing:** Verified bare-ground elevation/slope & per-pixel radar height error (HEM)
- **Mandatory_Stage13_Design_Guard:** Mandates strict DSM-not-DTM caveat and IND-C05 canopy/built-up surface-artifact flag.

#### `UNAV-06` — Official Census 2011 DCHB / PCA Reconciled Tables & Post-2011 Child Cohort Counts
- **Gap_ID:** UNAV-06
- **Missing_or_Unresolved_Source:** Official Census 2011 DCHB / PCA Reconciled Tables & Post-2011 Child Cohort Counts
- **Evidence_Location_or_Error:** Pending external Census PCA PDF/CSV verification
- **Epistemic_Status:** UNRESOLVED / UNAVAILABLE
- **Required_Attributes_Missing:** Reconciled 2011 village/town/mandal counts & current 6-17 resident cohort
- **Mandatory_Stage13_Design_Guard:** Quarantines 79,959 Census conflict (IND-B04); limits demand proxies to 1 km WorldPop intervals (IND-B01..B03).

#### `UNAV-07` — Verified Road Carriageway Widths, Bridge/Canal Crossings, Speeds & Network Topology
- **Gap_ID:** UNAV-07
- **Missing_or_Unresolved_Source:** Verified Road Carriageway Widths, Bridge/Canal Crossings, Speeds & Network Topology
- **Evidence_Location_or_Error:** Absent / incomplete across APSDMA, VTS, PMGSY DRRP (and VTS has 5 self-overlapping pairs)
- **Epistemic_Status:** UNAVAILABLE
- **Required_Attributes_Missing:** Navigable road network graph, legal width (9 m / 12 m), travel speeds
- **Mandatory_Stage13_Design_Guard:** Prohibits travel-time, shortest-path routing, and legal plot-frontage width claims.

#### `UNAV-08` — Irrigation/Revenue Certified FTL Maps & State Forest Dept Gazette Compartment Maps
- **Gap_ID:** UNAV-08
- **Missing_or_Unresolved_Source:** Irrigation/Revenue Certified FTL Maps & State Forest Dept Gazette Compartment Maps
- **Evidence_Location_or_Error:** con_hydro_* and con_reserve_forest are uncertified GIS layers
- **Epistemic_Status:** UNRESOLVED
- **Required_Attributes_Missing:** Gazetted FTL/Nadi boundaries & Forest Sec 4/20 notifications
- **Mandatory_Stage13_Design_Guard:** Prevents claiming GIS intersections as legally surveyed FTL or gazetted RF lines.

#### `UNAV-09` — GHSL Built-Up / Population 100 m Grid (E2025)
- **Gap_ID:** UNAV-09
- **Missing_or_Unresolved_Source:** GHSL Built-Up / Population 100 m Grid (E2025)
- **Evidence_Location_or_Error:** Deferred in Stage 9A (JRC server curl 56 reset; explicitly absent in Stage 9B)
- **Epistemic_Status:** UNAVAILABLE
- **Required_Attributes_Missing:** 100 m built/population auxiliary validation grid
- **Mandatory_Stage13_Design_Guard:** Cannot use 100 m modelled population; macro population stays strictly at 1 km WorldPop.

---

## PART 6 — `Stage13_Design_SHA256_Manifest.csv` (Verified On Disk)

```csv
file_name,relative_path,size_bytes,sha256,generated_date,stage_status
Stage13_Methodology_Design.md,09_Stage13_Design/v1/Stage13_Methodology_Design.md,14414,254d635660566d274743ba324a55303b2e1f51209bb93f0b1b3441e4bf1e57e0,2026-12-10,STAGE13_DESIGN_ONLY_NO_EXECUTION
Stage13_Indicator_Catalogue.xlsx,09_Stage13_Design/v1/Stage13_Indicator_Catalogue.xlsx,41729,c792ac79eaaabb59879c1712de86332a0aaa1c93333e7f60b8f8df1826333620,2026-12-10,STAGE13_DESIGN_ONLY_NO_EXECUTION
Stage13_Data_Lineage_Register.xlsx,09_Stage13_Design/v1/Stage13_Data_Lineage_Register.xlsx,15694,a61ef0d7ee6b548e169d23580ac0acf7d0173cfd9fa8d03dfb5a82b2f1a8907c,2026-12-10,STAGE13_DESIGN_ONLY_NO_EXECUTION
Stage13_Evidence_Completeness_Framework.md,09_Stage13_Design/v1/Stage13_Evidence_Completeness_Framework.md,8941,28d6c6e745d213bf7a283a637be796b5fbde95f54a854f76e83877cbb9b81f03,2026-12-10,STAGE13_DESIGN_ONLY_NO_EXECUTION
Stage13_Open_Decisions.md,09_Stage13_Design/v1/Stage13_Open_Decisions.md,7224,e9efe1407ba2d7bc58c1b03cc651d9e65e5b7ff1c865ee7904c4ae3981ea3c47,2026-12-10,STAGE13_DESIGN_ONLY_NO_EXECUTION
```
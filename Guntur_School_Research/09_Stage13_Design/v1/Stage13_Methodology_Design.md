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

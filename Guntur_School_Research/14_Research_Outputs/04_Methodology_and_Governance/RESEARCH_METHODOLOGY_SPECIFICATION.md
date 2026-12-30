# Quantitative & Explainable Symbolic Screening Methodology Specification

- **Authorization ID:** `AUTH-S14-UI-DEV-01`
- **Spatial Coordinate Systems:** Metric Calculations strictly in **`EPSG:32644` (WGS 84 / UTM Zone 44N)**; Web-GIS Display ONLY reprojected to **`EPSG:4326`**.
- **Authoritative Sources:** Stage 13 (`ACCEPT BATCH 7`, `33` production datasets), Stage 12B v2 GeoPackage (`100 m` grid `N = 243,931`), Stage 9B v2 constraint/road GeoPackage, and Stage 14 Consolidated Evidence Register (`47` rows).

---

## 1. School-Need Methodology (`A`)
- **Clean 5-Stratum Taxonomy:** `MGMT_1_GOVT_LOCAL` (`982` schools, `85,015` enr), `MGMT_2_GOVT_AIDED` (`90`, `11,928`), `MGMT_3_PRIVATE_UNAIDED` (`730`, `283,626`), `MGMT_4_CENTRAL_OTHER` (`5`, `3,302`), `MGMT_5_UNRECOGNIZED` (`11`, `1,133`) across `1,818` UDISE+ rows (`385,004` enr) and `17` Analysis Units (`GNT_EW` merges Guntur East + West for rural/urban school-code parity). Never reads `udise_pub_*`, `udise_scr_calc`, or `udise_ptr_calc`.
- **Formulas:** `SCR = Enrolment / Classrooms_Condition_Sum` (`ALL_STRATA = 24.2476`; `Govt = 19.7205`; `Pvt Unaided = 26.0998`); `PTR = Enrolment / Total_Teachers` (`ALL_STRATA = 27.6444`; `Govt = 17.8716`; `Pvt Unaided = 33.1998`). Dual unblended denominators preserved for `IND-A09` (all schools vs ramp-present schools for handrails) and `IND-A10d` (all vs playground-absent). Sparse BPL (`1`), Minority (`390`), and CWSN (`868`) omissions are never zero-filled.

## 2. Population Methodology (`B`)
- Uses **WorldPop 1 km unconstrained (`2020`: `1,863,176.9` -> `2025`: `1,909,023.6`, `+2.46%`)** at Tier-2 unit/mandal scale (`full`, `terr_excl_wb`, `terr_excl_wb_rf` denominators). Zero 100 m downscaling. Census `2011` (`+79,959` overcount in `IND-B04`) remains `QUARANTINED` (`DEMAND_USE_PROHIBITED = True`).

## 3. Accessibility Methodology (`C`)
- Reports `APSDMA` (`3,671` features), `APSAC VTS` (`17,561`), and `PMGSY DRRP` (`1,000`) **strictly separately** (`sources_merged = False`), tracking cell-level `d_min`, `d_max`, `road_poly_source_spread_m` (`IND-E02`), discretization interval width (`<= 70.71 m`, `IND-E03`), and Regime A/B/C quantiles (`IND-E05`/`SENS-06`). Zero unverified travel-time claims; `dist_poly == 0 != legal ROW`.

## 4. Land-Cover, Terrain & Environmental Methodology (`D`, `E`)
- Uses Stage 13 Batch 3 clipped ESA WorldCover 2021 (`10 m` within `100 m` cells, preserving `4,409` pixel-centre + `235` vector-fallback border cells; never sums `wc21_clip_valid_area_m2` district-wide).
- Copernicus 30 m `DSM` surface-cover bias (`mean = 0.348616 deg` slope, `155,762` exact zero-bias cells in `ind_c05_bias_decile == 0`) strictly preserves **`DSM_NOT_DTM`** and `EPSG:3855 != Indian MSL`.
- Physical constraints (`con_reserve_forest`, `con_krishna_flood`, `con_hydro_*`, `con_flood_zones_mandal`, and `11,596`-cell `IND-D04` disagreement) trigger factual screening flags with **inactive statutory law (`legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`)**; missing Flood2024 & ESZ (`HTTP 499`) never equal zero risk.

## 5. Explainable Non-Compensatory Symbolic Screening (`F`)
Strict mutually exclusive precedence over `243,931` cells (`SYM-R01`..`SYM-R06`):
- `SYM-R01` (`0` cells): Legal exclusion (`Excluded Area`) — inactive pending `WP14-03`/`06`.
- `SYM-R02` (`49,463`) + `SYM-R03` (`1,113` `IND-D04`-only) -> `Constraint-Affected Area` (`50,576`, `20.73%`).
- `SYM-R04` (`9,671`, `3.96%`): `0%` open terrestrial cover (`ind_d03_open_clip_pct <= 0`) -> `Insufficient Evidence`.
- `SYM-R05A` (`60,144` coarse mandal flood open) + `SYM-R05B` (`86,357` non-road-adjacent open) -> `Potential Search Area — Additional Evidence Required` (`146,501`, `60.06%`).
- `SYM-R06` (`37,183`, `15.24%`): Open cover `> 0%`, clear of mapped local physical/mandal-flood/D04 overlays, adjacent to `>=1` mapped road (`d_min == 0`) -> Internal class `Priority Search Corridor` (`VAR-A` preserved without silent replacement), explicitly presented in user-facing outputs as **`Provisional Diagnostic Candidate Pool (Road-Intersected Open Cover)`** alongside 7 unblended diagnostic variables (`wc21_crop_clip_pct`, `ind_d03_noncrop_open_clip_pct`, `wc21_built_clip_pct`, `road_hit_*`, `ind_e01_dist_poly_*_m`, `env_constraint_status`, `ev_completeness_summary`). Zero active exclusions (`SYM-R01 = 0`, `0.00%`) reflects `legal_rule_status = INACTIVE` and never implies zero legal restrictions exist. See [SYM_R06_METHODOLOGY_DECISION_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/02_Symbolic_Screening/SYM_R06_METHODOLOGY_DECISION_REPORT.md) and [FINAL_UNRESOLVED_LIMITATIONS.md](file:///C:/Guntur_School_Research/14_Research_Outputs/04_Methodology_and_Governance/FINAL_UNRESOLVED_LIMITATIONS.md).
""",Overwrite:true,Path:
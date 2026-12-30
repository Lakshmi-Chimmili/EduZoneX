# Stage 13 Batch 5 — Execution & Independent QA Report (`SENS-01`–`SENS-07`)

**Completed UTC:** `2026-12-11T12:59:48.555567+00:00`  
**Authorization:** **`AUTH-B5: AUTHORIZED — BATCH 5 ONLY`** (executes `SENS-01` through `SENS-07`; Batch 6 and Batch 7 **NOT EXECUTED**).  
**Preflight & Runtime Guards:** `verify_batch5_preflight()` **`PASS`** (`15/15` upstream manifests, `5/5` `v1.1` guard entries, `5/5` `batch_0..4_DONE.json` markers, `10/10` execution/audit manifests, post-`AUD-B4-01` Parquet verified, `0` `_FAILED` markers); AST self-scan **`PASS`** (`0` violations); `Final_Contract_Reconciliation` manifest **`5/5 PASS`** (`13` deterministic contracts).  
**Final Batch 5 Status:** **`BATCH 5 COMPLETE — STOPPED BEFORE BATCH 6`**

---

## 1. Production Output Contract Validation (`13/13 PASS`)

| Contract ID | Test ID | Output Path (`10_Stage13_Execution/v1/...`) | Expected Rows | Observed Rows | Cols | SHA-256 Prefix | QA Status |
|---|---|---|---:|---:|---:|---|---|
| `SENS01-T1` | `SENS-01` | `03_Sensitivity/stage13_sens01_mgmt_pooling_scr_ptr.csv` | `54` | `54` | `29` | `e523768a08fdddeb...` | `PASS` |
| `SENS01-T2` | `SENS-01` | `03_Sensitivity/stage13_sens01_spearman_rank_shift_summary.csv` | `6` | `6` | `13` | `26df1adce0c7cb83...` | `PASS` |
| `SENS02-T1` | `SENS-02` | `03_Sensitivity/stage13_sens02_denominator_sparsity_audit.csv` | `180` | `180` | `16` | `0864cf700151891e...` | `PASS` |
| `SENS03-T1` | `SENS-03` | `03_Sensitivity/stage13_sens03_worldpop_intervals.csv` | `35` | `35` | `31` | `26bf0194c88a2a7d...` | `PASS` |
| `SENS03-T2` | `SENS-03` | `03_Sensitivity/stage13_sens03_worldpop_rank_correlation_summary.csv` | `6` | `6` | `11` | `931ec29f61bbf1c8...` | `PASS` |
| `SENS04-T1` | `SENS-04` | `03_Sensitivity/stage13_sens04_dsm_mask_comparison.csv` | `9` | `9` | `18` | `f57611aa5957a59b...` | `PASS` |
| `SENS04-T2` | `SENS-04` | `03_Sensitivity/stage13_sens04_dsm_bias_slope_bivariate.csv` | `120` | `120` | `15` | `8deba7756e63a337...` | `PASS` |
| `SENS04-T3` | `SENS-04` | `03_Sensitivity/stage13_sens04_dsm_unit_spearman_summary.csv` | `18` | `18` | `16` | `7b346ae88bc544f1...` | `PASS` |
| `SENS05-T1` | `SENS-05` | `03_Sensitivity/stage13_sens05_border_worldcover_shift.csv` | `48` | `48` | `16` | `f2e5daa650bad9b5...` | `PASS` |
| `SENS05-T2` | `SENS-05` | `03_Sensitivity/stage13_sens05_d03_d04_border_impact.csv` | `6` | `6` | `22` | `031dcc8b91a924da...` | `PASS` |
| `SENS06-T1` | `SENS-06` | `03_Sensitivity/stage13_sens06_roads_envelope_regimes_densities.csv` | `144` | `144` | `38` | `bb3ab4200bd39c21...` | `PASS` |
| `SENS07-T1` | `SENS-07` | `03_Sensitivity/stage13_sens07_constraint_centroid_flood_toggle.csv` | `252` | `252` | `18` | `f1a86927a98caf66...` | `PASS` |
| `SENS07-T2` | `SENS-07` | `03_Sensitivity/stage13_sens07_ind_d04_hydro_disagreement_11596.csv` | `11596` | `11596` | `21` | `50bec333a5ff3378...` | `PASS` |

---

## 2. Sensitivity Execution Summary (`SENS-01`–`SENS-07`)

- **`SENS-01` (Management Pooling & Rank Shift):** Reconstructed `{1,2,3}` (`N=982`, `enr=85,015`, `SCR=19.7205`, `PTR=17.8716`), `{1,2,3,4,90,92,98}` (`SCR=20.2311`, `PTR=18.8295`), and `{1..98}` (`N=1,818`, `enr=385,004`, `SCR=24.2476`, `PTR=27.6444`) strictly in-memory from Stage 7 & Batch 1 (`0` Batch 1 rounding diffs; `0` Stage 12B pooled UDISE reads; `2` `GNT_EW` component mandals excluded from `54`-row production `SENS01-T1`). Across `17` units, `RURAL` SCR Spearman `rho(govt vs all)` = `0.5368` (max shift `11` places) and `URBAN` (`5` valid units) = `0.4000`.
- **`SENS-02` (Denominator & Sparsity Audit):** Verified exact District counts (`1,790` / `1,806` / `1,678` / `140` / `188` / `1,630` / `108` / `1,710`) and sparse omissions (`1` BPL in Tadepalle, `390` Minority, `868` CWSN) across `180` rows (`18` scopes × `10` metrics) with unblended `A09`/`A10d` metrics and zero zero-filling (`guard_a11c_a10c_denominators` PASS).
- **`SENS-03` (WorldPop `1 km` Intervals & Orderings):** Verified `WP2020 = 1,863,176.9` and `WP2025 = 1,909,023.6` across `35` units/mandals (`IND-B03` strictly `NULL` on `18` mandals), with `WP2020` vs `WP2025` density `Spearman rho = 0.9363–0.9436` and full vs terrestrial `rho = 0.9804`. Census `IND-B04` remains quarantined (`census_excluded = True`; `0` `100 m` WorldPop).
- **`SENS-04` (DSM Mask & Surface-Bias Diagnostics):** Verified District `ALL_TOUCHED=FALSE` (`2,684,483` px) vs `TRUE` (`2,692,335` px, `+7,852` exterior boundary px; `sub_district_extraction_performed = False` per `DEC-B5-04`). Verified post-`AUD-B4-01` tie-preserving bivariate table (`120` rows; `155,762` zeros in `bias_decile=0` with mean slope `0.348616°`; `0` split ties; no new `elev_std` decile cross-tab per `DEC-B5-03`) and retained existing `mean_dsm_elev_std_m` & `spearman_rho_elevstd_vs_bias` across `18` rows (`District rho(slope, bias) = 0.633404`).
- **`SENS-05` (WorldCover Border-Cell Shift):** Verified `239,287` `COMPLETE_INTERIOR` (`0.0%` max diff) and `4,644` border cells (`2,298` `BOUNDARY_CENTROID_IN` + `2,346` `BOUNDARY_CENTROID_OUT`; `4,409` pixel-center + `235` subpixel vector fallback; `2,000` changed cells). Continuous district overlap area (`2,416.056474 km²`) and pixel-center area (`2,416.058100 km²`) kept distinct; `wc21_clip_valid_area_m2` never summed (`AUD-B3-01`); `ind_d02_border_s4_sens05_pending = True` preserved in untouched Batch 4 Parquet for Batch 6 (`IND-F04`).
- **`SENS-06` (Unmerged Road Envelopes, Regimes & Densities):** Reconciled `144` rows (`36` scopes × `4` series) with `sources_merged = False`, District `mean spread = 262.6881 m`, `E03` straddles `38,550 / 68,195 / 34,163` (`width <= 70.710678 m`), monotonic `P10 <= P50 <= P90`, and `dens_full <= dens_terr_wb <= dens_terr_wbrf`.
- **`SENS-07` (Constraint Centroid/Flood Toggle & `11,596`-Cell `IND-D04` Reconciliation):** Locked `252` rows (`7` approved checks × `36` scopes) confirming canal/stream `0` centroid hits (`2,862` / `13,060` straddles) and `+77,629` cell (`+378.96%`) flood inflation when toggling coarse 7-polygon `con_flood_zones_mandal` (`98,114` vs `20,485`). Separately reconciled all `11,596` `IND-D04` disagreement cells (`1,502` `WC21_WATER_WET_POS_APSAC_0` + `10,094` `WC21_WATER_WET_0_APSAC_POS`) with `1:1` unique `cell_id` equality against Batch 4 Parquet.

---

## 3. Upstream Integrity, Unresolved Governance Conditions & Stop Boundary

- **Upstream & Runtime Guard Integrity:** All `15` upstream manifests, `5` `v1.1_Runtime_Guards` files, `3` `v1.2_Batch5_Runtime_Guards` files, and `10` Batch 0–4 / Audit / `AUD-B4-01` manifests remain bit-for-bit unchanged.
- **Unresolved Pre-Stage-14 Governance Conditions Carried Forward (Non-Batch-5):** `HTTP 499` Flood/ESZ blind spots (`FLOOD2024_HTTP499_UNAVAILABLE = True`, `ESZ_HTTP499_UNAVAILABLE = True`), quarantined Census 2011 (`+79,959` gap), missing CCLA tenure (`IND-F03` rejected), DSM-not-DTM surface limitation, `ind_d02_border_s4_sens05_pending` border `S4` promotion deferred to Batch 6 (`IND-F04`), and `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.
- **Stop Boundary:** **STOPPED after Batch 5.** Batch 6, Batch 7, composite modelling, weighting, ranking, and legal activation remain **NOT EXECUTED**.

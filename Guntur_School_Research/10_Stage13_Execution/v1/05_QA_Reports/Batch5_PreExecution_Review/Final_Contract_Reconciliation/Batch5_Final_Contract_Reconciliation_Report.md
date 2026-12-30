# Stage 13 Batch 5 — Final Output Contract Reconciliation & Validation Report

**Reconciliation Date:** 2026-12-11  
**Mode:** Contract Reconciliation & Validation Only (**Batch 5 execution NOT authorized**; `0` `SENS-01`–`SENS-07` calculations run; `0` files in `10_Stage13_Execution/v1/03_Sensitivity/`; `0` Batch 0–4 outputs or runtime guards modified).  
**Reconciliation Directory:** `10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Final_Contract_Reconciliation/`

---

## 1. Final Reconciliation Verdict

**FINAL VERDICT: `RECONCILED — READY FOR SUPERVISOR REVIEW & BATCH 5 AUTHORIZATION (`AUTH-B5` PENDING)`**

All three supervisor contract corrections (**Corrections 1–3**) are implemented and revalidated alongside **`DEC-B5-01`–`DEC-B5-05`** across **`13` deterministic production output contracts** (`12` reconciled existing contracts + `1` new `SENS07-T2` `11,596`-cell disagreement reconciliation contract) in [Batch5_Final_Deterministic_Output_Contracts.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Final_Contract_Reconciliation/Batch5_Final_Deterministic_Output_Contracts.csv). Batch 5 execution remains strictly blocked (`execution_authorized = false`, `batch5_execution_authorized = false`).

---

## 2. Summary of the Three Reconciled Corrections

1. **Correction 1 (`REC-B5-01` — `SENS-01` Exact `54`-Row Production Contract):**
   - Removed the `2` `GNT_EW` component mandal rows (`6833` Guntur East, `5074` Guntur West) from [SENS01-T1](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Final_Contract_Reconciliation/Batch5_Final_Deterministic_Output_Contracts.csv).
   - Locked `SENS01-T1` (`stage13_sens01_mgmt_pooling_scr_ptr.csv`) strictly to **`54` rows** = `18` spatial entities (`1` `DISTRICT_18_GUNTUR` + `17` `ANALYSIS_UNIT_17`) × `3` scopes (`ALL_RU`, `RURAL`, `URBAN`), with unique key `(tier_scope, spatial_id, rural_urban)`.
   - Kept `SENS01-T2` (`stage13_sens01_spearman_rank_shift_summary.csv`) at **`6` rows** (`2` metrics × `3` `rural_urban` slices).
   - Documented the excluded `2` component mandal rows separately in [Batch5_Excluded_and_Supplementary_Diagnostics.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Final_Contract_Reconciliation/Batch5_Excluded_and_Supplementary_Diagnostics.csv) (`optional_supplementary/stage13_sens01_gnt_ew_component_mandals_supp.csv`, explicitly marked `EXCLUDED_FROM_APPROVED_54_ROW_SENS01_T1`).
2. **Correction 2 (`REC-B5-02` — `SENS-07` Exact `252`-Row Production Contract):**
   - Removed the unapproved 8th check (`ind_d04_hydro_cross_disagree` across `36` spatial scopes = `36` rows) and its Tier-2 columns from `SENS07-T1` (`stage13_sens07_constraint_centroid_flood_toggle.csv`).
   - Restored `SENS07-T1` strictly to **`252` rows** = `7` approved checks (`reserve_forest`, `krishna_flood`, `hydro_waterbody`, `hydro_canal`, `hydro_stream`, `flood_zone_mandal`, `flood_toggle_krishna_vs_union_mandal`) × `36` spatial scopes (`1` District + `17` Analysis Units + `18` LGD Mandals), with unique key `(tier_scope, spatial_id, check_name)`.
   - Documented the excluded 8th check separately in [Batch5_Excluded_and_Supplementary_Diagnostics.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Final_Contract_Reconciliation/Batch5_Excluded_and_Supplementary_Diagnostics.csv) (`NOT_APPROVED_EXCLUDED_FROM_252_ROW_SENS07_T1`).
3. **Correction 3 (`REC-B5-03` — `SENS-07` `11,596`-Cell `IND-D04` Disagreement Reconciliation):**
   - Added separate deterministic contract **`SENS07-T2`** (`10_Stage13_Execution/v1/03_Sensitivity/stage13_sens07_ind_d04_hydro_disagreement_11596.csv`) with **`11,596` rows** and primary unique key `(cell_id)`.
   - Verified directly against read-only `stage13_batch4_tier3_indicators_243931.parquet` (`ind_d04_hydro_disagree_flag == 1`: exact `11,596` rows, `11,596` unique `cell_id`s) and `stage13_tier3_base_grid_243931.parquet` (`straddle_hydro_waterbody`, `dist_poly_hydro_waterbody_m`, `dist_cent_hydro_waterbody_m`).
   - Locks WorldCover clipped water/wetland columns (`wc21_water_clip_pct`, `wc21_wetland_clip_pct`, `ind_d04_water_wet_clip_pct`, `ind_d04_wc21_water_wet_pos`), APSAC waterbody columns (`in_hydro_waterbody`, `straddle_hydro_waterbody`, `dist_poly_hydro_waterbody_m`, `dist_cent_hydro_waterbody_m`), disagreement fields (`ind_d04_hydro_disagree_flag`, `disagreement_direction`), governance flags (`ind_d02_border_s4_sens05_pending`, `legal_rule_status`, `ind_d04_ftl_unverified`), and `source_provenance`.

---

## 3. Complete `13`-Contract Validation Matrix

| Contract ID | Output CSV Path (`10_Stage13_Execution/v1/03_Sensitivity/...`) | Exact Rows | Primary Unique Key | Null / Sentinel & Governance Status |
|---|---|---:|---|---|
| `SENS01-T1` | `stage13_sens01_mgmt_pooling_scr_ptr.csv` | `54` | `(tier_scope, spatial_id, rural_urban)` | `n_schools_*=0` + typed `NULL` on empty RU; `zero_udise_pub_used=True`; `0` GNT_EW mandal rows |
| `SENS01-T2` | `stage13_sens01_spearman_rank_shift_summary.csv` | `6` | `(metric, rural_urban_slice)` | Excludes empty RU units (`n_valid_units <= 17`); diagnostic correlation only |
| `SENS02-T1` | `stage13_sens02_denominator_sparsity_audit.csv` | `180` | `(tier_scope, spatial_id, metric_name)` | `zero_fill_prohibited=True`; `unblended_dual_metric_enforced=True`; `NULL` for undefined `A10c`/`A11c` N=1,818 |
| `SENS03-T1` | `stage13_sens03_worldpop_intervals.csv` | `35` | `(tier_scope, spatial_id)` | Typed `NULL` on 18 mandal `B03`/order cols + `b03_scope_status`; `census_excluded=True`; `0` 100 m WP |
| `SENS03-T2` | `stage13_sens03_worldpop_rank_correlation_summary.csv` | `6` | `(comparison_id)` | `0` NULLs; `n_units=17`; descriptive correlation only (not suitability rank) |
| `SENS04-T1` | `stage13_sens04_dsm_mask_comparison.csv` | `9` | `(row_type, mask_definition, variable)` | District/boundary only (`sub_district_extraction_performed=False`); DSM-not-DTM caveat |
| `SENS04-T2` | `stage13_sens04_dsm_bias_slope_bivariate.csv` | `120` | `(row_type, bias_decile, slope_decile)` | Post-`AUD-B4-01` bins; `new_elev_std_decile_crosstab_omitted=True`; `0.348616 deg` bin 0 |
| `SENS04-T3` | `stage13_sens04_dsm_unit_spearman_summary.csv` | `18` | `(spatial_scope, spatial_id)` | Retains `mean_dsm_elev_std_m` & `spearman_rho_elevstd_vs_bias`; `0` NaNs |
| `SENS05-T1` | `stage13_sens05_border_worldcover_shift.csv` | `48` | `(stratum_group, wc21_class_code)` | `wc21_clip_valid_area_sum_prohibited=True`; `4,644` (`4,409+235`) disclosures; `s4_border_pending_until_b6=True` |
| `SENS05-T2` | `stage13_sens05_d03_d04_border_impact.csv` | `6` | `(stratum_group)` | `0` NoData; `border_disclosures_preserved=True`; Batch 4 Parquet untouched |
| `SENS06-T1` | `stage13_sens06_roads_envelope_regimes_densities.csv` | `144` | `(tier_scope, spatial_id, road_series)` | `sources_merged=False`; typed `NULL` on `spread` densities + `density_scope_status` |
| `SENS07-T1` | `stage13_sens07_constraint_centroid_flood_toggle.csv` | `252` | `(tier_scope, spatial_id, check_name)` | `7` checks × `36` scopes; `legal_rule_status='INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS'` |
| `SENS07-T2` | `stage13_sens07_ind_d04_hydro_disagreement_11596.csv` | `11,596` | `(cell_id)` | `0` NULLs; `11,596` unique `cell_id`s; `1:1` equality to Batch 4 Parquet (`ind_d04_hydro_disagree_flag==1`) |

---

## 4. Cryptographic Integrity, Guards & Stop-Boundary Verification

- **Prior Manifests Verified (`15` manifests, `84` entries, `0` failures):** All files in `v1.1_Runtime_Guards` (`5`), `v1.2_Batch5_Runtime_Guards` (`3`), `Batch 0` (`4`), `Batch 1` (`7`), `Batch 1 Final Closure` (`4`), `Batch 2` (`9`), `Batch 2 Audit` (`6`), `Batch 3` (`5`), `Batch 3 Audit` (`8`), `Batch 4` (`11`), `Batch 4 Audit` (`4`), `AUD-B4-01` (`4`), `Batch5_PreExecution_Review` (`5`), `Conditions_Closure` (`5`), and `Supervisor_Decisions_Closure` (`4`) match disk SHA-256 hashes bit-for-bit.
- **Runtime Guard Unit Tests (`9/9 PASS`):** `v1.1_Runtime_Guards` (`5/5 PASS`) and `v1.2_Batch5_Runtime_Guards` (`4/4 PASS`) pass unmodified (`execution_authorized = false`, `batch5_execution_authorized = false`).
- **Stop Boundary:** `10_Stage13_Execution/v1/03_Sensitivity/` contains `0` files; neither `batch_5_DONE.json` nor `batch_5_FAILED.json` exists; `0` sensitivity calculations executed.

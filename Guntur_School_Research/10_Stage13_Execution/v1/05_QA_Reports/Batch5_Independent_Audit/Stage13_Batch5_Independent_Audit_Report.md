# Stage 13 Batch 5 — Independent Supervisor Audit Report (`BATCH5-IA-01`)

**Audit Date (UTC):** `2026-12-11T13:31:41.286597+00:00`  
**Audit Mode:** **STRICT READ-ONLY — NO CORRECTIONS — NO NEW EXECUTION**  
**Workspace:** `C:\Guntur_School_Research\`  
**Isolated Audit Directory:** `10_Stage13_Execution/v1/05_QA_Reports/Batch5_Independent_Audit/`

---

## 1. Final Independent Audit Verdict

**VERDICT: `ACCEPT BATCH 5`**

All `13/13` Batch 5 production contracts under `10_Stage13_Execution/v1/03_Sensitivity/` satisfy exact row counts, column schemas, data types, unique keys, NULL/sentinel rules, and provenance requirements, and reproduce independently from Stage 7, Stage 9B, Stage 12B v2, and Batch 0–4 source data with **`0` CRITICAL, `0` MAJOR, and `0` MODERATE findings** (`1` `MINOR` traceability note `AUD-B5-01` and `3` scientific `OBSERVATION`s `AUD-B5-02`–`04`). Batch 6 and Batch 7 remain unexecuted.

---

## 2. Scope, Files Inspected & Exact Audit Methods

- **Production & Governance Files Inspected:** All `13` CSVs in `03_Sensitivity/`, `Stage13_Batch5_Execution_Report.md`, `Stage13_Batch5_Sensitivity_QA_Report.csv`, `Stage13_Batch5_Lineage_Record.csv`, `Stage13_Batch5_Source_Provenance.csv`, `Stage13_Batch5_SHA256_Manifest.csv`, `_markers/batch_5_DONE.json`, `Batch5_Final_Deterministic_Output_Contracts.csv`, and `v1.1` / `v1.2` runtime guard packages.
- **Independent Raw-Source Reconstruction Methods (Exhaustive Coverage):**
  - `SENS-01` & `SENS-02`: Direct pandas aggregation from `02_Processed_Data/v2_verified/Guntur_School_Master_2024_25.csv` (using strictly authorized non-`udise_pub_*` columns) + cross-check of `A08b` `ZERO_FUNC_TOILET_DENOM` (`72` boys / `22` girls) against `stage13_udise_5stratum_schools.csv`.
  - `SENS-03`: Direct `osgeo.gdal` + `osgeo.ogr` (`ALL_TOUCHED=FALSE`) raster zonal summation of `WorldPop_2020_1km_Guntur_UTM44N.tif` and `WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif` against `Guntur_Stage9B_Prepared.gpkg` (`ref_analysis_units_17`, `ref_lgd_mandals_18`) + independent `scipy.stats` Spearman/Kendall checks.
  - `SENS-04`: Direct `osgeo.gdal` + `osgeo.ogr` (`ALL_TOUCHED=FALSE` vs `ALL_TOUCHED=TRUE`) masking of `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` and v2 `Slope_Deg` / `Slope_Pct` GeoTIFFs against `ref_district_boundary_18`, plus exhaustive `243,931`-cell verification of `stage13_batch4_tier3_indicators_243931.parquet` (`155,762` zeros in `bias_decile=0`, mean slope `0.348616°`, `0` tie splits).
  - `SENS-05`, `SENS-06`, `SENS-07`: Exhaustive `243,931`-cell Parquet reconstruction from `stage13_tier3_base_grid_243931.parquet`, `stage13_ind_d02_wc21_clipped_243931.parquet`, `stage13_batch4_tier3_indicators_243931.parquet`, `stage13_tier2_base_spatial_units_mandals.csv`, `stage13_ind_e05_road_quantiles_sens.csv`, and `stage13_ind_d03_d04_tier2_summary.csv`.
- **Audit Limitations:** No Stage 12A missing legal rules, HTTP 499 Flood/ESZ services, or CCLA tenure parcels exist on disk (external data blockers); therefore legal/safety/availability clearances remain strictly inactive/out-of-scope, as required. All checks above are **exhaustive** over all `13` Batch 5 tables (`0` sampled-only approximations).

---

## 3. Contract-by-Contract & Independent Reconstruction Summary (`13/13 PASS`)

| Contract ID | Rows | Primary Key (`Unique`) | Independent Reconstruction Result | Status |
|---|---:|---|---|---|
| `SENS01-T1` | `54` | `(tier_scope, spatial_id, rural_urban)` | `max_ratio_err = 0.000e+00` vs Stage 7 CSV; `6833` & `5074` excluded | `PASS` |
| `SENS01-T2` | `6` | `(metric, rural_urban_slice)` | `max_rho_err = 0.000e+00`; `0` suitability ranks | `PASS` |
| `SENS02-T1` | `180` | `(tier_scope, spatial_id, metric_name)` | `max_err = 0.000e+00` vs Stage 7 CSV; `1/390/868` omissions never zero-filled | `PASS` |
| `SENS03-T1` | `35` | `(tier_scope, spatial_id)` | Raw GeoTIFF diff `<= 0.0497` (`0.1`-dec Tier-2 rounding); `18` mandal B03/order `NULL` | `PASS` |
| `SENS03-T2` | `6` | `(comparison_id)` | `max_err = 0.000e+00`; Census excluded | `PASS` |
| `SENS04-T1` | `9` | `(row_type, mask_definition, variable)` | Raw DSM/Slope GeoTIFFs `2,684,483` vs `2,692,335` (`+7,852` px); `max_mean_err = 4.87e-5` | `PASS` |
| `SENS04-T2` | `120` | `(row_type, bias_decile, slope_decile)` | `max_err = 4.906e-07`; `155,762` zeros in `bin 0` (`0.348616°`); `0` split ties | `PASS` |
| `SENS04-T3` | `18` | `(spatial_scope, spatial_id)` | `max_err = 4.951e-07`; retains `mean_dsm_elev_std_m` & `spearman_rho_elevstd_vs_bias` | `PASS` |
| `SENS05-T1` | `48` | `(stratum_group, wc21_class_code)` | `max_err = 0.000e+00`; `239,287 + 4,644` (`4,409 + 235` fallback min area `1.946e-7 m²`) | `PASS` |
| `SENS05-T2` | `6` | `(stratum_group)` | Exact `IND-D03/D04` border impact; `wc21_clip_valid_area_m2` never summed; `S4` pending | `PASS` |
| `SENS06-T1` | `144` | `(tier_scope, spatial_id, road_series)` | `sources_merged=False`; straddles `38,550/68,195/34,163`; bound `70.710678 m`; `P10<=P50<=P90` | `PASS` |
| `SENS07-T1` | `252` | `(tier_scope, spatial_id, check_name)` | `max_int_diff = 0` (`7` checks × `36` scopes); flood toggle `+77,629` (`+378.96%`); legal `INACTIVE` | `PASS` |
| `SENS07-T2` | `11,596` | `(cell_id)` | Exact `1:1` `cell_id` set & value match vs Batch 4 (`1,502` + `10,094`); `ind_d04_ftl_unverified=True` | `PASS` |

---

## 4. Integrity, Marker Accounting (`17` vs `18`) & Stop Boundary

- **Cryptographic Integrity:** All **`17/17`** manifests (`v1.1`, `v1.2`, Batch 0–4, Audits, `AUD-B4-01`, Pre-Execution Review, Closures, Final Contract Reconciliation, and Batch 5 — **`106/106` entries**) pass SHA-256 verification with `0` failures.
- **Marker Accounting Explanation:** `Stage13_Batch5_SHA256_Manifest.csv` contains **`17`** entries (`13` production CSVs + `4` Batch 5 governance/QA reports), whereas `_markers/batch_5_DONE.json` lists **`18`** records: the exact `17` manifest entries **plus `05_QA_Reports/Stage13_Batch5_SHA256_Manifest.csv` itself** (`b0d2bc9c8d15e7477c0cee42ba0d7f404d02fd8d1c066c27279b86c2c7702262`). This matches the self-hashing exclusion convention documented in Batch 4 (`AUD-B4-04`) and is internally consistent (`AUD-B5-01`, `MINOR`).
- **Cross-Cutting Restrictions:** All **`15/15`** restrictions pass (`Stage13_Batch5_Scientific_Guardrail_Audit.csv`).
- **Stop Boundary:** `04_Completeness/` is empty; neither `batch_6_DONE.json` nor `batch_7_DONE.json` exists. Batch 6 (`IND-F04`/`IND-F05`) and Batch 7 remain **NOT EXECUTED**.

---

## 5. Findings Summary & Supervisor Recommendation

- **`AUD-B5-01` (`MINOR`):** `17` vs `18` manifest/marker self-hash convention undocumented in Batch 5 Execution Report (internally consistent with Batch 4 `AUD-B4-04`; no correction needed).
- **`AUD-B5-02`–`04` (`OBSERVATION`):** Upstream `0.1`-dec / `4`-dec / `6`-dec rounding inheritance (`SENS-03`/`04`), `SENS06-T1` District `Regime C` CDF estimator (`<= 0.0087 m`), and carried-forward Batch 6 (`IND-F04` border `S4` promotion) / Stage 14 gates.
- **Supervisor Recommendation:** **Issue `ACCEPT BATCH 5`**, close Batch 5, and proceed only upon explicit separate supervisor authorization for **Batch 6 (`IND-F04`, `IND-F05`)** while enforcing the Batch 6 `IND-F04` `S4` border-promotion gate (`batch_3_DONE.json` + `batch_5_DONE.json`).

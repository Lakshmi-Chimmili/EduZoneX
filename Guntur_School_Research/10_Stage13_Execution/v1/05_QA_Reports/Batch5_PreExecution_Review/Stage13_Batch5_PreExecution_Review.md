# Stage 13 Batch 5 — Independent Read-Only Pre-Execution Review (`SENS-01`–`SENS-07`)

**Review Date:** 2026-12-10T19:15:32.267750+00:00  
**Review Mode:** **Strictly READ-ONLY Pre-Execution Inspection** (`Batch 5` execution **NOT AUTHORIZED**; zero sensitivity runs executed; zero existing files modified; zero Batch 5 markers created).  
**Isolated Deliverable Folder:** `10_Stage13_Execution\v1\05_QA_Reports\Batch5_PreExecution_Review\`

---

## 1. Final Execution-Readiness Verdict

**VERDICT: `READY WITH CONDITIONS`**

All upstream inputs, Batch 0–4 outputs, independent audit records, and the targeted `AUD-B4-01` tie-preserving `IND-C05` correction are cryptographically intact and numerically verified (`0` missing hashes, `0` failed checks, `0` Batch 5–7/sensitivity artifacts). All source data and fields required for `SENS-01` through `SENS-07` exist on disk. Execution of Batch 5 may be authorized once the conditions in Sections 6–7 below (`OPEN-B5-01` through `OPEN-B5-06`) are explicitly governed in the Batch 5 authorization and runner script.

---

## 2. Upstream Acceptance, Cryptographic Integrity & Authoritative `IND-C05` Confirmation

| Stage / Artifact Group | Verdict / Status Verified | Manifest / Marker Integrity | Key Carried-Forward Conditions |
|---|---|---|---|
| **Upstream Design & Data (`15` Manifests)** | Stage 9B–12B v2 & Stage 13 Design `v1.2` `APPROVE` | **15/15 PASS** (`verify_batch0_manifests`) | Keep `Stages 1–12B` & `Stage 13 v1.2` read-only |
| **`Batch 0` Preflight** | `COMPLETE — 12/12 PASS` | `4/4` PASS; `batch_0_DONE.json` (`05ffe3d4...`) | `Option A` unified batch DAG enforced (`BLK-02` resolved) |
| **`Batch 1` + Final Closure** | **`BATCH 1 FULLY CLOSED`** | `7/7` Final + `5/5` audit/closure manifests OK; `batch_1_DONE.json` (`c78c5cab...`) | `10`-cell `NOT_APPLICABLE` sentinel closure, `A10c` QA diagnostic counts, zero-fill prohibition |
| **`Batch 2` + Independent Audit** | **`ACCEPT BATCH 2 WITH CONDITIONS`** | `9/9` + `6/6` Audit PASS; `batch_2_DONE.json` (`ca3b4498...`) | `AUD-B2-01` (`Evidence_Class` normalization), `AUD-B2-02` (`2,416.0565 km2` wording), `AUD-B2-03` (`0.7807` pooled density), `AUD-B2-05`/`06` |
| **`Batch 3` (`IND-D02`) + Independent Audit** | **`ACCEPT BATCH 3 WITH CONDITIONS`** | `5/5` + `8/8` Audit PASS; `batch_3_DONE.json` (`efb783da...`) | `AUD-B3-01` (`wc21_clip_valid_area_m2` per-cell only, never summed), `AUD-B3-02` (`DEP-07` border S4 promotion awaits `SENS-05`) |
| **`Batch 4` + Independent Audit + `AUD-B4-01`** | **`ACCEPT BATCH 4 WITH CONDITIONS` -> `AUD-B4-01` CLOSED** | `11/11` + `4/4` Audit + `4/4` `AUD-B4-01` + `21/21` (`7/7` transitions 64-hex) PASS; `batch_4_DONE.json` (`f526aecb...`) | Corrected post-`AUD-B4-01` `IND-C05` Parquet (`155,762` zeros in `bin 0`, `9` pos bins, `10` slope bins, `0` split ties, `rho=0.633404`) confirmed authoritative; `4,644` border cells preserve `ind_d02_border_s4_sens05_pending=True` |

---

## 3. Specification Summary for `SENS-01` Through `SENS-07`

*(Full 12-column structured audit extracted in [Stage13_Batch5_Sensitivity_Specification_Audit.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Stage13_Batch5_Sensitivity_Specification_Audit.csv).)*

1. **`SENS-01` (`IND-A01 & IND-A03` Management Pooling & `GNT_EW`):** Tests unit & rural/urban sensitivity between clean 5-stratum (`{1,2,3}, {4}, {5}, {90,92}, {98}`) vs retired pooled baselines across `17` units and Spearman rank shifts, reconstructing pooled checks solely in-memory from Stage 7 `Guntur_School_Master_2024_25.csv` / Batch 1 tables without ever reading `udise_pub_*`, `udise_scr_calc`, or `udise_ptr_calc` (`OPEN-B5-03`).
2. **`SENS-02` (`IND-A08a/b/c`, `A09`, `A10a/b/c/d`, `A11c` Denominator & Sparsity):** Compares sex-applicable toilet denominators (`1,790` / `1,806`) vs unadjusted `N=1,818` (`IND-A08a/c`), reports unblended dual columns (`IND-A09` `1,818` vs `1,678`; `IND-A10d` `1,818` vs `108`; `IND-A10c` `188`/`1,630`), and tests Tadepalle BPL excluding vs flagging `1` omitted row without zero-filling.
3. **`SENS-03` (`IND-B01..B03` WorldPop `1 km` Model & Area Denominators):** Quantifies multi-vintage `[WP2020, WP2025 R2025A]` population/density intervals and full (`poly_area_km2`) vs net terrestrial (`terr_excl_wb_km2` & `terr_excl_wb_rf_km2`) rank shifts across `17` units (`18` mandals for `B01/B02`), keeping WorldPop at Tier 2 (`0` `100 m` downscaling) and Census `IND-B04` quarantined.
4. **`SENS-04` (`IND-C01..C05` Copernicus GLO-30 DSM Mask & Surface Bias):** Compares `ALL_TOUCHED=FALSE` (`2,684,483` px) vs `ALL_TOUCHED=TRUE` (`2,692,335` px, `+7,852` exterior border px) DSM stats (district stats exist; unit/boundary `ALL_TOUCHED=TRUE` noted in `OPEN-B5-04`) and evaluates continuous tie-preserving decile cross-tabulations of `dsm_surface_cover_bias_pct` (`wc21_built_clip_pct + wc21_tree_clip_pct`) against both `dsm_slope_mean_deg` (using post-`AUD-B4-01` bins) AND `dsm_elev_std_m` (`OPEN-B5-04`), with zero arbitrary cutoffs.
5. **`SENS-05` (`IND-D01` vs `IND-D02` Border-Cell Land Cover):** Compares unclipped `IND-D01` vs clipped `IND-D02` (`wc21_<cls>_clip_pct`, `wc21_clip_px_n`, `wc21_clip_method`) across `2,298` `BOUNDARY_CENTROID_IN` and `2,346` `BOUNDARY_CENTROID_OUT` cells (isolating `235` `SUBPIXEL_VECTOR_FALLBACK` slivers vs `4,409` `CLIPPED_10M_PIXEL_CENTERS`), and compares `COMPLETE_INTERIOR` (`239,287`) vs `FULL` (`243,931`), while prohibiting summation of `wc21_clip_valid_area_m2` (`AUD-B3-01`) and preserving Batch 4 `ind_d02_border_s4_sens05_pending=True` until Batch 6 (`DEP-07` / `AUD-B3-02`).
6. **`SENS-06` (`IND-E01..E05` 3-Network Road Envelopes, 3 Regimes & 3 Denominators):** Tracks `[d_min, d_max]` & continuous `road_poly_source_spread_m` (`mean = 262.6881 m`), `IND-E03` sub-grid widths (`<= 70.710678 m`, straddles `38,550 / 68,195 / 34,163`), `IND-E05` Regimes A/B/C quantiles across `5,610` internal mandal-border cells (`17.3113 ha` Mangalagiri shift), and Full vs `terr_excl_wb` vs `terr_excl_wb_rf` densities across all `3` unmerged networks.
7. **`SENS-07` (`IND-F01` Constraint Centroid Toggle & Mandal Flood Provenance):** Compares polygon hit (`in_<L>`) vs centroid hit (`dist_cent_<L>_m == 0.0`) across all `6` constraint layers (`reserve_forest` `1,229` vs `1,033`; `krishna_flood` `20,485` vs `19,334`; `hydro_waterbody` `16,423` vs `11,736`; `hydro_canal` `2,862` vs `0`; `hydro_stream` `13,060` vs `0`; `flood_zone_mandal` `98,114` vs `96,726`) and toggles physical flood flags with vs without coarse `con_flood_zones_mandal` (`n=98,114`, `7` polygons / `12/18` mandals), preserving `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.

---

## 4. Mandatory Dependency & Cross-Cutting Scientific Compliance Checks

- **`SENS-04` Pre-Flight Confirmed:** Authoritative Batch 4 Parquet uses tie-preserving `bias_decile` (`bin 0 = 155,762` zeros; `bins 1..9 = 88,169` positives) and `slope_decile` (`bins 1..10 = 243,931`), `0` positional `np.argsort` tie-breaking, `36` continuous/non-bin columns identical to pre-patch backup, and `Spearman rho = 0.633404` unchanged. Notice `AUD-B4-01_Independent_Validation.csv` `VAL-08` prose had a stale literal `0.7204 deg`; verified `BIAS_BIN = 0` mean slope is `0.348616°` (`OPEN-B5-06`).
- **`SENS-05` Pre-Flight Confirmed:** Directly gated on Batch 3 `IND-D02` (`batch_3_DONE.json` verified `DONE/True`), isolates all `4,644` border cells (`2,298 IN` + `2,346 OUT`; `235` subpixel fallback slivers), preserves `ind_d02_border_s4_sens05_pending = True` in Batch 4 Parquet until `Batch 6` (`IND-F04`), prohibits district summation of `wc21_clip_valid_area_m2`, and never promotes `S8` unavailable evidence (`HTTP 499` Flood/ESZ, CCLA tenure, bare-earth DTM) to `VERIFIED`.
- **Cross-Cutting Restrictions Enforced (`11/11`):**
  1. Census `IND-B04` remains quarantined (`+79,959` gap, `DEMAND_USE_PROHIBITED = True`, `ind_b04_census_excluded = True`).
  2. WorldPop `1 km` remains strictly Tier 2 (`PROVISIONAL`, `0` `100 m` cols).
  3. Copernicus GLO-30 remains DSM surface, NOT bare-earth DTM (`slope` TIFFs carry no vertical datum).
  4. `APSDMA`, `APSAC VTS`, and `PMGSY DRRP` remain unmerged with correlation (`r = 0.4496–0.5443`) & shared-denominator (`terr_excl_wb_rf_km2`) disclosures intact.
  5. `in_flood_zone_mandal` remains explicitly mandal-level; missing `HTTP 499` flood/ESZ is never treated as absence of hazard.
  6. Tenure availability remains `UNAVAILABLE` (`IND-F03` permanently rejected).
  7. `legal_rule_status` stays `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` across `100%` of cells/units (`0 m` invented setbacks).
  8. Strictly cutoff-free, weight-free, score-free, rank-free, and suitability-class-free (`D13-07`, `SEP-09`).

---

## 5. Execution Safety & Open Issues Summary (`OPEN-B5-01`..`OPEN-B5-06`)

*(Detailed rows in [Stage13_Batch5_Dependency_Audit.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Stage13_Batch5_Dependency_Audit.csv), [Stage13_Batch5_Runtime_Guard_Audit.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Stage13_Batch5_Runtime_Guard_Audit.csv), and [Stage13_Batch5_Open_Issues.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch5_PreExecution_Review/Stage13_Batch5_Open_Issues.csv).)*

1. **`OPEN-B5-01` (`MODERATE` — Execution Gate):** `execution_authorized = false` in runtime config and `stage13_runtime_guards.py` lacks helper functions verifying `batch_1_DONE.json`, `batch_2_DONE.json`, and post-`AUD-B4-01` `batch_4_DONE.json` (currently validates Batch 0 manifests & Batch 3 marker only).
2. **`OPEN-B5-02` (`MODERATE` — Spec/Schema Condition):** `Batch_5_Sensitivity_Plan` leaves `03_Sensitivity/` exact filenames, column schemas, and numerical QA tolerances unlocked; must be locked cleanly in the Batch 5 authorization/script spec.
3. **`OPEN-B5-03` (`MODERATE` — Method Condition):** `SENS-01` must specify in-memory pooled reconstruction from Stage 7 CSV / Batch 1 tables while barring all reads of Stage 12B `udise_pub_*` / `udise_scr_calc` / `udise_ptr_calc`.
4. **`OPEN-B5-04` (`MINOR` — `SENS-04` Scope Condition):** Unit/boundary `ALL_TOUCHED=TRUE` DSM stats are not pre-computed in Tier-2 tables, and `dsm_elev_std_m` needs tie-preserving bivariate decile computation alongside `AUD-B4-01` `dsm_slope_mean_deg` bins.
5. **`OPEN-B5-05` (`MINOR` — `SENS-05` Audit Condition):** Enforce `AUD-B3-01` (never sum `wc21_clip_valid_area_m2`) and `AUD-B3-02` (`Batch 5` must not modify Batch 4 Parquet; `Batch 6` `IND-F04` performs border `S4` promotion after `SENS-05` QA).
6. **`OPEN-B5-06` (`MINOR` — Reporting Hygiene):** Use verified `0.348616°` zero-bias mean slope (correcting stale `0.7204` string in `VAL-08` prose), apply `AUD-B2-01` (`Evidence_Class` normalization) and `AUD-B2-02`/`03` area/density wording, and verify atomic `_tmp` + `os.replace()` staging with `batch_5_FAILED.json` fail-fast isolation.

---

**Stop Boundary Verified:** Zero `SENS-01`–`SENS-07` runs executed; zero Batch 5 markers created; all prior outputs & manifests remain unchanged.

# Stage 13 Batch 1 — Independent Scientific & Numerical Audit Report

**Audit Date:** 2026-12-10  
**Audit Scope:** Stage 13 Batch 1 Execution (`10_Stage13_Execution\v1\`) vs. Approved `v1.2` Methodology & Catalogue (`09_Stage13_Design\v1.2\`) and Raw Authoritative Source (`02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv`)  
**Audit Mode:** Strictly Read-Only Independent Recalculation (zero edits to Batch 1 production tables or Stages 1–12B)  
**Final Audit Verdict:** **`ACCEPT BATCH 1 WITH CONDITIONS`**

---

## 1. Executive Summary

An independent, from-scratch recalculation across all **`18`** Batch 1 indicators (`IND-A01`, `IND-A03`–`IND-A07`, `IND-A08a/b/c`, `IND-A09`, `IND-A10a/b/c/d`, `IND-A11a/b/c`, `IND-A12`) and all four persisted production tables (`stage13_udise_5stratum_schools.csv` [`1,818` rows × `39` cols], `stage13_udise_5stratum_units_17.csv` [`17` rows × `58` cols], `stage13_udise_5stratum_disagg_matrix.csv` [`324` rows × `53` cols], and `stage13_ind_a01_to_a12_summary.csv` [`6` rows × `33` cols]) confirms **100.0% numerical parity on every persisted value**:

- **Numerical & Spatial Parity:** Zero numerical discrepancies exceeded 4-decimal rounding tolerance (`<= 4.998e-5`) across all persisted cells in `units_17`, `disagg_matrix`, and `summary`, and zero discrepancies exceeded `1e-5` across all `1,818` rows of `schools.csv`. All `145` empty `(unit, stratum, rural_urban)` matrix cells (`n_schools == 0`) are persisted strictly as `NULL`.
- **Execution Boundary & Safeguard Integrity:** Pooled Stage 12B v2 fields (`udise_pub_*`, `udise_scr_calc`, `udise_ptr_calc`) were **never accessed (`NO`)**. Zero Batch 2–7 indicators, `IND-D02`, or `SENS-01`–`SENS-07` outputs exist (`15` total files under `10_Stage13_Execution\v1`). All Batch 0 (`4/4`), Batch 1 (`7/7`), Stage 13 Design `v1.2` (`7/7`), Stage 12B v2 (`17/17`), Stage 12A/Rev (`78/78`), and upstream Stage 9–11 integrity hashes remain intact (`569/569` verified).

However, the independent audit uncovered **2 Moderate** and **3 Minor** methodological/documentation discrepancies that preclude an unconditional acceptance verdict until addressed:

| Discrepancy ID | Indicator / Deliverable | Severity | Observed Discrepancy vs. Expected Specification |
|---|---|---|---|
| **DISC-B1-01** | `IND-A11a` (All 4 CSVs & `Lineage_Record.csv`) | **Moderate** | Catalogue (`Stage13_Indicator_Catalogue_v1.2.xlsx` row 16) & Execution Matrix (`Planned_Output_Fields`) specify **both** `Mgmt_Share(u,m)` and `Stage_Share(u,k)` across the 5 grade stages (`enr_preprimary`, `enr_primary_1_5`, `enr_upper_primary_6_8`, `enr_secondary_9_10`, `enr_higher_sec_11_12`). Persisted CSVs include only management shares; all 5 grade-stage shares were omitted while `Stage13_Batch1_Lineage_Record.csv` inaccurately lists `enr_preprimary..enr_higher_sec_11_12` as used. |
| **DISC-B1-02** | `IND-A08b` (`Execution_Report.md` & `Indicator_QA_Report.csv`) | **Moderate** | Execution & QA reports misstate `68/21 0-func schools=ZERO_FUNC_TOILET_DENOM` (corresponding to `total_*_toilet == 0`). Raw data and persisted `schools.csv` actually contain **`72` boys-applicable and `22` girls-applicable schools** with `total_*_func_toilet == 0` (`3` of the `72` boys-applicable schools — `7916738`, `8342864`, `7155204` — also have `enr_boys == 0`). Persisted CSVs are right (`72`/`22`); report prose is wrong. |
| **DISC-B1-03** | `IND-A08b` (`disagg_matrix.csv`) | **Minor** | In 2 single-sex `MGMT_4_CENTRAL_OTHER` cells (`5056` Tadikonda `9090328` Boys-only `type=1`; `5083` Kakumanu `8308419` Girls-only `type=2`; `4` rows counting `ALL_RU`+`RURAL`), the opposite-sex load column is labeled `ZERO_FUNC_TOILET_DENOM` instead of `NOT_APPLICABLE` (whereas `schools.csv` properly labels them `NOT_APPLICABLE` and `A08a`/`A08c` in `disagg_matrix.csv` label them `NULL`). |
| **DISC-B1-04** | `IND-A06`, `IND-A07`, `IND-A10a/b`, `IND-A11b/c`, `IND-A12` | **Minor** | Execution Matrix / Catalogue secondary breakdown columns (`ind_a06_rented_pct`, `ind_a06_no_bldg_n`, `ind_a07_no_wall_pct`, `code_6_8_counts`, `ind_a10a` handwash in `units_17`/`summary`, `ind_a10b_ict_upper_pct` in `units_17`/`summary`, `ind_a11c_min_rep_pct` in `summary`) were omitted from higher-level summary tables though preserved in `schools.csv` or `disagg_matrix.csv`. |
| **DISC-B1-05** | `Lineage_Record.csv` & `Execution_Report.md` | **Minor** | `Lineage_Record.csv` lists all 4 CSV filenames as `output_targets` for every indicator even where an indicator is absent from `schools.csv` (`IND-A11a`, `IND-A12`); `Execution_Report.md` line 17 contains a prose typo (`All 6 Stage 7 fields ... = 7 CSV fields`). |

---

## 2. Targeted Verification Findings (Audits 1–8)

### Audit 1 — Indicator Formula Parity (All 18 Indicators)
All persisted values across the 4 tables match independent recalculation from `Guntur_School_Master_2024_25.csv` and `feat_analysis_units_17`. Full indicator-by-indicator figures are in [Stage13_Batch1_Independent_Recalculation.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Independent_Audit/Stage13_Batch1_Independent_Recalculation.csv).

### Audit 2 — `IND-A08a/b/c` Toilet Indicators
- **Applicability denominators:** Boys `(1, 3)` = **`1,790`** (`28` Girls-only excluded as `NOT_APPLICABLE`); Girls `(2, 3)` = **`1,806`** (`12` Boys-only excluded as `NOT_APPLICABLE`). Never divided by `1,818`.
- **Reproducibility of `IND-A08b` loads:** **100% REPRODUCED.**
  - Boys load = `202,233 / 5,516 = 36.662980` → persisted **`36.6630`** (note: all `28` Girls-only schools have `enr_boys == 0`).
  - Girls load = `182,771 / 6,175 = 29.598543` → persisted **`29.5985`** (note: all `12` Boys-only schools have `enr_girls == 0`).
- **`IND-A08c` CWSN coverage:** Locked strictly to universal sex-applicable denominators (`1,790` / `1,806`; never sparse `enr_cwsn_row_present`): Boys `755 / 1,790 = 42.1788%`, Girls `711 / 1,806 = 39.3688%`. True zeros (`1,063` / `1,107`) preserved.

### Audit 3 — `IND-A09` & `IND-A10d` Dual Denominators
- `IND-A09`: Persisted in strictly separate columns `ind_a09_ramp_deficit_all_pct` (`140 / 1,818 = 7.7008%`) and `ind_a09_handrail_deficit_cond_pct` (`490 / 1,678 = 29.2014%`) with `140` `NOT_APPLICABLE` rows and integer counts (`ind_a09_n_all`, `ind_a09_n_ramp_present`, `ind_a09_n_handrail_na`). Never blended.
- `IND-A10d`: Persisted in strictly separate columns `ind_a10d_no_pg_all_pct` (`108 / 1,818 = 5.9406%`) and `ind_a10d_no_alt_pg_cond_pct` (`8 / 108 = 7.4074%`) with `1,710` `NOT_APPLICABLE` rows (plus `5076` Duggirala persisted as `NOT_APPLICABLE` in `units_17.csv` because `n_no_pg = 0`). Never blended.

### Audit 4 — `IND-A10c` & `IND-A11c` Safeguards
- **`IND-A10c`:** Higher-secondary eligibility (`highclass >= 11`) = **`188`** schools (`1,630` lower-grade schools strictly `NOT_APPLICABLE`); codes `(3, 4)` = `10 + 18 = 28`; `28 / 188 = 14.893617%` → **`14.8936%`** strictly reproduced.
- **`IND-A11c`:** Restricted `row_present` counts confirmed exact: BPL `1,817` (`1` omitted in `5054` Tadepalle, matching `feat_analysis_units_17.bpl_missing_row_count = 1`), Minority `1,428` (`390` omitted), CWSN `950` (`868` omitted). Zero rows were silently zero-filled (`PROVISIONAL_ROW_OMITTED` persisted in `schools.csv`). Denominators use restricted `row_present` enrolment (`384,965` BPL, `333,735` Minority, `244,619` CWSN), never `385,004` or `1,818`.

### Audit 5 & 6 — Five Management Strata, 17 Analysis Units, `IND-A01` & `IND-A03`
- Partitioning across all `1,818` schools (`385,004` enrolment, `15,878` classrooms, `13,927` teachers) and all `17` analysis units (`GNT_EW` = `589` schools = `241` Guntur East + `348` Guntur West) reconciles **100%** against `Guntur_School_Master_2024_25.csv` and `feat_analysis_units_17`. See [Stage13_Batch1_Management_Strata_Audit.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Independent_Audit/Stage13_Batch1_Management_Strata_Audit.csv).
- Diagnostic benchmark check confirms Stage 12B pooled public (`{1,2,3,4,90,92,98}`, `1,088` schools, SCR `20.2311`, PTR `18.8295`) was strictly avoided in favor of clean Govt/Local Body (`{1,2,3}`, `982` schools, SCR `19.7205`, PTR `17.8716`) vs. Govt-Aided (`{4}`, `90` schools, SCR `22.1710`, PTR `28.5359`) vs. Private Unaided (`{5}`, `730` schools, SCR `26.0998`, PTR `33.1998`).

### Audit 7 — `IND-A12` Area Denominators
- District sums: `poly_area_km2 = 2416.0564`, `terr_excl_wb_km2 = 2303.1609`, `terr_excl_wb_rf_km2 = 2292.8703` km² (`poly >= terr_wb >= terr_wbrf > 0` across all `17` units).
- Tadepalle (`5054`) shift verified: `+44.4300%` increase from full polygon (`79.4589` km²) to `terr_excl_wb_rf_km2` (`55.0155` km²).
- District enrolment density (`385,004 / 2292.8703 = 167.9136` /km²) and school density (`1,818 / 2292.8703 = 0.7929` /km²) match `100%`, exclude Census counts, and explicitly frame values as institutional attendance concentration.

### Audit 8 — Source Integrity & Execution Boundary
- Verified untouched: Stage 13 Batch 1 (`7/7`), Batch 0 (`4/4` + `_markers/batch_0_DONE.json`), Design `v1.2` (`7/7`), Execution Plan (`4/4`), Runtime Guards (`5/5`), Stage 12B v2 (`17/17`), Stage 12A/Rev (`78/78`), and `569/569` Batch 0 integrity entries (noting `3` external boundary `.gpkg` files live in `C:\Users\monoj kumar\Documents\` as recorded in `Stage9B_SHA256_Manifest.csv`).
- Zero Batch 2–7, `IND-D02`, or `SENS-01`–`SENS-07` outputs exist.

---

## 3. Conditions for Unconditional Closure (`ACCEPT BATCH 1 WITH CONDITIONS`)

Persisted Batch 1 numerical tables are **arithmetically sound (`0` value errors across all persisted cells)** and preserve all required safeguards. **Before final Stage 13 synthesis (`Batch 7`)—or via an authorized Batch 1 v1.1 supplemental patch—complete these four remediation conditions:**

1. **[DISC-B1-01 — Moderate]:** Materialize the five approved `IND-A11a` grade-stage enrolment share columns (`enr_preprimary`, `enr_primary_1_5`, `enr_upper_primary_6_8`, `enr_secondary_9_10`, `enr_higher_sec_11_12` shares of `enr_total`) at District / 17-Unit / Disagg-Matrix levels, or obtain explicit supervisor waiver narrowing `IND-A11a` to management shares only.
2. **[DISC-B1-02 — Moderate]:** Correct the QA/Execution report text (`68/21` → **`72/22`** `total_*_func_toilet == 0` counts matching the persisted `schools.csv` data).
3. **[DISC-B1-03 — Minor]:** Update `stage13_udise_5stratum_disagg_matrix.csv` so single-sex empty strata (`5056` `MGMT_4` girls & `5083` `MGMT_4` boys) report `NOT_APPLICABLE` instead of `ZERO_FUNC_TOILET_DENOM` / `NULL` for `IND-A08a/b/c`.
4. **[DISC-B1-04 & DISC-B1-05 — Minor]:** Optionally expose `IND-A06` (`rented_pct`, `no_bldg_n`) and `IND-A07` (`no_wall_pct`, `code_6_8`) sub-columns in `units_17`/`summary`, restrict `Lineage_Record.csv` `output_targets` per indicator to actual populated tables, and correct the `Execution_Report.md` line 17 count typo.

*(Note: Batch 2 `IND-B01..B04` calculations do **not** depend on `IND-A11a` grade-stage shares, only on `enr_total` which is 100% verified; thus this independent audit does not require blocking Batch 2 authorization if the supervisor elects to fold Condition 1–4 remediation into a targeted Batch 1 patch or before Batch 7 closure.)*

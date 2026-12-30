# Stage 13 Batch 1 — Independent Post-Correction Re-Audit Report

**Audit Date:** 2026-12-10  
**Audit Type:** Strictly Read-Only Independent Post-Correction Re-Audit (zero edits to production, design, original audit, or correction deliverables)  
**Final Verdict:** **`ACCEPT BATCH 1 WITH REMAINING CONDITIONS`** *(non-blocking minor schema/sentinel items only; all `5` original conditions `DISC-B1-01`–`DISC-B1-05` are verified **CLOSED** and `100.0%` of persisted numerical outputs match independent scratch recalculation)*

---

## 1. Verification Results (`A` through `F`)

### A. `DISC-B1-01` — `IND-A11a` Grade-Stage Enrolment Shares
- **Exhaustive Recalculation (`PASS`):** Independently reconstructed all five grade-stage enrolment shares from [Guntur_School_Master_2024_25.csv](file:///C:/Guntur_School_Research/02_Processed_Data/v2_verified/Guntur_School_Master_2024_25.csv) (`1,818` schools; `385,004` total enrolment):
  - Pre-primary (`enr_preprimary`): `27,030 / 385,004` = **`7.0207%`**
  - Primary 1–5 (`enr_primary_1_5`): `134,323 / 385,004` = **`34.8887%`**
  - Upper Primary 6–8 (`enr_upper_primary_6_8`): `96,145 / 385,004` = **`24.9725%`**
  - Secondary 9–10 (`enr_secondary_9_10`): `62,375 / 385,004` = **`16.2011%`**
  - Higher Secondary 11–12 (`enr_higher_sec_11_12`): `65,131 / 385,004` = **`16.9170%`**
- **Tier-2 Parity (`PASS`):** Verified across all **`17`** `units_17.csv` rows (`max diff <= 4.998e-5`), all **`324`** `disagg_matrix.csv` rows (`145` empty unit-stratum cells preserved strictly as `NULL`; `max diff <= 5.000e-5`), and all **`6`** `summary.csv` stratum rows (`max diff <= 4.998e-5`). Five stage percentages reconcile to `100.0%` (`max sum error = 0.000100%`).
- **Critical Question — Is `IND-A11a` required in `schools.csv`?**
  - In [Stage13_Indicator_Catalogue_v1.2.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/v1.2/Stage13_Indicator_Catalogue_v1.2.xlsx) Row `16` (`IND-A11a`), `Spatial_Resolution` states `Analysis Unit (17) & School (1,818 UDISE+)`, whereas the formal **`Formula`** specifies Tier-2 aggregation `Mgmt_Share(u,m) = 100 * sum_{s in u,m} enr_total(s) / enr_total(u)` and `Stage_Share(u,k) = 100 * sum_{s in u} enr_stage_k(s) / enr_total(u)`.
  - Neither [Stage13_Methodology_Design_v1.2.md](file:///C:/Guntur_School_Research/09_Stage13_Design/v1.2/Stage13_Methodology_Design_v1.2.md) (`L19, L33–L34`) nor [Stage13_43_Indicator_Execution_Matrix.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Execution_Plan/v1/Stage13_43_Indicator_Execution_Matrix.xlsx) (Row `16`, `Planned_Output_Fields: ind_a11a_enr_mgmt_share_pct; ind_a11a_enr_stage_share_pct; enr_total`) mandates `ind_a11a_*` columns inside `schools.csv` specifically, and the Supervisor Targeted Correction explicitly preserved [stage13_udise_5stratum_schools.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/01_Tier1_2_Tables/stage13_udise_5stratum_schools.csv) untouched (`832af020...`) while targeting Tier-2 outputs (`units_17`, `disagg_matrix`, `summary`). **Conclusion:** Omitting `IND-A11a` from `schools.csv` is **validly deferred under the Tier-2 unit formula `(u)` and authorization scope**, with [Stage13_Batch1_Lineage_Record.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Stage13_Batch1_Lineage_Record.csv) cleanly reflecting the actual 3 output files.

### B. `DISC-B1-02` — `IND-A08b` Zero-Functional-Toilet Counts
- **Verified Directly from Raw CSV (`PASS`):** Among applicable schools, **`72`** Boys-applicable (`school_type IN {1,3}`) and **`22`** Girls-applicable (`school_type IN {2,3}`) schools have `total_*_func_toilet == 0`, distinct from zero *total* toilets (`68` Boys / `21` Girls with `total_*_toilet == 0`).
- **Consistency & `0-enr_boys` Edge Case (`PASS`):** Both [Stage13_Batch1_Execution_Report.md](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Stage13_Batch1_Execution_Report.md) (lines 14 & 32) and [Stage13_Batch1_Indicator_QA_Report.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Stage13_Batch1_Indicator_QA_Report.csv) (row `IND-A08b`) consistently state `72/22` vs `68/21`. All `3` Boys-applicable zero-functional schools that also have `enr_boys == 0` (`7916738`, `8342864`, `7155204`) remain cleanly persisted as `ZERO_FUNC_TOILET_DENOM` in `schools.csv` (`0/0` NaN avoided).

### C. `DISC-B1-03` — `IND-A08b` Opposite-Sex Empty-Stratum Applicability
- **Verified Exact 4-Cell Fix (`PASS`):** `5056` Tadikonda `MGMT_4_CENTRAL_OTHER` (`ALL_RU` & `RURAL`, `ind_a08b_girls_pupil_toilet`) and `5083` Kakumanu `MGMT_4_CENTRAL_OTHER` (`ALL_RU` & `RURAL`, `ind_a08b_boys_pupil_toilet`) are strictly **`NOT_APPLICABLE`**.
- **No Collateral Alteration (`PASS`):** `5078` Tenali `MGMT_2_GOVT_AIDED` `RURAL` (`ind_a08a_boys_app_n = 1`, `ind_a08a_girls_app_n = 1`) remains **`ZERO_FUNC_TOILET_DENOM`**; all `145` empty matrix rows remain strictly **`NULL`** across all `65` columns. *(Residual minor note: the paired `ind_a08a_*_cov_pct` and `ind_a08c_*_cwsn_cov_pct` cells on those same `5056`/`5083` `MGMT_4` rows, as well as `MGMT_4`/`MGMT_5` zero-conditional-denominator cells in `summary.csv`, retain `NULL` instead of `NOT_APPLICABLE`.)*

### D. `DISC-B1-04` — Planned Tier-2 Field Completeness
Full classification across all 18 Batch 1 indicators is recorded in [Stage13_Batch1_Post_Correction_Specification_Crosswalk.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Post_Correction_Independent_Audit/Stage13_Batch1_Post_Correction_Specification_Crosswalk.csv). Key findings:
- **Present and Validated:** Every newly added field (`IND-A06` `rented_pct`/`no_bldg_n`, `IND-A07` `no_wall_pct`/`code6`/`code8`, `IND-A09` integer counts in `summary`, `IND-A10a` handwash in `units_17`/`summary`, `IND-A10b` `contradiction_pct`/`ict_upper_pct`, `IND-A10c` `n_na` in `summary`, `IND-A10d` integer counts in `summary`, `IND-A11a` 5 stage shares, `IND-A11b` `sc`/`st`/`obc`/`scst`, `IND-A11c` missing `summary` columns, `IND-A12` `poly`/`terr_wb` variants) is **100% present and exact** against raw data.
- **Minor Remaining Gaps Identified (Non-Blocking):**
  1. **`IND-A10c` (`phy_lab_cond` codes `1..4`):** Catalogue Row `14` `Formula` states `(reporting condition codes 1..4 separately)` (`137` / `23` / `10` / `18`), whereas Execution Matrix Row `14` `Planned_Output_Fields` specified only `{deficit_pct, n_hs_applicable, n_na}`. The Targeted Correction Crosswalk cited small sample size (`n=188`); **under `v1.2`, small sample size alone is an `Expected_Limitations` caveat, NOT an authorized omission rule**. Because `n=188` code counts are directly computable from Stage 7 CSV, this should be closed in a descriptive annex or Batch 7 table if strict Catalogue Formula symmetry is required.
  2. **Auxiliary Component Sums in Execution Matrix:** `IND-A04` (`regular_sum; contract_sum; part_time_sum`), `IND-A05` (`minor_sum; major_sum`), and `IND-A08c` (`func_cwsn_sums`) appear in Execution Matrix `Planned_Output_Fields` (Rows 4, 5, 10) and were verified in QA checks, but were not added as separate Tier-2 count columns alongside the validated ratios.

### E. `DISC-B1-05` — Lineage & Metadata Consistency
- **Lineage Targets (`PASS`):** Programmatic comparison across all `18` rows of [Stage13_Batch1_Lineage_Record.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Stage13_Batch1_Lineage_Record.csv) against actual CSV columns confirms **`18/18` exact target-table matches** (`IND-A11a` -> 3 Tier-2 files; `IND-A12` -> `units_17` & `summary`; all others -> 4 files).
- **Execution & QA Reports (`PASS`):** Line 17 of `Stage13_Batch1_Execution_Report.md` accurately reads `"All 7 Stage 7 fields noted in FIN-D01..."`, and `IND-A08b`/`IND-A11a`/`IND-A12` entries match across Execution Report, QA Report, and Correction Crosswalk.

### F. Integrity, Preservation & Boundary
- **Protected Assets Untouched (`PASS`):** `Guntur_School_Master_2024_25.csv` (`428b4029...`), `Guntur_Stage12B_Prepared_v2.gpkg` (`74b113c8...`), `stage13_udise_5stratum_schools.csv` (`832af020...`), `Stage13_Batch0_SHA256_Manifest.csv` (`4/4 PASS`), `Stage13_Design_v1.2_SHA256_Manifest.csv` (`7/7 PASS`), `Stage12B_v2_SHA256_Manifest.csv` (`17/17 PASS`), `Stage13_Batch1_Independent_Audit_SHA256.csv` (`4/4 PASS`), and `Stage13_Batch1_Correction_SHA256_Manifest.csv` (`3/3 PASS`) all verified intact.
- **Original Batch 1 Values Unchanged (`PASS`):** `0` unintended edits across all pre-existing numeric cells (`units_17`: `17×58`, `disagg_matrix`: `324×53` minus the `4` `DISC-B1-03` cells, `summary`: `6×33`).
- **Batch 1 Boundary Preserved (`PASS`):** `0` Batch 2–7 or `SENS-01`–`SENS-07` files exist under `10_Stage13_Execution\v1`.

---

## 2. Final Verdict Justification: **`ACCEPT BATCH 1 WITH REMAINING CONDITIONS`**

All **five** conditions raised in the first Independent Audit (`DISC-B1-01` through `DISC-B1-05`) are **verified closed**, all `32` files in Batch 0/1 pass SHA-256 integrity, and **every single persisted numeric value (`0` math failures across >30,000 cells)** is scientifically exact. Verdict is set to **`ACCEPT BATCH 1 WITH REMAINING CONDITIONS`** (non-blocking) solely because three minor residual specification/sentinel items remain documented for closure before final Stage 13 (`Batch 7`) packaging:
1. Materialize `IND-A10c` `phy_lab_cond` code `1..4` counts (`137`/`23`/`10`/`18`) in a Stage 13 descriptive annex or Tier-2 supplement (small `n=188` is a caveat, not an omission justification).
2. Either emit auxiliary raw numerator sums (`IND-A04` `regular/contract/part_time`, `IND-A05` `minor/major`, `IND-A08c` `func_cwsn`) listed in `Execution Matrix` `Planned_Output_Fields` or formally waive them as redundant with verified percentages + `schools.csv`.
3. Standardize empty-denominator sentinel text (`NULL` vs `NOT_APPLICABLE`) on the 2 conditional `summary.csv` cells (`MGMT_4` `A10d`, `MGMT_5` `A10c`) and 4 `disagg_matrix.csv` `A08a`/`A08c` cells (`5056`/`5083` `MGMT_4`).

*(Note: None of these three remaining minor conditions affect any downstream Batch 2–6 calculation; Batch 2 authorization remains strictly at the discretion of the research supervisor and is NOT granted by this audit.)*

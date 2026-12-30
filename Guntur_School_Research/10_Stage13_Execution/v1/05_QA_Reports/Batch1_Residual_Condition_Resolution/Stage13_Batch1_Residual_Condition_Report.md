# Stage 13 Batch 1 — Residual Condition Resolution Report

**Date:** 2026-12-10  
**Scope:** Strictly Read-Only Specification & Sentinel Investigation of the three non-blocking items noted in [Stage13_Batch1_Post_Correction_Independent_Audit_Report.md](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Post_Correction_Independent_Audit/Stage13_Batch1_Post_Correction_Independent_Audit_Report.md).  
**Protection Confirmation:** Zero modifications made to Stage 7 CSV, Stage 12B v2 GPKG, Stage 13 Design `v1.2`, any of the four Batch 1 production CSVs, `Batch 0`, or prior audit/correction deliverables. Batch 2 not started.

---

## Executive Summary of Resolutions

| Investigation | Scope | Core Finding | Recommended Disposition |
|---|---|---|---|
| **Investigation 1 — Sentinel Consistency** | `IND-A08a`, `A08c`, `A10c`, `A10d` | `NULL` means empty slice (`n_schools == 0`); `NOT_APPLICABLE` means `n_schools > 0` with `0` applicable schools; `ZERO_FUNC_TOILET_DENOM` means `app_n >= 1` with `0` functional toilets. `10` cells (`8` in `disagg_matrix` `A08a`/`A08c` on `5056`/`5083` `MGMT_4`; `2` in `summary.csv` `MGMT_5` `A10c` / `MGMT_4` `A10d`) use `NULL` inconsistently with sibling tables/columns. | **`TARGETED PATCH REQUIRED`** *(10-cell non-numeric string alignment only)* |
| **Investigation 2 — `IND-A10c` Condition Codes `1–4`** | `IND-A10c` (`phy_lab_cond`) | Explicit **document conflict**: Catalogue Row `14` `Formula` & `Numerator` state `(reporting condition codes 1..4 separately)`, whereas Execution Matrix Row `14` `Planned_Output_Fields` specifies only 3 columns (`deficit_pct`, `n_hs_applicable`, `n_na`) and Methodology Design `v1.2` does not specify separate code `1..4` outputs or small-n suppression. Raw Stage 7 counts `{1: 137, 2: 23, 3: 10, 4: 18}` (sum = `188`) verified 100%. | **`FORMAL SPECIFICATION DECISION REQUIRED`** |
| **Investigation 3 — Auxiliary Sums** | `IND-A04`, `IND-A05`, `IND-A08c` | `regular_sum` (`11,921`), `contract_sum` (`1,564`), `part_time_sum` (`442`), `minor_sum` (`402`), `major_sum` (`272`), and `func_cwsn_sums` (`1,290` / `1,233`) originate verbatim from Catalogue `Validation_Procedure` QA invariants (`func_cwsn_sums` is not even the numerator of `IND-A08c`). Execution Matrix copied them as shorthand tokens into `Planned_Output_Fields` without table destinations. | **`CLOSE — no production change required`** |

---

## Investigation 1 — Sentinel Consistency (`IND-A08a`, `IND-A08c`, `IND-A10c`, `IND-A10d`)

### Approved Three-Way Sentinel Taxonomy
1. **`NULL`:** No schools exist in the aggregation cell (`n_schools == 0`, specifically the `145` empty `(unit, stratum, rural_urban)` combinations in `stage13_udise_5stratum_disagg_matrix.csv`). Supported by Catalogue `Missing_Data_Treatment` (`"empty (unit, stratum) cells kept NULL"`).
2. **`NOT_APPLICABLE`:** Schools exist (`n_schools > 0`), but zero schools satisfy the indicator's eligibility denominator (`n_app == 0`). Consistent across `schools.csv` (`28` Boys-only/`12` Girls-only `A08a`/`b`/`c`, `1,630` `A10c`, `1,710` `A10d`), `units_17.csv` (`5076` Duggirala `A10d`), and `disagg_matrix.csv` (`50` `A10c` rows, `86` `A10d` rows, `4` `A08b` cells patched under `DISC-B1-03`).
3. **`ZERO_FUNC_TOILET_DENOM`:** Applicable schools exist (`n_app >= 1`), but functional toilet denominator sum `== 0` (`IND-A08b` only: `72` Boys / `22` Girls schools in `schools.csv`; `5078` Tenali `MGMT_2` `RURAL` in `disagg_matrix.csv`).

### Exact List of `10` Inconsistent Cells (`TARGETED PATCH REQUIRED`)
See [Stage13_Batch1_Sentinel_Adjudication.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Residual_Condition_Resolution/Stage13_Batch1_Sentinel_Adjudication.csv):
- **In `stage13_udise_5stratum_disagg_matrix.csv` (`8` cells across `4` rows — violates Catalogue Rows 8 & 10 & disagrees with sibling column `IND-A08b`):**
  1. `5083 | MGMT_4_CENTRAL_OTHER | ALL_RU` (`n_schools=1`, Boys `app_n=0`): `ind_a08a_boys_cov_pct = NULL`, `ind_a08c_boys_cwsn_cov_pct = NULL` → recommend **`NOT_APPLICABLE`**.
  2. `5083 | MGMT_4_CENTRAL_OTHER | RURAL` (`n_schools=1`, Boys `app_n=0`): `ind_a08a_boys_cov_pct = NULL`, `ind_a08c_boys_cwsn_cov_pct = NULL` → recommend **`NOT_APPLICABLE`**.
  3. `5056 | MGMT_4_CENTRAL_OTHER | ALL_RU` (`n_schools=1`, Girls `app_n=0`): `ind_a08a_girls_cov_pct = NULL`, `ind_a08c_girls_cwsn_cov_pct = NULL` → recommend **`NOT_APPLICABLE`**.
  4. `5056 | MGMT_4_CENTRAL_OTHER | RURAL` (`n_schools=1`, Girls `app_n=0`): `ind_a08a_girls_cov_pct = NULL`, `ind_a08c_girls_cwsn_cov_pct = NULL` → recommend **`NOT_APPLICABLE`**.
- **In `stage13_ind_a01_to_a12_summary.csv` (`2` cells — Catalogue Rows 14 & 15 allow `"NULL / NOT_APPLICABLE"`, but disagrees with `disagg_matrix.csv` for the identical district strata):**
  5. `MGMT_5_UNRECOGNIZED` (`n_schools=11`, `ind_a10c_n_hs_applicable=0`): `ind_a10c_hs_phy_lab_deficit_pct = NULL` (while `disagg_matrix` `DISTRICT_18_GUNTUR | MGMT_5 | ALL_RU` is `NOT_APPLICABLE`) → recommend **`NOT_APPLICABLE`**.
  6. `MGMT_4_CENTRAL_OTHER` (`n_schools=5`, `ind_a10d_n_no_pg=0`): `ind_a10d_no_alt_pg_cond_pct = NULL` (while `disagg_matrix` `DISTRICT_18_GUNTUR | MGMT_4 | ALL_RU` is `NOT_APPLICABLE`) → recommend **`NOT_APPLICABLE`**.

---

## Investigation 2 — `IND-A10c` Condition Codes `1–4`

- **Verified Raw Stage 7 Counts (`highclass >= 11`, `n=188`, `1,630` `highclass < 11`):**
  - `phy_lab_cond == 1`: **`137`** (`72.8723%`)
  - `phy_lab_cond == 2`: **`23`** (`12.2340%`)
  - `phy_lab_cond == 3`: **`10`** (`5.3191%`)
  - `phy_lab_cond == 4`: **`18`** (`9.5745%`)
  - Total = `137 + 23 + 10 + 18 = 188` (`100%` verified against both `phy_lab_cond` and `ind_phy_lab_applicable`).
- **Explicit Document Conflict (`FORMAL SPECIFICATION DECISION REQUIRED`):**
  1. [Stage13_Indicator_Catalogue_v1.2.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/v1.2/Stage13_Indicator_Catalogue_v1.2.xlsx) Row `14` `Formula` states `(reporting condition codes 1..4 separately)` and `Numerator` states `(code breakdown tracked)` (supporting **Interpretation 1: Mandatory persisted** or **Interpretation 2: Optional diagnostic**), while `Expected_Limitations` cites `Small sample size` strictly as an interpretive caveat (NOT an omission rule).
  2. [Stage13_43_Indicator_Execution_Matrix.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Execution_Plan/v1/Stage13_43_Indicator_Execution_Matrix.xlsx) Row `14` `Planned_Output_Fields` specifies strictly `ind_a10c_hs_phy_lab_deficit_pct; ind_a10c_n_hs_applicable; ind_a10c_n_na` (omitting discrete code `1..4` columns), and `Mandatory_QA_Checks` checks `ind_phy_lab_applicable.notna().sum() == 188`.
  3. [Stage13_Methodology_Design_v1.2.md](file:///C:/Guntur_School_Research/09_Stage13_Design/v1.2/Stage13_Methodology_Design_v1.2.md) Line `18` treats `IND-A10c` only as `HS Physics Lab (n=188)` without defining discrete code `1..4` column names.
  - Because choosing between persisted outputs (`Interpretation 1`) and optional/QA breakdown (`Interpretation 2/3`) resolves a genuine v1.2 document mismatch, a formal supervisor ruling is required (note: if persisted outputs are elected, codes `1..4` can be added directly without touching existing numbers).

---

## Investigation 3 — Auxiliary Sums (`IND-A04`, `IND-A05`, `IND-A08c`)

Evidence in [Stage13_Batch1_Specification_Conflict_Register.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Residual_Condition_Resolution/Stage13_Batch1_Specification_Conflict_Register.csv) confirms all six tokens trace directly to pre-aggregation **QA-only reconciliation checks** in `Stage13_Indicator_Catalogue_v1.2.xlsx` (`Validation_Procedure`):
- **`IND-A04` (`regular_sum` = `11,921`, `contract_sum` = `1,564`, `part_time_sum` = `442`):** Source fields `regular`, `contract`, `part_time` (`Stage 7 CSV`); intended in Catalogue Row `4` `Validation_Procedure` (`regular + contract + part_time == total_tch` across `1,818` rows). Neither `Catalogue` `Formula` nor `Methodology Design v1.2` requires persisting those 3 integer counts separately at Tier 2.
- **`IND-A05` (`minor_sum` = `402`, `major_sum` = `272`):** Source fields `classrooms_needs_minor_repair`, `classrooms_needs_major_repair` (`Stage 7 CSV`); intended in Catalogue Row `5` `Validation_Procedure` (`good + minor + major == ind_classrooms_condition_sum == 15,878`). Already represented via `ind_a05_cls_repair_pct` and `ind_a05_cls_major_pct` + `cls_sum`.
- **`IND-A08c` (`func_cwsn_sums` = `1,290` boys / `1,233` girls):** Source fields `func_boys_cwsn_friendly`, `func_girls_cwsn_friendly` on applicable schools (`Stage 7 CSV`); intended strictly in Catalogue Row `10` `Validation_Procedure` (`reconciles to Stage 11A`). Crucially, `1,290` / `1,233` are stall sums—**not** even the numerator of `IND-A08c` (which is school count `>= 1`: `755` / `711`)—proving that `Execution Matrix` `Planned_Output_Fields` contained QA/component descriptor shorthand rather than mandatory schema columns. **Disposition: `CLOSE — no production change required`.**

---

**Audit stopped cleanly per authorization. Zero production files changed; Batch 2 remains unauthorized.**

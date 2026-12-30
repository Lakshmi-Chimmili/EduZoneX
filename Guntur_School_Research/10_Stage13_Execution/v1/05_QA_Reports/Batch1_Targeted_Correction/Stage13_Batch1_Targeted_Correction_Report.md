# Stage 13 Batch 1 — Targeted Correction Execution Report

**Date:** 2026-12-10  
**Authorization:** Supervisor Targeted Correction Authorization (`ACCEPT BATCH 1 WITH CONDITIONS` — `DISC-B1-01`..`DISC-B1-05`)  
**Scope Guard:** Scoped strictly to `DISC-B1-01` through `DISC-B1-05`. Zero Batch 2–7 or sensitivity runs executed; Stage 7 source, Stage 12B v2, Design `v1.2`, `Batch 0`, `stage13_udise_5stratum_schools.csv`, and `Batch1_Independent_Audit` preserved untouched.  
**Final Status:** **`BATCH 1 CORRECTIONS COMPLETE — READY FOR INDEPENDENT RE-AUDIT`**

---

## 1. Corrections Applied (`DISC-B1-01`–`DISC-B1-05`)

1. **`DISC-B1-01` (`IND-A11a` Grade-Stage Enrolment Shares Added):**
   - Materialized `ind_a11a_preprimary_pct`, `ind_a11a_primary_1_5_pct`, `ind_a11a_upper_primary_6_8_pct`, `ind_a11a_secondary_9_10_pct`, and `ind_a11a_higher_sec_11_12_pct` in `stage13_udise_5stratum_units_17.csv` (`17` rows), `stage13_udise_5stratum_disagg_matrix.csv` (`324` rows, `145` empty cells `NULL`), and `stage13_ind_a01_to_a12_summary.csv` (`6` rows) directly from `Guntur_School_Master_2024_25.csv`.
   - Verified `100.0000%` reconciliation across all populated units/strata/cells (`max sum error <= 0.0002%`; District `ALL_STRATA`: Pre-primary `7.0207%`, Primary 1–5 `34.8887%`, Upper Primary 6–8 `24.9725%`, Secondary 9–10 `16.2011%`, Higher Sec 11–12 `16.9170%`).

2. **`DISC-B1-02` (`IND-A08b` Zero-Functional-Toilet Count Text):**
   - Corrected `Stage13_Batch1_Execution_Report.md` (lines 14 & 32) and `Stage13_Batch1_Indicator_QA_Report.csv` (row `IND-A08b`) from `68/21` to **`72` Boys-applicable and `22` Girls-applicable schools** (`total_*_func_toilet == 0`), explicitly distinguishing them from zero *total* toilets (`68/21`) and noting the `3` Boys-applicable schools where `enr_boys == 0`.

3. **`DISC-B1-03` (`IND-A08b` Opposite-Sex Empty-Stratum Cells):**
   - Corrected exact **4 cells** in `stage13_udise_5stratum_disagg_matrix.csv` from `ZERO_FUNC_TOILET_DENOM` to **`NOT_APPLICABLE`**: `5056` Tadikonda (`MGMT_4_CENTRAL_OTHER`, `ALL_RU` & `RURAL`, `ind_a08b_girls_pupil_toilet`, `ind_a08a_girls_app_n=0`) and `5083` Kakumanu (`MGMT_4_CENTRAL_OTHER`, `ALL_RU` & `RURAL`, `ind_a08b_boys_pupil_toilet`, `ind_a08a_boys_app_n=0`). Preserved valid `5078` Tenali `MGMT_2` `RURAL` (`app_n=1`) as `ZERO_FUNC_TOILET_DENOM`.

4. **`DISC-B1-04` (Tier-2 Planned Breakdown Fields Added & Deferred Dispositions Documented):**
   - **Added planned & computable fields:** `IND-A06` (`ind_a06_rented_pct`, `ind_a06_no_bldg_n`), `IND-A07` (`ind_a07_no_wall_pct`, `ind_a07_code6_others_n`, `ind_a07_code8_under_const_n`), `IND-A09` (`ind_a09_n_all`, `ind_a09_n_ramp_present`, `ind_a09_n_handrail_na` to `summary`), `IND-A10a` (`ind_a10a_no_hw_toilet_pct`, `ind_a10a_no_hw_meal_pct` to `units_17` & `summary`), `IND-A10b` (`ind_a10b_contradiction_pct`, `ind_a10b_ict_upper_pct`), `IND-A10c` (`ind_a10c_n_na` to `summary`), `IND-A10d` (`ind_a10d_n_all`, `ind_a10d_n_no_pg`, `ind_a10d_n_alt_na` to `summary`), `IND-A11b` (`sc_pct`, `st_pct`, `obc_pct`, `scst_pct`), `IND-A11c` (`bpl_omit_n`, `min_rep_pct`, `min_omit_n`, `cwsn_omit_n` to `summary`), and `IND-A12` (`sch_poly_km2`, `sch_terr_wb_km2`, plus `enr_poly_km2`, `enr_terr_wb_km2` in `summary`).
   - **Documented deferred / source-limited items in [Stage13_Batch1_Correction_Field_Crosswalk.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Targeted_Correction/Stage13_Batch1_Correction_Field_Crosswalk.csv):** `urinal_*` trough load (excluded by `v1.2` formula), `IND-A10c` code `1..4` Tier-2 split (deferred due to sparse `n=188`), and `IND-A11a`/`A12` omission from Tier-1 `schools.csv` (unit-level constructs).

5. **`DISC-B1-05` (Lineage & Report Metadata):**
   - Updated `Stage13_Batch1_Lineage_Record.csv` (`IND-A11a` -> `units_17; disagg_matrix; summary`; `IND-A12` -> `units_17; summary`) and corrected `Stage13_Batch1_Execution_Report.md` line 17 count typo (`"All 6 ... = 7 CSV fields"` → `"All 7 CSV fields"`).

---

## 2. File Change & SHA-256 Integrity Ledger (Backups Stored in `_backups/`)

| File Name | Before Size | Before SHA-256 | After Size | After SHA-256 |
|---|---:|---|---:|---|
| `stage13_udise_5stratum_units_17.csv` | 8131 | `87d2c87334991eba5f50418e4c0e732b1b10dd17191f6e0b6546753dc3674cc3` | 10701 | `f25156880edf6b4eac01adc0fe8544c6f3aef745fae3a3713e573701c5a2e79a` |
| `stage13_udise_5stratum_disagg_matrix.csv` | 103757 | `03a980336ddaaa96b23c6c8f79cd18520188dd90afb4f791a2581335eaf32eb1` | 125972 | `235477de955ae68549060a09b7bd127f3b33bc4d57d6f47562bd161105ddd7ba` |
| `stage13_ind_a01_to_a12_summary.csv` | 2186 | `29dd8ec9392776feaff26274d2b26961b8cb085a2ff7c0c54292767028715fb9` | 4026 | `ec6c734e0d01dd85cc5b80993d1d5929d11292683922132c16b1d229d59d8183` |
| `Stage13_Batch1_Indicator_QA_Report.csv` | 8416 | `acbe5ed25b96b0641eb779339227360aedec447a400e57d00114a9ca1e955758` | 8720 | `931c609f720e349377ec2fb7ace019c6070e5287ab6db0f834adf9bb6a4dde4f` |
| `Stage13_Batch1_Execution_Report.md` | 5619 | `3b8fa4999d134e2ef9ae1e2b95f4d7316a8f27d1228ff7eb798cb8cc0c7ae5ed` | 6486 | `cf8233571051b87256a8e0683f9bc6a94415e5d8ccca73da826a67230493b017` |
| `Stage13_Batch1_Lineage_Record.csv` | 6792 | `12ef4ad12256af814c8b01a7eb263dca4cb362c0aa0d9b52cd598397d4261009` | 6738 | `1f2a99f6ae4368a312a3b3d2be42ce1db1481c4b36c88ffa66149fbb2c440138` |
| `Stage13_Batch1_SHA256_Manifest.csv` | 3507 | `3ce013c257b5971463f46d3289949c5776d15b86924040d64906b55bb3691752` | 3599 | `79984c10123b1b98727f0fa811a383d0ea81b091a59325f7fffa4f3d0aa3022c` |
| `batch_1_DONE.json` | 2031 | `a2ec7458f57815f73624d5570cc00b287b661cd065415e762311d00fd026edfd` | 2234 | `31cebb4d5b9572f56e08ccfcc78d2c4e8a549182fae5b5a857d134d546b533a3` |

- **Protected Unchanged Files Verified (`PASS`):** `Guntur_School_Master_2024_25.csv` (`428b4029...`), `Guntur_Stage12B_Prepared_v2.gpkg` (`74b113c8...`), `stage13_udise_5stratum_schools.csv` (`832af020...`), `Stage13_Batch0_SHA256_Manifest.csv` (`15984e2a...`), and `Stage13_Batch1_Independent_Audit_SHA256.csv` (`713cdc02...`).

---

## 3. Post-Correction Validation Summary

All `9` post-correction checks in [Stage13_Batch1_Post_Correction_Validation.csv](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/05_QA_Reports/Batch1_Targeted_Correction/Stage13_Batch1_Post_Correction_Validation.csv) passed with `0` unexpected value changes across all original numeric cells.

**`BATCH 1 CORRECTIONS COMPLETE — READY FOR INDEPENDENT RE-AUDIT`**

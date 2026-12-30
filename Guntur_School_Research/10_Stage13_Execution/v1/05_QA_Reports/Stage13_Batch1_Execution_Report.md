# Stage 13 Batch 1 — Execution & QA Verification Report

**Date:** 2026-12-10 (`2026-12-10T14:54:54.820443+00:00`)  
**Authorization:** Supervisor Authorized **Batch 1 ONLY** (`18` UDISE+ `5`-Stratum Indicators `IND-A01..A12`)  
**Batch 0 Prerequisite:** `batch_0_DONE.json` verified `PASS`  
**Pooled Stage 12B Metrics (`udise_pub_*`, `udise_scr_calc`, `udise_ptr_calc`) Accessed?:** **`NO`** (`0` columns read from GPKG; verified strictly from `02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv`)  
**Batch 1 Final Status:** **`COMPLETE — ALL 18/18 INDICATORS PASS`**

---

## 1. Key Substantive Results & Safeguard Proofs (`District Totals`)
- **Exact Reconciliation (`1,818` schools):** `enr_total = 385,004`, `ind_classrooms_condition_sum = 15,878`, `total_tch = 13,927` (`0` missing).
- **`5` Clean `managment` Strata Contrast (`D13-01`):** Govt/Local Body `{1,2,3}` (`982` schools, `22.0816%` enr, SCR `19.7205`, PTR `17.8716`) vs. Private Unaided `{5}` (`730` schools, `73.6683%` enr, SCR `26.0998`, PTR `33.1998`).
- **Sequential Gate (`REV-01`):** `IND-A08a` (`1,790` Boys / `1,806` Girls) passed QA cleanly **before** `IND-A08b` (`5,516` Boys / `6,175` Girls functional toilets; **`72`** Boys-applicable / **`22`** Girls-applicable schools with `total_*_func_toilet == 0` logged as `ZERO_FUNC_TOILET_DENOM`, distinct from `68`/`21` `total_*_toilet == 0` counts; `3` of the `72` Boys-applicable schools also have `enr_boys == 0`).
- **Dual Separated Denominators (`AUD13-04`):** `IND-A09` (`ind_a09_ramp_deficit_all_pct=7.7008%` [`N=1,818`] vs `ind_a09_handrail_deficit_cond_pct=29.2014%` [`n=1,678`, `NA=140`]) and `IND-A10d` (`ind_a10d_no_pg_all_pct=5.9406%` [`N=1,818`] vs `ind_a10d_no_alt_pg_cond_pct=7.4074%` [`n=108`, `NA=1,710`]) persisted in strictly separate columns.
- **`REV-05` Zero-Fill & `IND-A10c` Guards:** Passed cleanly (`BPL` omit `1` in Tadepalle, `Minority` omit `390`, `CWSN` omit `868`, `HS` `188` applicable / `1,630` `NOT_APPLICABLE`, `0` zero-filled).
- **`FIN-D01` Runtime Audit Note:** All `7` Stage 7 fields noted in `FIN-D01` (`pucca_building_blocks`, `total_boys_cwsn_toilet`, `total_girls_cwsn_toilet`, `availability_of_handrails`, `ict_lab_yn`, `phy_lab_cond`, `playground_alt_yn`) verified intact on disk and used accurately.

---

## 2. Per-Indicator Status Table (`18/18 PASS`)

| Indicator | Status | Denominator & Count | Missing / `NOT_APPLICABLE` | Pooled Accessed? | QA Verification Summary |
|---|---|---|---|---|---|
| `IND-A01` | **`PASS`** | 15,878 classrooms (0 zero-denom schools) | 0 missing; empty unit-stratum cells = NULL | `NO` | Sum enr=385,004, cls=15,878; Govt{1,2,3} SCR=19.7205, Priv{5} SCR=26.0998 |
| `IND-A03` | **`PASS`** | 13,927 teachers (0 zero-denom schools) | 0 missing; empty unit-stratum cells = NULL | `NO` | Sum tch=13,927; Govt{1,2,3} PTR=17.8716, Priv{5} PTR=33.1998, Pooled ref=27.6444 |
| `IND-A04` | **`PASS`** | 13,927 total_tch | 0 missing; empty strata = NULL | `NO` | regular+contract+part_time==total_tch across 1,818 rows; District non-reg=14.4037% |
| `IND-A05` | **`PASS`** | 15,878 classrooms | 0 missing; empty strata = NULL | `NO` | good+minor+major==15,878; Repair=4.2449%, Major=1.7131% |
| `IND-A06` | **`PASS`** | 1,818 schools | 0 missing; empty strata = NULL | `NO` | 6 codes sum=1,818; Vuln=21.5072%, Govt{1,2,3}=3.1568% |
| `IND-A07` | **`PASS`** | 1,818 schools | 0 missing; codes 6 (n=103) & 8 (n=22) preserved separate | `NO` | 8 codes sum=1,818; Deficit=15.6766% |
| `IND-A08a` | **`PASS`** | Boys n=1,790; Girls n=1,806 | NA: 28 Girls-only (boys); 12 Boys-only (girls) | `NO` | Completed BEFORE A08b; Boys cov=95.9777%, Girls cov=98.7818% |
| `IND-A08b` | **`PASS`** | 5,516 Boys / 6,175 Girls functional toilets | NA: 28/12 opposite sex; 72/22 0-func-toilet app schools=ZERO_FUNC_TOILET_DENOM (vs 68/21 0-total-toilet counts) | `NO` | REV-01 sequential gate PASSED; Boys load=36.6630, Girls load=29.5985 |
| `IND-A08c` | **`PASS`** | Locked universal n=1,790 Boys; n=1,806 Girls | NA: 28/12 opposite sex; true 0s preserved | `NO` | Func sums 1,290/1,233; Boys CWSN=42.1788%, Girls CWSN=39.3688% |
| `IND-A09` | **`PASS`** | Col1 N=1,818 (Ramps); Col2 n=1,678 (Handrails) | 140 no-ramp schools preserved strictly as NOT_APPLICABLE | `NO` | Ramp deficit=7.7008%, Handrail cond deficit=29.2014% (separate cols) |
| `IND-A10a` | **`PASS`** | N=1,818 schools | 0 missing; constant zero-variance fields excluded | `NO` | No-water=0.0000%, No-HW toilet=0.1100%, No-HW meal=0.4400% |
| `IND-A10b` | **`PASS`** | N=1,818 schools | 0 missing; 26 contradictions preserved as interval | `NO` | ICT=40.9241%, contradictions=26 (upper=42.3542%) |
| `IND-A10c` | **`PASS`** | Locked HS n=188 (highclass >= 11) | 1,630 lower-grade schools strictly NOT_APPLICABLE | `NO` | REV-05 guard PASS (188/1,630); HS Phy lab deficit=14.8936% |
| `IND-A10d` | **`PASS`** | Col1 N=1,818 (No-PG); Col2 n=108 (Alt-PG) | 1,710 playground-present schools preserved strictly as NOT_APPLICABLE | `NO` | No-PG=5.9406%, No-Alt cond=7.4074% (separate cols) |
| `IND-A11a` | **`PASS`** | 385,004 students | 0 missing; sums == 100.0% | `NO` | Govt{1,2,3} enr=22.0816%, Priv{5}=73.6683% |
| `IND-A11b` | **`PASS`** | 385,004 students | 0 missing; exact Boys+Girls & Gen+SC+ST+OBC reconciliation | `NO` | Girls=47.4725%, SC=22.1437%, ST=4.2729%, OBC=40.9559% |
| `IND-A11c` | **`PASS`** | Restricted row_present sums (BPL=1,817; Min=1,428; CWSN=950) | PROVISIONAL_ROW_OMITTED: 1 BPL (Tadepalle), 390 Min, 868 CWSN (0 zero-filled) | `NO` | REV-05 zero-fill halt guard PASS; BPL=69.4574%, CWSN=1.4148% |
| `IND-A12` | **`PASS`** | District areas: poly=2416.0564, wb=2303.1609, wbrf=2292.8703 km2 | 0 missing; positive areas across 17 units | `NO` | District enr terr dens=167.9136/km2; sch=0.7929/km2 |

---

## 3. Targeted Post-Audit Correction Note (`DISC-B1-01`..`05`)
- **2026-12-10 Targeted Remediation Applied:** Materialized all `5` `IND-A11a` grade-stage enrolment-share columns + planned `IND-A06`/`A07`/`A09`/`A10a`/`A10b`/`A10c`/`A10d`/`A11b`/`A11c`/`A12` Tier-2 breakdowns into `units_17`, `disagg_matrix`, and `summary`; fixed `4` opposite-sex `MGMT_4` cells (`5056`, `5083`) in `disagg_matrix` to `NOT_APPLICABLE`; corrected `72/22` vs `68/21` functional-toilet wording & `FIN-D01` field count (`7`); and aligned `Stage13_Batch1_Lineage_Record.csv` output targets. See `Batch1_Targeted_Correction/Stage13_Batch1_Targeted_Correction_Report.md`.
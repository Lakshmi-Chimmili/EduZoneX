# Stage 13 Execution Runtime Preflight Checklist & Blocker Matrix

**Date:** 2026-12-10  
**Status:** Planning Deliverable Only — Execute as `Batch 0` Gate Once Supervisor Authorizes Stage 13 Execution

---

## 1. Mandatory Pre-Execution Preflight Gate (`Batch 0`)

- [ ] **P01 — Written Supervisor Authorization:** Confirm explicit authorization to execute Stage 13 (`Execution_Plan\v1`) under approved `v1.2` specification.
- [ ] **P02 — Upstream Integrity Verification (`13` Manifests + `Supervisor_Review\v1.2` + `Execution_Plan\v1`):** Verify `0` missing and `0` mismatched SHA-256 hashes across `Stage9B`, `Stage10`, `Stage11`, `Stage11A`, `Stage12A`, `Stage12A_Rev`, `Stage12B_v1`, `Stage12B_Audit`, `Stage12B_v2`, `Stage13_v1`, `Stage13_SupRev_v1`, `Stage13_v1_1`, `Stage13_v1_2`, `Stage13_v1.2_Independent_Audit_SHA256.csv`, and `Stage13_Execution_Plan_SHA256.csv`.
- [ ] **P03 — Read-Only Mount / File Guards:** Open all `15` sources (`SRC-L01`–`SRC-L15`) read-only; confirm `10_Stage13_Execution\v1\` is brand-new and empty on initial start.
- [ ] **P04 — Input Dimension & CRS Assertions:**
  - `Guntur_School_Master_2024_25.csv`: `1,818` schools, `sum(enr_total)==385,004`, `sum(ind_classrooms_condition_sum)==15,878`, `sum(total_tch)==13,927`, `min>0`.
  - `Guntur_Stage12B_Prepared_v2.gpkg`: `feat_analysis_units_17` (`17`), `feat_lgd_mandals_18` (`18`), `feat_grid_100m_polygons` (`243,931`), CRS `EPSG:32644`.
  - `Guntur_Stage9B_Prepared.gpkg`: `ref_district_boundary_18` (`1`), `ref_lgd_mandals_18` (`18`), `pop_census2011_mandal_flagged` (`18`), `pop_census2011_village_repaired` (`229`), `EPSG:32644`.
  - `Guntur_Spatial_Evidence_Validated.gpkg`: `A_apsdma_schools_lgd506` (`1,790` features).
  - Rasters: `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` (`7,600x7,100`), `WorldPop_2020/2025` (`76x71`), `Copernicus DSM` & `v2 Slope` (`2,436x2,252`), `stage12b_dsm_district_stats_v2.csv` (`6` rows).
- [ ] **P05 — Prohibition & Schema Code Scan on Execution Scripts:**
  - Assert script source contains **zero** reads of `udise_pub_*`, `udise_scr_calc`, or `udise_ptr_calc`.
  - Assert **zero** joins between `pseudocode` (UDISE+) and `school_cod` (APSDMA).
  - Assert **zero** `100 m` WorldPop resampling, **zero** `IND-B04`/`B05` demand scaling, **zero** binary thresholds (`> 700 m P90`, `< 10 px`), **zero** MCDA/fuzzy/neural/DST weights, and **`legal_rule_status == 'INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS'`** enforcement.
  - Assert `IND-D02` execution precedes `IND-D03`, `IND-D04`, `SENS-05`, and `IND-F04` border promotion (`FIN-D02`), and bind CSV/GPKG column checks directly to raw disk schemas + `Catalogue` (`FIN-D01`, `FIN-D03` safe).

---

## 2. Classification of Unresolved Blockers (`Task 5`)

| Classification Tier | Exact Blockers Identified | Stage 13 Impact & Runtime Rule |
|---|---|---|
| **A. Blocks ALL Stage 13 Calculations** | 1. Missing written supervisor authorization (`Open_Decisions` L4).<br>2. Any preflight SHA-256 failure, missing input file (`SRC-L01..L15`), CRS mismatch, or target output collision.<br>3. *(Structural `13A/13B` naming ambiguity resolved cleanly by Architecture Section 1 Option A unified batch DAG.)* | Immediate `Batch 0` abort before any computation runs. |
| **B. Blocks ONLY Specific Indicator or Batch** | 1. **`FIN-D02` (`IND-D02` Prerequisite):** Unexecuted `Batch 3` blocks `IND-D03` (`R33`), `IND-D04` (`R34`), `SENS-05`, and `IND-F04` (`R43` border `S4` promotion) across the `4,644` border cells.<br>2. **Inter-Batch DAG Gates:** `Batch 2` failure blocks `Batch 3`/`4`; `Batch 1`/`2` failure blocks `IND-B02`/`B03`/`C05`/`E02`/`E03`/`E05`; `Batches 1–4` block `Batch 5` & `Batch 6`.<br>3. **`FIN-D01` (`11` valid disk fields omitted from `SRC-L01..L03` strings) & `FIN-D03` (cosmetic `v1_1` headers/`<class>` variant):** Blocks naive scripts parsing `Lineage` strings rather than disk/`Catalogue` schemas.<br>4. **Data Sparsity (`IND-A11c` `1/390/868` omitted rows; `IND-A10c` `n=188` HS):** Prohibits zero-fill or unflagged ranking. | Enforced by `_markers/batch_<N>_DONE.json` gates, raw schema binding, and mandatory restricted denominators / counts. |
| **C. Does NOT Block Stage 13; Blocks Stage 14+ Legal / Parcel Feasibility** | 1. Six missing APBR `2017–2026` amendments (`401`, `180`, `175`, `145`, `7`, `20`), OCR checks, APCRDA/GP boundary (`UNAV-03`).<br>2. `HTTP 499` blocked Sept-2024 Flood & Wildlife ESZ endpoints (`UNAV-01`, `UNAV-02`).<br>3. Unreconciled Census `2011` `79,959` discrepancy & `109,216/11 HH` artifact (`IND-B04`, `UNAV-06`).<br>4. Absent CCLA / Webland / Adangal vacancy, ownership & encumbrance (`16/18` mandals missing, `UNAV-04`, `IND-F03` rejected).<br>5. Absent bare-earth DTM (`UNAV-05`), Irrigation FTL & Forest Gazette maps (`UNAV-08`), navigable road-width graph (`UNAV-07`), GHSL `100 m` grid (`UNAV-09`), and UDISE+ (`1,818`) vs APSDMA (`1,790`) school linkage (`SEP-03`). | **Never invented or patched in Stage 13.** Tracked explicitly in `IND-F04`/`IND-F05` (`ev_s7_legal_apbr_status=UNRESOLVED`, `ev_s8_crit_unavail_status=UNAVAILABLE`, `6` systemic booleans=`True`) and block Stage 14 legal/parcel claims. |

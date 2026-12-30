# Stage 13 Final Execution Architecture & Batch Specification (`Execution_Plan v1`)

**Date:** 2026-12-10  
**Planning Status:** **Planning Only — Zero Calculations Executed, Awaiting Explicit Supervisor Authorization**  
**Approved Design Baseline:** `09_Stage13_Design\v1.2\` (`APPROVE` under [Stage13_v1.2_Independent_Supervisor_Audit.md](file:///C:/Guntur_School_Research/09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Independent_Supervisor_Audit.md))

---

## 1. Resolution of Execution Phase Ambiguity (`Task 1`)

### Recommendation: **Option A — One Unified Stage 13 Execution with Dependency-Ordered Batches (`Batch 0`–`Batch 7`)**

- **Observed Design Fact:** While the audit reports reference `"Stage 13A / Stage 13B"` informally as summary phase labels, **none of the approved `v1.2` design deliverables (`Stage13_Methodology_Design_v1.2.md`, `Stage13_Indicator_Catalogue_v1.2.xlsx`, `Stage13_Data_Lineage_Register_v1.2.xlsx`, `Stage13_Evidence_Completeness_Framework_v1.2.md`, `Stage13_Open_Decisions_v1.2.md`) define a formal `Stage 13A` vs `Stage 13B` partition**.
- **Justification for Option A:**
  1. **Zero Unauthorized Split:** Adopting a single Stage 13 execution governed by deterministic topological batches respects the rule *"Do not invent a split"* while executing the `43` active indicators, `7` sensitivity plans (`SENS-01`–`SENS-07`), and `2` epistemic governance layers (`IND-F04`/`F05`) strictly under `v1.2`.
  2. **Exact Enforcement of Multi-Hop DAG Edges:** A binary `13A/13B` split is both too coarse and scientifically imprecise because real `v1.2` dependencies span multiple sequential layers (`Batch 2 -> Batch 3 [IND-D02] -> Batch 4 [IND-D03, D04, C05] -> Batch 5 [SENS-05] -> Batch 6 [IND-F04 S4 border promotion]`, plus `IND-A11a + IND-B01 -> IND-B03` and `IND-E01 -> IND-E02/E03/E05`).
  3. **Atomic Checkpointing & Restartability:** Numbered batches (`Batch 0`–`Batch 7`) with verified `_markers/batch_<N>_DONE.json` gates ensure exact reproducibility, isolated error containment, and zero silent partial completions. *(If supervisor preference later calls batches `0–3` "Phase A" and `4–7` "Phase B" purely in reporting titles, the underlying batch DAG remains identical without altering `v1.2`.)*

---

## 2. Numbered Batch Sequence Summary (`Batch 0` through `Batch 7`)

*(Complete cell-level metadata, file paths, exact validation tests, and stop conditions are tabulated in [Stage13_43_Indicator_Execution_Matrix.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Execution_Plan/v1/Stage13_43_Indicator_Execution_Matrix.xlsx) and [Stage13_Dependency_Register.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Execution_Plan/v1/Stage13_Dependency_Register.xlsx).)*

1. **`Batch 0` — Pre-Flight Hash, Schema & Quarantine Gate *(Independent Entry Gate)***
   - Verifies all `13` upstream manifests (`Stage9B`–`Stage13_v1_2`), `Supervisor_Review\v1.2` hashes, `SRC-L01..L15` paths, CRS `EPSG:32644`, dimensions, and initializes isolated `C:\Guntur_School_Research\10_Stage13_Execution\v1\`.
2. **`Batch 1` — Clean `5`-Stratum UDISE+ Indicators (`18` Indicators: `IND-A01`, `A03..A07`, `A08a/b/c`, `A09`, `A10a/b/c/d`, `A11a/b/c`, `A12`) *(Requires `Batch 0` only)***
   - Reads strictly from `02_Processed_Data\v2_verified\Guntur_School_Master_2024_25.csv` (plus `feat_analysis_units_17` BPL completeness & areas for `A11c`/`A12`). Prohibits `udise_pub_*`, `udise_scr_calc`, and `udise_ptr_calc`. Persists separated dual columns on `IND-A09` (`N=1,818` vs `n=1,678`, `NA=140`) and `IND-A10d` (`N=1,818` vs `n=108`, `NA=1,710`). Internal sequential check: `IND-A08a` validates toilet applicability counts before `IND-A08b`.
3. **`Batch 2` — Tier-2/3 Base Spatial, APSDMA, WorldPop Base, DSM Base, Full-Box WorldCover, Base Roads & Census Audit (`14` Indicators: `IND-A13a/b`, `B01`, `B04`, `C01..C04`, `D01`, `D05`, `E01`, `E04`, `F01`, `F02`) *(Requires `Batch 0` only; independent of `Batch 1`)***
   - Preserves APSDMA `1,790` unlinked isolation (`SEP-03`), Tier-2 `1 km` WorldPop bounds (`SEP-05`), quarantined `IND-B04` Census gap, `DSM-not-DTM` & `ALL_TOUCHED=FALSE` vs `TRUE` separation (`SEP-06`), `3` unmerged float64 road networks (`SEP-04`), mandal flood provenance guard & `legal_rule_status = INACTIVE` (`IND-F01`), and `5,610` internal border artifact guard (`IND-F02`).
4. **`Batch 3` — District-Clipped `10 m` WorldCover Boundary Prerequisite (`1` Indicator: `IND-D02`) *(Requires `Batch 0` + `Batch 2`)***
   - Masks `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` against `ref_district_boundary_18` (`Stage9B` GPKG) across `feat_grid_100m_polygons` (`243,931` cells), emitting locked **`wc21_<cls>_clip_pct`**, **`wc21_clip_px_n`**, and **`wc21_clip_method`** with sub-pixel fallback when `wc21_clip_px_n == 0` and zero `<10 px` cutoff. Specifically isolates the **`4,644` boundary cells** (`2,298` `BOUNDARY_CENTROID_IN` + `2,346` `BOUNDARY_CENTROID_OUT`) from external Palnadu/Bapatla/Krishna pixels while asserting exact equality with `IND-D01` (`wc21_clip_px_n == 100`) on all `239,287` `COMPLETE_INTERIOR` cells. **HARD STOP GATE before `Batch 4`, `SENS-05`, and `IND-F04` border promotion.**
5. **`Batch 4` — Dependency-Downstream Indicators (`8` Indicators: `IND-B02`, `B03`, `C05`, `D03`, `D04`, `E02`, `E03`, `E05`) *(Strictly Requires `Batch 1`, `Batch 2`, and `Batch 3`)***
   - `IND-B02` (from `B01`); `IND-B03` (from `A11a` + `B01` institutional-attendance concentration only); `IND-C05` (from `C01..C03` + `D01/D02` continuous bivariate deciles & Spearman rho); **`IND-D03` & `IND-D04`** (requiring **`IND-D02`** outputs on `4,644` border cells, enforcing `FIN-D02`); `IND-E02` (`[d_min, d_max]` & continuous spread from `E01`, zero `> 700 m` cutoff); `IND-E03` (<=`70.71 m` sub-grid straddle); `IND-E05` (`3`-regime P10/P50/P90 quantiles across `5,610` internal border cells using `feat_lgd_mandals_18` & `ref_lgd_mandals_18`).
6. **`Batch 5` — Uncertainty & Sensitivity Plan (`SENS-01` through `SENS-07`) *(Strictly Requires `Batches 1–4`)***
   - Executes all `7` sensitivity tables with zero invented cutoffs or weights, including `SENS-05` (`IND-D01` vs `IND-D02` across `2,298 IN` vs `2,346 OUT` border cells) and `SENS-07` (`in_flood_zone_mandal` toggle).
7. **`Batch 6` — Non-Compensatory Epistemic Completeness & Blind-Spot Guards (`2` Indicators: `IND-F04`, `IND-F05`) *(Strictly Requires `Batches 1–5`)***
   - Persists locked `8` status fields (`ev_s1_udise_core_status`..`ev_s8_crit_unavail_status`) and `5` tally fields (`ev_n_verified`..`ev_n_not_applicable`) summing strictly to `8` across `17` units, `18` mandals, and `243,931` cells (promoting `ev_s4_wc21_cover_status` on the `4,644` border cells to `VERIFIED` only after verifying `Batch 3` `IND-D02` & `Batch 5` `SENS-05` passed), plus `IND-F05` systemic/schema booleans and continuous `243,931`-cell decile ranks. Zero algebraic blending (`SEP-09`).
8. **`Batch 7` — Independent Output Validation, Cleanup & SHA-256 Manifests *(Requires `Batches 0–6`)***
   - Runs independent disk-direct validation across all emitted outputs, confirms `0` modifications to `Stages 1–12B` and `Stage 13` design/audit folders, logs `FIN-D01`/`FIN-D03` metadata notes cleanly, removes verified `_tmp/` staging artifacts, and writes `Stage13_Execution_Validation_Report.md` and `Stage13_Execution_SHA256_Manifest.csv`.

---

## 3. Isolated Output Layout, Checkpointing & Failure/Recovery Strategy (`Task 4`)

- **Isolated Execution Workspace Root:** `C:\Guntur_School_Research\10_Stage13_Execution\v1\`
  - `_tmp/` — Staging directory for atomic writes (`<file>.part`). Cleaned strictly after each batch commits and asserts valid checksums.
  - `_markers/` — Immutable JSON completion receipts (`batch_<0..7>_DONE.json`) recording UTC timestamp, script SHA-256, row/cell counts, QA assertions passed, and output SHA-256 list.
  - `01_Tier1_2_Tables/` — School (`1,818`), Analysis-Unit (`17`), Mandal (`18`), and Census-Quarantine (`229`) CSV tables (`IND-A01..A13a`, `B01..B04`, `C04`, `D03..D05`, `E04..E05`, `F01`).
  - `02_Tier3_Grid/` — `243,931`-cell grid outputs (`IND-D02..D04`, `C05`, `E02..E03`, plus verified base/completeness geometry joins if materialized inside `v1`).
  - `03_Sensitivity/` — Multi-sheet workbook/CSVs for `SENS-01`–`SENS-07`.
  - `04_Completeness/` — Tier-2 & Tier-3 `IND-F04` (`8`-slot + `5`-count) & `IND-F05` tables.
  - `05_QA_Reports/` — `preflight_integrity_report.json`, `Stage13_Execution_Validation_Report.md`, `Stage13_Execution_SHA256_Manifest.csv`.
- **Atomic Failure & Restart Rule:**
  1. Never write directly to final output filenames; write to `_tmp/<batch>/...part`, validate schema/invariants in memory/disk, then execute atomic `os.replace()`.
  2. If any assertion in Batch `N` fails, write `_markers/batch_<N>_FAILED.json` (with exact traceback and failing indicator ID), delete partial `_tmp/batch_<N>/` files, leave prior `DONE` batches intact, and **halt immediately**. A failed batch MUST NEVER emit `_DONE.json` or allow Batch `N+1` to start.
  3. On restart (`--resume-from batch_N`), the orchestrator first re-runs `Batch 0` prior-stage hash verification AND verifies the SHA-256 hashes recorded inside `_markers/batch_<0..N-1>_DONE.json` against disk before executing Batch `N`.

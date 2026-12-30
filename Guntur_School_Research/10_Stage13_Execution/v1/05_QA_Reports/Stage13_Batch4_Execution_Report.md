# Stage 13 Batch 4 — Execution & Validation Report

**Date:** 2026-12-10T18:45:24.124432+00:00  
**Authorization:** Supervisor Explicitly Authorized **Batch 4 ONLY** (`IND-B02`, `IND-B03`, `IND-C05`, `IND-D03`, `IND-D04`, `IND-E02`, `IND-E03`, `IND-E05`)  
**Prerequisites Verified:** `15/15` upstream manifests (`560` entries), `Batch 0` (`4/4`), `Batch 1` (`7/7`), `Batch 2` (`9/9`), `Batch 2 Audit` (`6/6`), `Batch 3` (`5/5` + `batch_3_DONE.json`), `Batch 3 Audit` (`8/8`)  
**Sequential & DAG Gates Verified:** `REV-02` (`IND-D02` before `IND-D03`/`IND-D04`/`IND-C05`); `REV-01` (`IND-E02` passed QA before `IND-E05` started)  
**Batch 4 Final Status:** **`BATCH 4 COMPLETE — STOPPED BEFORE BATCH 5`**

---

## 1. Substantive Execution Summary (`8/8 PASS`)

- **`IND-B02` (WorldPop `2020 -> 2025 R2025A` Relative Shift):** Executed across all `17` units & `18` mandals (`range = -21.77%` to `75.14%`); `GNT_EW` reconciles identically to `Guntur East + Guntur West`. Explicitly restricted as unconstrained-vs-constrained model shift (`PROVISIONAL`; Census excluded).
- **`IND-B03` (Institutional-Attendance Concentration Diagnostic):** Executed strictly across **`17` Analysis Units ONLY** (`enr_total = 385,004`, `enr_govt_123`, `enr_priv_5` over `[WP2020, WP2025]`; `min <= max` across all `17` units; ratio `[0.0574, 0.3230]`). Strictly NOT NER or verified demand.
- **`IND-C05` (Continuous DSM Surface-Artifact Diagnostic):** Paired Stage 12B v2 DSM slope/std with `IND-D02` clipped `wc21_built_clip_pct + wc21_tree_clip_pct` across `243,931` cells (District `Spearman rho(slope, bias) = 0.6334`). Produced `10×10` empirical decile table and `17`-unit Spearman correlations with **zero invented cutoffs**.
- **`IND-D03` & `IND-D04` (Border-Clipped Physical Open Ground & Water/Wetland):** Built cleanly from Batch 3 `IND-D02` percentages (`239,287` interior cells match `IND-D01` exact `0.0%` error; cropland isolated from non-crop open ground). `IND-D04` `hydro_cross_disagreement_rate` vs APSAC `in_hydro_waterbody` = `0.0475` (`11,596/243,931` cells). Preserved `AUD-B3-01` (never sum `wc21_clip_valid_area_m2`) and `AUD-B3-02` (`4,644` border S4 promotion awaits `SENS-05`).
- **`IND-E02` & `IND-E03` (Unmerged Road Envelope & Sub-Grid Straddle):** `road_poly_source_spread_m == d_max - d_min` verified across `243,931` cells (`mean = 262.69 m`, continuous `1..10` deciles, **zero `>700 m P90` cutoff**). Passed `REV-01` gate before `IND-E05`. `IND-E03` verified `dist_poly <= dist_cent` (`width <= 70.71 m`) across all `3` unmerged networks (straddles: APSDMA `38,550`, VTS `68,195`, PMGSY `34,163`).
- **`IND-E05` (3-Regime Road Proximity Quantiles):** Computed `P10 <= P50 <= P90` across all `35` units/mandals × `4` unmerged series (`140` rows × `3` regimes = `420` triples passing monotonicity). `Regime C` clipped directly against `feat_analysis_units_17` / `feat_lgd_mandals_18`, isolating the `5,610` internal border cells and `17.31 ha` max mandal area bug.

---

## 2. Carried-Forward Audit Conditions & Hard Governance Guards
- **From Batch 2 (`AUD-B2-01`, `02`, `03`):** Recorded for Batch 6/7 harmonization (not prematurely normalized into suitability scores); `2,416.0565 km²` maintained strictly as within-district clipped intersection area sum (`AUD-B2-02`), `0.780681 pts/km²` as pooled density (`AUD-B2-03`).
- **From Batch 3 (`AUD-B3-01`, `02`):** `wc21_clip_valid_area_m2` excluded from all Batch 4 sums (`IND-D03/D04` read percentage columns only); `ind_d02_border_s4_sens05_pending = True` preserved on all `4,644` border cells until `SENS-05` completes.
- **Stop Boundary:** Batch 5 (`SENS-01..07`), Batch 6 (`IND-F04`/`F05`), and Batch 7 remain **NOT EXECUTED**. `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`, Census `IND-B04` excluded (`True`), and `0` suitability weights/ranks exist.

---

## 3. AUD-B4-01 Targeted Revision Note (`IND-C05` Tie-Preserving Binning)
- **Updated:** 2026-12-10T19:00:09.468899+00:00 under explicit `AUD-B4-01` supervisor authorization.
- **Bias Binning:** `155,762` exact zero-bias cells unified into single stratum `bias_decile = 0` (`ZERO_BIAS_EXACT_0_PCT`); `88,169` positive-bias cells partitioned via `pd.qcut(q=10, duplicates='drop')` into `9` tie-preserving empirical bins (`1..9`, top bin merges `[94.0, 100.0]` duplicate quantile boundaries across `12,716` `100.0%` cells).
- **Slope Binning:** `243,931` cells partitioned via `pd.qcut(q=10, duplicates='drop')` into `10` tie-preserving bins (`1..10`). Zero identical values split (`0` tie splits), continuous metrics & `Spearman rho = 0.633404` unchanged.

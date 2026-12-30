# AUD-B4-01 Targeted Correction Report — `IND-C05` Tie-Preserving Empirical Binning

**Date:** 2026-12-10T19:00:10.096062+00:00  
**Authorization Scope:** **AUD-B4-01 ONLY** (targeted fix for `IND-C05` discrete quantile ties; Batch 4 remains `ACCEPT BATCH 4 WITH CONDITIONS`; Batch 5–7 / `SENS-01..07` **NOT** authorized).  
**Backups:** All pre-patch Batch 4 files preserved verbatim in `05_QA_Reports/AUD_B4_01_Targeted_Correction/_backups/`.

---

## 1. Tie-Preserving Binning Method Implemented

1. **Bias Dimension (`dsm_surface_cover_bias_pct = wc21_built_clip_pct + wc21_tree_clip_pct`):**
   - **Zero-Bias Stratum (`bin = 0`, label `ZERO_BIAS_EXACT_0_PCT`):** All **`155,762` cells** (`63.85%`) with exact `bias == 0.0%` are grouped into one common category (`0` cells placed into positive bins).
   - **Positive-Bias Empirical Quantiles (`bins 1..9`, `88,169` cells):** Computed strictly over `bias > 0.0%` using `pd.qcut(q=10, duplicates='drop')`. Because `12,716` cells (`14.42%` of positive-bias cells) share exact `100.0%` built/tree cover, duplicate top edges merge cleanly into **`9` tie-preserving empirical bins** (`[1.0, 3.0]`, `(3.0, 8.0]`, ..., `(76.0, 94.0]`, `(94.0, 100.0]`) without splitting any tied value and without inventing any minimum cutoff.
2. **Slope Dimension (`dsm_slope_mean_deg`, `243,931` cells):**
   - Computed over all `243,931` cells using `pd.qcut(q=10, duplicates='drop')`, yielding **`10` tie-preserving empirical bins (`1..10`)** spanning `[0.0, 0.12]` through `(1.36, 40.53]`.
   - **`0` identical values split** across adjacent bins in either dimension (`0` positional `argsort` ties; verified invariant under reversed-row permutation).
3. **Recalculated Bivariate Table (`stage13_ind_c05_bivariate_decile_tables.csv`):**
   - `10` bias bins (`0..9`) × `10` slope bins (`1..10`) = `100` populated cells reconciling to exact **`243,931` cells** (`155,762` zero-bias cells cleanly summarized with unified mean slope `0.3486°`).

---

## 2. Scientific Preservation & Validation Results (`10/10 PASS`)
- **All Continuous Data & Other Indicators Untouched:** `0` changes to continuous `dsm_surface_cover_bias_pct`, `open_cover_share_pct`, or any of the `36` other Parquet columns; `Spearman rho(slope, bias) = 0.633404` matches raw & saved CSV (`0.633404`); `IND-B02`, `B03`, `D03`, `D04`, `E02`, `E03`, `E05` CSVs, `run_stage13_batch4.py`, Batch 0–3, Audit manifests, and `15/15` upstream manifests remain **bit-for-bit identical**.
- **Hash Changes Recorded (Synchronized Atomically):**
  - `02_Tier3_Grid/stage13_batch4_tier3_indicators_243931.parquet`: `86a2b84e52ea40a3...` -> `b3924e656e9f2b6c...`
  - `01_Tier1_2_Tables/stage13_ind_c05_bivariate_decile_tables.csv`: `b233d2579c8044ee...` -> `8e073c16baf753f2...`
  - Plus updated `Stage13_Batch4_Indicator_QA_Report.csv`, `Lineage_Record.csv`, `Execution_Report.md`, `SHA256_Manifest.csv`, and `_markers/batch_4_DONE.json` (full old/new digests logged in `AUD-B4-01_Integrity_Audit.csv`).

**Stop Confirmation:** Stopped cleanly after `AUD-B4-01` correction & validation. Zero Batch 5–7 or sensitivity runs executed.

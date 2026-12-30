# Stage 13 Batch 4 — Independent Supervisor Audit Report

**Audit Date:** 2026-12-10  
**Scope Audited:** Stage 13 Batch 4 (`8` indicators: `IND-B02`, `IND-B03`, `IND-C05`, `IND-D03`, `IND-D04`, `IND-E02`, `IND-E03`, `IND-E05`) under `10_Stage13_Execution\v1\`  
**Strict Mode:** Read-only independent reconstruction from raw `WorldPop` GeoTIFFs, raw `Guntur_School_Master_2024_25.csv`, raw `Stage 9B` repaired vector layers, `Stage 12B v2`, `Batch 1`, `Batch 2`, and `Batch 3 IND-D02`.

---

## 1. Final Audit Verdict

**FINAL VERDICT: `ACCEPT BATCH 4 WITH CONDITIONS`**

All **8 Batch 4 indicators** were independently reconstructed from authoritative source data with numerical parity at machine/export precision (`0.0` differences on `IND-B03` counts, `<= 6.80e-7` on WorldPop/UDISE+ ratios, exact `0.6334` District `Spearman rho`, `0` discrepancies on `11,596 / 243,931` hydrology disagreements, `0.00e+00 m` on `IND-E02`/`IND-E03` road distances and `38,550 / 68,195 / 34,163` straddles, and `max err = 4.995e-7 m` across all **`1,260` quantiles** in `IND-E05` Regime A/B/C!).

- **Critical Findings:** `0`
- **Major Findings:** `0`
- **Moderate Findings:** `1` (`AUD-B4-01`: `IND-C05` zero-bias & slope tie-splitting across positional deciles)
- **Minor Findings:** `3` (`AUD-B4-02`, `AUD-B4-03`, `AUD-B4-04`)
- **Observations:** `2` (`AUD-B4-05`, `AUD-B4-06`)

**Mandatory Conditions for Batch 4 Acceptance:**
1. **`AUD-B4-01` (`MODERATE`) — Proposed Targeted Correction Before `SENS-04` / `Batch 5`:** Because `155,762` cells (`63.85%`) share `dsm_surface_cover_bias_pct = 0.0%`, Batch 4's positional `np.argsort` decile routine splits tied `0.0%` cells across `ind_c05_bias_decile` `1..7` by `cell_id` row order, causing artificial slope oscillations (`0.51°–1.05°`) across Deciles `1..6` in `stage13_ind_c05_bivariate_decile_tables.csv`. Prior to executing Batch 5 (`SENS-04`), submit and apply a narrowly scoped patch replacing `assign_empirical_deciles` on `IND-C05` with **tie-invariant binning** (collapsing the `0.0%` mass into a single base tie-stratum bin via rank-average / `pd.qcut(..., duplicates='drop')`) while keeping continuous percentages and `Spearman rho = 0.6334` unchanged.
2. **Enforce Carried-Forward Safeguards (`AUD-B2-01..03`, `AUD-B3-01..02`):** Keep `wc21_clip_valid_area_m2` absent/unsummed, retain `ind_d02_border_s4_sens05_pending = True` on all `4,644` border cells until `SENS-05` completes, maintain Census `IND-B04` quarantined, keep `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`, and execute no Batch 5–7 pipelines without explicit supervisor authorization.

> **Stop Boundary:** Batch 5 (`SENS-01..07`), Batch 6, and Batch 7 are **NOT authorized** by this audit.

---

## 2. Independent Reconstruction Results (Exhaustive)

| Indicator | Reconstruction Scope | Key Independently Verified Results | Finding / Status |
|---|---|---|---|
| `IND-B02` | **EXHAUSTIVE** (`17`U & `18`M vs raw WP TIFFs) | Shift range `[-21.7667%, +75.1413%]`; max diff `0.000182%`; `GNT_EW == East+West` (`0.0`); Census excluded; Tier 2 only | **PASS** |
| `IND-B03` | **EXHAUSTIVE** (`17`U, `1,818` schools, `385,004` students) | Direct raw CSV reconstruction confirms `MGMT_3_PRIVATE_UNAIDED` fix (`283,626` + `85,015` public); ratio `[0.0574, 0.3230]` (`max diff <= 6.80e-7`); NOT NER | **PASS** (`AUD-B4-06`) |
| `IND-C05` | **EXHAUSTIVE** (`243,931` cells, `17`U, `10×10` deciles) | District `Spearman rho(slope, bias) = 0.633404` (`17`U err `<= 4.85e-7`); interior parity `0.0%`; DSM-not-DTM preserved; **tied `0.0%` cells (`n=155,762`) split across Deciles `1..7`** | **MODERATE** (`AUD-B4-01`, `AUD-B4-02`) |
| `IND-D03` | **EXHAUSTIVE** (`243,931` cells & `35` Tier-2 rows) | Clipped shares err `<= 1.42e-14%`; `239,287` interior == `IND-D01` (`0.0%`); cropland isolated; `wc21_clip_valid_area_m2` excluded; tenure `UNAVAILABLE` | **PASS** (`AUD-B4-05`) |
| `IND-D04` | **EXHAUSTIVE** (`243,931` cells vs raw Stage 9B waterbodies) | `16,423` waterbody cells vs `7,831` WC21 pos cells -> exact **`11,596 / 243,931 = 0.047538`** disagreement (`0` diff); NOT legal FTL/WALTA | **PASS** (`AUD-B4-05`) |
| `IND-E02` | **EXHAUSTIVE** (`243,931` cells vs raw Stage 9B roads) | `spread = d_max - d_min` (`0.00e+00 m` err); mean `262.6881 m`; **0 tie splits** across empirical deciles (`0.0` `n=20,116` all in Decile 1); 0 `>700 m` cutoffs; unmerged | **PASS** |
| `IND-E03` | **EXHAUSTIVE** (`243,931` cells × `3` raw Stage 9B roads) | `dp_err=0`, `dc_err=0`; `0` centroid coincidences; exact straddles **`38,550 / 68,195 / 34,163`**; `width <= 70.710678 m` (`50√2 m` square half-diagonal theorem — `0` exceptions) | **PASS** (`AUD-B4-03`) |
| `IND-E05` | **EXHAUSTIVE** (`140` rows / `1,260` quantiles vs `ref_lgd_mandals_18` & `ref_analysis_units_17`) | Max quantile err **`4.995e-7 m`**; `0` monotonicity violations; Regime C sums = **`241,605.6474 ha`** (`0` double-count); eliminates **`17.3113 ha`** Mangalagiri bug; isolates `5,610` border cells | **PASS** |

---

## 3. Specific Technical Deep-Dives

### 3.1 `IND-E03` Geometric Half-Diagonal Bound (`width <= 70.710678 m`)
In any `100 m × 100 m` cell square $C$ with centroid $c$, every boundary or interior point $p \in C$ satisfies $\|c - p\|_2 \le \sqrt{50^2 + 50^2} = 50\sqrt{2} \approx 70.710678\text{ m}$. By the Euclidean triangle inequality to the nearest point $r^*$ on any road polyline, $d_{\text{cent}}(c) \le \|c - p^*\|_2 + \|p^* - r^*\|_2 \le 50\sqrt{2} + d_{\text{poly}}(C)$, so `width = d_cent - d_poly` is **strictly bounded by $50\sqrt{2}$ m across all `243,931` cells** (`0` exceptions, max observed `70.710678 m`). It is a pure mathematical cell-discretization property, NOT a statutory or suitability buffer, and `dist_poly == 0` is never interpreted as legal road frontage.

### 3.2 `IND-E05` Regime C Polygon Clipping & the `17.31 ha` Mandal-Border Discrepancy
- `feat_lgd_mandals_18` (`Stage 12B v2`) and `ref_lgd_mandals_18` (`Stage 9B`) have identical polygon areas (`max diff = 0.0 m²`, district total = `241,605.6474 ha`).
- Because `5,610` internal mandal-border cells are assigned `100%` to a single mandal in `feat_grid_100m_polygons`, summing unclipped cell `dist_overlap_area_m2` by `mandal_lgd` (Regime A raw sum) diverges from true mandal geometry by up to **`17.3113 ha` in Mangalagiri (`5055`: `441` border cells, `13,348.51 ha` raw vs `13,365.82 ha` clipped)** and `13.1575 ha` in Thullur (`5053`).
- Batch 4 `IND-E05` Regime C directly intersects grid cells against `feat_lgd_mandals_18` (`18` mandals) and `feat_analysis_units_17` (`17` units), using exact `area(cell ∩ zone)` weights summing identically to **`241,605.6474 ha`** across both hierarchies with **`0` double-counting**.

### 3.3 Integrity, Manifests & Cross-Cutting Safeguards
- **Manifest Reconciliation (`INT-B4-01..03`):** `15/15` upstream manifests (`560` entries), `Batch 0` (`4/4`), `Batch 1` (`7/7`), `Batch 2` (`9/9`), `Batch 2 Audit` (`6/6`), `Batch 3` (`5/5`), `Batch 3 Audit` (`8/8`), and `Batch 4` (`11/11`) all match disk SHA-256 bit-for-bit. `batch_4_DONE.json` lists all `11` manifest entries + `Stage13_Batch4_SHA256_Manifest.csv` itself (`12` entries). Zero Batch 5–7, `SENS`, `_tmp_`, or `FAILED` files exist (`97` total files before writing Batch 4 Audit).
- **Proposed Targeted Correction Plan (`AUD-B4-01` — Awaiting Supervisor Approval):**
  1. Target ONLY `ind_c05_bias_decile`, `ind_c05_slope_decile` in `stage13_batch4_tier3_indicators_243931.parquet` and `stage13_ind_c05_bivariate_decile_tables.csv` (`0` changes to continuous `dsm_surface_cover_bias_pct`, `open_cover_share_pct`, or `Spearman rho`).
  2. Replace positional `np.argsort` in `assign_empirical_deciles` with tie-preserving rank binning (preserving equal `0.0%` bias cells in a single collapsed zero-bias bin `bin = 0` or rank-average bin alongside empirical quantiles of positive-bias cells).
  3. Re-commit atomically and update Batch 4 manifest/`DONE` marker after independent verification, prior to Batch 5 (`SENS-04`).

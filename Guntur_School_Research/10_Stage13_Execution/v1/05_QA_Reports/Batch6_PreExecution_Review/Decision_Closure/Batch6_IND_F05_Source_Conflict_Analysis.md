# Stage 13 Batch 6 — IND-F05 Source Conflict Analysis (DEC-B6-02)

- **Review ID:** `BATCH6-DEC-CLOSURE-01`
- **Date:** `2026-12-11`
- **Execution Authorization:** **NOT GRANTED**
- **Scope:** Analytical and schema reconciliation between `Stage13_Indicator_Catalogue_v1.2.xlsx` Row 44 (`IND-F05`), `Stage13_43_Indicator_Execution_Matrix.xlsx` Row 44, `Stage13_Dependency_Register.xlsx` (`DEP-13`), Stage 12B v2 GPKG, Batch 2 Base Grid, Batch 3 `IND-D02`, and Batch 4 `IND-C05`/`IND-E02` (`AUD-B4-01`, `AUD-B4-02`).

---

## 1. Conflict Statement

Two authoritative project artifacts point to non-identical Tier 3 WorldCover source inputs for the DSM surface-cover bias term required by `IND-F05`:

1. **Position A (`Catalogue R44` Formula / Stage 12B v2 & Batch 2 Base Grid):**
   `Catalogue R44` expresses the surface-cover bias term using the unclipped Stage 12B v2 GPKG fields `wc21_built_pct + wc21_tree_pct` (persisted in `stage13_tier3_base_grid_243931.parquet`, corresponding to `IND-D01` unclipped box shares).
2. **Position B (`DEP-13`, Batch 4 `IND-C05`, `AUD-B4-01`, `AUD-B4-02`):**
   Batch 4 computed `IND-C05` using the **district-clipped** WorldCover shares produced in Batch 3 `IND-D02` (`stage13_ind_d02_wc21_clipped_243931.parquet`):
   `dsm_surface_cover_bias_pct = wc21_built_clip_pct + wc21_tree_clip_pct`, together with the post-`AUD-B4-01` tie-preserving decile column `ind_c05_bias_decile` (`0..9`) stored in `10_Stage13_Execution/v1/02_Tier3_Grid/stage13_batch4_tier3_indicators_243931.parquet`.

---

## 2. Direct Empirical Verification on Live Workspace Data

Read-only comparison between `stage13_tier3_base_grid_243931.parquet` (`bg`), `stage13_ind_d02_wc21_clipped_243931.parquet` (`d02`), and corrected post-`AUD-B4-01` `stage13_batch4_tier3_indicators_243931.parquet` (`b4`) across all `243,931` cells shows:

| Metric | Observed Value | Interpretation |
|---|---:|---|
| Total grid cells compared | `243,931` | Exact row parity across `bg`, `d02`, and `b4` |
| Max `| (wc21_built_clip_pct + wc21_tree_clip_pct) - dsm_surface_cover_bias_pct |` | `0.000000e+00` | Batch 4 `dsm_surface_cover_bias_pct` equals `IND-D02` clipped sum identically |
| Interior cells differing (`|unclipped - clipped| > 1e-9`) | `0` | On all `239,287` interior cells, Position A and Position B are mathematically identical |
| Border cells differing (`is_boundary_cell == 1`) | `1,463` (of `4,644`) | Differences occur exclusively on partial border cells (`76` in the `235` `SUBPIXEL_VECTOR_FALLBACK` cells and `1,387` in `CLIPPED_10M_PIXEL_CENTERS` cells) |
| Total cells differing | `1,463` | Non-trivial divergence along district boundary due to out-of-district pixel removal |
| Exact zero-bias count — unclipped `wc21_built_pct + wc21_tree_pct` | `155,406` | Unclipped full-box sum misses `356` cells whose only built/tree pixels fell outside Guntur district |
| Exact zero-bias count — clipped `dsm_surface_cover_bias_pct` (`AUD-B4-01`) | `155,762` | Matches `ind_c05_bias_decile == 0` (`155,762` exact zero-bias stratum) |

---

## 3. Road Network Spread Verification (`IND-E02`)

Live schema inspection of `stage13_batch4_tier3_indicators_243931.parquet` confirms `road_poly_source_spread_m` (`float64`) and `spread_decile_rank` (`int32`, `1..10`) are already co-persisted alongside `dsm_surface_cover_bias_pct` and `ind_c05_bias_decile`, preserving `sources_merged=False` across APSDMA, VTS, and PMGSY (`IND-E01`/`E02`/`SENS-06`).

---

## 4. Constraint `straddle_*` Inspection (`active 6` vs `retired IND-F03`)

Inspection of `Guntur_Stage12B_Prepared_v2.gpkg [feat_grid_100m_polygons]` versus `stage13_tier3_base_grid_243931.parquet` (`IND-F01`) confirms:

| Field Name | In Stage 12B v2 GPKG | In Batch 2 `stage13_tier3_base_grid_243931.parquet` | Active Status in Batch 6 |
|---|---:|---:|---|
| `straddle_reserve_forest` | Present | Present (`int64`) | **ACTIVE** |
| `straddle_krishna_flood` | Present | Present (`int64`) | **ACTIVE** |
| `straddle_hydro_waterbody` | Present | Present (`int64`) | **ACTIVE** |
| `straddle_hydro_canal` | Present | Present (`int64`) | **ACTIVE** |
| `straddle_hydro_stream` | Present | Present (`int64`) | **ACTIVE** |
| `straddle_flood_zone_mandal` | Present | Present (`int64`) | **ACTIVE** |
| `straddle_ulb_govt_footprint_unverified` | Present | **EXCLUDED** | **RETIRED (`IND-F03`) — MUST NOT INCLUDE** |

No retired `IND-F03` field exists anywhere in `stage13_tier3_base_grid_243931.parquet` or `stage13_batch4_tier3_indicators_243931.parquet`.

---

## 5. Source-Selection Recommendation (Requires Supervisor Approval)

- **Recommended `IND-F05` Covariate & Decile Source:** `10_Stage13_Execution/v1/02_Tier3_Grid/stage13_batch4_tier3_indicators_243931.parquet` (post-`AUD-B4-01`), selecting exact fields:
  - `dsm_surface_cover_bias_pct` (`double`/`float64`)
  - `ind_c05_bias_decile` (`int32`)
  - `road_poly_source_spread_m` (`double`/`float64`)
  - `spread_decile_rank` (`int32`)
  - **Rationale:** Consistent with `DEP-13`, `AUD-B4-01` tie preservation (`155,762` bin-0 zeros), `AUD-B4-02` district-clipped border integrity (`1,463` corrected border cells), and `Batch 5` `SENS-04`/`SENS-05` audit results; avoids mixing unclipped `IND-D01` border contamination back into Batch 6.
- **Recommended `straddle_*` Source:** `10_Stage13_Execution/v1/02_Tier3_Grid/stage13_tier3_base_grid_243931.parquet` (`6` active fields only; explicitly exclude `straddle_ulb_govt_footprint_unverified`).
- **Governance Rule:** Because `Stage13_Indicator_Catalogue_v1.2.xlsx` Row 44 text explicitly names unclipped `wc21_built_pct + wc21_tree_pct`, this recommendation **is NOT unilaterally substituted** and **DEC-B6-02 remains `OPEN_SUPERVISOR_DECISION`** awaiting written supervisor sign-off.

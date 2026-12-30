# Stage 13 Design `v1.1` — Evidence Completeness & Epistemic Uncertainty Framework

**Date:** 2026-12-10  
**Version:** `v1.1` (Supervisor-Authorized Revision resolving `INC-02` & `INC-03` under `D13-01`–`D13-07`)  
**Scope:** Strictly atomic, non-compensatory epistemic tracking across **17 Analysis Units**, **18 LGD Mandals**, **243,931 100 m Polygon Cells**, and **1,818 UDISE+ Schools** (`GNT_EW` combined at school tier).  
**Zero-Blending Rule:** Completeness counts never combine algebraically with school-need or physical variables into suitability scores, weights, or Dempster–Shafer masses.

---

## 1. Five Mutually Exclusive Epistemic States

Every atomic slot and active indicator takes **exactly one** epistemic category (never hybrid slash strings inside the `8`-slot count):
1. **`VERIFIED`:** Local, schema-checked, internally reconciled, and valid for its explicit construct and spatial tier.
2. **`PROVISIONAL`:** Locally usable, but carries model error, unmerged network incompleteness, boundary clipping pending computation, or uncertified legal boundaries.
3. **`UNRESOLVED`:** Conflicting or incomplete statutory/administrative baselines (`APBR 2017–2026`, `GNT_EW` split at 18-mandal level, Census `79,959` discrepancy) — **strictly quarantined**.
4. **`UNAVAILABLE`:** Blocked external agency endpoints (`HTTP 499` Flood 2024 & Wildlife ESZ), missing district CCLA tenure (`16/18` mandals absent; `IND-F03` rejected), absent bare-earth LiDAR DTM / `HEM` / `WBM`, and absent road routing/width graph.
5. **`NOT_APPLICABLE`:** Structurally or scale-wise inapplicable (e.g., Tier-1/2 UDISE+ and `1 km` WorldPop evaluated at `100 m` grid tier; single-sex opposite-sex toilets; conditional handrails/HS-labs).

---

## 2. Refactored `IND-F04`: Eight Atomic Single-Status Completeness Slots (`S1`–`S8`)

Resolving Audit Inconsistency **`INC-02`**, `IND-F04` replaces hybrid domain summaries with **eight strictly atomic, single-status constructs**, guaranteeing **`n_VERIFIED + n_PROVISIONAL + n_UNRESOLVED + n_UNAVAILABLE + n_NOT_APPLICABLE == 8`** identically for 100% of evaluated entities:

| Slot | Atomic Construct Evaluated | `17` Analysis Units | `16` Non-GNT LGD Mandals | `Guntur East (6833)` & `Guntur West (5074)` | `239,287` Interior `100 m` Cells | `4,644` Border `100 m` Cells *(Pre-`D02` Run)* |
|---|---|---|---|---|---|---|
| **`S1`** | **UDISE+ 2024–25 Core 5-Stratum Capacity & Infra** *(Stage 7 CSV)* | `VERIFIED` | `VERIFIED` | `UNRESOLVED` *(urban split)* | `NOT_APPLICABLE` *(Tier 1/2 only)* | `NOT_APPLICABLE` *(Tier 1/2 only)* |
| **`S2`** | **WorldPop `[2020, 2025 R2025A]` `1 km` Macro Proxy** | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `NOT_APPLICABLE` *(no 100 m downscaling)* | `NOT_APPLICABLE` *(no 100 m downscaling)* |
| **`S3`** | **Copernicus GLO-30 Physical DSM Surface & Slope** | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* |
| **`S4`** | **ESA WorldCover 2021 (`10 m`) Physical Land Cover** | `VERIFIED` *(clipped)* | `VERIFIED` *(clipped)* | `VERIFIED` *(clipped)* | `VERIFIED` *(exact 100 px)* | `PROVISIONAL` *(until `IND-D02` clipped)* |
| **`S5`** | **Unmerged `APSDMA`/`VTS`/`PMGSY` Euclidean Roads** | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` |
| **`S6`** | **Local Physical Hydro, Flood & RF Geometries** *(unactivated)* | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` |
| **`S7`** | **APBR `2017–2026` Statutory Buffers & Jurisdictions** | `UNRESOLVED` | `UNRESOLVED` | `UNRESOLVED` | `UNRESOLVED` | `UNRESOLVED` |
| **`S8`** | **External Missing Criticals (`Flood2024/ESZ HTTP499`, CCLA Tenure, DTM)** | `UNAVAILABLE` | `UNAVAILABLE` | `UNAVAILABLE` | `UNAVAILABLE` | `UNAVAILABLE` |
| **Sum** | **Tally `(n_VER, n_PROV, n_UNRES, n_UNAVAIL, n_NA)`** | **`(3, 3, 1, 1, 0) = 8`** | **`(3, 3, 1, 1, 0) = 8`** | **`(2, 3, 2, 1, 0) = 8`** | **`(2, 2, 1, 1, 2) = 8`** | **`(1, 3, 1, 1, 2) = 8`** |

*(Note: Once `IND-D02` boundary-cell clipping executes and passes validation, `S4` on the `4,644` border cells transitions cleanly to `VERIFIED`, yielding `(2, 2, 1, 1, 2) = 8` across all `243,931` cells. Sub-indicator sparse flags such as Tadepalle's `1` missing BPL row and Census `79,959` quarantine are tracked deterministically in `IND-F05` without breaking `S1..S8` arithmetic.)*

---

## 3. Revised `IND-F05`: Threshold-Free Blind-Spot & Uncertainty Guards (`INC-03` Resolved)

Per supervisor decision **`D13-07`** (zero invented cutoffs):
- **Systemic Booleans (`True` district-wide):** `FLOOD2024_HTTP499_UNAVAILABLE`, `ESZ_HTTP499_UNAVAILABLE`, `CENSUS_79959_UNRESOLVED`, `LEGAL_6AMEND_INCOMPLETE`, `TENURE_UNVERIFIED_DISTRICTWIDE`, `BARE_EARTH_DTM_UNAVAILABLE`.
- **Factual Schema Booleans:** `is_combined_analysis_unit`, `is_boundary_cell`, `is_internal_mandal_border_cell`, `straddle_*`, `bpl_missing_row_count > 0`.
- **Cutoff-Free Continuous Uncertainty Covariates:** `dsm_surface_cover_bias_pct = wc21_built_pct + wc21_tree_pct` (`IND-C05`) and `road_poly_source_spread_m` (`IND-E02`) reported as continuous values and empirical decile ranks — **never** discretized with binary high/low cutoffs.

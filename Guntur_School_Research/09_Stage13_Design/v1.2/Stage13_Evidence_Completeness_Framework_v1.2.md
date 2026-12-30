# Stage 13 Design `v1.2` — Evidence Completeness & Epistemic Uncertainty Framework

**Date:** 2026-12-10  
**Version:** `v1.2` (Supervisor-Authorized Audit Closure `AUD13-01`–`AUD13-05` under `D13-01`–`D13-07`)  
**Scope:** Strictly atomic, non-compensatory epistemic tracking across **17 Analysis Units**, **18 LGD Mandals**, **243,931 100 m Polygon Cells**, and **1,818 UDISE+ Schools** (`GNT_EW` combined at school tier).  
**Zero-Blending Rule (`SEP-09`):** Completeness fields never combine algebraically with school-need or physical variables into suitability scores, weights, or Dempster–Shafer masses.

---

## 1. Five Mutually Exclusive Epistemic States

Every atomic completeness slot and every active row's primary `Evidence_Class` takes **exactly one** controlled category from the five states below (`0` hybrid/slash strings):
1. **`VERIFIED`:** Local, schema-checked, internally reconciled, and valid for its explicit construct and spatial tier.
2. **`PROVISIONAL`:** Locally usable, but carries model error, unmerged network incompleteness, pending execution refinement, or uncertified legal boundaries (detailed in `Expected_Limitations`).
3. **`UNRESOLVED`:** Conflicting or incomplete statutory/administrative baselines (`APBR 2017–2026`, `GNT_EW` split at 18-mandal level, Census `79,959` discrepancy) — **strictly quarantined**.
4. **`UNAVAILABLE`:** Blocked external agency endpoints (`HTTP 499` Flood 2024 & Wildlife ESZ), missing district CCLA tenure (`16/18` mandals absent; `IND-F03` rejected), absent bare-earth LiDAR DTM / `HEM` / `WBM`, and absent road routing/width graph.
5. **`NOT_APPLICABLE`:** Structurally or scale-wise inapplicable (e.g., Tier-1/2 UDISE+ and `1 km` WorldPop evaluated at `100 m` grid tier; single-sex opposite-sex toilets; `n=140` handrail NA rows in `IND-A09`; `n=1,710` alt-playground NA rows in `IND-A10d`; `1,630` non-HS lab rows in `IND-A10c`).

---

## 2. Locked Schema for `IND-F04`: Eight Atomic Status Fields & Five Tally Fields

Resolving `INC-02` and `AUD13-05`, **`IND-F04`** evaluates epistemic readiness across **eight foundational evidence constructs (`S1`–`S8`)**—distinct from the `43` active indicators, which cluster across those upstream datasets—using identically locked column names across Methodology, Catalogue, and Execution Outputs:

- **Eight Locked Status Fields (`TEXT` enum in `{VERIFIED, PROVISIONAL, UNRESOLVED, UNAVAILABLE, NOT_APPLICABLE}`):**
  1. `ev_s1_udise_core_status` *(Construct `S1`)*
  2. `ev_s2_worldpop_1km_status` *(Construct `S2`)*
  3. `ev_s3_dsm_terrain_status` *(Construct `S3`)*
  4. `ev_s4_wc21_cover_status` *(Construct `S4`)*
  5. `ev_s5_roads_3src_status` *(Construct `S5`)*
  6. `ev_s6_phys_con_local_status` *(Construct `S6`)*
  7. `ev_s7_legal_apbr_status` *(Construct `S7`)*
  8. `ev_s8_crit_unavail_status` *(Construct `S8`)*
- **Five Locked Integer Tally Fields (`INTEGER`, exact identity `ev_n_verified + ev_n_provisional + ev_n_unresolved + ev_n_unavailable + ev_n_not_applicable == 8`):**
  - `ev_n_verified`
  - `ev_n_provisional`
  - `ev_n_unresolved`
  - `ev_n_unavailable`
  - `ev_n_not_applicable`

| Locked Slot & Field Name | Atomic Construct Evaluated | `17` Analysis Units | `16` Non-GNT LGD Mandals | `Guntur East (6833)` & `Guntur West (5074)` | `239,287` Interior `100 m` Cells | `4,644` Border `100 m` Cells *(Pre-`D02` Run)* |
|---|---|---|---|---|---|---|
| **`ev_s1_udise_core_status`** | `S1`: **UDISE+ 2024–25 Core 5-Stratum Capacity & Infra** *(Stage 7 CSV)* | `VERIFIED` | `VERIFIED` | `UNRESOLVED` *(urban split)* | `NOT_APPLICABLE` *(Tier 1/2 only)* | `NOT_APPLICABLE` *(Tier 1/2 only)* |
| **`ev_s2_worldpop_1km_status`** | `S2`: **WorldPop `[2020, 2025 R2025A]` `1 km` Macro Proxy** | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `NOT_APPLICABLE` *(no 100 m downscaling)* | `NOT_APPLICABLE` *(no 100 m downscaling)* |
| **`ev_s3_dsm_terrain_status`** | `S3`: **Copernicus GLO-30 Physical DSM Surface & Slope** | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* | `VERIFIED` *(as DSM)* |
| **`ev_s4_wc21_cover_status`** | `S4`: **ESA WorldCover 2021 (`10 m`) Physical Land Cover** | `VERIFIED` *(clipped)* | `VERIFIED` *(clipped)* | `VERIFIED` *(clipped)* | `VERIFIED` *(exact 100 px)* | `PROVISIONAL` *(until `IND-D02` clipped)* |
| **`ev_s5_roads_3src_status`** | `S5`: **Unmerged `APSDMA`/`VTS`/`PMGSY` Euclidean Roads** | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` |
| **`ev_s6_phys_con_local_status`** | `S6`: **Local Physical Hydro, Flood & RF Geometries** *(unactivated)* | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` | `PROVISIONAL` |
| **`ev_s7_legal_apbr_status`** | `S7`: **APBR `2017–2026` Statutory Buffers & Jurisdictions** | `UNRESOLVED` | `UNRESOLVED` | `UNRESOLVED` | `UNRESOLVED` | `UNRESOLVED` |
| **`ev_s8_crit_unavail_status`** | `S8`: **External Missing Criticals (`Flood2024/ESZ HTTP499`, CCLA Tenure, DTM)** | `UNAVAILABLE` | `UNAVAILABLE` | `UNAVAILABLE` | `UNAVAILABLE` | `UNAVAILABLE` |
| **Locked Tally Vector** | **`(ev_n_verified, ev_n_provisional, ev_n_unresolved, ev_n_unavailable, ev_n_not_applicable)`** | **`(3, 3, 1, 1, 0) = 8`** | **`(3, 3, 1, 1, 0) = 8`** | **`(2, 3, 2, 1, 0) = 8`** | **`(2, 2, 1, 1, 2) = 8`** | **`(1, 3, 1, 1, 2) = 8`** |

*(Note: Once `IND-D02` boundary-cell clipping executes and passes validation, `ev_s4_wc21_cover_status` on the `4,644` border cells transitions cleanly to `VERIFIED`, yielding `(2, 2, 1, 1, 2) = 8` across all `243,931` cells. Sub-indicator sparse flags such as Tadepalle's `1` missing BPL row and Census `79,959` quarantine are tracked deterministically in `IND-F05` without breaking `ev_s1`..`ev_s8` arithmetic.)*

---

## 3. Threshold-Free Blind-Spot & Uncertainty Guards (`IND-F05`, `D13-07` & `AUD13-03`)

Per supervisor decision **`D13-07`** and audit condition **`AUD13-03`** (zero invented cutoffs):
- **Systemic Booleans (`True` district-wide):** `FLOOD2024_HTTP499_UNAVAILABLE`, `ESZ_HTTP499_UNAVAILABLE`, `CENSUS_79959_UNRESOLVED`, `LEGAL_6AMEND_INCOMPLETE`, `TENURE_UNVERIFIED_DISTRICTWIDE`, `BARE_EARTH_DTM_UNAVAILABLE`.
- **Factual Schema Booleans:** `is_combined_analysis_unit`, `is_boundary_cell`, `is_internal_mandal_border_cell`, `straddle_*`, `bpl_missing_row_count > 0`.
- **Cutoff-Free Continuous Uncertainty Covariates:** `dsm_surface_cover_bias_pct = wc21_built_pct + wc21_tree_pct` (`IND-C05`) and `road_poly_source_spread_m` (`IND-E02`) reported strictly as continuous float values and empirical `243,931`-cell decile ranks — **never** discretized with fixed distance or percentage cutoffs.

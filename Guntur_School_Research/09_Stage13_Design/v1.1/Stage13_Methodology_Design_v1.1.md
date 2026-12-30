# Stage 13 Design `v1.1` — Quantitative–Symbolic Methodology & Data-Lineage Specification

**Date:** 2026-12-10  
**Version:** `v1.1` (Supervisor-Authorized Revision under `D13-01`–`D13-07`)  
**Status:** Design Specification Complete (`43` active atomic indicators) — **Zero Calculations Executed**  
**Non-Parcel Scope Guard:** District-wide school-need & physical feasibility zone screening in current Guntur District (`18` LGD Mandals). Ownership, vacancy, encumbrance, legal clearance, and field engineering remain unverified.

---

## 1. Summary of Authorized Revisions (`v1` -> `v1.1`)

- **Retained (`22`):** `IND-A04`, `A05`, `A06`, `A07`, `A09`, `A12`, `B01`, `B02`, `B04`, `C01`, `C02`, `C03`, `C04`, `D01`, `D04` (border-aligned), `D05`, `E01`, `E02`, `E03`, `E04`, `F01` (with mandatory mandal-flood resolution guard), `F02`.
- **Rejected & Removed (`3`):** `IND-A02` (pooled SCR -> QA benchmark note inside `A01`), `IND-B05` (obsolete 2011 child cohort), `IND-F03` (`2/18`-mandal unverified ULB poramboke footprint).
- **Revised & Atomized (`13` -> `21` active atomic rows):**
  - `IND-A01` & `IND-A03` (`D13-01` / `INC-01`): Explicitly **prohibit** Stage 12B v2 pooled `udise_pub_*` fields; require direct extraction from `02_Processed_Data/v2_verified/Guntur_School_Master_2024_25.csv` across `5` clean `managment` strata (`{1,2,3}`, `{4}`, `{5}`, `{90,92}`, `{98}`) + `rural_urban` (`1/2`).
  - `IND-A08` -> **`IND-A08a`**, **`A08b`**, **`A08c`**: Separate sex-applicable Toilet Coverage `%`, Pupil-to-Toilet Ratio, and universal CWSN Toilet Coverage `%` (locked `1,790`/`1,806` denominators).
  - `IND-A10` -> **`IND-A10a`**, **`A10b`**, **`A10c`**, **`A10d`**: Separate Composite Functional Drinking Water/Handwash (`N=1,818`), ICT Lab & `26` contradictions (`N=1,818`), HS Physics Lab (`n=188`), and Playground/Conditional Alt Playground (`N=1,818`/`n=108`).
  - `IND-A11` -> **`IND-A11a`**, **`A11b`**, **`A11c`**: Separate verified Management/Stage (`A11a`), Gender/Social (`A11b`), and provisional sparse BPL/Minority/CWSN diagnostics (`A11c`, zero-fill prohibited).
  - `IND-A13` -> **`IND-A13a`** (`Tier 2` point density) & **`IND-A13b`** (`Tier 3` cell proximity); strictly **unlinked** from UDISE+ `1,818` records.
  - `IND-B03`: Renamed to **`Institutional-Attendance-to-Modelled-Population Concentration Diagnostic`** (never Net Enrolment Rate or verified demand rate).
  - `IND-C05` (`D13-03`/`D13-07`): Pure continuous bivariate deciles & Spearman correlations (`0` regime cutoffs).
  - `IND-D02` & `IND-D03` (`D13-02`/`D13-07`/`INC-06`): Locked clipped columns **`wc21_<class>_clip_pct`**, **`wc21_clip_px_n`**, and **`wc21_clip_method`** (with sub-pixel fallback when `px == 0`, zero `< 10 px` threshold) and bound Level-2 `IND-D03`/`D04` boundary cells to clipped values.
  - `IND-E05` (`INC-07`): Added 3-regime weighted/interior proximity quantiles isolating the `5,610` internal mandal-border cells (`AUD-F2`).
  - `IND-F04` (`INC-02`) & `IND-F05` (`INC-03`/`D13-07`): Eight atomic single-status completeness slots (`S1`–`S8`) whose five epistemic tallies sum strictly to `8` for every evaluated unit, mandal, and grid cell, plus threshold-free blind-spot & continuous bias/spread covariates.

---

## 2. Three-Tier Scale-Isolation & Methodological Safeguards

1. **Tier 1 (`1,818` UDISE+ Schools) & Tier 2 (`17` Analysis Units / `18` Mandals):**
   - Clean 5-stratum UDISE+ metrics live strictly at Tier 1 and Tier 2 (`17` Analysis Units, `GNT_EW` combined). Never distribute unit rates to `100 m` grid cells or match `1,790` `A_apsdma_schools_lgd506` points to `pseudocode`s.
   - `WorldPop 2020 & 2025 R2025A` (`1 km`) remains strictly at Tier 2 (`17` units / `18` mandals) as an interval `[WP2020, WP2025]` (`0` `100 m` downscaling).
   - `Census 2011` (`IND-B04`, `79,959` diff) remains quarantined (`IND-B05` rejected).
2. **Tier 3 (`243,931` `100 m` Polygons, `EPSG:32644`):**
   - `ALL_TOUCHED=FALSE` Level-1 DSM (`2,684,483` px) stays separate from `ALL_TOUCHED=TRUE` Level-2 (`2,692,335` px); **DSM-not-DTM** disclosure stays mandatory across `IND-C01`–`C05`.
   - `APSDMA`, `APSAC VTS`, and `PMGSY DRRP` remain unmerged across `IND-E01`–`E05` with explicit `r = 0.45–0.54` correlation & denominator documentation. Euclidean proximity only (`0` travel-time claims).
   - **Mandal-Level Flood Provenance Guard (`IND-F01`):** `in_flood_zone_mandal` (`98,114` cells from `7` coarse binary mandal polygons covering `12/18` mandals) MUST preserve mandal-level attribution and MUST NEVER be mislabeled as verified `100 m` cell flood observation. `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.
3. **Zero Scores / Weights / Corridors:** Stage 13 `v1.1` defines zero suitability scores, weights, MCDA/fuzzy/neural/DST models, or priority search corridors.

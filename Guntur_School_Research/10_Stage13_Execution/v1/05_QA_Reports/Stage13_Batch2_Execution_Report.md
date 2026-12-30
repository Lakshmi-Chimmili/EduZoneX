# Stage 13 Batch 2 — Execution & QA Verification Report

**Date:** 2026-12-10T16:22:59.816569+00:00  
**Authorization:** Supervisor Formally Authorized **Batch 2 ONLY** (`14` Tier-2/3 Base Spatial & Quarantine Indicators: `IND-A13a`, `A13b`, `B01`, `B04`, `C01..C04`, `D01`, `D05`, `E01`, `E04`, `F01`, `F02`)  
**Prerequisites:** `_markers/batch_0_DONE.json` (`PASS`) and `_markers/batch_1_DONE.json` (`PASS`) verified  
**Batch 2 Final Status:** **`BATCH 2 COMPLETE — ALL 14/14 INDICATORS PASS`**

---

## 1. Key Substantive Results & Safeguard Proofs

- **APSDMA Unlinked Spatial Isolation (`IND-A13a`/`A13b`):** Verified exact `1,790` points across `17` analysis units and `18` mandals with `0` UDISE+ `pseudocode` joins; Tier-3 proximity bounds satisfy `dist_poly <= dist_cent` across `100%` of `243,931` cells (`1625` edge-straddle cells).
- **WorldPop 1 km Interval & Census Quarantine (`IND-B01` & `IND-B04`):** Modelled `2020–2025` sums (`1,863,176.9` vs `1,909,023.6`) persisted strictly at Tier 2 (`17` units / `18` mandals; `0` 100 m WorldPop columns). **`IND-B04` strictly quarantined (`UNRESOLVED`, `DEMAND_USE_PROHIBITED = True`)** with `2,200,291` mandal sum vs `2,280,250` village sum (`+79,959` exact gap reconciled against `Stage9B_Census_Population_Reconciliation.xlsx` across `18` mandals and `229` village/town rows, `26` flagged rows).
- **Copernicus GLO-30 DSM Terminology (`IND-C01..C04`):** Persisted elevation (`1.00–256.28 m` EGM2008), within-cell relief (`max = 99.69 m`), and Horn 3×3 surface slope (`mean = 0.7202 deg`) labeled explicitly `COPERNICUS_GLO30_DSM_NOT_BARE_EARTH_DTM`. Strict pixel-centre stats (`2,684,483` px, mean `23.4404 m` / `0.7181 deg`) kept strictly separated from `ALL_TOUCHED=TRUE` (`2,692,335` px).
- **Land Cover (`IND-D01` & `IND-D05`):** Full-box WorldCover 2021 8-class proportions sum to exact `100%` on all `243,931` cells; unit/mandal area sums exact at `241,605.81 ha`; `IND-D02` district boundary clipping NOT executed (reserved for Batch 3).
- **Three Unmerged Road Networks (`IND-E01` & `IND-E04`):** `APSDMA`, `APSAC VTS`, and `PMGSY DRRP` preserved strictly separate (`0` NaNs, `0` false zeros, `dens_full <= dens_terr_wb <= dens_terr_wbrf` across all `35` Tier-2 rows).
- **Physical Constraints & Boundary Meta (`IND-F01` & `IND-F02`):** `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` on `100%` of `243,931` cells; `in_flood_zone_mandal` (`98,114` cells) tagged explicitly with 7-polygon mandal provenance; `243,931 = 239,287 + 2,298 + 2,346`, `5,610` internal mandal-border cells, and `2,416.0565 km2` district overlap sum verified.

## 2. Per-Indicator Status Table (`14/14 PASS`)

| Indicator | Status | Spatial Scale | Output Target | Evidence Class | Key QA Verification |
|---|---|---|---|---|---|
| `IND-A13a` | **`PASS`** | 17 Units & 18 Mandals | `stage13_tier2_base_spatial_units_mandals.csv` | `PROVISIONAL` | 1,790 pts exact; 0 UDISE+ joins |
| `IND-A13b` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `PROVISIONAL` | `dist_poly <= dist_cent` 100% |
| `IND-B01` | **`PASS`** | 17 Units & 18 Mandals | `stage13_tier2_base_spatial_units_mandals.csv` | `PROVISIONAL` | 1km Tier 2 only; WP20/25 interval |
| `IND-B04` | **`QUARANTINED_PASS`** | 18 Mandals & 229 Villages | `stage13_ind_b04_census_quarantine_audit.csv` | `UNRESOLVED` | +79,959 gap locked; demand prohibited |
| `IND-C01` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `VERIFIED (as DSM)` | min<=mean<=max; px>=1; DSM-not-DTM |
| `IND-C02` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `VERIFIED (as DSM)` | relief>=0, std>=0; DSM-not-DTM |
| `IND-C03` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `VERIFIED (as DSM slope)` | 0<=mean<=max; v2 TIFFs immutable |
| `IND-C04` | **`PASS`** | 17 Units, 18 Mandals & Dist | `stage13_tier2_base_spatial_units_mandals.csv`; `stage13_ind_c04_dsm_district_ref.csv` | `VERIFIED (as DSM)` | 2,684,483 vs 2,692,335 px separated |
| `IND-D01` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `VERIFIED (interior)` | Sum 8 classes==100% across 243,931 cells |
| `IND-D05` | **`PASS`** | 17 Units & 18 Mandals | `stage13_tier2_base_spatial_units_mandals.csv` | `PROVISIONAL` | 241,605.81 ha; 50K LULC excluded |
| `IND-E01` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `PROVISIONAL` | 3 float64 sources unmerged; 0 false 0s |
| `IND-E04` | **`PASS`** | 17 Units & 18 Mandals | `stage13_tier2_base_spatial_units_mandals.csv` | `PROVISIONAL` | full<=wb<=wbrf monotonic across 35 rows |
| `IND-F01` | **`PASS`** | 243,931 Grid & 17/18 Tier 2 | Both Tier 2 & Tier 3 files | `PROVISIONAL` | legal=INACTIVE 100%; mandal flood guard |
| `IND-F02` | **`PASS`** | 100 m Grid (243,931) | `stage13_tier3_base_grid_243931.parquet` | `VERIFIED` | 239,287+2,298+2,346; 5,610 border cells |

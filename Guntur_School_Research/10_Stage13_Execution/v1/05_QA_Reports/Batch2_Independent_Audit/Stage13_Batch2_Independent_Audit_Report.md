# Stage 13 Batch 2 — Independent Read-Only Audit Report

**Audit Date:** 2026-12-10  
**Audit Scope:** Stage 13 Batch 2 (`14` Base Spatial & Quarantine Indicators: `IND-A13a`, `IND-A13b`, `IND-B01`, `IND-B04`, `IND-C01`, `IND-C02`, `IND-C03`, `IND-C04`, `IND-D01`, `IND-D05`, `IND-E01`, `IND-E04`, `IND-F01`, `IND-F02`)  
**Execution Target Audited:** `C:\Guntur_School_Research\10_Stage13_Execution\v1\`  
**Authoritative References:** `09_Stage13_Design\v1.2\`, `09_Stage13_Design\Execution_Plan\v1\`, `09_Stage13_Design\Execution_Plan\v1.1_Runtime_Guards\`, `08_Stage12_Revised_Preparation\v1\06_Stage12B_Technical_Preparation_v2\`, `05_Stage9B_Prepared\v2\`, `04_Spatial_Evidence\02_Validated_Data\`  

---

## 1. Executive Audit Verdict

**FINAL VERDICT: `ACCEPT BATCH 2 WITH CONDITIONS`**

All **14 authorized Batch 2 indicators** were independently reconstructed from raw source GeoTIFFs, raw Stage 9B repaired constraint/road/LULC/boundary vector layers, raw Spatial Evidence APSDMA points, and Stage 9B Census reconciliation workbooks. Every quantitative value in Batch 2 matches raw source truth within documented Stage 12B v2 storage rounding tolerances (`0.000e+00 m` on all 243,931-cell road and constraint Euclidean distances; `0` WorldCover `IND-D01` class mismatches across all `24,393,100` pixels; `0` `IND-A13a` school count differences; exact `+79,959` Census quarantine isolation).

- **Critical Findings:** `0`
- **Major Findings:** `0`
- **Moderate Findings:** `0`
- **Minor Findings:** `3` (`AUD-B2-01`, `AUD-B2-02`, `AUD-B2-03`)
- **Observations:** `3` (`AUD-B2-04`, `AUD-B2-05`, `AUD-B2-06`)

**Conditions for Batch 2 Acceptance:**
1. **Normalize `Evidence_Class` parsing in Batch 6/7 (`AUD-B2-01`):** Downstream aggregation (`IND-F04`/`F05`) must treat Batch 2 QA/Lineage parenthetical labels (`VERIFIED (as DSM)`, `VERIFIED (as DSM slope)`, `VERIFIED (interior)`, and `VERIFIED_AS_DSM_PROVISIONAL_AS_DTM`) strictly under their approved v1.2 Catalogue primary token `VERIFIED`, retaining DSM/border caveats in limitations.
2. **Clarify `2,416.0565 km2` area terminology in synthesis (`AUD-B2-02`):** Label `sum(dist_overlap_area_m2)` explicitly as the **sum of within-district clipped cell intersections (`= 2,416.056474 km²`, identical to `ref_district_boundary_18` polygon area)**, distinct from nominal grid area (`2,439.310000 km²`) and pairwise overlap (`0.0 m²`), and never sum by `mandal_lgd`.
3. **Relabel `0.7807 pts/km2` in `IND-A13a` synthesis (`AUD-B2-03`):** Identify `0.7807 pts/km²` as the **district-wide pooled terrestrial school density** (`1,790 / 2,292.8703 km²`), separate from unweighted arithmetic means (`0.7749` across 17 units; `0.8927` across 18 mandals).

> **Execution Stop Boundary Notice:** This audit does **not** authorize Batch 3 (`IND-D02`) or any subsequent batch. Batch 3 requires separate explicit supervisor authorization.

---

## 2. Cryptographic Integrity, Manifests & Execution Boundaries (Exhaustive)

All upstream and execution manifests were independently hashed against disk after Batch 2 execution:

1. **15 Upstream Manifests (`stage13_runtime_guards.verify_batch0_manifests`):** **15/15 PASS** (`560` file entries + `3` mandatory governance artifacts including `Stage13_Execution_Plan_SHA256.csv` and `Stage13_Final_Runtime_Guardrails_Extraction.md`). Stage 7, Stage 9B, Stage 12B v2, and Stage 13 Design v1.2 remain completely unmodified.
2. **Batch 0 Manifest (`Stage13_Batch0_SHA256_Manifest.csv`):** **4/4 PASS** (self SHA-256 `15984e2a65d84a5d91af6760c2408437b0bb58d261d0cdf8273d46a5a94e9c8e`).
3. **Batch 1 Manifest (`Stage13_Batch1_SHA256_Manifest.csv`):** **7/7 PASS** (self SHA-256 `2374a640eeac9c8942d431b65f3192f7e9e88a638d5768c02163fd9a225a1407`).
4. **Batch 2 Manifest (`Stage13_Batch2_SHA256_Manifest.csv`):** **9/9 PASS** (self SHA-256 `7fd345080b0b3d4c9efffd4137765470a11583ed5d0855100757dce093fffd83`).
5. **Completion Marker (`_markers/batch_2_DONE.json`):** Verified (`ca3b4498f16484234dc0ea42e350eaae3f2e758eb688cc05fb2d36eb988b6120`), matching all `9` artifacts + Batch 2 manifest, recording `ind_d02_executed: false` and `census_quarantined_gap: 79959`.
6. **Unauthorized Artifact Scan:** All `61` files inside `10_Stage13_Execution\v1` scanned; zero Batch 3–7, `IND-D02`, `wc21_*_clip_pct`, `IND-F04/F05`, or `SENS-01..07` files exist.
7. **Execution Script Audit (`scratch/run_stage13_batch2.py`):** Verified read-only SQLite URI loads (`?mode=ro`), atomic temporary writes (`_tmp_batch2` -> `os.replace`), guard invocation (`assert_blk02_resolved`, `assert_census_excluded_from_demand`, `guard_b04_census_quarantine`), and exact 14-indicator scope. Script copies pre-validated Stage 12B v2 GPKG fields for spatial indicators while checking raw asset hashes (`AUD-B2-04`); all values were independently verified here directly against raw assets.

---

## 3. Indicator-by-Indicator Reconstruction Verification Summary

Explicit verification scope is declared for every check (`EXHAUSTIVE` vs `SAMPLED`):

| Indicator | Verification Scope | Raw Source Verified Against | Key Observed Parity & Status |
|---|---|---|---|
| `IND-A13a` | **EXHAUSTIVE** (17 units, 18 mandals, 1,790 pts) | `A_apsdma_schools_lgd506` + `ref_analysis_units_17` / `ref_lgd_mandals_18` | `1,790` sum exact across 17 units & 18 mandals; `0` point-count diffs; `dens` max err `<= 4.95e-7`; `UNLINKED_ZERO_PSEUDOCODE_JOIN`. **PASS** (`AUD-B2-03` text note). |
| `IND-A13b` | **EXHAUSTIVE** (243,931 cells) | `A_apsdma_schools_lgd506` + `feat_grid_100m_polygons` | `STRtree` nearest distance: `max_poly_err = 0.00e+00 m`, `max_cent_err = 0.00e+00 m`, `straddle = 1,625` (`0` mismatches), `0` `dist_poly > dist_cent`, `float64`, `ind_a13b_udise_unlinked = True`. **PASS**. |
| `IND-B01` | **EXHAUSTIVE** (17 units, 18 mandals) | `WorldPop_2020_1km_Guntur_UTM44N.tif` & `WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif` | `0` cell-count diffs; `WP20` sum `1,863,176.9` (`max_diff = 0.0497`), `WP25` sum `1,909,023.6` (`max_diff = 0.0445`); Tier 2 ONLY (`0` WorldPop cols in Tier 3); `ind_b01_census_excluded = True`. **PASS**. |
| `IND-B04` | **EXHAUSTIVE** (18 mandals, 229 villages) | `pop_census2011_mandal_flagged`, `pop_census2011_village_repaired`, `Stage9B_Census_Population_Reconciliation.xlsx` | `2,200,291` vs `2,280,250` (`+79,959` / `+3.6340%`), `26` flagged rows, `11` zero-pop rows; `evidence_class = UNRESOLVED`, `demand_use_prohibited = True`, `ind_f05_census_quarantine_flag = True` across all rows. `0` Census cols in Tier 2/3. **PASS**. |
| `IND-C01` | **SAMPLED** (2,000 cells) + **EXHAUSTIVE** invariants (243,931) | `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` | `1,500` interior + `500` boundary exact polygon overlap: `max_err = 4.99e-3 m` (2-dec rounding); exhaustive `1.00–256.28 m`, `0` NaNs, `min <= mean <= max`, `dsm_surface_classification = COPERNICUS_GLO30_DSM_NOT_BARE_EARTH_DTM`. **PASS** (`AUD-B2-01`). |
| `IND-C02` | **SAMPLED** (2,000 cells) + **EXHAUSTIVE** formula (243,931) | `stage13_tier3_base_grid_243931.parquet` + raw DSM | Exact `relief = max - min >= 0` (med `0.78 m`, max `99.69 m`); `std >= 0`; canopy/rooftop surface caveats preserved. **PASS** (`AUD-B2-01`). |
| `IND-C03` | **EXHAUSTIVE** Horn 3x3 raster (`2,676,844 px`) + **SAMPLED** (2,000 cells) + **EXHAUSTIVE** grid | `Slope_Deg_30m_UTM44N_v2.tif`, `Slope_Pct_30m_UTM44N_v2.tif`, `DSM_v1` | Horn 3x3 `max_deg_diff = 3.48e-5 deg`, `max_pct_diff = 6.32e-5%`; 2,000-cell zonal `max_err = 4.998e-3 deg`; v2 TIFFs 2D EPSG:32644 (`SLOPE_UNITS` present, no `VERTICAL_DATUM`). **PASS** (`AUD-B2-01`). |
| `IND-C04` | **EXHAUSTIVE** district masks + 35 Tier-2 units | `ref_district_boundary_18` + `DSM_v1` / `Slope_Deg_v2` | GDAL `RasterizeLayer` matches `2,684,483 px` (`ALL_TOUCHED=FALSE`, `23.4404 m` / `0.7181 deg`) & `2,692,335 px` (`ALL_TOUCHED=TRUE`, `23.4539 m` / `0.7189 deg`); `blending_prohibited = True`. **PASS** (`AUD-B2-01`). |
| `IND-D01` | **EXHAUSTIVE** (243,931 cells / 24,393,100 px) | `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` (`V2.0.0`) | `0` class-pct mismatches across all 8 classes, `0` dominant-code mismatches, 100% sums == `100%`, `4,644` boundary cells unclipped, `0` `IND-D02` cols. **PASS** (`AUD-B2-01`). |
| `IND-D05` | **EXHAUSTIVE** (17 units & 18 mandals WC21; 17 units SIS-DP) | `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` + `lulc_apsac_sisdp_10k_repaired` | `wc21_total_ha = 241,605.8100 ha` (`diff = 0.0000 ha`), max pct diff `<= 0.00497%`; SIS-DP 10K 5-class overlay diff `<= 0.0050%`; `delta_built` err `1.78e-15`; `ind_d05_lulc50k_excluded = True`. **PASS**. |
| `IND-E01` | **EXHAUSTIVE** (243,931 cells x 3 networks) | `net_roads_apsdma`, `net_roads_apsac_vts`, `net_roads_apsac_pmgsy_drrp` | `max_err = 0.000e+00 m` for all 3; `exact_intersects == (dist == 0.0)` (`38,550`, `68,195`, `34,163` — `0` false zeros); `0` negatives; unmerged `float64`. **PASS**. |
| `IND-E04` | **EXHAUSTIVE** (35 units/mandals x 3 networks) | `net_roads_*` + `feat_analysis_units_17` / `feat_lgd_mandals_18` | Clipped lengths (`3,248.793 / 6,880.367 / 2,854.267 km`) match `<= 0.00049 km`; `dens_full <= dens_terr_wb <= dens_terr_wbrf` on 35/35 rows x 3 networks; `shift_ratio` err `0.0`; `sources_merged = False`. **PASS**. |
| `IND-F01` | **EXHAUSTIVE** (243,931 cells x 6 constraint layers + Tier 2) | `con_reserve_forest`, `con_krishna_flood_areas`, `con_flood_zones_mandal`, `con_hydro_*` | `max_dp_err = 0.000e+00 m`, `max_dc_err = 0.000e+00 m`, `0` `in`/`straddle` mismatches; dissolved Tier 2 area diff `<= 0.0049 ha`; `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` (authorized verbatim per v1.2); mandal flood provenance retained. **PASS**. |
| `IND-F02` | **EXHAUSTIVE** (243,931 cells & district/mandal polygons) | `ref_district_boundary_18` + `ref_lgd_mandals_18` | `239,287 + 2,298 + 2,346 = 243,931`; `5,610` internal border cells (`0` mismatches); `sum(dist_overlap_area_m2) = 2,416.056474 km²` == district polygon area. **PASS** (`AUD-B2-02` wording note). |

---

## 4. Specific Investigations Required by the Audit Mandate

### 4.1 Investigation: `IND-F01` `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`
Cross-checking all `v1.2` design and execution artifacts shows:
- **Authorized Literal Status:** `Stage13_Methodology_Design_v1.2.md` (`L41`), `Stage13_Open_Decisions_v1.2.md` (`L16`, `D13-05`), `Stage13_Indicator_Catalogue_v1.2.xlsx` (`Row 41`, `Validation_Procedure`), `Stage13_43_Indicator_Execution_Matrix.xlsx` (`IND-F01`, `Mandatory_QA_Checks`), `Stage13_Final_Runtime_Guardrails_Extraction.md` (`L39`, `L108`), and `Stage13_Runtime_Preflight_Checklist.md` (`L22`) explicitly require the exact string **`INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`**.
- **Prose Shorthand Elsewhere:** `Stage13_Execution_Architecture.md` (`L30`) and `Stage13_Dependency_Register.xlsx` use `INACTIVE` solely as prose summary.
- **Conclusion:** Batch 2's persistence of `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` on `100%` of `243,931` Tier-3 rows and all `35` Tier-2 rows is **strictly compliant**. No statutory buffers, exclusions, or Flood2024/ESZ assumptions were activated.

### 4.2 Investigation: `IND-F02` `"2,416.0565 km² overlap"` Ambiguity (`AUD-B2-02`)
Independent vector measurements in `EPSG:32644` establish:
- `ref_district_boundary_18` polygon area: **`2,416.056474 km²`** (`ref_analysis_units_17` sum = `2,416.056474 km²`; `ref_lgd_mandals_18` sum = `2,416.056474 km²`).
- `sum(dist_overlap_area_m2)` across all `243,931` cells: **`2,416.056474 km²`**.
- Full unclipped 100 m × 100 m grid box sum (`243,931 × 10,000 m²`): **`2,439.310000 km²`** (`+23.253526 km²` is the portion of the `4,644` boundary cells falling outside the Guntur boundary).
- Pairwise grid cell-to-cell overlap: **`0.0 m²`** (disjoint polygon grid).
Therefore, `2,416.0565 km²` is **the clipped district polygon area summed across cell-district intersections**, NOT cell overlap. The phrase `"district overlap sum"` in Batch 2 reports (`Stage13_Batch2_Execution_Report.md` L17; `Stage13_Batch2_Indicator_QA_Report.csv` R15) is flagged as **`MINOR` (`AUD-B2-02`)** for unambiguous relabeling in Batch 6/7 outputs.

### 4.3 Investigation: `IND-C01..C04` DSM-Not-DTM & Evidence Class Normalization (`AUD-B2-01`)
All persisted data artifacts (`dsm_surface_classification = 'COPERNICUS_GLO30_DSM_NOT_BARE_EARTH_DTM'`, `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` vs 2D `Slope_*_v2.tif`, separated `2,684,483 px` strict vs `2,692,335 px` buffered masks in `stage13_ind_c04_dsm_district_ref.csv`) uphold the DSM-not-DTM separation cleanly. Only the metadata label string in QA/Lineage reports (`'VERIFIED (as DSM)'`, `'VERIFIED (as DSM slope)'`, `'VERIFIED (interior)'`, `'VERIFIED_AS_DSM_PROVISIONAL_AS_DTM'`) deviates slightly from `AUD13-05`'s single-token `'VERIFIED'` (`MINOR`, `AUD-B2-01`).

### 4.4 Cross-Indicator & Stage 11 Framework Checks
- Zero Census population values appear in any demand metric (`IND-B04` strictly isolated; `0` leaked fields).
- Zero UDISE+ school attributes or `pseudocode` links touch `IND-A13a` or `IND-A13b`.
- `lulc_apsdma_50k_2015_16_repaired` is completely excluded (`ind_d05_lulc50k_excluded = True`).
- All 3 road networks (`APSDMA`, `VTS`, `PMGSY`) remain unmerged (`ind_e04_sources_merged = False`), with monotonic terrestrial density ordering (`dens_full <= dens_terr_wb <= dens_terr_wbrf`) across all `35` Tier-2 rows and all `3` sources.
- `Stage 11` 5-category suitability/classification fields, invented thresholds, weights, scores, rankings, and parcel ownership/vacancy claims are **completely absent (`0` hits)**.

---

## 5. Findings Register Summary

| Finding ID | Severity | Scope | Summary & Required Action |
|---|---|---|---|
| `AUD-B2-01` | **MINOR** | `IND-C01..C04`, `IND-D01` | Parenthetical `evidence_class` variants in Batch 2 QA/Lineage/Exec/C04 ref CSV vs strict Catalogue v1.2 single token `'VERIFIED'` (`AUD13-05`). Map to `'VERIFIED'` in Batch 6 completeness tallies while retaining limitation caveats. |
| `AUD-B2-02` | **MINOR** | `IND-F02` | Ambiguous phrase `"2,416.0565 km2 district overlap sum"` in Exec Report & QA CSV. Clarify in Batch 6/7 synthesis that this equals `Σ area(cell_i ∩ District) = district polygon area`, not pairwise overlap. |
| `AUD-B2-03` | **MINOR** | `IND-A13a` | QA CSV calls `0.7807 pts/km2` `"mean terr dens"`; it is the district-wide pooled ratio (`1,790 / 2,292.8703 km²`), distinct from unweighted arithmetic means (`0.7749` units / `0.8927` mandals). |
| `AUD-B2-04` | **OBSERVATION** | Provenance / Script | Script copies Stage 12B v2 pre-computed spatial fields while hashing raw layers; independent audit reconstructed raw Stage 9B & GeoTIFF sources directly with 100% parity. |
| `AUD-B2-05` | **OBSERVATION** | Parquet CRS & Dependencies | Tier-3 Parquet lacks GeoParquet `geo` key (tabular UTM44N + `cell_id` join); shared `terr_excl_wb_rf_km2` denominator warnings must remain active in Batch 6/7. |
| `AUD-B2-06` | **OBSERVATION** | `IND-F01` Flood Zones | `con_flood_zones_mandal` (`7` core polygons > 7,945 ha touching `5` adjacent borders = `12/18` intersecting) preserves coarse mandal provenance; keep separate in Batch 5 (`SENS-07`). |

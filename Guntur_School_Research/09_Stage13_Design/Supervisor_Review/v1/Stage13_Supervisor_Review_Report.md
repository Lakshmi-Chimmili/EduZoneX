# Stage 13 — Independent Supervisor Review Package & Audit Report

**Review Date:** 2026-12-10  
**Reviewed Package:** `09_Stage13_Design/v1/` (read-only audit; zero files modified)  
**Review Package Folder:** `09_Stage13_Design/Supervisor_Review/v1/`  
**Execution Guard:** **Zero Stage 13 calculations executed; Stages 1–12B untouched; zero weights, cutoffs, suitability scores, legal setbacks, or corridors created.**

---

## 1. Executive Audit Verdict

All `6` deliverables in `09_Stage13_Design/v1/` were read completely (`3` Markdown specifications, `Stage13_Indicator_Catalogue.xlsx` across `4` sheets / `38` indicators × `21` columns, `Stage13_Data_Lineage_Register.xlsx` across `2` sheets / `13` local + `9` unavailable/unresolved entries, and `Stage13_Design_SHA256_Manifest.csv`). Complete verbatim contents are preserved in `Stage13_Source_Design_Complete_Extract.md`, and complete tabular audit matrices are stored in `Stage13_Indicator_Review_Audit.xlsx`.

- **Recommend `APPROVE` as designed:** **`22`** indicators (`IND-A04`, `A05`, `A06`, `A07`, `A09`, `A12`, `B01`, `B02`, `B04`, `C01`, `C02`, `C03`, `C04`, `D01`, `D04`, `D05`, `E01`, `E02`, `E03`, `E04`, `F01`, `F02`)
- **Recommend `REVISE` before Stage 13 computation:** **`13`** indicators (`IND-A01`, `A03`, `A08`, `A10`, `A11`, `A13`, `B03`, `C05`, `D02`, `D03`, `E05`, `F04`, `F05`)
- **Recommend `REJECT` from active Stage 13 catalogue:** **`3`** indicators (`IND-A02` pooled SCR as standalone indicator; `IND-B05` 2011 Census child cohort; `IND-F03` `2/18`-mandal unverified ULB poramboke overlay)

> [!IMPORTANT]
> **Bottom-Line Supervisor Guidance:** Stage 13 Design `v1` is technically well-grounded in Stage 11A and Stage 12B v2, and passes `100%` of raw schema checks (`76/76` file paths, `719/719` fields). However, **before executing calculations**, the supervisor should resolve **`D13-01`–`D13-07`** and authorize a targeted **`v1.1` catalogue refinement** fixing **`8` cross-document inconsistencies**, decomposing **`4` overloaded indicator rows** (`A08`, `A10`, `A11`, `A13`), refactoring `IND-F04` into atomic tally slots, removing `IND-B05`/`IND-F03`/`IND-A02`, and purging implied cutoffs in `IND-C05`/`D02`/`F05`.

---

## 2. Decision-by-Decision Explanation (`D13-01` to `D13-07`)

| ID | Issue | Empirical Stake / Trade-Off | Recommendation |
|---|---|---|---|
| **`D13-01`** | **Management Strata (`{1,2,3}` vs Stage 12B `udise_pub_*`)** | Private Unaided `{5}` = `73.67%` enrolment (PTR `33.20`) vs Local Body `{3}` = `20.71%` (SCR `19.45`, PTR `17.84`; spikes to `25.23` in Tadepalle & `34.20` in `GNT_EW` Dept of Ed). Stage 12B v2 `udise_pub_*` pooled `{1,2,3,4,90,92,98}` (`+90` Aided + `11` Unrecognized Madarsa). | **Approve Opt A:** Compute clean 5-stratum disaggregation directly from `Guntur_School_Master_2024_25.csv`; do not reuse Stage 12B v2 pooled `udise_pub_*`. |
| **`D13-02`** | **Boundary WorldCover Clipping (`IND-D02`, `4,644` cells)** | Full-box `wc21_*_pct` imports external Palnadu/Bapatla/Krishna pixels on `4,644` border cells (`2,298` centroid-in + `2,346` centroid-out). | **Approve Opt A:** Compute clipped shares inside `ref_district_boundary_18` (`wc21_<cls>_clip_pct` + `wc21_clip_px_n`) alongside unclipped `IND-D01`. |
| **`D13-03`** | **Copernicus DSM vs Absent Bare-Earth DTM (`IND-C05`)** | radar DSM includes buildings/canopy; LiDAR DTM & `HEM` masks absent. Treating DSM slope as bare earth misleads urban/orchard cells. | **Approve Opt A:** Keep DSM-not-DTM caveat strict; replace thresholded regimes in `IND-C05` with continuous bivariate quantile diagnostics. |
| **`D13-04`** | **`GNT_EW` Split & Tier-2 Demand Isolation** | UDISE+ blocks `GUNTUR`/`GUNTUR EAST` (`589` schools) lack clean LGD `5074`/`6833` mapping; Census `79,959` unresolved. | **Approve Opt A:** Keep all UDISE+ metrics strictly on `17` units (`GNT_EW` combined) and `1 km` WorldPop at Tier 2 (`0` `100 m` downscaling). |
| **`D13-05`** | **Legal Setback Activation Gate (`APBR 2017–2026`)** | `6` G.O. amendments missing (`401, 180, 175, 145, 7, 20`), `G.O.4`/`273` OCR table checks incomplete, Irrigation FTL uncertified, APCRDA/GP polygon absent. | **Approve Opt A for Stage 13 / Mandate Opt B before Stage 14:** Keep `legal_rule_status = INACTIVE`; compute zero guessed setbacks. |
| **`D13-06`** | **Blocked `HTTP 499` Hazard & ESZ Layers** | `APSAC/PROTECTED` (ESZ) & `APSDMA/Flood` + `APSDMA2025` (2024 flood) blocked. | **Supervisor Choice:** Acquire authorized vector exports (Opt B) or retain universal `HTTP 499` blind-spot locks (Opt A). |
| **`D13-07`** | **Zero Invented Cutoffs / Empirical Policy** | Stage 11A removed arbitrary thresholds (`tau_theta`, cluster cutoffs). | **Approve Strictly:** Keep Stage 13 `100%` threshold-free; expose raw values, empirical quantiles `P10..P90`, and intervals. |

---

## 3. Critical Synthesis of Cross-Cutting Audit Findings

### 3.1 Duplicate & Highly Correlated Indicator Clusters (`9` Clusters Audited)
- **Deterministic Duplicates / Pools:** `IND-A02` (`SCR_pooled`) is an exact algebraic weighted pool of `IND-A01`. `IND-B02` is derived strictly from `IND-B01`. `IND-C04` is the `ALL_TOUCHED=FALSE` aggregation of `IND-C01..C03`. `IND-D02..D05` are clipped/linear transforms of `IND-D01`. `IND-E02`, `E03`, `E05` are deterministic transforms of `IND-E01`.
- **Shared Numerators & Denominators:** `enr_total` drives `IND-A01`, `A02`, `A03`, `A11`, `A12`, `B03`; `ind_classrooms_condition_sum` drives `IND-A01`, `A02`, `A05`; `total_tch` drives `IND-A03`, `A04`; `terr_excl_wb_rf_km2` drives `IND-A12`, `B01`, `E04`.
- **Physical/Empirical Covariance:** Cross-road Pearson correlation `r = 0.45–0.54` (`IND-E01`); canopy/building heights co-drive `IND-C02`, `C03`, `C05`, `D01`; fluvial flood/hydrology/surface water co-vary (`IND-D04`, `IND-F01`).

### 3.2 Ecological Fallacy & Spatial-Resolution Risks (`8` Traps Identified)
1. **`GNT_EW` Intra-Urban Masking (`IND-A01..A12`):** `589` schools pooled across `~189.84 km²` mask ward-level crowding.
2. **`IND-B03` Cross-Scale Commuting Fallacy:** Dividing `2024–25` institutional attendance (`enr_total`) by `1 km` all-age resident WorldPop mixes student inflows with residential catchment.
3. **DSM Canopy/Rooftop Pseudo-Steepness (`IND-C01..C05`):** `30 m` DSM gradients in urban/orchard cells reflect rooftops/trees, not bare ground; `ALL_TOUCHED=TRUE` (`2,692,335` px) vs `FALSE` (`2,684,483` px) shifts district baseline by `7,852` exterior-centered pixels.
4. **Border-Cell Cross-District Leakage (`IND-D01` vs `D02`):** Unclipped `100 m` WorldCover boxes on `4,644` border cells import outside-district pixels.
5. **Internal Mandal-Border Quantile Skew (`IND-E05`, `IND-F02`):** `5,610` internal border cells assigned 100% to one `mandal_lgd` shift summed areas up to `17.31 ha` (`AUD-F2`) and perturb unweighted mandal quantiles.
6. **Coarse Binary Mandal Flood Polygon (`IND-F01`):** `con_flood_zones_mandal` marks `98,114` cells (~40.2% of grid) uniformly flood-affected across `12/18` mandals.
7. **Sub-Grid Edge Straddling (`straddle_*`):** `dist_poly == 0.0` coincides with up to `70.71 m` clear interior ground within the same `1 ha` square.
8. **Unlinked APSDMA vs UDISE+ Points (`IND-A13`):** `1,790` unlinked points vs `1,818` UDISE+ rows prohibit attribute transfer.

### 3.3 Indicators That Cannot Be Calculated Reliably From Available Data
- **Quarantined / Missing District Coverage:** `IND-B04` & **`IND-B05`** (Census 2011 `79,959` gap, `Guntur East` `109,216 / 11 HH`, 15-year cohort obsolescence -> **REJECT `IND-B05`**); **`IND-F03`** (`opt_ulb_govt_lands_unverified` absent in `16/18` mandals & `>89%` poramboke in `2/18` -> **REJECT as active indicator**); Statutory setbacks (`6` missing G.O.s, OCR/CRDA/FTL gaps), Flood 2024 & ESZ (`HTTP 499`), Bare-Earth LiDAR DTM, Road Travel-Time, District CCLA Parcel Tenure.
- **Not Directly Computable from Stage 12B v2 GPKG Alone:** Clean `{1,2,3}` vs `{4}` UDISE+ indicators (`IND-A01/A03..A12`) require reading `Guntur_School_Master_2024_25.csv`; `IND-D02` requires masking `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif`; `IND-E05` requires grouping `feat_grid_100m_polygons`.

### 3.4 Confirmed Cross-Document Inconsistencies (`8` Found)
1. **`INC-01` (Major):** `IND-A01`/`A03` list Stage 12B v2 `udise_pub_scr`/`ptr` (which pool `{1,2,3,4,90,92,98}`) without explicitly prohibiting reading them in Stage 13 computation.
2. **`INC-02` (Major):** `Evidence_Completeness_Framework.md` uses compound multi-state strings inside 8 domain slots (`E_School`, `E_Terrain`, `E_LandCover`, `E_HazardPhys`), preventing deterministic `n_VER + ... == 8` tally arithmetic in `IND-F04`.
3. **`INC-03` (Major):** `D13-07` prohibits Stage 13 cutoffs, yet `IND-C05` proposes discrete categories, `IND-D02` proposes `N_in_dist_total < 10`, and `IND-F05` encodes boolean thresholded flags (`CELL_DSM_SURFACE_BIAS`, `CELL_ROAD_SPREAD_HIGH`).
4. **`INC-04` (Major):** `IND-B05` tries to filter clean 2011 Census mandals without a persisted clean-mandal column and conflicts with `SRC-L12` / Methodology quarantine.
5. **`INC-05` (Moderate):** `IND-A08`, `A10`, `A11`, `A13` bundle multiple distinct denominators/units inside single rows.
6. **`INC-06` (Moderate):** `IND-D02` lacks locked output schema names in `SRC-L04`, leaving `IND-D03`/`D04` border cell default ambiguous.
7. **`INC-07` (Minor-Moderate):** `IND-E05` needs weighted/centroid sensitivity across `5,610` internal mandal-border cells (`IND-F02`).
8. **`INC-08` (Minor):** `Data_Lineage_Register.xlsx` omits Stage 7 GPKG & Stage 10 Dictionary references (`Stage12B_Feature_Dictionary_v2.xlsx` delegates legacy columns there) and `SRC-L01` omits `mandal_name_lgd`.

---

## 4. Per-Indicator Verdict Summary (`IND-A01` to `IND-F05`)

Full 16-column per-indicator audit details (formula, numerator, denominator, scale, source, limitations, validation, correlation, fallacy risk, reliability, verdict, required revision) are stored in `Stage13_Indicator_Review_Audit.xlsx` (`38_Indicator_Audit_Verdicts`).

| Verdict | Indicator IDs | Summary Action |
|---|---|---|
| **APPROVE (`22`)** | `IND-A04`, `A05`, `A06`, `A07`, `A09`, `A12`, `B01`, `B02`, `B04`, `C01`, `C02`, `C03`, `C04`, `D01`, `D04`, `D05`, `E01`, `E02`, `E03`, `E04`, `F01`, `F02` | Approved conceptually for Stage 13 (pending `D13-01`..`D13-07` sign-off; `B04` remains quarantined audit guard). |
| **REVISE (`13`)** | `IND-A01`, `A03`, `A08`, `A10`, `A11`, `A13`, `B03`, `C05`, `D02`, `D03`, `E05`, `F04`, `F05` | Revise specification (`v1.1`): enforce `{1,2,3}` isolation, split multi-denominator rows (`A08`/`A10`/`A11`/`A13`), standardize `IND-D02`/`D03` clipped schema, rename `B03`, remove cutoffs in `C05`/`D02`/`F05`, weight `E05`, atomize `F04` tally slots. |
| **REJECT (`3`)** | `IND-A02`, `IND-B05`, `IND-F03` | Remove as standalone active Stage 13 indicators (demote `A02` to `A01` QA benchmark; drop obsolete `B05`; keep `F03` strictly in Stage 9B offline notes). |
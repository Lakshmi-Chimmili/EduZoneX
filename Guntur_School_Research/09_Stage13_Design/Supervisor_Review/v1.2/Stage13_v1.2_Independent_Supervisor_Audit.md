# Stage 13 Design `v1.2` — Final Independent Supervisor Audit Report (Read-Only)

**Audit Date:** 2026-12-10  
**Project:** *An Explainable, Constraint-Aware Quantitative–Symbolic Geospatial Framework for School-Need and Feasibility Zone Screening* (Guntur District, AP)  
**Audited Design Directory:** `C:\Guntur_School_Research\09_Stage13_Design\v1.2\` (`8` deliverables inspected directly on disk)  
**Prior References Inspected:** `v1.1\`, `Supervisor_Review\v1.1\Stage13_v1.1_Independent_Supervisor_Audit.md`, and raw `stage13_schema_dump.json`  
**Audit Scope:** Strictly read-only Audits **A, B, C, D, E** conducted independently of `Stage13_v1.2_Validation_Report.md`. Zero Stage 13 calculations executed.

---

## 1. Overall Executive Audit Verdict & Calculation Authorization Decision

### **Verdict: `APPROVE`** *(Ready for Stage 13 Execution with Mandatory Runtime Guards; `0` Critical, `0` Major, `0` Moderate, `3` Minor Documentation Notes `FIN-D01`–`FIN-D03`)*

- **Should Stage 13 Indicator Calculations Be Authorized?:** **YES — Authorize Stage 13 Descriptive Indicator Execution (`Stage 13A` / `Stage 13B`)** under the locked **`v1.2`** specification without requiring a `v1.3` design rewrite, **strictly subject to the mandatory execution-time runtime guards in Section 7** (`IND-D02` must run prior to `IND-D03`/`D04`; `IND-B04` must remain quarantined; `IND-A09`/`A10d` must persist separated columns; legal setback rules must stay `INACTIVE`; zero MCDA/fuzzy/neural/DST weights or suitability corridors may be produced).
- **Why `APPROVE` (and Not `REVISE`):** Independent cell-by-cell inspection across all workbooks, schemas, markdown specifications, and SHA-256 manifests confirmed that all five **`AUD13-01`–`AUD13-05`** conditions from the `v1.1` supervisor audit are **substantively `RESOLVED`**, all **`43`** active indicators satisfy all `10` Audit B criteria within explicitly framed epistemic bounds, all **`80`** dataset paths and **`733`** literal source fields verify directly against raw schemas on disk, and zero unsupported land-availability, flood-safety, bare-earth, or suitability claims exist.
- **Transparency Statement (`3` Minor Non-Blocking Notes Observed Independently):** Independent cross-checking beyond the author's validation script surfaced **`3` minor documentation housekeeping findings (`FIN-D01`–`FIN-D03`)** cited verbatim in Section 5. None invalidates any indicator formula, source schema, denominator, spatial scale, or scientific restriction, and each is safely addressed during execution logging or optional post-hoc cleanup.

---

## 2. Audit A — Independent Verification of `AUD13-01` through `AUD13-05`

| Audit Finding | Audited Target & Method | Observed Evidence Across Actual `v1.2` Files | Independent Status |
|---|---|---|---|
| **`AUD13-01`** | Regex/cell scan for `udise_pub_*`, `udise_scr_calc`, `udise_ptr_calc`, `udise_priv_*`, retired `IND-A02`/`B05`/`F03`, and pre-split `IND-A08`/`A11` | Zero obsolete comparison/selection phrases (`retain udise_pub_*`, `or udise_pub_*`); `SRC-L02` `Referenced_Source_Fields` cleanly removes `udise_scr_calc`, `udise_ptr_calc`, and `udise_priv_*`; `0` retired/pre-split IDs in active Catalogue cells (excluding `Parent_v1_ID` lineage column); all `5` clean UDISE+ strata strictly use Stage 7 CSV and preserve explicit Stage 12B pooled prohibitions (`Formula`, `SEP-02`, `SRC-L01/L02`). | **`RESOLVED`** |
| **`AUD13-02`** | Cross-file scan for WorldCover schema & Lineage inputs on `IND-D02`, `D03`, `D04`, `E05`, `SENS-05`, `SRC-L03/L04/L13` | Zero `_clipped_pct` or `N_in_dist_total` occurrences in active specs (`26` aligned `wc21_<cls>_clip_pct` / `wc21_clip_px_n` / `wc21_clip_method` references verified); `IND-D03` `Denominator` = `wc21_clip_px_n`; `IND-D04` `Input_Dataset` adds `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` & `ref_district_boundary_18` + `IND-D02` dependency; `IND-E05` Regime C adds `feat_lgd_mandals_18` & `ref_lgd_mandals_18`. *(See `FIN-D03` for `<class>` text variant in Crosswalk INC-06.)* | **`RESOLVED`** |
| **`AUD13-03`** | Pattern scan for `700 m`, `> 700`, `P90`, `< 10 px`, or fixed screening cutoffs | `(> 700 m P90)` removed cleanly from `IND-E02` `Missing_Data_Treatment`; zero operational distance/pixel cutoffs in `Catalogue`, `Lineage`, `Framework`, `Methodology`, or `Open_Decisions`; `P90` appears solely as an empirical quantile summary `(P10, P50, P90)` or in audit deletion logs (`D13-07` compliant). | **`RESOLVED`** |
| **`AUD13-04`** | Cell inspection of `IND-A09` (`Row 11`), `IND-A10d` (`Row 15`), `SENS-02`, & `Methodology` | `IND-A09` locks `ind_a09_ramp_deficit_all_pct` (`N=1,818`) vs `ind_a09_handrail_deficit_cond_pct` (`n=1,678`, `n=140` `NOT_APPLICABLE`); `IND-A10d` locks `ind_a10d_no_pg_all_pct` (`N=1,818`) vs `ind_a10d_no_alt_pg_cond_pct` (`n=108`, `n=1,710` `NOT_APPLICABLE`). Explicit denominator counts & never-combine rules enforced. | **`RESOLVED`** |
| **`AUD13-05`** | All `43` `Evidence_Class` cells, `IND-A12` direction, & cross-doc `IND-F04` schema + dependency parity | `43/43` Catalogue rows hold strictly ONE controlled status (`27` `VERIFIED`, `15` `PROVISIONAL`, `1` `UNRESOLVED`) with caveats in `Expected_Limitations`; `IND-A12` reads `concentrated institutional attendance (commuting-hub capacity pressure), NOT concentrated resident demand`; all `8` `IND-F04` status fields (`ev_s1_udise_core_status`..`ev_s8_crit_unavail_status`) and `5` tally fields (`ev_n_verified`..`ev_n_not_applicable`) match byte-for-byte across Methodology, Catalogue, and Framework summing to `8`; `IND-F04` `Correlations` cleanly distinguishes `8` constructs (`S1`–`S8`) from `43` indicators without circularity. | **`RESOLVED`** |

---

## 3. Audit B — Methodological Soundness Review & High-Risk Topic Audit

### 3.1 Ten Critical Geospatial & Statistical Boundaries Verified
1. **UDISE+ (`1,818`) vs APSDMA (`1,790`):** Strictly unlinked (`IND-A01..A12` vs `IND-A13a/b`, `SEP-03`); zero pseudocode matching or cell attribution.
2. **Institutional Attendance vs Resident Demand:** `IND-A12` & `IND-B03` measure commuting-affected institutional concentration, never NER/GER or unmet residential demand.
3. **WorldPop `1 km` Scale Isolation:** `IND-B01..B03` locked strictly at Tier 2 (`17` units / `18` mandals); zero `100 m` downscaling; `ev_s2_worldpop_1km_status = NOT_APPLICABLE` at `100 m`.
4. **Copernicus GLO-30 DSM vs Bare-Earth DTM:** `IND-C01..C04` strictly defined as DSM elevation/slope (`ALL_TOUCHED=FALSE` vs `TRUE` isolated); continuous surface bias tracked in `IND-C05`.
5. **Correlated Road Sources:** `APSDMA`, `VTS`, and `PMGSY` (`r = 0.4496–0.5443`) kept strictly unmerged (`IND-E01..E05`); VTS `5` self-overlaps (`205.6 m`) & PMGSY urban bias documented; Euclidean only.
6. **Mandal-Level Flood Guard:** `con_flood_zones_mandal` (`7` coarse binary polygons covering `12/18` mandals = `98,114` cells) cannot be mislabeled as verified `100 m` cell flood observation (`IND-F01`), while `FLOOD2024_HTTP499_UNAVAILABLE = True` blocks flood-free claims.
7. **ESA WorldCover Compositional Proportions:** `8` classes sum to `100%`; `77.49%` cropland isolated (`IND-D03`); `4,644` border cells bound to `IND-D02` (`wc21_<cls>_clip_pct`).
8. **Internal Mandal-Border Cells (`5,610`):** `IND-F02` prevents `17.31 ha` area-summation fallacy; `IND-E05` enforces Regimes A/B/C with `feat_lgd_mandals_18` & `ref_lgd_mandals_18`.
9. **Census `2011` (`79,959` Gap) & `IND-B04`:** Quarantined exclusively as an `UNRESOLVED` data-quality guard (`IND-B05` rejected); never used in Stage 13 demand denominators.
10. **Govt-Land Vacancy & Legal Rules:** `IND-F03` rejected/absent; `legal_rule_status = INACTIVE` pending Stage 12A legal completeness (`6` missing G.O.s + FTL + CRDA boundary).

### 3.2 Special Finding on Computable-but-Bounded Indicators (Never Over-Interpreted)
- **Zero indicators are uncomputable or scientifically invalid**, provided `IND-B04` stays strictly quarantined as an audit-gap check, `IND-A11c` (`Tadepalle bpl_missing_row_count=1`, `390` omitted Minority rows, `868` omitted CWSN rows) is never zero-filled or used for district ranking, `IND-A10c` (`n=188` HS schools) is reported with raw denominator counts due to small stratum cell sizes, and `IND-F01`/`F04`/`F05` stay non-compensatory (`SEP-09`).
- **Dependence Structure (`43` Indicators Across `8` Constructs):** `3` indicators are structurally **Independent** (`IND-A10a`, `B04`, `F02`/`F04`/`F05` governance group = `5` total), `20` are **Partially Dependent**, and `18` are **Strongly Dependent** on shared numerators/denominators/rasters (logged identically in [Stage13_v1.2_Indicator_by_Indicator_Audit.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Indicator_by_Indicator_Audit.xlsx)). Downstream analysis must NEVER treat these `43` indicators as `43` independent statistical votes.

---

## 4. Audit C — Research Integrity & Claim Boundaries (`10/10 PASS`)

Verified across `v1.2` that zero deliverables claim or imply: `(1)` vacant/available school land, `(2)` verified ownership/encumbrance, `(3)` parcel-level feasibility, `(4)` certified flood safety (`HTTP 499` retained), `(5)` certified forest/ESZ clearance (`HTTP 499` retained), `(6)` engineering bare-earth terrain suitability, `(7)` UDISE+-APSDMA school linkage, `(8)` trained neural/neuro-symbolic weights, `(9)` MCDA/fuzzy/DST fusion, or `(10)` statutory compliance while `legal_rule_status = INACTIVE`. Missing evidence is never treated as absence of risk.

---

## 5. Audit D — Cross-Document Consistency & Independent Findings Register (`FIN-D01`–`FIN-D03`)

All **`38/38`** `v1` indicators trace accurately across [Stage13_Revision_Crosswalk_v1.2.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/v1.2/Stage13_Revision_Crosswalk_v1.2.xlsx) (`22` retained, `13 -> 21` revised/decomposed, `3` rejected `IND-A02/B05/F03` verified absent). Independent deep checking uncovered **`0` Critical**, **`0` Major**, **`0` Moderate**, and **`3` Minor** non-blocking findings:

| Finding ID | Severity | Exact File, Sheet, Row & Field Citation | Independent Observation | Recommended Handling |
|---|---|---|---|---|
| **`FIN-D01`** | **Minor** | `Stage13_Indicator_Catalogue_v1.2.xlsx` -> `Indicator_Catalogue` Rows `6` (`IND-A06`), `10` (`A08c`), `11` (`A09`), `13` (`A10b`), `14` (`A10c`), `15` (`A10d`), `35` (`D05`) `Col Exact_Source_Fields` vs `Stage13_Data_Lineage_Register_v1.2.xlsx` -> `Local_Data_Lineage` Rows `2–4` (`SRC-L01..L03`) `Col Referenced_Source_Fields` | `11` valid disk fields referenced in `Exact_Source_Fields` (`pucca_building_blocks`, `total_boys_cwsn_toilet`, `total_girls_cwsn_toilet`, `availability_of_handrails`, `ict_lab_yn`, `phy_lab_cond`, `playground_alt_yn` on Stage 7 CSV; `sisdp10k_agri_pct`, `sisdp10k_forest_pct`, `sisdp10k_waste_pct`, `sisdp10k_water_pct` on Stage 12B v2 GPKG) exist cleanly on disk (`100%` verified) yet were omitted from explicit enumeration in `SRC-L01`/`L02`/`L03` (`SRC-L13` covers `sisdp10k_*` via wildcard). | Non-blocking for Stage 13 calculations because all `11` fields exist on disk and validate in Catalogue. Sync into `SRC-L01..L03` during next routine metadata update. |
| **`FIN-D02`** | **Minor** | `Stage13_Indicator_Catalogue_v1.2.xlsx` -> `Indicator_Catalogue` Row `32` (`IND-D02`, `Evidence_Class=PROVISIONAL`) vs Rows `33` (`IND-D03`) & `34` (`IND-D04`, `Evidence_Class=VERIFIED`) | `IND-D03` and `IND-D04` evaluate `4,644` border cells (`1.9%`) using `IND-D02` outputs, while `IND-D02` itself is `PROVISIONAL` pre-execution (`Expected_Limitations` on both rows accurately notes border dependency & `Framework` `S4` keeps border cells `PROVISIONAL` pre-`D02`). | Non-blocking runtime sequencing rule: Stage 13 execution scripts MUST execute & QA-validate `IND-D02` prior to writing `IND-D03` and `IND-D04` border-cell metrics. |
| **`FIN-D03`** | **Minor / Cosmetic** | `Stage13_Indicator_Catalogue_v1.2.xlsx` -> `Indicator_Catalogue` Row `1` Col `C` (`v1_to_v1_1_Action`); `Stage13_Revision_Crosswalk_v1.2.xlsx` -> `INC_01_to_08_Resolution` Row `1` Col `D` (`Resolution_Status_in_v1_1`) & Row `7` (`INC-06`, `wc21_<class>_clip_pct`) | Legacy `v1_1` column header names survived on `2` Excel columns alongside `v1.2` rows, and `INC-06` text writes `wc21_<class>_clip_pct` instead of canonical `wc21_<cls>_clip_pct`. | Informational only; zero ambiguity in Stage 13 execution scripts (`wc21_<cls>_clip_pct` enforced). |

---

## 6. Audit E — SHA-256 Integrity Verification

All **`13` SHA-256 manifests** (`Stage9B` `86`, `Stage10` `98`, `Stage11` `105`, `Stage11A` `113`, `Stage12A` `35`, `Stage12A_Rev` `43`, `Stage12B_v1` `19`, `Stage12B_Audit` `15`, `Stage12B_v2` `17`, `Stage13_v1` `5`, `Stage13_SupRev_v1` `3`, `Stage13_v1_1` `7`, `Stage13_v1_2` `7`) plus `Supervisor_Review\v1.1\Stage13_v1.1_Independent_Supervisor_Audit.md` (`1`) verified directly on disk with **`0` missing** and **`0` mismatched** hashes. Detailed manifest hashes are logged in [Stage13_v1.2_Cross_Document_Consistency.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Cross_Document_Consistency.xlsx).

---

## 7. Unresolved Methodological Risks (Stage 14 Gate) & Mandatory Execution Guardrails

1. **External Agency Blockers Remaining Until Stage 14:** `6` missing APBR `2017–2026` amendments (`401`, `180`, `175`, `145`, `7`, `20`), `HTTP 499` blocked Sept-2024 Flood & Wildlife ESZ endpoints, unreconciled Census `2011` (`79,959` gap), absent CCLA Webland tenure (`16/18` mandals missing), uncertified FTL/gazetted RF polygons, bare-earth DTM absence, and unlinked APSDMA (`1,790`) vs UDISE+ (`1,818`) school IDs.
2. **Mandatory Guardrails Upon Authorizing Stage 13 Calculations:** Execute `IND-D02` before `IND-D03`/`D04` (`FIN-D02`); strictly quarantine `IND-B04`; never read `udise_pub_*` / `udise_scr_calc` / `udise_ptr_calc`; persist `IND-A09` & `IND-A10d` dual denominator columns separately without combining; enforce `ev_n_verified + ev_n_provisional + ev_n_unresolved + ev_n_unavailable + ev_n_not_applicable == 8`; maintain zero weights, scores, thresholds, or active legal setbacks.

---

## 8. Indicator-by-Indicator Audit Summary (`43` Active Indicators)
*(Full `17`-column Audit B evaluation per indicator persisted in [Stage13_v1.2_Indicator_by_Indicator_Audit.xlsx](file:///C:/Guntur_School_Research/09_Stage13_Design/Supervisor_Review/v1.2/Stage13_v1.2_Indicator_by_Indicator_Audit.xlsx).)*

| Indicator_ID | Cat Row | Domain | Evidence_Class | Dependence | Audit_Status | Key Risk / Audit Verification |
|---|---|---|---|---|---|---|
| `IND-A01` | Row `2` | `A_School_Need` | `VERIFIED` | Strongly Dependent | **`PASS`** | Shares enr_total (A03, A11a/b, A12, B03) and ind_classrooms_condition_sum (A05). |
| `IND-A03` | Row `3` | `A_School_Need` | `VERIFIED` | Strongly Dependent | **`PASS`** | Shares enr_total (A01, A11a/b, A12, B03) and total_tch (A04). |
| `IND-A04` | Row `4` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS`** | Shares total_tch denominator with IND-A03; distinct contract/part-time construct. |
| `IND-A05` | Row `5` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS`** | Shares ind_classrooms_condition_sum denominator with IND-A01; self-reported condition. |
| `IND-A06` | Row `6` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS_OBS`** | Relates to urban density & management {5} rented status; FIN-D01 missing pucca_building_blocks in SRC-L01. (`FIN-D01`: pucca_building_blocks absent in Lineage) |
| `IND-A07` | Row `7` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS`** | Complements IND-A06; preserves ambiguous codes 6 ('Others') & 8 ('Under const'). |
| `IND-A08a` | Row `8` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS`** | Sex-applicable toilet presence (1,790/1,806); feeds numerator scope of IND-A08b. |
| `IND-A08b` | Row `9` | `A_School_Need` | `VERIFIED` | Strongly Dependent | **`PASS`** | Shares enr_boys/enr_girls (A11b) and functional toilet counts (A08a). |
| `IND-A08c` | Row `10` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS_OBS`** | Universal sex-applicable CWSN check (1,790/1,806); FIN-D01 missing total_*_cwsn_toilet in SRC-L01. (`FIN-D01`: total_boys_cwsn_toilet, total_girls_cwsn_toilet absent in Lineage) |
| `IND-A09` | Row `11` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS_OBS`** | Handrail applicability (n=1,678) gated deterministically on availability_ramps==1; FIN-D01 missing availability_of_handrails in SRC-L01. (`FIN-D01`: availability_of_handrails absent in Lineage) |
| `IND-A10a` | Row `12` | `A_School_Need` | `VERIFIED` | Independent | **`PASS`** | Distinct 5-source drinking water union & handwash facility indicators across N=1,818. |
| `IND-A10b` | Row `13` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS_OBS`** | Varies by school_category; 26 contradictions preserved; FIN-D01 missing ict_lab_yn in SRC-L01. (`FIN-D01`: ict_lab_yn absent in Lineage) |
| `IND-A10c` | Row `14` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS_OBS`** | Strictly gated to n=188 HS schools (small sample variance); FIN-D01 missing phy_lab_cond in SRC-L01. (`FIN-D01`: phy_lab_cond absent in Lineage) |
| `IND-A10d` | Row `15` | `A_School_Need` | `VERIFIED` | Partially Dependent | **`PASS_OBS`** | Relates to urban rented campuses (A06); dual N=1,818/n=108 cleanly separated; FIN-D01 missing playground_alt_yn in SRC-L01. (`FIN-D01`: playground_alt_yn absent in Lineage) |
| `IND-A11a` | Row `16` | `A_School_Need` | `VERIFIED` | Strongly Dependent | **`PASS`** | Compositional sum==100% of enr_total across 5 strata & 5 grade stages; feeds B03/A01/A03. |
| `IND-A11b` | Row `17` | `A_School_Need` | `VERIFIED` | Strongly Dependent | **`PASS`** | Compositional sum==100% of enr_total across gender & social categories. |
| `IND-A11c` | Row `18` | `A_School_Need` | `PROVISIONAL` | Partially Dependent | **`PASS`** | Sparse reported-subset ratios (1 BPL missing in Tadepalle, 390 Minority, 868 CWSN omitted); zero-fill prohibited; NOT for district ranking. |
| `IND-A12` | Row `19` | `A_School_Need` | `VERIFIED` | Strongly Dependent | **`PASS`** | Combines enr_total (A11a) with terr_excl_wb_rf_km2 shared with B01, E04, A13a; commuting attendance only. |
| `IND-A13a` | Row `20` | `A_School_Need` | `PROVISIONAL` | Partially Dependent | **`PASS`** | Uses 1,790 unlinked APSDMA points & shared terr_excl_wb_rf_km2; isolated from UDISE+. |
| `IND-A13b` | Row `21` | `A_School_Need` | `PROVISIONAL` | Partially Dependent | **`PASS`** | Tier-3 proximity complement to A13a; correlates with roads (E01) & urban cover (D01). |
| `IND-B01` | Row `22` | `B_Population_Demand` | `PROVISIONAL` | Partially Dependent | **`PASS`** | Uses WorldPop 2020/2025 1 km (Tier 2 only) & shared terrestrial area denominators; 2025 model uses built-cover covariates. |
| `IND-B02` | Row `23` | `B_Population_Demand` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | Exact algebraic shift between IND-B01 endpoints (2020 unconstrained vs 2025 R2025A constrained). |
| `IND-B03` | Row `24` | `B_Population_Demand` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | Composite ratio of IND-A11a enr_total over IND-B01 WorldPop bounds; attendance hub diagnostic ONLY. |
| `IND-B04` | Row `25` | `B_Population_Demand` | `UNRESOLVED` | Independent | **`PASS`** | Quarantined Census 2011 79,959 discrepancy & 109,216/11 HH artifact audit guard; EXCLUDED from demand calculations. |
| `IND-C01` | Row `26` | `C_Terrain_DSM` | `VERIFIED` | Partially Dependent | **`PASS`** | GLO-30 DSM elevation (not DTM); correlates with built/tree cover (D01/C05) & lowland/flood zones. |
| `IND-C02` | Row `27` | `C_Terrain_DSM` | `VERIFIED` | Strongly Dependent | **`PASS`** | Derived directly from GLO-30 pixel distribution (C01); shares canopy/rooftop step bias (C05). |
| `IND-C03` | Row `28` | `C_Terrain_DSM` | `VERIFIED` | Strongly Dependent | **`PASS`** | Horn 3x3 slope on same GLO-30 DSM surface; non-linearly coupled with C02 and C05. |
| `IND-C04` | Row `29` | `C_Terrain_DSM` | `VERIFIED` | Strongly Dependent | **`PASS`** | Strict pixel-centre aggregation (2,684,483 px) of same DSM/Slope rasters as C01/C03. |
| `IND-C05` | Row `30` | `C_Terrain_DSM` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | Deterministic surface-bias proxy (wc21_built+tree) vs DSM slope (C03/D01); zero cutoffs. |
| `IND-D01` | Row `31` | `D_Land_Cover` | `VERIFIED` | Partially Dependent | **`PASS`** | Compositional 8 classes summing to 100%; border cells (4,644) contain external pixels (use D02 for district clip). |
| `IND-D02` | Row `32` | `D_Land_Cover` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | District-clipped refinement of D01 on 4,644 border cells; pending Stage 13 execution. |
| `IND-D03` | Row `33` | `D_Land_Cover` | `VERIFIED` | Strongly Dependent | **`PASS_OBS`** | Linear sum of D01/D02 crop+bare+grass+shrub; border cells depend on D02 executing first (FIN-D02); 77.49% cropland. (`FIN-D02`: run IND-D02 before border cells) |
| `IND-D04` | Row `34` | `D_Land_Cover` | `VERIFIED` | Strongly Dependent | **`PASS_OBS`** | Linear sum of D01/D02 water+wetland; border cells depend on D02 executing first (FIN-D02); correlates with hydro (F01). (`FIN-D02`: run IND-D02 before border cells) |
| `IND-D05` | Row `35` | `D_Land_Cover` | `PROVISIONAL` | Partially Dependent | **`PASS_OBS`** | Level-1 clipped WC21 + SIS-DP 10K ontology delta; FIN-D01 missing 4 explicit sisdp10k_* columns in SRC-L02/L03 (uses wildcard in L13). (`FIN-D01`: sisdp10k_agri_pct, sisdp10k_forest_pct, sisdp10k_waste_pct, sisdp10k_water_pct absent in Lineage) |
| `IND-E01` | Row `36` | `E_Road_Accessibility` | `PROVISIONAL` | Partially Dependent | **`PASS`** | 3 unmerged networks correlated r=0.4496-0.5443; PMGSY urban bias; Euclidean proximity only. |
| `IND-E02` | Row `37` | `E_Road_Accessibility` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | Exact deterministic envelope & range (max-min) of IND-E01; continuous spread without cutoffs. |
| `IND-E03` | Row `38` | `E_Road_Accessibility` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | Exact deterministic edge-vs-centroid pair (<=70.71 m bound) on IND-E01 columns. |
| `IND-E04` | Row `39` | `E_Road_Accessibility` | `PROVISIONAL` | Partially Dependent | **`PASS`** | Unit/mandal line-length density across 3 unmerged networks & 3 denominators; shares terr_excl_wb_rf_km2. |
| `IND-E05` | Row `40` | `E_Road_Accessibility` | `PROVISIONAL` | Strongly Dependent | **`PASS`** | Tier-2 quantile summary of IND-E01/E02 across 3 regimes isolating 5,610 internal border cells; links feat/ref_lgd_mandals_18. |
| `IND-F01` | Row `41` | `F_Evidence_Completeness_and_Spatial_Context` | `PROVISIONAL` | Partially Dependent | **`PASS`** | Fluvial correlation across flood/hydro/water; coarse mandal flood zone provenance guard; legal_rule_status INACTIVE. |
| `IND-F02` | Row `42` | `F_Evidence_Completeness_and_Spatial_Context` | `VERIFIED` | Independent | **`PASS`** | Geometric boundary & 5,610 internal mandal-border metadata control preventing 17.31 ha area-sum fallacy. |
| `IND-F04` | Row `43` | `F_Evidence_Completeness_and_Spatial_Context` | `VERIFIED` | Independent | **`PASS`** | Non-compensatory epistemic metadata over 8 upstream evidence constructs (S1-S8), distinct from 43 indicators; SEP-09 blocks blending. |
| `IND-F05` | Row `44` | `F_Evidence_Completeness_and_Spatial_Context` | `VERIFIED` | Independent | **`PASS`** | 6 systemic blind-spot booleans + factual flags + continuous decile covariates; D13-07 cutoff-free. |
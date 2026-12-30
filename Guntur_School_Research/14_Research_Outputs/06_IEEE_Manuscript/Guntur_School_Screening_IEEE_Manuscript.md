# An Explainable, Constraint-Aware Quantitative–Symbolic Geospatial Framework for School-Need and Feasibility Zone Screening: Evidence from Reconstituted Guntur District, Andhra Pradesh

**Authoring Consortium:** Guntur School-Need and Spatial Feasibility Research Consortium  
**Governance Authorization:** `AUTH-S14-UI-DEV-01` (preserving immutable Stage 13 `ACCEPT BATCH 7` 37/37 SHA-256 baseline and `WP14-03`–`WP14-09` prohibitions)

---

## Abstract

Equitable expansion of public school infrastructure in rapidly urbanizing and administratively reorganized regions requires jointly diagnosing educational capacity deficits and screening buildable search corridors without fabricating unverified legal, hydrological, or cadastral evidence. Conventional GIS suitability pipelines frequently pool heterogeneous school-management records, ignore post-reorganization demographic discrepancies, treat satellite Digital Surface Models (DSMs) as bare-earth terrain, or assign deceptive zero-risk values to missing hazard and Eco-Sensitive Zone (ESZ) datasets. This paper presents an explainable, constraint-aware quantitative and non-compensatory symbolic screening framework applied across reconstituted Guntur District, Andhra Pradesh, India (18 LGD mandals, 17 analytical units, $2,416.06\text{ km}^2$ clipped `EPSG:32644` extent, and $243,931$ square $100\text{ m}\times 100\text{ m}$ grid cells). Across `1,818` validated UDISE+ (2024–25) institutional records serving `385,004` learners, disaggregated management analysis eliminates pooling distortion (`SENS-01`) by contrasting Government/Local Body capacity (`982` schools, `85,015` enrolment, Student–Classroom Ratio $\text{SCR}=19.72$, Pupil–Teacher Ratio $\text{PTR}=17.87$) against Private Unaided provision (`730` schools, `283,626` enrolment, $\text{SCR}=26.10$, $\text{PTR}=33.20$). Rather than inventing Multi-Criteria Decision Analysis (MCDA) weights over incomplete tenure records and inactive Andhra Pradesh Building Rules (APBR 2017–2025) statutes, every grid cell enforces an 8-construct evidence-completeness invariant (`V+P+U+X+NA == 8`) feeding six precedence-ordered symbolic rules (`SYM-R01`–`SYM-R06`). On the baseline non-legalized grid (`VAR-A`), `37,183` cells (15.24%) enter the Provisional Diagnostic Candidate Pool, `146,501` (60.06%) require additional evidence, `50,576` (20.73%) fall in Constraint-Affected Area (including `11,596` `IND-D04` hydrological disagreements comprising `10,094` APSAC-vector-only and `1,502` ESA optical-only detections), `9,671` (3.96%) fall in Insufficient Evidence, and `0` (0.00%) trigger statutory Excluded Area solely because legal rules remain inactive. Evaluation across eight `SYM-R06` formulations (`1,174`–`97,614` cells) proves that `78.92%` of the baseline pool contains cropland cover only and `100%` depends on geometric road-line intersection without verified legal Right-of-Way, justifying transparent symbolic screening and an offline-capable read-only Web GIS platform prior to Track 2 institutional release.

## Index Terms

Educational GIS, school infrastructure need, UDISE+, non-compensatory symbolic screening, uncertainty accounting, Web GIS, Guntur District, India.

---

## 1. Introduction

Public school capacity planning under universal education mandates sits at the intersection of institutional infrastructure shortages, administrative boundary restructuring, and multi-agency spatial, hydrological, and land-tenure compliance. In peri-metropolitan districts undergoing rapid territorial change—such as reconstituted Guntur District in Andhra Pradesh's Capital Region—conventional GIS pipelines systematically introduce six failure modes: (1) pooling Government and Private Unaided schools distorts localized public deficits (`SENS-01`); (2) unconditional denominators hide conditional accessibility or social-group reporting omissions (`SENS-02`); (3) unquarantined pre-reorganization Census 2011 extracts inject mismatched population counts (`+79,959`, `IND-B04`); (4) Copernicus 30 m DSM heights and `EPSG:3855` are conflated with bare-earth engineering elevation above local Mean Sea Level (`SENS-04`); (5) unclipped district-border cells bias area-weighted land cover (`4,644` border cells, `SENS-05`); and (6) unmerged road layers and missing Flood2024 or ESZ layers (`HTTP 499`) are misclassified as safe, accessible land (`SENS-06`, `SENS-07`).

## 2. Literature Review and Research Gaps

Classical educational facility siting couples demographic catchment thresholds with GIS Multi-Criteria Decision Analysis (`MCDA`) weighted indices such as `AHP`, `WLC`, and `TOPSIS` (`Malczewski 1999/2006`, `Saaty 1980`, `Hwang & Yoon 1981`), Sentinel-based land-cover screening (`Anjang Ahmad et al. 2021`), and multi-hazard educational planning frameworks (`Gagnon et al. 2024`). Specifically in rural Indian school mapping under the RTE Act, `Agrawal & Gupta (2026)` integrated Census 2011 village tables (326 Bara tehsil villages, $743.60\text{ km}^2$), 475 handheld GPS school points manually matched to DISE addresses, Euclidean `1 km / 3 km` buffers, and Sentinel-2B Maximum Likelihood LULC clipping (`>85%`), building on prior educational WebGIS work (`Agrawal & Gupta 2020`).

Four critical research gaps remain unresolved in prior workflows:
1. **Compensatory Masking:** Additive `WLC`/`AHP` allows favorable road proximity to compensate for flood risk or missing legal compliance unless non-compensatory gating precedes ranking.
2. **Null-as-Safe Fallacy:** Unacquired official layers (e.g., Flood2024, ESZ, FTL) are silently treated as zero hazard rather than tracked explicitly as evidentiary unavailability.
3. **DSM vs. Bare-Earth Conflation:** Global satellite DSM elevation reflects rooftops and tree cover rather than certified engineering `DTM` levels.
4. **Reorganization & Institutional Linkage Governance:** District splits invalidate legacy village–mandal joins, and unverified string/proximity matching risks false institutional joins between national UDISE+ and state APSDMA registries.

## 3. Study Area and Data Sources

### 3.1 Study Area
Reconstituted under Andhra Pradesh Revenue Orders `G.O.Ms.No.186`, `187`, and `188` dated `02.04.2022`, Guntur District encompasses `18` LGD mandals spanning `$2,416.06\text{ km}^2$` (`2,416.0564\text{ km}^2`) in projected `EPSG:32644` (Fig. 1). Excluding `$112.90\text{ km}^2$` of mapped waterbodies produces `$2,303.16\text{ km}^2$` (`terr_excl_wb_km2`), and further excluding `$10.29\text{ km}^2$` of Reserve Forest leaves `$2,292.87\text{ km}^2$` (`terr_excl_wb_rf_km2`). Combining Guntur East (`6833`) and Guntur West (`5074`) into `GNT_EW` yields `17` analytical units.

![Fig. 1 Study Area](figures/fig1_study_area_units_apsdma.png)

### 3.2 Multi-Source Dataset Inventory & Quarantine Governance
- **UDISE+ (2024–25):** `1,818` institutions, `385,004` learners across five clean management strata.
- **APSDMA School Points:** `1,790` unlinked GIS points kept separate (`+28` net delta; `+71` in `GNT_EW`, exact `0` delta on only 3 of 17 units) until official DEO crosswalk (`REQ-S14-05`).
- **WorldPop 1 km & Quarantined Census 2011:** Unconstrained 1 km population increases from `1,863,176.9` (2020) to `1,909,023.6` (2025, `+2.46%`) strictly at Tier-2 scale (`0` 100 m downscaling); Census 2011 (`+79,959` gap) stays quarantined (`DEMAND_USE_PROHIBITED = True`).
- **ESA WorldCover 10 m v200 & Copernicus GLO-30 DSM:** Vector-clipped across all `243,931` cells (including `4,644` border cells) alongside `2,684,483` strict DSM pixel centers (`DSM != DTM`, `EPSG:3855` unresolved vs Indian MSL).
- **Unmerged Roads & Stage 14 Evidence:** Separate APSDMA (`3,248.79 km`), APSAC VTS (`6,880.37 km`), and PMGSY DRRP (`2,854.27 km`) networks, plus `47` consolidated Stage 14 evidence items including partial retired `opt_ulb_govt_lands_unverified` (`1,858` rows / `3,736.05 ha` restricted strictly to Guntur `1,521` & Pedakakani `337` mandals).

## 4. Problem Formulation and Limitations of Traditional Scoring/MCDA

Across the 100 m lattice $\mathcal{G}$ ($N=243,931$), missing regulatory/physical datasets $\mathcal{M}_{\text{miss}}=\{\text{Flood2024},\text{ESZ},\text{DTM},\text{CCLA},\text{APBR\_Active}\}$ prevent valid evaluation of compensatory index $S_{\text{WLC}}(g)=\sum_j w_j f_j(g)$, because compensatory trade-offs mask constraint breaches, missing layers falsely default to zero hazard, and disaggregating 1 km population introduces uncalibrated noise. Stage 13/14 screening therefore formulates suitability screening strictly as a **non-compensatory deterministic state-partition problem** governed by construct completeness.

## 5. Proposed Quantitative + Symbolic Geospatial Screening Architecture

As depicted in Fig. 0, the end-to-end architecture operates across three strictly isolated tiers guarded by `v1.5` (`8/8`) and `v1.6` (`4/4`) automated runtime guards: Tier 1 (clean 5-stratum UDISE+ capacity), Tier 2 (unblended 1 km WorldPop, unmerged road density, and clipped WorldCover under three area denominators), and Tier 3 (100 m symbolic precedence partition + 8-construct evidence accounting).

![Fig. 0 Workflow Diagram](figures/fig0_methodology_workflow.png)

## 6. Quantitative Spatial Analysis

Clean ratio computation separates Government Local Body (`982` schools, $\text{SCR}=19.72$, $\text{PTR}=17.87$) from Private Unaided (`730` schools, $\text{SCR}=26.10$, $\text{PTR}=33.20$), whereas naive district pooling yields `SCR = 24.25` and `PTR = 27.64` across `1,818` schools serving `385,004` learners (Table 1). Conditioned infrastructure metrics isolate ramp-equipped handrail deficit (`29.20%` vs unadjusted `7.70%`) and preserve reporting omissions (`BPL=1`, `Min=390`, `CWSN=868`). Cross-source `IND-D04` hydrological reconciliation isolates `11,596` disagreement cells: `10,094` (`87.05%`) `WC21=0 & APSAC=1` and `1,502` (`12.95%`) `WC21>0 & APSAC=0`. Copernicus DSM reveals `17.12%` mean surface-cover bias ($\rho=0.6334$ against DSM slope; `155,762` exact zero-bias decile-0 cells), while unmerged road distances exhibit `262.69 m` mean inter-source spread.

| Stratum | Schools | Enrolment | SCR | PTR |
|---|---:|---:|---:|---:|
| **`ALL_STRATA`** | **1,818** | **385,004** | **24.25** | **27.64** |
| `MGMT_1_GOVT_LOCAL` | 982 | 85,015 | 19.72 | 17.87 |
| `MGMT_2_GOVT_AIDED` | 90 | 11,928 | 22.17 | 28.54 |
| `MGMT_3_PRIVATE_UNAIDED` | 730 | 283,626 | 26.10 | 33.20 |
| `MGMT_4_CENTRAL_OTHER` | 5 | 3,302 | 34.04 | 20.51 |
| `MGMT_5_UNRECOGNIZED` | 11 | 1,133 | 17.43 | 23.60 |

## 7. Explainable Rule-Based Symbolic Reasoning Model

Every output entity enforces `ev_n_verified + ev_n_provisional + ev_n_unresolved + ev_n_unavailable + ev_n_not_applicable == 8` (`2+2+1+1+2 = 8` on all `243,931` cells). Six precedence-ordered rules (`SYM-R01`–`SYM-R06`) map cells into five mutually exclusive classes (`Excluded Area`, `Constraint-Affected Area`, `Insufficient Evidence`, `Potential Search Area — Additional Evidence Required`, and `Priority Search Corridor` disclosed strictly as `Provisional Diagnostic Candidate Pool`), carrying seven independent diagnostic fields without inventing arbitrary numerical suitability scores.

## 8. Sensitivity Analysis

Seven Stage 13 sensitivity protocols (`SENS-01`–`SENS-07`), three Stage 14 variants (`VAR-A/B/C`, Fig. 4), and eight `SYM-R06` alternatives (`ALT-0`–`ALT-7`, ranging `1,174`–`97,614` cells) quantify structural robustness (Table 2). Management pooling (`SENS-01`) shifts unit ranks ($\rho=0.8676$ SCR, $\rho=0.8431$ PTR). Because `78.92%` (`29,344`) of baseline `SYM-R06` cells contain cropland only and `5,881` carry `<50%` open cover without statutory cutoffs, `VAR-A` (`37,183` cells) is preserved honestly as a provisional candidate pool.

| Alt ID | Cells | % Grid | Delta vs. `VAR-A` | Crop-Only | Status |
|---|---:|---:|---:|---:|---|
| `ALT-0` (`VAR-A`) | 37,183 | 15.24% | 0 | 78.92% | Retained Provisional |
| `ALT-1` (>=50% open, <50% built) | 31,292 | 12.83% | -5,891 | 84.23% | Sensitivity Only |
| `ALT-2` (>=50% open, B+T<50%) | 31,196 | 12.79% | -5,987 | 84.42% | Sensitivity Only |
| `ALT-3` (noncrop>0%, built<50%) | 6,351 | 2.60% | -30,832 | 0.00% | Sensitivity Only |
| `ALT-4` (noncrop>=25%, built<50%) | 1,174 | 0.48% | -36,009 | 0.00% | Rejected Heuristic |
| `ALT-5` (>=2 road hits, >=50% open) | 15,031 | 6.16% | -22,152 | 82.77% | Sensitivity Only |
| `ALT-6` (d_min<=100 m, >=50% open) | 67,367 | 27.62% | +30,184 | 88.74% | Proximity Bench. |
| `ALT-7` (d_min<=250 m, >=50% open) | 97,614 | 40.02% | +60,431 | 90.26% | Proximity Bench. |

## 9. Web-Based GIS Decision Support System Architecture

`13_WebGIS_App/` delivers 10 client modules backed by read-only SQLite (`grid_cells.sqlite?mode=ro`), GeoJSONs, directional two-tone `IND-D04` and `DSM` bias PNG overlays, interactive 100 m cell inspection, offline HTML5 Canvas fallback, live ReportLab PDF summaries, and CSV exports across all quantitative, symbolic, and `LIM` closure tables.

## 10. Experimental Results and Comparison with Existing Methods

Table comparison against `Agrawal & Gupta (2026)` (Bara tehsil: Census 2011 unquarantined, `475` GPS schools linked manually, Euclidean `1 km / 3 km` buffers, Sentinel-2B MLC without formal legal/hydro/cadastral completeness accounting) and conventional `AHP`/`WLC` (where an artificial 12-site test confirms WLC admits 3 constraint-violating sites into the Top-3) demonstrates why constraint-first symbolic screening prevents silent fabrication prior to Track 2 institutional verification.

![Fig. 2 Clean SCR/PTR Comparison](figures/fig2_mgmt_scr_ptr_comparison.png)
![Fig. 3 Symbolic 5-Class Partition](figures/fig3_symbolic_screening_5class_grid.png)
![Fig. 4 Symbolic Sensitivity Variants](figures/fig4_symbolic_sensitivity_variants.png)
![Fig. 5 Stage 14 Evidence Dispositions](figures/fig5_stage14_evidence_dispositions.png)

## 11. Validation, Audit and Reproducibility Framework

Stage 13 stands closed under `ACCEPT BATCH 7` (`37/37` manifest, `38/38` marker), zero-diff grid replay reproduces all `243,931` cells identically, all `13` sensitivity files pass exact row-count locks, live Chrome CDP + HTTP regression confirms clean rendering and invariant SQLite SHA-256 checksums, and automated workspace/delivery SHA-256 manifests guarantee bit-exact reproducibility.

## 12. Critical Limitations, Governance Safeguards and Future Work

Eleven registered limitations (`LIM-01`–`LIM-11`) govern Track 2 progression: `APSDMA Flood2024` (`REQ-S14-02`), certified MoEFCC/APSAC ESZ (`REQ-S14-03`), Irrigation `FTL` (`11,596` `IND-D04` cells), CCLA Webland / IGRS Sec. 22A / FMB (`REQ-S14-01`), formal `REV-SLOT-A/B/ADJ` review of scanned APBR orders (`LIM-07`), bare-earth `DTM` (`REQ-S14-06`), CAPTCHA exports of Gazettes `485`–`487` & `LGD-2026` (`HUM-DEC-01`), DEO school crosswalk (`REQ-S14-05`), and external Overleaf / TeX Live compilation (`compile_ieee_latex.bat`) for the camera-ready PDF (`LIM-11`).

## 13. Conclusion

By coupling clean 5-stratum UDISE+ capacity metrics with an 8-construct evidence-completeness invariant, explicit missingness gates, and a read-only interactive Web GIS dashboard across 243,931 cells, this research establishes a scientifically honest, reproducible Track 1 educational-planning baseline ready for Track 2 cadastral and statutory clearance.

## References

- UDISE+ (2024–25) Institutional Master for Guntur District (`1,818` schools).
- Agrawal, S., & Gupta, R. D. (2026). *ISPRS Archives*, XLVIII-4/W19-2025, 5–13 (`doi:10.5194/isprs-archives-XLVIII-4-W19-2025-5-2026`).
- Agrawal, S., & Gupta, R. D. (2020). *Arabian Journal of Geosciences*, 13, 1–20.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data*, 4, 170004.
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200. *Zenodo*.
- ESA (2022). Copernicus Digital Elevation Model (`GLO-30`).
- Govt. of AP (2017–2025). APBR `G.O.Ms.No.119` through `273`; Revenue Reorganization `G.O.Ms.No.186–188` (2022).
- Malczewski, J. (1999, 2006); Jankowski, P. (1995); Saaty, T. L. (1980); Hwang, C.-L. & Yoon, K. (1981); Anjang Ahmad et al. (2021); Gagnon et al. (UNESCO IIEP, 2024).

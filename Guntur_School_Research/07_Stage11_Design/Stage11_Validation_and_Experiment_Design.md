# Stage 11 — Validation Strategy & Experimental Evaluation Design

**Project:** *An Explainable, Constraint-Aware Neuro-Symbolic Geospatial Framework for Candidate School-Land Feasibility Assessment* (Guntur District, Andhra Pradesh)  
**Stage 11 Purpose:** Define a rigorous, non-fabricated validation and sensitivity analysis protocol tailored to **school-need and spatial feasibility zone screening** under **missing ground-truth parcel availability and missing legal tenure records**.  
**Strict Honesty Guard:** This design **prohibits** reporting classification accuracy, ROC-AUC, F1-score, precision/recall, or real-world site-validity metrics without independently verified reference parcel ground truth.

---

## 1. Epistemic Reality of Validation Without Parcel Ground Truth

A critical methodological mistake in GIS suitability papers is claiming "model validation" by checking whether existing old schools fall in "high suitability" zones or by comparing a proposed weighted score against another subjective weighted score. For Guntur District, **three empirical facts prohibit supervised predictive accuracy claims at Stage 11/12**:
1. **No Ground-Truth Parcel Labels:** Neither `Guntur_ULB_Govt_Lands` (`opt_ulb_govt_lands_unverified`, `2` of `18` mandals, 89%+ `డొంక`/`శికం`/`వంక`/`రైల్వేస్`/burial headings) nor any CCLA Webland dataset provides district-wide verified "available and alienable school land" vs "unavailable" ground truth.
2. **Unlinked & Incomplete School Points:** `1,818` UDISE+ 2024–25 schools lack coordinates (`pseudocode` only), while APSDMA's `1,790` school points (`-28` net gap, `-71` in `GNT_EW`, undated census snapshot) lack a deterministic crosswalk and may themselves sit on legacy, rented, or hazard-exposed footprints that do not validate *new* school siting rules.
3. **Blocked & Missing Reference Layers:** Verified DEM/slope (`0` local files), `APSAC/PROTECTED` ESZ/sanctuaries (`HTTP 499`), and `APSDMA/Flood` 2024 layers (`HTTP 499`) remain inaccessible.

Therefore, Stage 12 validation must evaluate **structural correctness, internal consistency, uncertainty propagation, resolution robustness, and baseline risk-reduction behavior**, supplemented by explicit **external audit protocols** once authoritative datasets are acquired.

---

## 2. Seven-Pillar Validation & Experiment Design

### Pillar 1 — Independent Internal & External Data Verification Checks
- **Internal Cross-Source Consistency (Runnable on Current Stage 10 Data):**
  - *Land Cover Cross-Audit:* Pixel-to-polygon confusion matrix between `ESA WorldCover 2021` (`10 m`, `241,605.81 ha`) and clipped `SIS-DP 10K` (~2012–16, `241,605.65 ha`) per analytical unit to quantify peri-urban built-up expansion and agricultural conversion disagreement before using cover shares in screening.
  - *Road Network Cross-Audit:* Correlation, rank concordance (Spearman $\rho$), and maximum divergence ($\Delta_{\text{road}} = \max_k d_k - \min_k d_k$) across `net_roads_apsdma`, `net_roads_apsac_vts`, and `net_roads_apsac_pmgsy_drrp` across all `241,585` cells and `17` units.
  - *Demographic Proxy Cross-Audit:* Divergence mapping between `WorldPop 2020` and `WorldPop 2025 R2025A` (`1 km`), flagging units with >20% inter-vintage swing (`GNT_EW` `700,851.6 -> 596,041.8`; `Tadepalle` `82,356.6 -> 133,070.9`; `Pedakakani` `68,535.4 -> 120,033.8`).
- **External Grounding Targets (Pending Data Acquisition / Supervisor Approval):**
  - Official **Census 2011 DCHB/PCA** tables to resolve the `79,959` APSDMA population discrepancy (`Guntur East` `109,216 / 11 HH`, Tenali/Ponnur `SUB-DISTRICT` rows).
  - Independent open **Copernicus GLO-30 DEM** (`30 m`) to verify flat-delta vs hillock (`గుట్ట`) terrain slopes.
  - Stratified **Collectorate / Tahsildar / DEEO field-check sample** (optional future Phase) across ~30–50 sampled corridors to measure true legal availability rates and FTL errors.

### Pillar 2 — Parameter & Rule Threshold Sensitivity Analysis (OAT + Ensemble Perturbation)
Because continuous membership curves ($Q$) and provisional policy buffers ($S$) use supervisor-reviewed parameters rather than calibrated ground truth, Stage 12 must test **stability of Priority Search Corridors** under systematic parameter perturbations:
- **Quantitative Breakpoint Perturbation:** Vary unit-need (`SCR`, `PTR`, enrolment density) and road-proximity decay thresholds by $\pm 10\%$, $\pm 25\%$, and across quantile vs policy-anchored breakpoints.
- **Buffer Envelope Perturbation (Water/Hydrology/Flood Caution):** Perturb provisional river/tank/canal screening envelopes across AP Building Rules 2017 regimes (`2 m / 9 m / 30 m / 50 m / 100 m` plus grid half-diagonal `70.71 m` allowance) to measure how many cells shift between `Priority Search Corridor` and `Potential Search Area`.
- **Stability Metrics:** Report **Jaccard Similarity ($J$)**, **Cohen's Kappa ($\kappa$)** on categorical assignments across parameter ensembles, **rank-shift fraction**, and identify **Invariant Core Corridors** (cells classified as `Priority Search Corridor` across $\ge 90\%$ of valid parameter perturbations).

### Pillar 3 — Spatial Resolution & Modifiable Areal Unit (MAUP) Sensitivity
1. **Box-vs-Centroid Alignment Check (Direct Mitigation of Stage 10 Asymmetry):** Compare cell classification when proximity `dist_*_m` and `in_flood_zone_mandal` are evaluated on `100 m × 100 m` polygon geometries (`min distance from 100m cell square`) versus Stage 10 `cent_pts` (`195` Reserve Forest edge cells, `994` Krishna Flood edge cells, and `4,672` Waterbody edge cells currently exhibit box-True / centroid-dist>0 asymmetry).
2. **Grid Aggregation Scaling:** Re-aggregate the `100 m` grid (`241,585` cells) to **`200 m` (4 ha)** and **`500 m` (25 ha)** screening grids and compare corridor fragmentation, edge loss, and area stability against the `17` unit tier (`feat_analysis_units_17`).
3. **WorldPop 1 km Boundary Sensitivity:** Quantify pixel-center containment variance vs fractional polygon-area allocation on smaller mandals such as `Tadepalle` (`79.46 km²`, `77` R2025A cells).

### Pillar 4 — Epistemic Uncertainty & Missing-Evidence Propagation
- Propagate documented Stage 10 data gaps through the Dempster–Shafer $(\text{Bel}, \text{Pl}, \Theta)$ structure to report:
  - What percentage of district area transitions category when `in_flood_zone_mandal` (`40.04%` of cells = `96,726` cells) is treated as `Constraint-Affected` vs `Potential Search Area`?
  - How sensitive is Tadepalle's school-need demand interval to `bpl_missing_row_count = 1` (school `2837007`) under minimum (`0`) vs maximum plausible (`upper-bound unit school size`) imputation checks?
  - What fraction of `Priority Search Corridor` candidates lie in the northern Reserve Forest mandals (`Thullur`, `Tadepalle`, `Mangalagiri`, `Tadikonda`) or eastern Krishna river belt where `APSAC/PROTECTED` and `APSDMA 2024 Flood` (`HTTP 499`) ignorance mass is highest?

### Pillar 5 — Symbolic Rule Conflict & Adversarial Invariant Testing (Deterministic Unit Tests)
Define an automated **Symbolic Safety Test Suite** (all tests must pass 100% prior to reporting any Stage 12 outputs):
- **T1 (Reserve Forest Non-Compensability):** Synthetic & real `in_reserve_forest == True` cells combined with maximum unit need (`GNT_EW` `SCR = 27.75`) and `dist_road_vts_m = 0` MUST output `Excluded Area`.
- **T2 (Waterbody Bed Non-Compensability):** `in_hydro_waterbody == True` cells MUST output `Excluded Area` regardless of need/road proximity.
- **T3 (Krishna Flood Caution Dominance):** `in_krishna_flood == True` (`20,319` cells) MUST NEVER output `Priority Search Corridor` (capped at `Constraint-Affected Area`).
- **T4 (Tenure Lock Invariance):** Every single output row across all 5 categories MUST hold `tenure_status == "Unverified Tenure / Collectorate Verification Required"`. Even `opt_ulb_govt_lands_unverified` polygons tagged `ప్రభుత్వ భూమి` MUST retain this lock, while `శికం`/`వంక`/`రైల్వేస్`/`శ్మశానం`/`దేవాలయ`/`వక్ఫ్`/`D.K.T పట్టా`/`House Sites` MUST be capped at `Constraint-Affected Area`.
- **T5 (Census Anomaly Guard):** Enabling/disabling `census2011_mandal_pop_unresolved` (`Guntur East` `109,216 / 11 HH`) MUST produce zero unintended effect on Stage 12 screening decisions while `UNRESOLVED` guard is active.
- **T6 (APSDMA School Separation):** Zero APSDMA unlinked points may receive UDISE+ `enr_total` or `SCR` values.
- **T7 (Resolution Guard):** Zero `100 m` grid cells may receive downscaled `1 km` WorldPop values or claim UDISE+ `pseudocode` level school counts.

### Pillar 6 — Baseline Method Comparison (Structural & Safety Benchmarking)
Compare the proposed **Constraint-Aware NeSy Framework** against **three transparent baseline architectures** using Stage 10 features (without claiming external parcel accuracy):
1. **Baseline A — Unconstrained Quantitative Weighted Sum (Naive MCDA):** Equal-weight normalized linear combination of UDISE+ need + road proximity + non-water `ESA WorldCover` without symbolic constraints or epistemic gates.
2. **Baseline B — Boolean GIS Sieve Overlay:** Binary mask (`!in_reserve_forest & !in_hydro_waterbody & !in_krishna_flood & dist_road <= threshold`) without continuous multi-source intervals, school-need coupling, or uncertainty tracking.
3. **Baseline C — Unverified-Cover-as-Land Heuristic (Naive Open-Land Screening):** Treating bare/grass/shrub/wasteland (`wc21_bare_pct`, `wc21_grass_pct`, `sisdp10k_waste_pct`) as "vacant candidate sites" without tenure/ignorance locks.

**Comparison Metrics (Objective & Non-Fabricated):**
- **Constraint Violation Leakage Rate (%):** Fraction of Baseline A/C top-ranked cells that intersect `Reserve Forest`, `Waterbody`, or `Krishna Flood` footprints (`0.00%` by construction in NeSy).
- **Hidden Ignorance Fraction (%):** Fraction of screened "high priority" zones in Baselines A–C carrying undisclosed `HTTP 499` / `Census` / `Road-disagreement` / `Box-centroid edge` conflicts.
- **Explanation Completeness Score:** Percentage of output corridors accompanied by explicit rule provenance, quantitative drivers, missing-data disclosures, and tenure verification locks (`100%` target for NeSy).
- **Spatial Agreement Matrix:** Cross-tabulation of corridor overlaps between Baseline A, Baseline B, and NeSy to demonstrate exactly *where* and *why* symbolic guards reject unsafe or unverified high-scoring cells.

### Pillar 7 — Reproducibility & Cryptographic Audit Trail
- Preserve fixed `EPSG:32644` coordinate reference system, fixed `730 × 675` (`100 m`) origin `(406100, 1834400)`, pinned library versions, deterministic seeds for Monte Carlo/OAT sweeps, and automated pre-/post-run **SHA-256 hash verification** chaining back cleanly to all `86` Stage 1–9B files + `13` Stage 10 files (`99` prior files).

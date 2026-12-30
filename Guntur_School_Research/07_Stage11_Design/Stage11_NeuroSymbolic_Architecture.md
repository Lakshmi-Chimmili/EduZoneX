# Stage 11 — Constraint-Aware Neuro-Symbolic Architecture Specification

**Project Title:** *An Explainable, Constraint-Aware Neuro-Symbolic Geospatial Framework for Candidate School-Land Feasibility Assessment*  
**Stage 11 Revised Scope:** District-wide, constraint-aware **school-need and spatial feasibility zone screening** across current Guntur District, Andhra Pradesh (`EPSG:32644`; `18` LGD mandals; `17` UDISE+ analytical units including combined `GNT_EW`; `241,585` `100 m × 100 m` grid cells covering `2,415.85 km²`), producing **Priority Search Corridors** — **never** claiming verified candidate land availability, vacancy, or parcel-level legal feasibility.  
**Optional ULB Pilot Guardrail:** Any optional overlay involving `opt_ulb_govt_lands_unverified` (`1,858` polygons in Guntur & Pedakakani ULBs) remains strictly exploratory and carries the mandatory parcel-level status: **`Unverified Tenure / Collectorate Verification Required`**.  
**Design Status:** Blueprint & Draft Architecture ONLY (no weights calibrated, no suitability scores calculated, no ML trained, no corridors exported).

---

## 1. Architectural Rationale: Why Genuine Neuro-Symbolic Coupling Is Required

Classical GIS school-siting pipelines fail on Guntur's empirical evidence profile for two opposite reasons:
1. **Purely Numerical / Linear MCDA / Black-Box Neural Models** enforce *compensability* and *label certainty*: a cell with high UDISE+ overcrowding (`SCR`) and proximity to a state road (`dist_road_vts_m`) can numerically offset partial waterbody encroachment, historical Krishna flood exposure, missing `HTTP 499` Eco-Sensitive Zone (ESZ) data, or unverified revenue tenure (`ప్రభుత్వ భూమి` / `శికం`). Moreover, Guntur lacks verified positive/negative ground-truth parcel labels required to train a supervised neural classifier without fabricating training targets.
2. **Purely Rule-Based GIS Overlays** cannot capture continuous multi-scale school-need pressure, multi-source accessibility divergence across unmerged road datasets (`APSDMA`, `VTS`, `PMGSY`), partial/fuzzy proximity decay near uncertified hydrology lines, or quantitative epistemic uncertainty intervals across `17` analytical units and `241,585` grid cells.

To avoid calling a simple GIS overlay "neuro-symbolic," this framework implements a **five-component, bi-directionally coupled Neuro-Symbolic (NeSy) architecture** in which a **Differentiable Quantitative & Evidential Computation Stream ($Q$)** and a **Typed Defeasible Symbolic Ontology & Constraint Reasoner ($S$)** continuously exchange constraints, graded predicates, interval bounds, and veto proofs.

```mermaid
flowchart TD
    subgraph E["Component A: Multi-Tier Evidence Layer (Read-Only Stage 10 Inputs)"]
        E1["Tier 1: feat_analysis_units_17 (17 rows)<br/>UDISE+ 2024-25 (1,818 schools, 385,004 students),<br/>SCR/PTR, BPL lower-bound, WorldPop 1km, Road density"]
        E2["Tier 2: feat_lgd_mandals_18 (18 rows)<br/>Official LGD units, Rev Div crosswalk,<br/>UNRESOLVED Census 2011 anomaly flags"]
        E3["Tier 3: feat_grid_100m_centroids (241,585 cells)<br/>ESA WorldCover 2021 (10m->100m), Raw distances (m),<br/>RF/Water/Flood intersections, ULB footprint flag"]
        E4["Metadata & Epistemic Blind-Spot Registry<br/>DEM=UNAVAILABLE, ESZ/Flood2024=HTTP499,<br/>UDISE coords=UNAVAILABLE, Census=UNRESOLVED"]
    end

    subgraph Q["Component B: Quantitative & Evidential Computation Stream (Q)"]
        Q1["Macro School-Need Intensity Estimator<br/>Unit-level SCR/PTR/Enrolment pressure + BPL interval"]
        Q2["Multi-Source Continuous Accessibility & Land-Cover Vector<br/>Bounded road proximity + source disagreement spread;<br/>non-built/non-water share"]
        Q3["Evidential Uncertainty Quantification<br/>Belief (Bel), Plausibility (Pl), Ignorance Mass (Theta)<br/>from missing/HTTP499/resolution-gap indicators"]
    end

    subgraph S["Component C: Symbolic Ontology & Constraint Engine (S)"]
        S1["Tier 1: Hard Legal Statutory Rules (FCA 1980, Waterbody Bed)"]
        S2["Tier 2: Conditional Policy & Statutory Rules (AP Bldg Rules 2017, RTE 2009, NDMA 2016)"]
        S3["Tier 3: Epistemic & Governance Guards (Tenure Lock, Census Guard, Unlinked Point Guard)"]
        S4["Tier 4: Provisional Physical & Access Screening Rules"]
    end

    subgraph I["Component D: Bi-Directional Neuro-Symbolic Interaction"]
        I1["1. Downward Symbolic Gating:<br/>Hard constraints mask Q feasibility domain & set epistemic ceiling"]
        I2["2. Upward Predicate Grounding:<br/>Continuous Q outputs & source-spreads activate graded symbolic predicates"]
        I3["3. Non-Compensatory Dominance Invariant:<br/>High Q score can NEVER override symbolic veto or epistemic deficit"]
    end

    subgraph X["Component E: Explainable Screened Output & Audit Trace"]
        X1["5 Screening Categories:<br/>Priority Search Corridor | Potential Search Area — Additional Evidence Required |<br/>Constraint-Affected Area | Insufficient Evidence | Excluded Area"]
        X2["Mandatory Universal Lock:<br/>Unverified Tenure / Collectorate Verification Required"]
        X3["Per-Cell & Per-Corridor Explanation Tuple:<br/>Rules Triggered + Feature Drivers + Conflict/Missingness Flags"]
    end

    E1 & E2 & E3 & E4 --> Q1 & Q2 & Q3
    E1 & E2 & E3 & E4 --> S1 & S2 & S3 & S4
    Q1 & Q2 & Q3 <--> I
    S1 & S2 & S3 & S4 <--> I
    I --> X1 & X2 & X3
```

---

## 2. Detailed Specification of the Five Components

### Component A — Multi-Tier Evidence Layer ($E$)
The Evidence Layer enforces Stage 10's strict **resolution separation invariant** so no indicator is propagated to an unsupported spatial unit:
1. **Unit Tier (`feat_analysis_units_17`, 17 polygons):** Verified Stage 7 UDISE+ 2024–25 indicators (`total_schools = 1,818`, `enr_total = 385,004`, `udise_scr_calc`, `udise_ptr_calc`, `udise_enr_density_km2`, applicability-guarded toilet/ramp/tap/boundary-wall counts), `enr_bpl_reported_sum` with explicit sparse-missing count (`bpl_missing_row_count = 1` in Tadepalle), distinct source road densities (`road_apsdma_dens_km_km2`, `road_vts_dens_km_km2`, `road_pmgsy_dens_km_km2`), environmental percentages, and `PROVISIONAL` `1 km` WorldPop sums (`wp2020_1km_pop_sum`, `wp2025_1km_pop_sum`). `GNT_EW` remains combined (`589` schools, `192,504` students).
2. **Mandal Tier (`feat_lgd_mandals_18`, 18 polygons):** Official LGD reference units with verified revenue divisions (resolving Stage 5 `Pedakakani`/`Kakumanu` swaps), unlinked APSDMA school counts, and explicitly flagged `UNRESOLVED` Census 2011 fields (`Guntur East` `109,216` pop on `11` HH artifact).
3. **Grid Tier (`feat_grid_100m_centroids`, 241,585 spatial index points / 100 m cells):** `ESA WorldCover 2021` (`10 m` → `100 m` exact sub-pixel percentages across 8 classes, `100%` valid cells), raw Euclidean distances in `EPSG:32644` (`dist_reserve_forest_m`, `dist_krishna_flood_m`, `dist_hydro_waterbody_m`, `dist_hydro_canal_m`, `dist_hydro_stream_m`, `dist_road_apsdma_m`, `dist_road_vts_m`, `dist_road_pmgsy_m`), cell-box intersections (`in_reserve_forest`, `in_krishna_flood`, `in_hydro_waterbody`, `in_ulb_govt_footprint_unverified`), coarse mandal flood flag (`in_flood_zone_mandal`), and unlinked APSDMA point distance (`dist_apsdma_unlinked_school_m`, `PROVISIONAL` only).
4. **Uncertainty & Blind-Spot Registry:** First-class state vector tracking `DEM = UNAVAILABLE`, `APSAC/PROTECTED ESZ = UNAVAILABLE (HTTP 499)`, `APSDMA Flood/2024 = UNAVAILABLE (HTTP 499)`, `GHSL E2025 = UNAVAILABLE`, `MoE UDISE+ Coordinates = UNAVAILABLE`, `Road Network Travel Time = UNAVAILABLE`, `Census 2011 = UNRESOLVED`, and `Statutory Setback Widths = AWAITING SURVEY/GAZETTE VERIFICATION`.

---

### Component B — Quantitative & Evidential Computation Stream ($Q$)
Because **no ground-truth parcel feasibility labels exist**, Stage 11 explicitly rejects supervised deep learning (MLP/CNN/GNN trained on fabricated "suitable/unsuitable" labels) and rejects arbitrary fixed MCDA weights. Instead, $Q$ performs **three mathematically justified, data-supported numerical operations**:

1. **Multi-Dimensional School-Need Continuous Profile (Unit Tier $u \in \{1..17\}$):**
   - Computes bounded continuous indicators across verified school capacity strain (`udise_scr_calc`, `udise_ptr_calc`, `udise_enr_density_km2`, `wp2025_1km_dens_km2` sensitivity covariate) using **non-parametric rank-quantile or piecewise differentiable membership curves** parameterized by policy anchors (or tested over parameter ensembles during Stage 12 sensitivity analysis) rather than a single arbitrary weight vector.
   - Missing BPL data (`bpl_missing_row_count = 1` in Tadepalle) and WorldPop inter-vintage divergence (`2020` vs `2025 R2025A`, e.g., `GNT_EW` `700,851.6` vs `596,041.8`) are propagated as **min–max numerical intervals** $[q^{\min}_u, q^{\max}_u]$ instead of point estimates.

2. **Cell-Level Continuous Accessibility & Physical-Cover Profile (Grid Tier $i \in \{1..241,585\}$):**
   - Computes source-specific proximity decay values $a^{(k)}_i = f_{\text{decay}}(d^{(k)}_i)$ separately for $k \in \{\text{APSDMA}, \text{VTS}, \text{PMGSY}\}$ along with an explicit **Inter-Source Road Disagreement Spread**:
     $$\Delta_{\text{road}}(i) = \max_k d^{(k)}_i - \min_k d^{(k)}_i \quad \text{and} \quad d^{\text{best}}_i = \min_k d^{(k)}_i$$
     This directly quantifies reliability between independent road mappings without merging geometries.
   - Computes continuous physical surface composition from `ESA WorldCover 2021` (e.g., `wc21_built_pct`, `wc21_water_pct + wc21_wetland_pct`, and non-built/non-water open-surface share `wc21_crop_pct + wc21_grass_pct + wc21_shrub_pct + wc21_bare_pct`) while also measuring **Temporal LULC Agreement** against historical clipped `SIS-DP 10K` at the unit tier.
   - Computes continuous edge-proximity uncertainty around box-vs-centroid geometries (flagging cells within $\le 70.71\text{ m}$ half-diagonal of any polygon boundary).

3. **Dempster–Shafer / Evidential Ignorance Quantification ($\text{Bel}, \text{Pl}, \Theta$):**
   - Rather than forcing missing data into neutral midpoint scores (`0.5`) or zero, $Q$ represents evidence for screening state $\mathcal{H} = \{\text{Screenable}, \text{Constrained}\}$ via mass assignments $(m(\text{Screenable}), m(\text{Constrained}), m(\Theta))$ where $\Theta$ is **explicit epistemic ignorance** driven by missing `DEM`, blocked `HTTP 499` flood/ESZ layers, unverified water FTL widths, and coarse mandal flood tags.
   - Consequently, **Plausibility** $\text{Pl}(\text{Screenable}) = 1 - m(\text{Constrained})$ and **Belief** $\text{Bel}(\text{Screenable}) = m(\text{Screenable})$ diverge cleanly whenever evidence is absent, giving the symbolic layer an exact quantitative measure of *incompleteness* vs *negative hazard*.

*(Optional Modular Extension — Only Under Supervisor Approval in Stage 12+):* Differentiable spatially regularized clustering / connected-component corridor formation over adjacent `100 m` cells that pass symbolic feasibility gates, enabling formation of contiguous **Priority Search Corridors** (e.g., $\ge N$ contiguous `1 ha` cells) without supervised training labels.

---

### Component C — Symbolic Ontology & Constraint Engine ($S$)
The symbolic engine encodes domain knowledge in `Stage11_Rule_Ontology_Draft.xlsx` using four strictly segregated rule strata:
1. **Stratum 1 — `HARD_LEGAL_STATUTORY` (Verified Authoritative Law):** Non-compensable prohibitions grounded in enacted statutes (`Forest (Conservation) Act, 1980 Section 2` for `in_reserve_forest`; AP waterbody bed prohibition for verified `in_hydro_waterbody`).
2. **Stratum 2 — `POLICY_NORMATIVE_CONDITIONAL` (Authoritative Policy / Gazette Rules Awaiting Local Parameters):** Statutory rules whose legal source is established, but local spatial/attribute prerequisites are incomplete (`AP Building Rules, 2017` river `50 m / 100 m`, lake/tank `9 m / 30 m`, canal/drain `2 m / 9 m` buffers awaiting certified FTL & channel-width attributes; `NDMA School Safety Policy 2016` hazard avoidance; `RTE Act 2009 / AP RTE Rules 2010` `1 km / 3 km` walking norm awaiting `1,818` UDISE+ coordinates & routable network).
3. **Stratum 3 — `EPISTEMIC_AND_GOVERNANCE_GUARDS` (Mandatory Integrity Rules):** Non-negotiable reasoning invariants (`TenureLock` forcing `Unverified Tenure / Collectorate Verification Required` on every output; `CensusGuard` preventing raw `Guntur East` / `villagewise_population` anomalies from driving need; `UnlinkedSchoolGuard` separating `1,790` APSDMA points from `1,818` UDISE+ records; `Http499AndDemBlindSpotGuard` preventing absence-of-data from proving safety).
4. **Stratum 4 — `PROVISIONAL_SCREENING_CRITERIA` (Exploratory Zone Screening Rules):** Configurable analytical rules linking unit-level need regimes (`SCR`, `PTR`, enrolment pressure), continuous road proximity, and `ESA WorldCover` composition into screening categories, explicitly labelled provisional.

---

### Component D — Bi-Directional Neuro-Symbolic Interaction
Numerical outputs ($Q$) and symbolic logic ($S$) interact through **three explicit structural coupling loops**:

1. **Loop 1 — Downward Symbolic Gating & Feasibility Domain Masking ($S \rightarrow Q$):**
   - Before any spatial corridor aggregation or need-accessibility prioritization runs, Stratum 1 legal exclusions (`in_reserve_forest`, `in_hydro_waterbody`) and Stratum 3 epistemic locks mask out excluded cells ($g_i = 0$) and inject minimum ignorance mass $\Theta_i \ge \Theta_{\min}$ into $Q$'s evidential combiner.
   - Edge cells experiencing Stage 10's box-vs-centroid asymmetry (`in_reserve_forest=True` while `dist_reserve_forest_m > 0`, `195` cells; `in_hydro_waterbody=True` while `dist_hydro_waterbody_m > 0`, `4,672` cells; `in_krishna_flood=True` while `dist_krishna_flood_m > 0`, `994` cells) are automatically flagged `BOUNDARY_GEOM_SENSITIVE` by $S$ so $Q$ treats centroid distance as upper-bounded ambiguity rather than guaranteed clearance.

2. **Loop 2 — Upward Quantitative Predicate Grounding & Conflict Detection ($Q \rightarrow S$):**
   - $Q$ does not emit raw arbitrary floats to override decisions; instead it grounds typed symbolic predicates with interval confidence:
     - `UnitNeedRegime(u) ∈ {HighNeed, ModerateNeed, LowNeed, IntervalAmbiguous}` derived from multi-indicator unit demand (`udise_scr_calc`, `udise_ptr_calc`, `udise_enr_density_km2`) plus `WorldPop 2020–2025` range agreement.
     - `RoadAccessRegime(i) ∈ {NearAnyVerified, Moderate, Remote, MultiSourceDisagreement}` where $\Delta_{\text{road}}(i)$ triggers `MultiSourceDisagreement(i)` if APSDMA, VTS, and PMGSY disagree strongly (e.g., $\Delta_{\text{road}}(i) > \tau_{\text{spread}}$).
     - `HydroCautionProximity(i)` activated when `dist_hydro_*_m` falls inside conservative policy screening bands corresponding to `AP Building Rules 2017` max river (`100 m`) / tank (`30 m`) envelope + `70.71 m` `100 m`-grid diagonal allowance (`171 m` / `101 m` sensitivity envelope, *strictly as screening trigger pending FTL verification, never a claimed legal demarcation*).
     - `HighEpistemicIgnorance(i)` activated whenever $\Theta_i > \tau_\Theta$ or mandatory attributes (`DEM`, `PROTECTED ESZ`, `Flood 2024`) are flagged `UNAVAILABLE`.

3. **Loop 3 — Non-Compensatory Symbolic Dominance Invariant ($S \circ Q \rightarrow \text{Category}$):**
   - Category assignment obeys a strict **hierarchical ceiling constraint**:
     $$\text{Ceiling}(\text{ReserveForest} \lor \text{WaterbodyBed}) = \text{Excluded Area}$$
     $$\text{Ceiling}(\text{KrishnaFlood} \lor \text{NearWaterFTLCaution} \lor \text{ULB\_ProtectedHeading}) \le \text{Constraint-Affected Area}$$
     $$\text{Ceiling}(\text{HighEpistemicIgnorance} \lor \text{UnresolvedCoreConflict} \lor \text{MandalFloodFlagOnly}) \le \text{Potential Search Area / Insufficient Evidence}$$
   - Under this invariant, **no increase in unit school overcrowding (`SCR = 27.75` in `GNT_EW`) or highway proximity (`dist_road_vts_m = 0 m`) can mathematically override a Reserve Forest veto, flood caution, missing-evidence state, or the universal `Unverified Tenure / Collectorate Verification Required` lock.**

---

## 3. Output Category Definitions & Mandatory Tenure Lock

All Stage 12+ screened zones and `100 m` indexing cells (plus spatial corridors formed from contiguous cells) MUST resolve to exactly one of the **five output categories**, paired with the universal mandatory tenure status **`Unverified Tenure / Collectorate Verification Required`**:

| Output Category | Formal Logic / Trigger Summary | Physical & Need Qualification | Mandatory Tenure Status | Operational Meaning for Research / Policy |
| :--- | :--- | :--- | :--- | :--- |
| **1. `Priority Search Corridor`** | Passes all verified legal exclusions (`!in_reserve_forest`, `!in_hydro_waterbody`); free of Krishna flood & waterbody FTL caution envelope; passes quantitative unit school-need + road-proximity criteria; low source conflict. *(Subject to Supervisor Decision D1 on district-wide `DEM/ESZ` handling — see `Stage11_Design_Decisions_and_Open_Questions.md`.)* | Contiguous zone of `100 m` cells in high/moderate UDISE+ school-need unit with verified `ESA WorldCover` screening compatibility & road proximity. | **`Unverified Tenure / Collectorate Verification Required`** | Macro-to-meso geographic zone prioritizing field reconnaissance, FTL/ESZ check, DEM/topographic check, and CCLA/Collectorate parcel inquiry. **NOT available land.** |
| **2. `Potential Search Area — Additional Evidence Required`** | Passes verified legal exclusions (`!in_reserve_forest`, `!in_hydro_waterbody`), BUT triggers one or more provisional/unresolved caveats: e.g., `in_flood_zone_mandal=True` (coarse mandal flag only), marginal `AP Building Rules` river/tank proximity envelope pending FTL/width verification, multi-source road/LULC divergence, or moderate/ambiguous unit need. | Potentially screenable macro zone where local field survey, FTL survey, DEM slope check, or resolved DCHB/UDISE coordinates could resolve status upward or downward. | **`Unverified Tenure / Collectorate Verification Required`** | Secondary screening candidate requiring targeted local constraint & evidence resolution prior to parcel search. |
| **3. `Constraint-Affected Area`** | Intersects documented hazard/regulatory constraint indicators (`in_krishna_flood == True` historical flood footprint, OR falls inside verified river/tank/canal proximity envelope awaiting statutory mitigation clearance under `NDMA 2016` / `AP Building Rules 2017`), OR overlaps optional `opt_ulb_govt_lands_unverified` protective headings (`శికం`, `వంక`, `రైల్వేస్`, `శ్మశానం`, `దేవాలయ భూములు`, `వక్ఫ్`, `D.K.T పట్టా`, `House Sites`). | Physically hazard-exposed or encumbered-heading context; high quantitative school need cannot convert this into a Priority Search Corridor. | **`Unverified Tenure / Collectorate Verification Required`** | Constrained zone; excluded from priority siting unless authoritative Engineering/Irrigation/NDMA mitigation & legal de-reservation evidence is produced. |
| **4. `Insufficient Evidence`** | Epistemic ignorance mass $\Theta_i$ exceeds threshold or core screening inputs conflict/fail sufficiency — e.g., built-up dense urban core where `WorldCover` 2021 + missing `HTTP 499` urban drain/flood + `1 km` WorldPop discrepancy prevent reliable macro screening, or if strict sufficiency gate disqualifies cells lacking DEM/ESZ when required by Decision D1. | Indeterminate status due to blocked `HTTP 499` layers, missing DEM, unlinked `-28` school gap, or unresolved Census/LULC conflicts. | **`Unverified Tenure / Collectorate Verification Required`** | Explicitly held out as *unassessed / data-blocked* rather than silently assumed safe or unsafe. |
| **5. `Excluded Area`** | Triggered **ONLY** by verified authoritative legal/physical prohibitions: `in_reserve_forest == True` (`Forest Conservation Act 1980`) or `in_hydro_waterbody == True` (notified `con_hydro_river` / `con_hydro_tanks_*` waterbody beds, plus edge-cell box review). | Legally prohibited Reserve Forest or notified surface waterbody bed. | **`Unverified Tenure / Collectorate Verification Required`** | Screened out under authoritative legal prohibition (note: external unmapped Protected/ESZ zones cannot enter here until `HTTP 499` data is acquired). |

---

## 4. Per-Result Explainability Contract

Every `100 m` cell and aggregated search corridor output in Stage 12 must store a structured JSON/relational explanation schema containing:
1. **`screening_category`** (1 of 5 categories above) & **`tenure_status`** (fixed: `Unverified Tenure / Collectorate Verification Required`).
2. **`rules_triggered`** (ordered list of Rule IDs from `Stage11_Rule_Ontology_Draft.xlsx`, grouped by rule stratum).
3. **`quantitative_drivers`** (unit `SCR`/`PTR`/enrolment regime, best/worst road distances across `APSDMA`/`VTS`/`PMGSY`, `ESA WorldCover` percentages).
4. **`uncertainty_and_ignorance_flags`** (`DEM_UNAVAILABLE`, `PROTECTED_ESZ_HTTP499`, `FLOOD2024_HTTP499`, `BOX_CENTROID_EDGE_CELL`, `BPL_SPARSE_MISSING_UNIT`, `CENSUS_UNRESOLVED`, `APSDMA_UNLINKED_SCHOOLS`).
5. **`conflict_diagnostics`** (cross-source road distance spread $\Delta_{\text{road}}$, `WorldPop 2020 vs 2025` divergence, `SIS-DP 10K vs WorldCover 2021` temporal shift, optional `ULB legend` conflict).

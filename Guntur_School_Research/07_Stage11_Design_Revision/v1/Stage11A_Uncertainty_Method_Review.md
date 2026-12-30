# Stage 11A — Mathematical Review of Dempster–Shafer Theory vs. Interval-Based Uncertainty

**Purpose:** Critically evaluate Stage 11's proposal to use Dempster–Shafer Evidence Theory (DST) in Component $Q$, provide rigorous mathematical definitions, test whether Guntur's datasets satisfy DST assumptions, and recommend a scientifically defensible alternative. **No numerical mass assignments or arbitrary thresholds are invented.**

---

## 1. Explicit Mathematical Definitions of Dempster–Shafer Components

### 1.1 Frame of Discernment ($\Omega$)
Let the finite, mutually exclusive, exhaustive set of screening hypotheses for any analytical spatial unit or `100 m` cell $i$ be:
$$\Omega = \{S, C\}$$
where $S$ denotes *"physically & access-screenable for search-corridor consideration (subject to tenure & missing-layer verification)"* and $C$ denotes *"constrained / excluded by hazard, environmental, or saturation restrictions"*. The power set is:
$$2^\Omega = \{\emptyset, \{S\}, \{C\}, \Omega\}$$
where the compound focal element $\Omega = \{S, C\}$ represents **epistemic ignorance ($\Theta$)** — inability to commit evidence exclusively to $S$ or $C$.

### 1.2 Evidence Sources ($\mathcal{E}$)
In Stage 10, distinct thematic sources form a heterogeneous collection $\mathcal{E} = \{E_1, \dots, E_M\}$ spanning:
- Administrative school-need (`UDISE+ 2024–25`, 17 units),
- Three unmerged road networks (`APSDMA`, `APSAC VTS`, `PMGSY DRRP`),
- Land cover (`ESA WorldCover 2021`, clipped `SIS-DP 10K`),
- Environmental & hazard layers (`con_reserve_forest`, `con_hydro_*`, `con_krishna_flood_areas`, `con_flood_zones_mandal`),
- Macro demographic proxies (`WorldPop 2020`, `WorldPop 2025 R2025A`),
- Blocked / missing layers (`DEM = UNAVAILABLE`, `APSAC/PROTECTED ESZ = HTTP 499`, `APSDMA Flood 2024 = HTTP 499`, `Census 2011 = UNRESOLVED`).

### 1.3 Basic Probability Assignment / Mass Function ($m_k$)
For each source $E_k$, a mass function $m_k : 2^\Omega \to [0, 1]$ must satisfy:
$$m_k(\emptyset) = 0, \qquad \sum_{A \subseteq \Omega} m_k(A) = m_k(\{S\}) + m_k(\{C\}) + m_k(\Omega) = 1$$

### 1.4 Belief ($\text{Bel}$) and Plausibility ($\text{Pl}$)
Given a combined mass function $m$ on $2^\Omega$:
$$\text{Bel}(A) = \sum_{\emptyset \neq B \subseteq A} m(B), \qquad \text{Pl}(A) = \sum_{B \cap A \neq \emptyset} m(B) = 1 - \text{Bel}(A^c)$$
For the singleton hypothesis $\{S\}$:
$$\text{Bel}(\{S\}) = m(\{S\}), \qquad \text{Pl}(\{S\}) = m(\{S\}) + m(\Omega) = 1 - m(\{C\})$$
Here $\text{Bel}(\{S\})$ represents direct supporting evidence for screenability, while $\text{Pl}(\{S\})$ represents the upper bound that cannot be ruled out by evidence for $\{C\}$.

### 1.5 Ignorance Mass ($\Theta$)
The epistemic uncertainty interval length equals the uncommitted mass on $\Omega$:
$$\Theta = m(\Omega) = \text{Pl}(\{S\}) - \text{Bel}(\{S\}) = 1 - m(\{S\}) - m(\{C\})$$
When an entire evidence source $E_k$ is **unavailable** (e.g., `DEM`, `HTTP 499` ESZ/Flood), a purely epistemic source assigns vacuous mass $m_k(\Omega) = 1, m_k(\{S\}) = m_k(\{C\}) = 0$. However, note that **under Dempster's combination rule, combining any non-vacuous $m_1$ with vacuous $m_k(\Omega)=1$ leaves $m_1$ completely unchanged ($m_1 \oplus m_{\text{vacuous}} = m_1$)!** That means adding an unavailable source as $m_k(\Omega)=1$ fails to increase combined ignorance $\Theta$ unless $m_1$ was already discounted by a reliability weight $\alpha_k \in [0, 1]$ (Shafer discounting)!

### 1.6 Evidence Conflict ($K$) and Combination Failures
The pairwise conjunctive conflict between independent masses $m_1$ and $m_2$ is:
$$K = \sum_{B \cap C = \emptyset} m_1(B)m_2(C) = m_1(\{S\})m_2(\{C\}) + m_1(\{C\})m_2(\{S\})$$
Under **Dempster's Rule of Combination** (for $K < 1$):
$$m_{1 \oplus 2}(A) = \frac{1}{1 - K} \sum_{B \cap C = A} m_1(B)m_2(C), \quad \forall A \neq \emptyset$$
Two well-known pathologies occur with contradictory spatial evidence:
1. **Zadeh Conflict Amplification:** If `WorldCover` strongly supports $\{S\}$ while a flood or constraint layer strongly supports $\{C\}$ with only residual $\Omega$ overlap, dividing by $(1-K)$ hides severe contradiction inside normalized singletons rather than preserving ignorance.
2. **Yager / Dubois–Prade Conflict Preservation:** Resolving this requires non-normalized rules (e.g., Yager assigns conflict $K$ into $m(\Omega)$), yet without empirical calibration the choice of pooling rule itself arbitrarily changes outcomes.

### 1.7 Dependence Between Evidence Sources (Violation of DST Independence)
Classical Dempster's combination **strictly assumes cognitive and statistical independence** among all sources $E_1, \dots, E_M$. Guntur's spatial layers violate independence across at least four groups:
1. **Road Networks ($r \in [0.4496, 0.5443]$):** `APSDMA`, `VTS`, and `PMGSY` map overlapping physical roads (`r = 0.5443` APSDMA–VTS; `0.4953` APSDMA–PMGSY; `0.4496` VTS–PMGSY across `241,585` cells). Combining them as independent DST masses double- and triple-counts physical road presence.
2. **Fluvial / Hydrological Correlation:** `con_hydro_river`, `con_krishna_flood_areas`, `in_flood_zone_mandal`, and `wc21_water_pct` share physical dependence along the Krishna River and delta canals.
3. **Forest & Canopy Overlap:** `con_reserve_forest` shares spatial structure with `wc21_tree_pct` and `wc21_shrub_pct`.
4. **Shared Numerators & Footprint Covariates:** `udise_scr_calc` and `udise_ptr_calc` share `enr_total`; `WorldPop 2025 R2025A` is constrained by satellite built-up footprints correlated with `ESA WorldCover wc21_built_pct`.

---

## 2. Critical Audit Verdict & Recommended Uncertainty Method

### Why Numerical DST Mass Assignments Are NOT Defensible Here
1. **No Ground-Truth Calibration Data:** Guntur has zero verified positive/negative parcel feasibility labels. Any function mapping raw meters (`dist_road_m`, `wc21_crop_pct`, `SCR`) into mass triples $(m_k(\{S\}), m_k(\{C\}), m_k(\Omega))$ or Shafer reliability factors $\alpha_k$ would be **invented analyst numbers**, violating the strict rule against fabricating thresholds and weights.
2. **Source Dependence:** Combining correlated geospatial layers via Dempster's orthogonal sum creates spurious confidence inflation.
3. **Vacuous-Source Neutrality Paradox:** Standard DST neutralizes vacuous ($m(\Omega)=1$) missing layers instead of enforcing mandatory multi-domain completeness checks.

### Recommended Replacement: **Stratified Interval Uncertainty & Completeness-Tuple Framework**
Replace DST numerical combination in Stage 11/12 with a transparent, mathematically assumption-free **Three-Part Interval & Epistemic Uncertainty Representation**:

1. **Direct Multi-Source / Multi-Vintage Empirical Intervals (Zero Invented Masses):**
   - *Road Accessibility Interval:* Track observed minimum, maximum, and inter-source spread across the 3 independent networks: $[d^{\min}_i, d^{\max}_i]$ where $\Delta_{\text{road}}(i) = d^{\max}_i - d^{\min}_i$ (in meters), rather than fusing them into one artificial belief mass.
   - *Macro Population Sensitivity Interval:* Track $[\text{WP}^{2020}_u, \text{WP}^{2025}_u]$ strictly at the `17`-unit tier.
   - *Public vs. Total Need Bounds:* Track `[Govt/Local-Body SCR & PTR, Total Pooled SCR & PTR]` per analytical unit, plus Tadepalle's explicit sparse-missing indicator `bpl_missing_row_count = 1`.
   - *Geometry Edge Interval:* Track `[dist_poly_*_m, dist_cent_*_m]` across each `100 m` cell to capture exact sub-grid boundary straddling without inflating statutory setbacks.
2. **Non-Compensatory Epistemic Completeness Vector ($\mathbf{u}_i$):**
   - Replace scalar $\Theta$ with an explicit structured vector of non-compensated missing/blocked flags: `(DEM_MISSING, ESZ_HTTP499, FLOOD2024_HTTP499, FTL_WIDTH_UNVERIFIED, GEOM_EDGE_STRADDLE, TENURE_UNVERIFIED)`.
   - Category promotion strictly requires every relevant gate in the symbolic engine to hold **simultaneously** (conjunctive verification), ensuring missing data can never hide inside a pooled belief number.
3. **Envelope Sensitivity Over Explicit Policy Switches:**
   - Measure category stability directly by toggling provisional parameters (e.g., whether coarse `in_flood_zone_mandal` caps cells; Govt-only vs total SCR; road spread thresholds) and reporting exact **Jaccard stability & transition matrices**, rather than trusting uncalibrated DST mass parameters.

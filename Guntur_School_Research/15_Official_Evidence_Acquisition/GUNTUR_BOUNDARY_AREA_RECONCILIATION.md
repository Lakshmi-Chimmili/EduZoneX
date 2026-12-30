# Guntur District Boundary & Area Reconciliation Audit Report (`2,416.06 km²` vs `2,447 km²`)

- **Verdict:** **`PARTIALLY_DECOMPOSED — RESIDUAL 29.22 km² (GEODESIC) / 30.94 km² (UTM44N) RETAINED STRICTLY AS UNRESOLVED`**
- **Track-1 Integrity:** Existing Stage 13 baseline (**`2,416.0564 km²`**, `EPSG:32644`) is preserved completely unmodified. No boundary geometry or area is altered without certified CSS&LR / Collectorate evidence.

---

## 1. Exact Quantitative Decomposition of the Discrepancy

Comparing Track-1 Stage 9B/13 (`2,416.0565 km²` `EPSG:32644`) against the official district profile figure (`2,447 km²` / `2,44,700 ha`) yields a gross difference of **`-30.9435 km²` (`-1.265%`)**:

| Component | Measured / Cited Magnitude (`km²`) | Share of Gap | Evidence & Certainty |
|---|---:|---:|---|
| **1. Track-1 GIS Planar Area (`EPSG:32644` UTM 44N)** | **`2,416.0565`** | Baseline | Exact sum of `Stage9B/ref_lgd_mandals_18` (`18` valid polygons, `0` overlaps). Matches APSDMA `229`-village union (`sym_diff = 0.0035 km²`). |
| **2. Planar UTM 44N Scale Compression -> WGS 84 Geodesic (`pyproj.Geod`)** | **`+1.7279`** | **5.58% (Resolved)** | Guntur sits `~80.4°E` near the edge of UTM Zone 44N (`81°E`, $k_0 = 0.9996$); true ellipsoidal WGS 84 / `EPSG:6933` Equal-Area area is **`2,417.7844 km²`**. |
| **3. Internal APSDMA Layer Variance (Mandal vs Village Layer)** | *(+2.5732 already inside Track-1)* | Resolved internally | Raw APSDMA `FeatureServer/7` gives `2,413.4833 km²` because `Tadepalle` omits `2.5732 km²` (`76.89` vs `79.46 km²`), which Track-1 includes via the `229`-village layer (`79.4589 km²`). |
| **4. Official Public Figure Divergence (`2,447 km²` vs `2,443 km²`)** | **`4.0000`** | Public summary variance | Official AP / `ap.gov.in` / statistical handbook sources cite both **`2,447 km²`** (`2,44,700 ha`) and **`2,443 km²`** (`2,44,300 ha`); `G.O.Ms.No.186` itself prints **zero district area**. |
| **5. Unresolved Residual Gap (`2,447.00 - 2,417.7844`)** | **`+29.2156`** *(or `+25.22` vs `2,443`)* | **94.42% (`UNRESOLVED`)** | Exceeds projection distortion (`1.73 km²`), geometry repair (`0.00 km²`), and WebGIS display simplification (`0.09 km²`). Requires certified revenue/cadastral sources to resolve. |

---

## 2. Diagnostic Cause Attribution (Tasks 1–7)

| Potential Cause | Audited Finding | Verdict |
|---|---|---|
| **A. Missing Mandals (`G.O.Ms.No.186` Coverage)?** | Both primary `G.O.Ms.No.186` (`02.04.2022`) and `Stage9B/ref_lgd_mandals_18` contain the **exact same `18` mandals** (`10` Guntur Div + `8` Tenali Div). | **NOT CAUSED BY MISSING MANDALS** (`18 == 18`). |
| **B. Geometry Invalidity / Polygon Overlaps?** | Analytical `Stage 2 v2` & `Stage 9B v2` layers have **`0` invalid features, `0` empty polygons, and `0` overlaps**. | **NOT CAUSED BY GEOMETRY ERRORS.** *(WebGIS simplified `mandals_18.geojson` has `0.2387 km²` display overlap only and is excluded from analytics.)* |
| **C. CRS / Measurement Projection Distortion?** | UTM 44N under-reports true WGS 84 geodesic / Equal-Area by **`1.7279 km²`** (`2,416.0565 -> 2,417.7844 km²`). *(Raw APSDMA `SHAPE__Area` Mercator inflates to `2,636.22 km²`, proving we avoided Mercator error.)* | **MINOR CONTRIBUTOR (`1.73 km²` / `5.6%`).** |
| **D. Krishna River Boundary & Revenue Village Tabular Sums (`2,44,700 ha`)?** | Public mandal comparison provides a decisive empirical clue: interior **Tadikonda** matches verbatim (`193.1874 km²` GIS vs `193.19 km²` cited — `0.00 km²` diff), whereas Krishna-riverfront **Thullur** shows `181.64 km²` UTM (`181.77 km²` geodesic) vs **`195.41 km²`** cited (`-13.64 km²` deficit alone!), and **Tadepalle** fluctuates `+2.57 km²` across APSDMA mandal vs village/forest polygons along the Krishna River. Revenue abstracts (`2,44,700 ha`) typically sum cadastral village rolls (including full river-bed/*lanka*/*Poramboke* extents), whereas APSDMA's generalized polygons appear clipped near mid-river banks. | **PRIMARY PLAUSIBLE HYPOTHESIS — UNCONFIRMED WITHOUT `OEA-CAD-01` & REVENUE VILLAGE ROSTER.** |
| **E. Official Profile Source Opacity (`2,447` vs `2,443 km²`) & TLS Block?** | `guntur.ap.gov.in` exhibited an expired TLS certificate (`SC14-P1-02`), and secondary AP/district summaries alternate between `2,447 km²` (`2,44,700 ha`) and `2,443 km²` (`2,44,300 ha`) without specifying vector boundaries, survey dates, or river-area inclusion rules. `LGD-2026` (`lgdirectory.gov.in`) and `Gazette 485` (`apegazette.cgg.gov.in`) remain unacquired (`CAPTCHA`), and CSS&LR village cadastral polygons are `0%` acquired. | **RETAINS `29.22 km²` GAP AS `UNRESOLVED`.** |

---

## 3. Governance Conclusion & Impact on Phase 17 / Research

1. **No Unverified Replacement:** Track-1 Stage 13 outputs remain anchored cleanly to the documented `EPSG:32644` polygon baseline (**`2,416.0564 km²`**, with WGS 84 geodesic equivalent **`2,417.7844 km²`** stored alongside).
2. **Impact on Track-1 Zone Screening:** None of the 243,931 `100 m` diagnostic cells, `SYM-R01`–`SYM-R06` physical flags, `1,818` UDISE+ metrics, or `8`-construct completeness tallies change.
3. **Human Action Needed in Phase 17:** Keep the discrepancy flagged during human review of [`LTR_03`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md) and resolve authoritatively only upon receiving:
   - Certified 18-mandal revenue village area roster & `Gazette 485` from District Collector (`LTR_03`) / `HUM-DEC-01` (`LGD-2026`), and
   - Certified `OEA-CAD-01` village cadastral boundary polygons from CSS&LR (`LTR_01`), checking Krishna riverbank / *lanka* inclusion explicitly.

---

## 4. Linked Deliverables
- [`GUNTUR_BOUNDARY_SOURCE_COMPARISON.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/GUNTUR_BOUNDARY_SOURCE_COMPARISON.csv)
- [`GUNTUR_BOUNDARY_VALIDATION_REPORT.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/GUNTUR_BOUNDARY_VALIDATION_REPORT.md)

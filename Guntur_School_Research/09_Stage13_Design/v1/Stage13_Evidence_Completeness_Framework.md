# Stage 13 — Evidence Completeness and Epistemic Uncertainty Framework

**Date:** 2026-12-10  
**Scope:** Multi-scale, non-compensatory epistemic evidence tracking across Guntur District's **18 LGD mandals**, **17 analysis units**, **243,931 100 m grid polygons**, and **1,818 verified UDISE+ schools**.  
**Strict Governance Rule:** Evidence completeness is tracked strictly alongside quantitative–symbolic indicators and **NEVER** combined with school-need metrics into a blended scalar suitability score. No Dempster–Shafer numerical belief/plausibility masses (`m_k`) are assigned.

---

## 1. Five Epistemic Evidence Categories

Every indicator (`IND-A01`–`IND-F05`), thematic domain, and spatial entity is classified using five mutually exclusive epistemic states (extending Stage 11A `Stage11A_Uncertainty_Method_Review.md`):

| Category | Formal Definition | Operational Examples in Current Guntur Archive | Mandatory Analytical Rule |
|---|---|---|---|
| **`VERIFIED`** | Source present on disk, schema-checked, internally reconciled, and methodologically valid for its exact defined construct and scale. | UDISE+ 2024–25 core enrolment, SCR/PTR, applicability-adjusted toilets/ramps; `ESA WorldCover 2021` (`10 m`) on interior cells; Stage 12B v2 `100 m` Euclidean geometries; Copernicus GLO-30 **strictly as physical DSM**. | Permitted directly in primary stratified summaries and sensitivity baselines while respecting its exact unit and construct scope. |
| **`PROVISIONAL`** | Source present and technically usable, but affected by model uncertainty, incomplete network coverage, uncertified legal boundaries, vintage lag, or boundary clipping gaps. | `WorldPop 2020 & 2025 R2025A` (`1 km`); unlinked `1,790` APSDMA school points; unmerged `APSDMA`/`VTS`/`PMGSY` road networks; clipped `SIS-DP 10K`; `con_flood_zones_mandal` (`12/18` coarse binary); `con_krishna_flood_areas` (undated); `con_hydro_*` (uncertified FTL); `con_reserve_forest` (un-gazetted boundary); Tadepalle BPL (`1` missing row); `4,644` border grid cells' unclipped `wc21_*_pct`; DSM **as proxy for ground terrain**. | Permitted only with explicit uncertainty intervals (e.g., `[WP2020, WP2025]`, `[d_min, d_max]`, `[dist_poly, dist_cent]`) and sensitivity toggles; cannot override verified vetoes. |
| **`UNRESOLVED`** | Conflicting local records, missing consolidated statutory text, or unverified jurisdictional/demographic boundaries exist where adopting a single number would distort truth. | Census 2011 `79,959` discrepancy (`2,200,291` vs `2,280,250`) & `Guntur East 109,216 / 11 HH`; UDISE+ urban split between `Guntur East` & `Guntur West`; APBR 2017–2026 numeric setbacks (missing `G.O. 401, 180, 175, 145, 7, 20` + scanned OCR verification + APCRDA vs GP boundary map); cadastral area gap (`2,443–2,447 km²` vs `2,416.06 km²`). | **Quarantined (`DO_NOT_ACTIVATE`).** Zero unresolved numbers may enter school-need denominators, statutory exclusion buffers, or ranking metrics. |
| **`UNAVAILABLE`** | Required authoritative dataset is absent locally, blocked by external access tokens (`HTTP 499`), or missing across entire mandals. | `APSAC/PROTECTED` ESZ (`HTTP 499`); `APSDMA/Flood` & `APSDMA2025` Sept-2024 flood (`HTTP 499`); district-wide CCLA Webland/Adangal tenure/vacancy (`16/18` mandals absent; `2/18` unverified poramboke only); bare-earth LiDAR DTM; Copernicus `WBM`/`HEM` masks; verified road widths & routing speeds; `GHSL 100 m`. | **Blind-Spot Disclosure (`EV_BLIND_SPOT_FLAGS`).** Missing evidence is **NEVER** treated as zero hazard, zero ESZ restriction, or available public land. |
| **`NOT_APPLICABLE`** | Attribute or test does not physically or logically apply to the sub-population or entity based on verified structural rules. | Boys toilets in Girls-only schools (`28` schools); Girls toilets in Boys-only schools (`12` schools); Ramp handrails where `availability_ramps == 2` (`140` schools); Alt playground where `playground_available == 1` (`1,710` schools); HS Physics lab where `highclass < 11` (`1,630` schools). | **Excluded from denominator (`NaN` / `NA`).** Never treated as `0` facility deficit or incomplete reporting. |

---

## 2. Structured Multi-Domain Completeness Representation (Zero Blended Scoring)

To replace scalar Dempster–Shafer ignorance (`Theta`) without losing granularity across levels, each **Analysis Unit (17)** and **100 m Polygon Cell (243,931)** carries a **Structured Eight-Slot Epistemic Completeness Tuple `E(x)`** (`IND-F04`) paired with explicit **Blind-Spot Flags `B(x)`** (`IND-F05`):

```text
E(x) = (
  E_School      [UDISE+ core SCR/PTR/toilets = VERIFIED; Tadepalle BPL = PROVISIONAL (1 missing row);
                 APSDMA 1,790 points = PROVISIONAL; Unit-level GNT_EW split = UNRESOLVED at 18-mandal tier],
  E_Population  [WorldPop 2020/2025 1 km = PROVISIONAL (17/18 units only; NOT_APPLICABLE at 100 m);
                 Census 2011 = UNRESOLVED (quarantined)],
  E_Terrain     [GLO-30 Elevation & Horn 3x3 Slope = VERIFIED_AS_DSM / PROVISIONAL_AS_BARE_EARTH;
                 Bare-earth DTM & Copernicus HEM = UNAVAILABLE],
  E_LandCover   [ESA WorldCover 2021 (10 m) = VERIFIED on 239,287 complete interior cells & Level-1 units;
                 PROVISIONAL on 4,644 border cells until IND-D02 clipping runs; Tenure = UNAVAILABLE],
  E_Road        [APSDMA, VTS, PMGSY Euclidean distances/densities = PROVISIONAL (3 unmerged networks);
                 Travel time / legal width / graph routing = UNAVAILABLE],
  E_HazardPhys  [Physical intersections (RF, hydro, kflood, fz_mandal) = PROVISIONAL (uncertified FTL/date);
                 2024 Flood Extent & Wildlife ESZ = UNAVAILABLE (HTTP 499)],
  E_LegalStat   [Statutory buffers & siting rules = UNRESOLVED / INACTIVE (6 missing APBR G.O.s + OCR + CRDA/GP map)],
  E_Tenure      [District-wide government land vacancy & encumbrance = UNAVAILABLE (2/18 ULB layer = PROVISIONAL_UNVERIFIED_TENURE)]
)
```

Alongside `E(x)`, report **unweighted domain tally counts** `(n_VERIFIED, n_PROVISIONAL, n_UNRESOLVED, n_UNAVAILABLE, n_NA)` purely as a descriptive governance audit badge — **never** divided or multiplied against SCR, PTR, road proximity, or elevation.

---

## 3. Strict Missing-Data & Anti-False-Certainty Rules

1. **Missing Hazard/ESZ != Safe Land:** Whenever `FLOOD2024_HTTP499_UNAVAILABLE == True` or `ESZ_HTTP499_UNAVAILABLE == True`, no cell in Guntur may be labeled *"Verified Flood-Free"* or *"Verified Outside Protected ESZ"*, even if `in_krishna_flood == False` and `in_reserve_forest == False`.
2. **Missing ULB Rural Footprint != Zero Govt Land & Presence != Availability:** `opt_ulb_govt_lands_unverified` exists only in `Guntur` and `Pedakakani` (`2/18` mandals) and consists of `>89%` non-transferable revenue headings (`shikam`, `vanka`, `donka`, `railways`, `burial`, `temple/waqf`, `house sites`, `DKT patta`). Never compare Guntur/Pedakakani against the other `16` mandals on this layer, and never label intersecting cells *"vacant govt land"*.
3. **Zero vs Missing vs Not Applicable in UDISE+:**
   - Single-sex sanitation nulls (`28` boys-inapplicable, `12` girls-inapplicable), no-ramp handrail nulls (`140`), playground-present alt nulls (`1,710`), and non-HS Physics lab nulls (`1,630`) are **`NOT_APPLICABLE`** — never `0` and never denominator-included.
   - True zeros inside applicable records (e.g., `68` boys-applicable schools with `0` boys toilets; `1,063` zero functional boys CWSN toilets) are **confirmed `0` deficits** (`VERIFIED`).
   - Sparse missing enrolment rows (`1` missing BPL row in Tadepalle; `390` omitted minority rows; `868` omitted CWSN rows) are flagged **`PROVISIONAL_ROW_OMITTED`** and **never zero-filled**.
   - Zero-variance constants (`electricity_availability=1`, `library_availability=1`, `internet=1`, `approachable_road=1`, `special_training=9`) carry **zero discriminatory information** and are excluded from need screening.
4. **Scale-Boundary Prohibition:**
   - **UDISE+ 2024–25** stays at `1,818` schools and `17` analysis units (`GNT_EW` combined). **Never** disaggregate `GNT_EW` arbitrarily into `Guntur East` vs `Guntur West`, and **never** copy unit-wide `SCR`/`PTR` down onto `100 m` grid cells as if measured per hectare.
   - **WorldPop 1 km** stays strictly at `17` units and `18` mandals (`IND-B01`–`IND-B03`). **Never** resample or disaggregate `1 km` population to `100 m`.
   - **100 m Grid `dist_overlap_area_m2`** sums strictly to district total (`2,416.0565 km²`) and is **never** summed by `mandal_lgd` (`5,610` internal border cells create up to `17.31 ha` divergence).
5. **Mask-Separation Prohibition:** Strict pixel-centre DSM statistics (`ALL_TOUCHED=FALSE`, `2,684,483` px) and buffered touching-mask statistics (`ALL_TOUCHED=TRUE`, `2,692,335` px) remain in separate tables/denominators (`stage12b_dsm_district_stats_v2.csv`).

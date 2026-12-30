# Stage 9A — School Coordinate Matching Feasibility Report

**Policy Rule:** No unverified or approximate school coordinate matching was performed. No artificial coordinates were generated.

---

## 1. Identifier & Schema Comparison

| Property | Stage 7 Validated Master (`Guntur_School_Master_2024_25.csv`) | APSDMA `NP_Education/FeatureServer/4` (`schools`) |
| :--- | :--- | :--- |
| **Record Count (Current Guntur)** | **1,818** schools (UDISE+ 2024–25 DSP) | **1,790** points (`district_lgd=506`) |
| **Primary Identifier** | `pseudocode` (7-digit masked string, 100% unique) | `school_cod` (11-digit UDISE code stored as `float64`) |
| **Contains `school_name`?** | **No (`False`)** — anonymized in UDISE+ DSP | Yes (`school_nam`) |
| **Contains 11-digit UDISE Code?** | **No (`False`)** — masked to `pseudocode` | Yes (`school_cod`, `938/1,790` with `.999`/`.000` float precision artifacts) |
| **Contains Coordinates?** | **No (`False`)** | Yes (`latitude`, `longitude`, `EPSG:4326`) |
| **Official Crosswalk Available?** | **No (`False`)** | **No (`False`)** |

---

## 2. Deterministic Match Verification & Boundary Check

- **Verified Exact Crosswalk Matches:** **`0` out of `1,818`** (`100%` remain unmatched deterministically).
- **Why Name/Attribute Matching Cannot Substitute:** Stage 7 UDISE+ DSP omits `school_name` entirely. Even on `(analysis_unit_name, lgd_vill_name, lgd_ward_name)` alone, `291` village/ward locations in Stage 7 contain multiple schools (only `72` singleton tuples), making any non-crosswalk matching ambiguous and non-verifiable.
- **Spatial Integrity of APSDMA Points:**
  - `0` points in `district_lgd=506` fall outside Stage 7's `18` mandal polygons.
  - `0` points inside Stage 7's `18` mandals (out of `3,706` bbox points) lack `district_lgd=506`.
  - `0` null coordinates, `0` zero coordinates, and `0` duplicate geometries in the `1,790` points.

---

## 3. Mandal & Analytical-Unit Reconciliation (`1,818` vs `1,790`, Net `-28`)

| Stage 7 Analytical Unit | Stage 7 UDISE+ (2024-25) | APSDMA `schools` (Spatial Join) | Difference (`APSDMA - Stage7`) | Notes |
| :--- | ---: | ---: | ---: | :--- |
| Chebrolu | 64 | 68 | +4 | Undated vintage / net school change |
| Duggirala | 71 | 69 | -2 | Undated vintage / net school change |
| Guntur East + Guntur West (Combined Urban-Agglomeration Unit) | 589 | 518 | -71 | APSDMA splits 313 Urban + 205 Rural = 518 (286 East / 232 West) |
| Kakumanu | 46 | 47 | +1 | Undated vintage / net school change |
| Kollipara | 56 | 59 | +3 | Undated vintage / net school change |
| Mangalagiri | 126 | 129 | +3 | Undated vintage / net school change |
| Medikonduru | 66 | 71 | +5 | Undated vintage / net school change |
| Pedakakani | 69 | 76 | +7 | Undated vintage / net school change |
| Pedanandipadu | 43 | 47 | +4 | Undated vintage / net school change |
| Phirangipuram | 66 | 67 | +1 | Undated vintage / net school change |
| Ponnur | 121 | 126 | +5 | Undated vintage / net school change |
| Prathipadu | 55 | 55 | +0 | Exact count match (still unjoinable 1:1) |
| Tadepalle | 75 | 75 | +0 | Exact count match (still unjoinable 1:1) |
| Tadikonda | 62 | 62 | +0 | Exact count match (still unjoinable 1:1) |
| Tenali | 204 | 210 | +6 | Undated vintage / net school change |
| Thullur | 56 | 60 | +4 | Undated vintage / net school change |
| Vatticherukuru | 49 | 51 | +2 | Undated vintage / net school change |
| **TOTAL** | **1818** | **1790** | **-28** | **Unresolved without MoE DSP crosswalk** |

**Conclusion:** Until an official MoE UDISE+ DSP `pseudocode ↔ udise_code` crosswalk is obtained, Stage 7 attributes (`1,818` schools, `385,004` students) must be joined to Stage 9 spatial layers strictly at the **17 verified analytical units (`analysis_unit_id`)** level, while APSDMA's `1,790` points can serve only as an unlinked spatial point-density reference with explicit disclosure of the `-28` school gap.

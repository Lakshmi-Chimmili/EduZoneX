# Stage 12B Technical Spatial Preparation — Before/After QA Report

**Timestamp:** 2026-12-10 15:14:10  
**GeoPackage:** `02_Stage12B_GPKG/Guntur_Stage12B_Prepared.gpkg`  
**Legal Rule Status:** `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` (no statutory setbacks, exclusions, or scores activated)

---

## 1. Copernicus DSM & Slope Validation (Task 1)
- **Originals Preserved:** Both `N15_00_E080_00` and `N16_00_E080_00` COG tiles verified unchanged via pre/post SHA-256.
- **Reprojection & Alignment:** Seamless VRT warped to **`EPSG:32644`**, **`30.0 m × 30.0 m`**, **`bilinear`** resampling, snapped to Stage 10 origin `(406100, 1834400)` (`CLIP_XMIN=406070, CLIP_YMAX=1834430`, `2436 × 2252` px).
- **NoData & Edge-Window Strategy:** Explicit `Float32` `NoData = -9999.0` (preserving `0.0` and negative elevations). Slope (Horn 3×3) was computed on the **unclipped** buffered `EPSG:32644` DSM prior to `ALL_TOUCHED=TRUE` district masking, eliminating 3×3 boundary NaN erosion.
- **Vertical Datum & Caveat:** Source vertical datum **EGM2008 (`EPSG:3855`)**, units **metres**, **DSM (not bare-earth DTM)**.

| Raster Product | Dimensions | Valid Pixels | NoData (-9999) | Min | Max | Mean | Std |
|---|---|---|---|---:|---:|---:|---:|
| `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` | 2436 × 2252 | 2,692,335 | 2,793,537 | 1.0 m | 256.2766 m | 23.4539 m | 18.9502 m |
| `Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif` | 2436 × 2252 | 2,692,335 | 2,793,537 | 0.0° | 46.6823° | 0.7189° | 2.047° |
| `Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N.tif` | 2436 × 2252 | 2,692,335 | 2,793,537 | 0.0% | 106.0518% | 1.2759% | 3.8713% |

---

## 2. 100 m × 100 m Polygon Grid & Stage 10 Comparison (Task 2)
- **Origin & Lattice:** `EPSG:32644`, origin `(406100.0, 1834400.0)`, `730 × 675` (`492,750` lattice slots).
- **Stable Cell ID Assignment:** `cell_id = GNT100M_R{row_idx:03d}_C{col_idx:03d}`. **100% (`241,585 / 241,585`)** of Stage 10 `cell_id`s match identically.
- **Boundary Inclusion Rule:** Retains **all** `100 m × 100 m` polygons intersecting `ref_district_boundary_18` (`intersects == True`), recovering **`2,346`** exterior-centroid boundary cells omitted by Stage 10.

| Metric | Stage 10 (`feat_grid_100m_centroids`) | Stage 12B (`feat_grid_100m_polygons`) |
|---|---:|---:|
| **Geometry Type** | `POINT` (centroids) | `POLYGON` (`100 m × 100 m`) |
| **Total Active Cells** | 241,585 | **243,931** |
| **Complete Interior Cells (`covered_by`)** | Not tracked separately | **239,287** |
| **Boundary Cells — Centroid Inside** | Included in 241,585 | **2,298** |
| **Boundary Cells — Centroid Outside** | **0 (silently excluded)** | **2,346** |
| **Total Centroid-in-District Cells** | 241,585 | **241,585** (100% match) |
| **Sum of Overlap Area vs. Vector Area (`2,416.0565 km²`)** | 2415.85 km² (`-20.65 ha`) | **2416.0565 km²** (`0.00 ha` gap) |

---

## 3. Before/After Geometry Correction QA (Task 3)

| Constraint Layer | Stage 10 `in_*` True | Stage 10 Contradictions (`in=True, dist>0`) | Stage 12B `in_*` (S10 Subset / All) | Stage 12B Contradictions (`in=True, dist_poly>0`) | Stage 12B Edge-Straddle Cells (`dist_poly=0, dist_cent>0`) |
|---|---:|---:|---:|---:|---:|
| `con_reserve_forest` | 1,228 | **195** | 1,228 / 1,229 | **0** | 196 |
| `con_krishna_flood_areas` | 20,319 | **994** | 20,319 / 20,485 | **0** | 1,151 |
| `water_poly_unclipped` | 15,950 | **4,672** | 15,952 / 16,423 | **0** | 4,687 |
| `con_flood_zones_mandal` | 96,726 *(point within)* | N/A | 97,232 / 98,114 | **0** | 1,388 |

*(Note: Unclipping `water_poly` resolved the `+2` boundary cell discrepancy on the Stage 10 subset: `15,950 -> 15,952`; `in_flood_zone_mandal` switched from centroid-within to polygon-intersects: `96,726 -> 97,232` on the Stage 10 subset.)*

---

## 4. Integrity & Validity Checks (Task 4)
- **All Geometries Valid:** Polygons `True`, Units 17 `True`, Mandals 18 `True`.
- **DSM / Slope Coverage on Grid:** `0` NaN elevation cells, `0` NaN slope cells across all `243,931` cells.
- **Input Integrity:** Pre- and post-execution SHA-256 hashes matched identically across all 8 read-only inputs.

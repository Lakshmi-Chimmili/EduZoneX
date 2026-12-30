# Stage 11A — Geometry Methodology Revision Specification

**Target Output Version (Future Stage 12 / Stage 10 v2 Only):** New polygon-based `100 m` grid feature layer; **the existing `C:\Guntur_School_Research\06_Stage10_Features\v1\01_Feature_GPKG\Guntur_Stage10_Features.gpkg` remains 100% read-only and unaltered.**

---

## 1. Root Cause of Stage 10 Geometry Asymmetry (`S10-M01`)

Direct inspection of `stage10_feature_pipeline.py` (lines 361–394) and empirical verification across all `241,585` grid cells in `EPSG:32644` confirmed three structural geometry inconsistencies in Stage 10:

1. **Vector-Box Intersections vs. Centroid Euclidean Distances:**
   - `in_reserve_forest`, `in_krishna_flood`, `in_hydro_waterbody`, and `in_ulb_govt_footprint_unverified` were evaluated using **`100 m × 100 m` cell bounding boxes (`cell_boxes`)** with predicate `intersects`, whereas `dist_reserve_forest_m`, `dist_krishna_flood_m`, `dist_hydro_waterbody_m`, and all road distances were computed from **`POINT` centroids (`cent_pts`)**.
   - As a result, cells whose `100 m` square edge intersects a constraint while their centroid falls slightly outside simultaneously record `in_* == True` AND `dist_*_m > 0`:

| Constraint Layer | Stage 10 Box `in_* == True` | Stage 10 Centroid `dist == 0` | Contradictory Edge Cells (`in=True, dist>0`) | Max Centroid Dist Inside Intersecting Box (`m`) |
| :--- | ---: | ---: | ---: | ---: |
| `con_reserve_forest` | `1,228` | `1,033` | **`195`** | `69.03 m` |
| `con_krishna_flood_areas` | `20,319` | `19,325` | **`994`** | `70.12 m` |
| `water_poly_union` (clipped) | `15,950` | `11,278` | **`4,672`** | `70.43 m` |

2. **Point-Within Check on `in_flood_zone_mandal`:**
   - Unlike all other `in_*` booleans, `in_flood_zone_mandal` used `cent_pts` (`predicate="within"`) yielding **`96,726`** True cells, whereas `cell_boxes` (`predicate="intersects"`) yields **`97,232`** True cells — a **`506`-cell perimeter discrepancy**.

3. **Clipped vs. Unclipped District-Edge Handling:**
   - Stage 10 clipped `water_poly_union` (rivers + tanks) to `dist_geom`, whereas `con_hydro_canals`, `con_hydro_streams_dedup`, `con_reserve_forest`, `con_krishna_flood_areas`, and road layers remained unclipped. Re-evaluating `water_unclip` across `cell_boxes` increases intersecting water cells from `15,950` to **`15,952`** (`+2` perimeter cells along the Krishna/district border where unclipped geometry just crosses a cell edge, with unclipped centroid distance reaching `145.07 m` where rivers are truncated at district boundary).

---

## 2. Mandatory Geometry Corrections for the Next Version (`feat_grid_100m_polygons`)

1. **Reconstruct Exact `100 m × 100 m` Square Polygon Grid:**
   - In the new derived GeoPackage version (never altering `Guntur_Stage10_Features.gpkg`), construct the primary grid geometry as `POLYGON` (`cell_boxes`: $[x_c - 50, x_c + 50] \times [y_c - 50, y_c + 50]$ in `EPSG:32644`, aligned identically to origin `(406100, 1834400)`, dimensions `730 × 675`, `241,585` active cells).
2. **Consistent Polygon Intersection & Edge-to-Feature Distance:**
   - Evaluate ALL `in_*` booleans (`in_reserve_forest`, `in_krishna_flood`, `in_hydro_waterbody`, `in_flood_zone_mandal`, `in_ulb_govt_footprint_unverified`) using the **same `100 m` polygon geometry** (`intersects`).
   - Compute **`dist_poly_*_m`** as the minimum Euclidean distance in `EPSG:32644` from the **`100 m` cell polygon boundary** to the **unclipped constraint geometry** (`con_reserve_forest`, `con_krishna_flood_areas`, unclipped `water_poly_union`, `con_hydro_canals`, `con_hydro_streams_dedup`, and each distinct road layer).
   - **Zero-Distance Invariant:** Whenever a `100 m` polygon cell intersects a geometry measured on the same geometry (`intersects(cell_poly, geom) == True`), GEOS `distance(cell_poly, geom)` is guaranteed to equal **`0.0 m`** identically — zero `in_*=True & dist>0` contradictions.
3. **Retain Centroid Distances Separately as Descriptive Variables:**
   - Keep `dist_cent_*_m` (cell-center distance) alongside `dist_poly_*_m` (cell-edge distance) as separate descriptive attributes so edge-straddling cells (`dist_poly == 0` AND `dist_cent > 0`) are explicitly measurable (`edge_straddle_flag = True`, measuring internal penetration uncertainty across the `100 m × 100 m` hectare cell).
4. **No Mathematical Alteration of Statutory Setbacks:**
   - Do **NOT** add `70.71 m` (half-diagonal) or any ad-hoc grid tolerance onto legal statutory setback distances. Report sub-grid spatial edge ambiguity (`dist_poly <= 0` vs `dist_cent`) transparently as **spatial resolution uncertainty**, separate from legal text.
5. **Raster Edge & Boundary-Cell Treatment Documentation:**
   - `Guntur_100m_StudyArea_Grid_Template.tif` (`241,585` cells = `2,415.85 km²`) differs by `-20.65 ha` (`-0.0085%`) from the dissolved `18`-mandal vector area (`2,416.0565 km²`) because template rasterization includes cells whose centroids fall inside the district polygon. All `241,585` active cells contain exact `10 × 10 = 100` valid `10 m` pixels in `ESA WorldCover 2021` (`0` partial/NoData cells). Perimeter cells straddling external district borders are preserved and flagged via exact mandal membership (`mandal_lgd`) and edge-cell geometry flags rather than silently dropped.

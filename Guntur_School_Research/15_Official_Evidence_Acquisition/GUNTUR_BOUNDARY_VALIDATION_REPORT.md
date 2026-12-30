# Guntur District Boundary Geometry, CRS & Coverage Validation Report

- **Audit Scope:** Strictly read-only inspection of upstream raw APSDMA layers, Stage 2 (`v2_verified`), Stage 9B (`v2`), Stage 13 (`Tier 2`), WebGIS display GeoJSONs, and `G.O.Ms.No.186` (`02.04.2022`).
- **Immutability Confirmed:** Zero Track-1 geometries, Stage 13 files, Stage 14 files, WebGIS files, authorization flags, or IEEE manuscript files were modified.

---

## 1. Exact Source & Vintage of Track-1 GIS Boundary (`2,416.0565 km²`)

1. **Upstream Spatial Provider:** Andhra Pradesh State Disaster Management Authority (**APSDMA**) ArcGIS REST Services (`NP_Demographics`), acquired during Stage 4 / Stage 9A on **`2026-12-10T05:23:20Z–22Z`** using filter `district_lgd=506` in `EPSG:4326`:
   - **Mandal REST Layer (`FeatureServer/7` — `population_mandal`):** [`C_apsdma_pop_mandal_lgd506.esrijson`](file:///C:/Guntur_School_Research/04_Spatial_Evidence/01_Raw_Downloads/vectors/C_apsdma_pop_mandal_lgd506.esrijson) (`source_table = new_ap_population_mandalwise`, `18` mandal polygons).
     - Geometric area: **`2,413.4833 km²`** (`EPSG:32644`) / **`2,415.2092 km²`** (WGS 84 geodesic).
     - Internal attribute pitfalls detected: `SHAPE__Area` sums to **`2,636.2171 km²`** because ESRI REST stores Web Mercator (`EPSG:3857`) planar area, and `shape_area_1` sums to **`2,602.8393 km²`** because BOTH `Guntur East` (`6833`) and `Guntur West` (`5074`) rows retain the undivided pre-split `Guntur` area (`189.6119 km²`).
   - **Village REST Layer (`FeatureServer/8` — `population_village`):** [`C_apsdma_pop_village_lgd506.esrijson`](file:///C:/Guntur_School_Research/04_Spatial_Evidence/01_Raw_Downloads/vectors/C_apsdma_pop_village_lgd506.esrijson) (`229` Census-2011 village/urban polygons across `17` `dmname` blocks, where `GUNTUR` groups East + West).
     - Geometric area: **`2,416.0565 km²`** (`EPSG:32644`) / **`2,417.7844 km²`** (WGS 84 geodesic).
2. **Trace Into Track-1 Analytical Baseline:**
   - Stage 2 ([`Guntur_School_Analysis.gpkg`](file:///C:/Guntur_School_Research/02_Processed_Data/v2_verified/Guntur_School_Analysis.gpkg) via `Guntur_Current_Mandals.gpkg`) -> Stage 9B ([`Guntur_Stage9B_Prepared.gpkg`](file:///C:/Guntur_School_Research/05_Stage9B_Prepared/v2/01_Repaired_Constraints_GPKG/Guntur_Stage9B_Prepared.gpkg) layers `ref_lgd_mandals_18`, `ref_analysis_units_17`, `ref_district_boundary_18`) -> Stage 13 (`2,416.0564 km²`).
   - **Symmetric Difference Audit (`EPSG:32644`):**
     - `ref_district_boundary_18` vs `ref_lgd_mandals_18` union: **`0.0000 km²`** (exact topological partition).
     - `ref_district_boundary_18` vs `229`-village union (`raw_C_apsdma_pop_village_lgd506`): **`0.003528 km²`** (virtually identical).
     - `ref_district_boundary_18` vs raw mandal layer (`raw_C_apsdma_pop_mandal_lgd506`): **`2.5980 km²`** (`+2.5732 km²` located entirely in **Tadepalle [`5054`]**, where `FeatureServer/7` reports `76.8857 km²` whereas the `10` Tadepalle village/forest polygons in `FeatureServer/8` and Stage 2/9B sum to **`79.4589 km²`**).

---

## 2. Geometry Quality, Overlaps, Multipart Topology & Simplification Audit

| Layer | Features | Original CRS | Geom Types | Invalid | Empty/Null | Overlaps (`>0.01 m²`) | Interior Holes | Planar `EPSG:32644` (`km²`) | Geodesic WGS 84 (`km²`) |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| `raw_C_apsdma_pop_mandal_lgd506` | 18 | `EPSG:4326` | Polygon (18) | 0 | 0 | 0 | 1 | `2,413.4833` | `2,415.2092` |
| `raw_C_apsdma_pop_village_lgd506` | 229 | `EPSG:4326` | Polygon (229) | 1 | 0 | 0 | 0 | `2,416.0565` | `2,417.7844` |
| `Stage9B/pop_census2011_village_repaired` | 229 | `EPSG:32644` | Polygon (229) | 0 | 0 | 0 | 0 | `2,416.0565` | `2,417.7844` |
| `Stage2/lgd_mandals_18` & `Stage9B/ref_lgd_mandals_18` | 18 | `EPSG:32644` | MultiPolygon (18) | 0 | 0 | 0 | 2 | `2,416.0565` | `2,417.7844` |
| `Stage9B/ref_analysis_units_17` | 17 | `EPSG:32644` | MultiPolygon (17) | 0 | 0 | 0 | 2 | `2,416.0565` | `2,417.7844` |
| `Stage9B/ref_district_boundary_18` | 1 | `EPSG:32644` | MultiPolygon (1) | 0 | 0 | 0 | 2 | `2,416.0565` | `2,417.7844` |
| `WebGIS/mandals_18.geojson` *(display only)* | 18 | `EPSG:4326` | Polygon (18) | 0 | 0 | **30** (`0.2387 km²`) | — | `2,416.1495` (sum) / `2,415.9109` (union) | `2,417.8775` (sum) / `2,417.6385` (union) |
| `WebGIS/district_boundary.geojson` *(display only)* | 1 | `EPSG:4326` | Polygon (1) | 0 | 0 | 0 | — | `2,416.1083` | `2,417.8363` |

- **Geometry Health Verdict:** Track-1 analytical layers (`Stage 2 v2` and `Stage 9B v2`) are **topologically clean** (`0` invalid features, `0` empty/null features, `0` overlaps). Minor overlaps (`30` pairs totaling `0.2387 km²`) appear strictly in the simplified WebGIS Leaflet visualization GeoJSONs and never enter quantitative tables.

---

## 3. Projected vs Equal-Area vs Geodesic Calculation Audit

To test whether `EPSG:32644` planar distortion caused the `2,416.06 vs 2,447 km²` gap, we recomputed the authoritative `ref_lgd_mandals_18` (`Stage9B_v2`) polygons under four distinct mathematical definitions:
1. **`EPSG:32644` (WGS 84 / UTM Zone 44N, Central Meridian `81°E`, $k_0 = 0.9996$):** **`2,416.056474 km²`** (`Stage 13` reported `2,416.0564 km²`).
2. **`EPSG:6933` (WGS 84 / NSIDC EASE-Grid 2.0 Global Equal Area):** **`2,417.784357 km²`**.
3. **India Albers Equal Area (`+proj=aea +lat_1=12 +lat_2=28 +lon_0=80 +datum=WGS84`):** **`2,417.784376 km²`**.
4. **Exact WGS 84 Ellipsoidal Geodesic (`pyproj.Geod(ellps="WGS84")`):** **`2,417.784376 km²`** (`+1.727902 km²` or `+0.0715%` above `EPSG:32644`, which is stored cleanly inside `ref_lgd_mandals_18.area_wgs84_geod_km2`).

**Conclusion on Measurement Method:** UTM Zone 44N planar compression explains exactly **`1.73 km²`** (`5.6%`) of the `30.94 km²` gap, leaving **`29.22 km²`** (`1.194%`) **not caused by CRS or polygon validity errors**.

---

## 4. Statutory Coverage Parity (`G.O.Ms.No.186` vs Track-1 GIS Identifiers)

- Primary signed **`G.O.Ms.No.186`** (dt. `02.04.2022`, Form-II effective `04.04.2022`, Schedule-I inspected in Stage 14 Activity A) partitions reconstituted Guntur District into **exact `18` mandals**:
  - **Guntur Division (`10`):** Tadikonda (`5056`), Thullur (`5053`), Phirangipuram (`5072`), Medikonduru (`5073`), Guntur East (`6833`), Guntur West (`5074`), Prathipadu (`5081`), Vatticherukuru (`5080`), Pedanandipadu (`5082`), Pedakakani (`5075`).
  - **Tenali Division (`8`):** Mangalagiri (`5055`), Tadepalle (`5054`), Tenali (`5078`), Kollipara (`5077`), Ponnur (`5084`), Chebrolu (`5079`), Duggirala (`5076`), Kakumanu (`5083`).
- **Mandal Coverage Verdict:** Exact **`18 / 18` match** (`G.O.186` = `Stage 9B ref_lgd_mandals_18` = `APSDMA FeatureServer/7`). Two mandals (`Guntur East` `6833` + `Guntur West` `5074`) are merged into `GNT_EW` inside `analysis_units_17` solely because UDISE+ urban wards lack an East/West crosswalk, with zero missing area (`85.3161 + 104.5213 = 189.8374 km²`).
- **Village Identifier Gap:** Track-1 holds `229` Census-2011 polygons (`FeatureServer/8`), not verified 2022–2026 CSS&LR/LGD revenue villages (`ADMIN-VILLAGE-MANDAL-XWALK` remains `PROVISIONAL_WITH_CAVEATS`; `LGD-2026` & `Gazette 485` remain `NOT_ACQUIRED` pending `HUM-DEC-01` & `LTR_03`/`LTR_01`).

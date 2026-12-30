# Stage 12A-Revision: Copernicus GLO-30 Raster Validation

**Audit Timestamp:** 2026-12-10 14:13:26  
**Raster Input Directory:** `C:\Guntur_School_Research\08_Stage12_Revised_Preparation\v1\01_Raw_Downloads\dem\`  
**Mode:** Strictly read-only (no modification, reprojection, clipping, or resampling of original tiles)

---

## 1. Official Copernicus GLO-30 Specification vs. Embedded Tile Metadata

| Attribute | Official Copernicus DEM GLO-30 (COG) Spec | `N15_00_E080_00` Embedded GDAL Metadata | `N16_00_E080_00` Embedded GDAL Metadata |
|---|---|---|---|
| **Product / Release** | `COP-DEM_GLO-30` (AWS Open Data / ESA COG `COG_10`, 1 arc-sec) | `LAYOUT=COG`, `COMPRESSION=DEFLATE`, `PREDICTOR=3`, `GTiff` | `LAYOUT=COG`, `COMPRESSION=DEFLATE`, `PREDICTOR=3`, `GTiff` |
| **Surface Definition** | **Digital Surface Model (DSM)** (WorldDEM / TanDEM-X radar surface incl. buildings & tree canopy) | Product filename `Copernicus_DSM_COG_10_*_DEM.tif` | Product filename `Copernicus_DSM_COG_10_*_DEM.tif` |
| **Horizontal CRS** | WGS 84 Geographic (`EPSG:4326`), 1 arc-sec (`1/3600°`) | `EPSG:4326` (`dataAxisToSRSAxisMapping: [2, 1]`), pixel `0.000277777778°` | `EPSG:4326` (`dataAxisToSRSAxisMapping: [2, 1]`), pixel `0.000277777778°` |
| **Vertical Datum & Units** | **EGM2008 geoid (`EPSG:3855`)**, orthometric height in **metres** | No embedded vertical CRS; band `unit_type` is empty (`""`) | No embedded vertical CRS; band `unit_type` is empty (`""`) |
| **Pixel Interpretation** | **Pixel-is-Point (`AREA_OR_POINT=Point`)**: coordinates reference pixel center (grid node) | `AREA_OR_POINT=Point`; origin `(79.99986111111112, 16.000138888888888)` | `AREA_OR_POINT=Point`; origin `(79.99986111111112, 17.000138888888888)` |
| **NoData & Masks** | DGED uses `-32767.0`; AWS COG omits ocean tiles, lacks internal GeoTIFF NoData tag, and sets open ocean to `0.0`; aux masks (`WBM`, `HEM`, `EDM`, `FLM`) distributed separately | `NoData` unset (`None`); 0 `NaN`/Inf; no local aux masks | `NoData` unset (`None`); 0 `NaN`/Inf; no local aux masks |
| **Dimensions / Type** | `3600 × 3600` (`Float32`, 1024×1024 blocks, overviews) | `3600 × 3600`, `Float32`, blocks `1024×1024`, overviews `[1800, 900, 450]` | `3600 × 3600`, `Float32`, blocks `1024×1024`, overviews `[1800, 900, 450]` |

**Key Pixel Interpretation Implication:** Because `AREA_OR_POINT=Point`, the upper-left corner of pixel `(0,0)` is shifted half a pixel (`0.0001388889°`) west/north of `80°E, 16°N` / `17°N` (i.e., `79.9998611°E`). Aligning directly to `PixelIsArea` grids without honoring `AREA_OR_POINT=Point` introduces a ~15 m (0.5-pixel) spatial offset.

---

## 2. Coverage & Pixel Accounting (Full Tile vs. Inside Guntur Study Boundary)

Study boundary: `ref_district_boundary_18` (`EPSG:32644`, area **2,416.0565 km²**, 18 mandals), reprojected in-memory to `EPSG:4326` and rasterized onto an in-memory (`MEM`) mask matching each original tile's exact native grid (pixel centers inside boundary; `ALL_TOUCHED=TRUE` also cross-checked).

| Metric | `N15_00_E080_00` | `N16_00_E080_00` | Combined Guntur Study Area |
|---|---|---|---|
| **Geometric Tile Coverage of Guntur** | Covers southern tip (`15.980861°N–16.000139°N`) | Covers main body (`16.000139°N–16.591008°N`) | **100.0000%** (`0.0000 km²` uncovered; `0` mandals with gaps) |
| **Tile-Wide Total Pixels** | 12,960,000 | 12,960,000 | — |
| **Tile-Wide Zero Pixels (`== 0.0`)** | 8,792,980 (**67.8471%**) | 18,513 (**0.1428%**) | — |
| **Tile-Wide Negative Pixels (`< 0.0`)** | 74 (**0.000571%**) | 23 (**0.000177%**) | — |
| **Guntur Pixel-Center Count** | 6,910 | 2,642,325 | **2,649,235** (`ALL_TOUCHED`: 2,656,983) |
| **Valid Finite Pixel Coverage Inside Guntur** | 6,910 (**100.0000%**) | 2,642,325 (**100.0000%**) | **2,649,235 (100.0000%)** |
| **Zero-Value Pixels Inside Guntur** | **0 (0.0000%)** | **0 (0.0000%)** | **0 (0.0000%)** (`ALL_TOUCHED`: 0) |
| **Negative-Value Pixels Inside Guntur** | **0 (0.0000%)** | **0 (0.0000%)** | **0 (0.0000%)** (`ALL_TOUCHED`: 0) |
| **NoData / NaN / Inf Pixels Inside Guntur** | **0 (0.0000%)** | **0 (0.0000%)** | **0 (0.0000%)** |
| **Elevation Range Inside Guntur (m)** | `+1.0000` to `+14.1609` (mean `5.2126`) | `+1.0000` to `+256.3961` (mean `23.4933`) | **`+1.0000 m` to `+256.3961 m`** |

---

## 3. Spatial Investigation of Zero and Negative Pixels (Not Invalid Data)

1. **Why `8,792,980` Zero Pixels Occur in `N15_00_E080_00` (`67.8471%`):**
   - Spatial bounding box of zeros: `80.0361°E–80.9997°E, 15.0003°N–16.0000°N`.
   - These pixels represent **hydro-flattened ocean water in the Bay of Bengal** (and minor coastal deltaic channels south/east of Guntur). Under the AWS Copernicus COG specification, sea-level ocean surfaces flattened against the EGM2008 geoid are encoded as `0.0 m`.
   - **Inside Guntur district (`ref_district_boundary_18`): `0` zero pixels (`0.0000%`)**, because Guntur is bounded inland from the Bay of Bengal.
2. **Why `18,513` Zero Pixels Occur in `N16_00_E080_00` (`0.1428%`):**
   - Spatial bounding box of zeros: `80.8575°E–80.9997°E, 16.0003°N–16.1303°N` — located exclusively in the **far southeastern corner of the tile** (Bay of Bengal / Krishna estuary mouth east of Guntur's easternmost boundary at `80.8039°E`).
   - **Inside Guntur district: `0` zero pixels (`0.0000%`).**
3. **Where All `97` Negative Pixels Occur (`74` in `N15`, `23` in `N16`):**
   - **100% (`97/97`) lie outside Guntur district** (`in_guntur = false`), concentrated in two small coastal/intertidal patches in adjacent Bapatla/coastal delta wetlands:
     - Patch 1 (straddling the `16°N` tile seam): `80.7597°E–80.7647°E, 15.9986°N–16.0008°N` (values `-1.5000 m`, `-0.2062 m`, `-0.0270 m`).
     - Patch 2 (coastal creek/intertidal flat): `80.7736°E–80.8000°E, 15.9150°N–15.9217°N` (values `-0.5000 m`, `-0.0527 m`).
   - **Interpretation:** Under Copernicus GLO-30 (EGM2008 vertical datum), coastal intertidal flats, mudflats, and minor shoreline hydro-editing transitions can validly sit slightly below the EGM2008 geoid (`-0.027 m` to `-1.5 m`). They are **physically/geodetically plausible surface heights**, not NoData sentinel codes.

---

## 4. NoData & Auxiliary Mask Conclusion
- **NoData is genuinely absent** in the GeoTIFF band headers (`GetNoDataValue() == None`), and there are `0` `NaN`/`Inf` pixels in either tile.
- **No quality or water masks (`WBM`, `HEM`, `EDM`, `FLM`) are present** locally in `01_Raw_Downloads\dem\`.
- **Impact on Guntur Study Area:** Because **100% of the `2,649,235` Guntur pixels** have finite positive heights (`+1.00 m` to `+256.40 m`) with zero `0.0` or negative pixels inside the district boundary, the absence of `NoData` and `WBM` masks causes **zero contamination inside Guntur**, provided downstream Stage 12B+ processing clips strictly to the Guntur boundary before computing terrain statistics or slope.

---

## 5. Known Limitations Summary (for Stage 12B+ Design)
1. **DSM Canopy/Building Bias:** Urban structures and tree canopy elevate surface heights above bare ground.
2. **Geographic Units (`EPSG:4326`) & `Point` Registration:** Must reproject to `EPSG:32644` (or apply latitude-aware Z-factor) and account for `AREA_OR_POINT=Point` before slope calculation or 100 m grid alignment.
3. **30 m Horizontal Resolution:** Does not resolve sub-30 m micro-topography (narrow drains, bunds, canal banks).
4. **No Local `HEM`/`WBM`:** Per-pixel TanDEM-X height error (`HEM`) and inland river/lake masks (`WBM`) are not in the local acquisition folder (use Stage 9B `con_hydro_*` layers for inland water masking if needed).

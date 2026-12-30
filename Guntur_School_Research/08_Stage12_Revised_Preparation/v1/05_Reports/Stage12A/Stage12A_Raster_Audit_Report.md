# Stage 12A Raster Audit Report (Read-Only Acquisition Validation)

**Audit Timestamp:** 2026-12-10 14:01:43  
**Input Directory:** `C:\Guntur_School_Research\08_Stage12_Revised_Preparation\v1\01_Raw_Downloads\dem\`  
**Original Files Modified:** None (read-only GDAL inspection; SHA-256 verified unchanged)

---

## 1. Product Identification
- **Product & Version:** **Copernicus DEM GLO-30** (`COP-DEM_GLO-30-DGED` / Cloud-Optimized GeoTIFF `COG_10`, 1 arc-second ≈ 30 m nominal spacing).
- **Surface Type:** **Digital Surface Model (DSM)** — confirmed by the official Copernicus `Copernicus_DSM_COG_10_*_DEM.tif` product naming convention (`DSM`). It represents the earth surface *including* buildings, infrastructure, and vegetation canopy, **not** a bare-earth Digital Terrain Model (DTM).
- **Vertical Datum & Units:** GDAL `GetUnitType()` is empty (`""`) and the GeoTIFF CRS is 2D `EPSG:4326` (no embedded vertical CRS tag). Per the Copernicus DEM GLO-30 specification, pixel values represent **orthometric heights in metres** referenced to the **EGM2008 geoid**.

---

## 2. GDAL Metadata & Pixel Statistics

| Property | Tile 1 (`N15_00_E080_00`) | Tile 2 (`N16_00_E080_00`) |
|---|---|---|
| **Filename** | `Copernicus_DSM_COG_10_N15_00_E080_00_DEM.tif` | `Copernicus_DSM_COG_10_N16_00_E080_00_DEM.tif` |
| **File Size (Bytes)** | 16,815,045 | 47,527,962 |
| **SHA-256** | `c9d85019702570d129c81b34c8b194ec896e78084526c82b825b0daf5f05b5d9` | `4cbdb47bebed8262a9ea2e42ab62240a750f5cb23b8685570353c5adc2bed302` |
| **Driver / Format** | `GTiff` (`LAYOUT=COG`, `DEFLATE`, `PREDICTOR=3`) | `GTiff` (`LAYOUT=COG`, `DEFLATE`, `PREDICTOR=3`) |
| **Dimensions (W × H)** | 3600 × 3600 pixels (1 band) | 3600 × 3600 pixels (1 band) |
| **Block Size / Overviews** | 1024 × 1024; 3 overviews (1800, 900, 450) | 1024 × 1024; 3 overviews (1800, 900, 450) |
| **Coordinate Reference** | `EPSG:4326` (WGS 84, Axis mapping `2, 1` Lon/Lat) | `EPSG:4326` (WGS 84, Axis mapping `2, 1` Lon/Lat) |
| **Pixel Resolution** | `0.000277777778° × -0.000277777778°` (1 arc-sec) | `0.000277777778° × -0.000277777778°` (1 arc-sec) |
| **AREA_OR_POINT** | `Point` (grid-node registered) | `Point` (grid-node registered) |
| **Bounds (LonMin, LatMin, LonMax, LatMax)** | `79.9998611°E, 15.0001389°N` to `80.9998611°E, 16.0001389°N` | `79.9998611°E, 16.0001389°N` to `80.9998611°E, 17.0001389°N` |
| **Data Type** | `Float32` | `Float32` |
| **NoData Value** | `None` (not set in header) | `None` (not set in header) |
| **Vertical Units Tag** | `""` (empty in GDAL metadata; metres by spec) | `""` (empty in GDAL metadata; metres by spec) |
| **Min / Max Value** | -1.500 / 274.783 | -1.500 / 564.940 |
| **Mean / Std Dev** | 3.787 / 10.740 | 49.439 / 47.799 |
| **NaN / Inf Pixels** | 0 / 0 | 0 / 0 |
| **Zero / Negative Pixels** | 8,792,980 / 74 | 18,513 / 23 |

---

## 3. Tile Geometry, Overlap, Gaps & Study Boundary Coverage
- **Tile-to-Tile Relationship:** Both tiles share identical longitude bounds (`79.9998611°E` to `80.9998611°E`) and abut edge-to-edge along `16.0001389°N` (`tile_intersection_area_deg2 = 0.0`). There is **zero overlap** and **zero spatial gap** between the two tiles.
- **Guntur Study Boundary (`ref_district_boundary_18`, `EPSG:32644`):**
  - District extent in `EPSG:4326`: `80.121333°E–80.803925°E`, `15.980861°N–16.591008°N` (area: **2416.0565 km²** across 18 mandals / 17 analysis units).
  - Union coverage: **100.0000% covered** (**0.0000 km² uncovered**; 0 mandals with gaps).
  - Note: Because the southern district boundary reaches `15.980861°N` (south of `16.000139°N`), **both** `N15_00_E080_00` and `N16_00_E080_00` are strictly required for complete boundary coverage.
  - The combined tiles also cover the full Stage 9B 100 m study grid template (`406100–479100 E`, `1766900–1834400 N` in `EPSG:32644`).

---

## 4. Suitability for Slope/Elevation Analysis & Key Limitations
**Suitability:** Suitable for district-scale macro-topographic elevation, relief, and slope screening (consistent with 30 m regional terrain analysis and aggregation onto a 100 m analysis grid).

**Identified Limitations (to address in Stage 12B+):**
1. **DSM vs. DTM Bias:** Copernicus GLO-30 is a radar-derived DSM; tall buildings in urban areas (Guntur, Mangalagiri, Tadepalli, Tenali) and dense tree canopies elevate pixel heights above bare ground, introducing artificial local slope spikes unless filtered or interpreted as surface height.
2. **Geographic CRS (`EPSG:4326`) & `AREA_OR_POINT=Point`:** Slope must **not** be computed directly in decimal degrees without Z-factor scaling or metric reprojection (`EPSG:32644`, WGS 84 / UTM Zone 44N). Point-registered pixel centers (`79.9998611°E` origin) should be handled carefully when aligning to area-registered (`100 m`) grids.
3. **Missing NoData Tag & Water/Negative Values:** `NoData` is unset (`None`). Ocean/coastal/water pixels carry `0.0` (8.79M pixels in `N15`) and minor negative radar/coastal values (`-1.5 m`: 74 pixels in `N15`, 23 pixels in `N16`). Explicit study-boundary clipping and water masking are required before computing statistics.
4. **30 m Resolution Limit:** Cannot resolve narrow canal embankments, road crown heights, or micro-drainage features below ~30 m.

# Stage 12B Targeted Audit — Methods and Quantitative Evidence

**Audit Timestamp:** 2026-12-10 18:33:28  
**Independent Verification Principle:** All checks read persisted Stage 12B rasters and `Guntur_Stage12B_Prepared.gpkg` directly from disk and evaluated them against unmodified Stage 9B, Stage 10, and Stage 12A inputs without importing or calling Stage 12B's `stage12b_technical_preparation.py` helper functions.

---

## 1. Check A & B — GDAL Raster Metadata Inspection
- **Method:** Opened all three `.tif` files read-only (`gdal.GA_ReadOnly`), inspected `GetGeoTransform()`, `GetSpatialRef().ExportToWkt(["FORMAT=WKT2_2019"])`, `IsCompound()`, `IsVertical()`, `GetMetadata("")`, `GetMetadata("IMAGE_STRUCTURE")`, `GetNoDataValue()`, and `GetUnitType()`.
- **Evidence:**
  - All 3 rasters share `dims = [2436, 2252]`, `geotransform = [406070.0, 30.0, 0.0, 1834430.0, 0.0, -30.0]`, `bounds = [406070.0, 1766870.0, 479150.0, 1834430.0]`, `NoData = -9999.0`, `dtype = Float32`.
  - Formal WKT2 CRS on all 3 rasters is `PROJCRS["WGS 84 / UTM zone 44N", ..., ID["EPSG",32644]]` (`crs_is_compound = false`, `crs_has_vertical = false`).
  - `metadata_default` on `Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N.tif` and `Slope_Pct` erroneously contains `VERTICAL_DATUM = "EGM2008 (EPSG:3855)"` alongside `VERTICAL_UNITS = "degree"` / `"percent"`.

## 2. Check C — Independent Geometry QA Against Raw Stage 9B Unions
- **Method:** Read `feat_grid_100m_polygons` (`243,931` rows) and `feat_grid_100m_centroids` from `Guntur_Stage12B_Prepared.gpkg`. Built full un-subdivided, un-chunked `union_all()` geometries for each of the 7 Stage 9B constraint layers, drew a stratified sample (up to 100 boundary-adjacent cells `0 < dist <= 5 m`, 100 intersecting cells, and 150 random cells; 261–350 cells/layer), and independently computed `shapely.intersects` and `shapely.distance`.

| Layer | Persisted `in=True` | `in=True & dp>0` | `in=False & dp=0` | `0.01 m` Clamped | Sample `n` | Indep `in` Mismatch | Max `dist_poly` Diff | Max `dist_cent` Diff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `reserve_forest` | 1,229 | 0 | 0 | 0 | 261 | **0** | 0.0 m | 0.0 m |
| `krishna_flood` | 20,485 | 0 | 0 | 2 | 327 | **0** | 0.01 m | 0.0 m |
| `hydro_canal` | 2,862 | 0 | 0 | 0 | 350 | **0** | 0.0 m | 0.0 m |
| `hydro_stream` | 13,060 | 0 | 0 | 3 | 350 | **0** | 0.0 m | 0.0 m |
| `ulb_govt_footprint_unverified` | 8,858 | 0 | 0 | 1 | 350 | **0** | 0.0 m | 0.0 m |
| `flood_zone_mandal` | 98,114 | 0 | 0 | 0 | 293 | **0** | 0.0 m | 0.0 m |
| `hydro_waterbody` | 16,423 | 0 | 0 | 0 | 350 | **0** | 0.0 m | 0.0 m |

- **Road & School `dist_poly == 0.0` Sub-Centimeter Check:**
  - `dist_poly_road_apsdma_m`: `38,551` zeros (`38,550` true intersects, **`1`** `<0.005 m` rounding false zero)
  - `dist_poly_road_vts_m`: `68,202` zeros (`68,195` true intersects, **`7`** `<0.005 m` rounding false zeros)
  - `dist_poly_road_pmgsy_m`: `34,169` zeros (`34,163` true intersects, **`6`** `<0.005 m` rounding false zeros)
  - `dist_poly_apsdma_unlinked_school_m`: `1,625` zeros (`1,625` true intersects, **`0`** false zeros)

## 3. Check D — District Pixel Inclusion Comparison
- **Method:** Rasterized `ref_district_boundary_18` onto the exact `2436 × 2252` `30 m` grid using `ALL_TOUCHED=FALSE` (strict pixel-center inside district) and compared against Stage 12B's `valid` (`!= -9999.0`, `ALL_TOUCHED=TRUE`) mask.
- **Evidence:**
  - `ALL_TOUCHED=TRUE`: `2,692,335` px (`2423.1015 km²`) | Elev mean `23.4539 m`, std `18.9502 m` | Slope mean `0.7189°` (`1.2759%`)
  - `ALL_TOUCHED=FALSE` (pixel centers inside): `2,684,483` px (`2416.0347 km²`, `0` missing) | Elev mean `23.4404 m`, std `18.9299 m` | Slope mean `0.7181°` (`1.2747%`)
  - Exterior boundary-touched pixels included in Stage 12B raster: **`7,852` px (`7.0668 km²`)**.

## 4. Check E & F — ESA WorldCover & Grid Verification
- **ESA WorldCover (`ESA_WorldCover_2021_10m_Guntur_UTM44N.tif`):** `EPSG:32644`, `GT=(405000.0, 10.0, 0.0, 1836000.0, 0.0, -10.0)`, `NoData=0.0`. Grid bbox pixel distribution (`49,275,000` 10 m pixels): `10` (`5,253,534`), `20` (`1,287,637`), `30` (`368,943`), `40` (`38,163,790`), `50` (`2,984,690`), `60` (`492,595`), `80` (`703,601`), `90` (`20,210`); `0` cells with `sum(wc21_*_pct) != 100`.
- **Grid Geometry & Mandal Assignment:** `243,931` unique `cell_id`s, `all_valid=True`, all boxes `100.0 × 100.0 m`. District sum of `dist_overlap_area_m2` = `2,416.0565 km²` (`0.00 m²` diff vs `ref_district_boundary_18`), whereas per-mandal grouping of `dist_overlap_area_m2` differs from `ref_lgd_mandals_18` by up to `173,112.87 m²` (`17.31 ha`) across shared internal mandal borders.

## 5. Check H — SHA-256 Manifest Verification
- `Stage12A_SHA256_Manifest.csv`: **35 / 35** matched (`0` missing, `0` mismatched).
- `Stage12A_Revision_SHA256_Manifest.csv`: **43 / 43** matched (`0` missing, `0` mismatched).
- `Stage12B_SHA256_Manifest.csv`: **19 / 19** matched (`0` missing, `0` mismatched; manifest itself excluded from self-hash).
- `Stage9B` (**86 / 86**), `Stage10` (**98 / 98**), `Stage11` (**105 / 105**), and `Stage11A` (**113 / 113**) manifests: **100% matched, 0 missing, 0 mismatched**.

# Stage 9B — Raster Resolution, Coverage & Grid-Template Report

## Strict Anti-Resampling & Provenance Rules
- **Original Resolutions Preserved:** `ESA WorldCover 2021` (`10 m`), `WorldPop 2020` (`1 km`), and `WorldPop 2025 R2025A` (`1 km`) are kept strictly distinct.
- **No Fake Downscaling:** `1 km` WorldPop population grids were **NOT** resampled to `100 m` and are never represented as `100 m` population data.
- **GHSL E2025 (`100 m`) Status:** Explicitly **NOT locally available** in Stage 9B (deferred in Stage 9A after JRC server throttled to ~14 KB/s and reset `curl 56`). It is NOT included as a local raster layer.

## Raster Inventory & Metrics

| Dataset | Role | Native CRS & Res | Metric Derived File (`EPSG:32644`) | Derived Dimensions | Pixel Size | Notes & Limitations |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- |
| `ESA_WorldCover_10m_2021_v200_N15E078_Map.tif` | Raw 10m Land Cover (2021) | `EPSG:4326`, ~10 m (`36,000×36,000`) | `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` (Stage 9A) | `7,600 × 7,100` | `10 m × 10 m` | Physical land cover ONLY (not legal land tenure or vacancy) |
| `ind_ppp_2020_1km_Aggregated.tif` | Raw 1km Modelled Pop (2020) | `EPSG:4326`, ~1 km (`3,508×3,451`) | `WorldPop_2020_1km_Guntur_UTM44N.tif` (Stage 9A) | `76 × 71` | `1,000 m × 1,000 m` | Modelled dasymetric estimate; 1 km spatial resolution preserved |
| `ind_pop_2025_CN_1km_R2025A_UA_v1.tif` | Raw 1km Constrained Pop (2025) | `EPSG:4326`, ~1 km (`3,504×3,451`) | `WorldPop_2025_R2025A_1km_Guntur_UTM44N.tif` (Stage 9A) | `76 × 71` | `1,000 m × 1,000 m` | Modelled R2025A estimate; 1 km spatial resolution preserved |
| `Guntur_100m_StudyArea_Grid_Template.tif` | Blank Analysis Grid Mask (Stage 9B) | Created in `EPSG:32644` | `02_Rasters_Audit/Guntur_100m_StudyArea_Grid_Template.tif` | `730 × 675` | `100 m × 100 m` | Empty geometry mask (`1` = inside 18 mandals [`241,585` cells = `2,415.85` km²], `0` = outside). Contains NO suitability values and NO resampled 1 km data. |

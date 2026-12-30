# Stage 9A — Geospatial Dataset Quality & Coverage Validation Report

**Study Area Reference:** Stage 7 `Guntur_School_Analysis.gpkg` (`EPSG:32644`, `18` LGD mandals, `17` analytical units incl. combined `GNT_EW`, `1` dissolved district boundary).  
**Validated Metric Output:** `02_Validated_Data/Guntur_Spatial_Evidence_Validated.gpkg` (`EPSG:32644`) and `02_Validated_Data/rasters/`.  
**Raw Source Rule:** All files in `01_Raw_Downloads/` remain untouched in their original downloaded format.

---

## 1. Acquired vs Restricted / Deferred Datasets Summary

- **Acquired & Validated Vector Layers:** `17` target layers (+ `1` diagnostic bbox school layer `A_apsdma_schools_bbox_all`, `3,706` pts) spanning Categories A–F (`EPSG:32644` validated copies written to `Guntur_Spatial_Evidence_Validated.gpkg`).
- **Acquired & Validated Rasters:** `3` open GeoTIFFs (`ESA WorldCover 10m 2021` tile `N15E078`, `WorldPop 2020 1km`, `WorldPop 2025 R2025A 1km`) clipped cleanly to Guntur metric bounds `[405000, 1765000, 481000, 1836000]` in `EPSG:32644`.
- **Token-Gated (Not Accessed / Not Bypassed):** `APSDMA Flood`, `APSDMA APSDMA2025`, and `APSAC PROTECTED` all returned `HTTP 499 Token Required`.
- **Documented / Deferred Bulk Rasters:** `GHSL E2025 100m` (`R7_C26` `75.96 MB`, `R8_C26` `50.05 MB`) confirmed `HTTP 200 OK` (`Last-Modified 2024-09-24`) but remote JRC server throttled to ~14 KB/s and reset (`curl 56`); `WorldPop 2020 100m` (`1.84 GB`) lacked HTTP Range support for server-side windowing.

---

## 2. Geometry, Attribute, Null & Duplicate Validation Highlights

| Dataset ID | Raw Count | Guntur Count | Raw Invalid Geoms | Dup Geoms | Key Attribute / Quality Findings |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `A_apsdma_schools_lgd506` | 1,790 | 1,790 | 0 | 0 | 0 null/zero coords; `938/1,790` `school_cod` have IEEE float rounding (`.999`/`.000`); `0` points outside 18 mandals. |
| `B_apsdma_road_network_lgd506` | 3,671 | 3,671 | 0 | 0 | Total `3,290.71 km`; `ruleid` & `override` 100% null (3,671); `0` near-dup bounds/length; `0` linear overlap pairs. |
| `B_apsac_vts_ap_road_bbox` | 27,032 | 17,561 | 0 | 0 | Total `7,509.89 km` inside Guntur; `0` near-dup bounds/len; `4` self-overlap pairs. |
| `B_apsac_pmgsy_road_drrp_bbox` | 1,921 | 1,000 | 0 | 0 | Total `3,213.99 km` rural DRRP segments; `0` overlap pairs. |
| `C_apsdma_pop_mandal_lgd506` | 18 | 18 | 0 | 0 | Census 2011 pop sum = `2,200,291`; retains legacy `Pedakakani=Tenali` / `Kakumanu=Guntur` rev-div swap fixed in Stage 7. |
| `C_apsdma_pop_village_lgd506` | 229 | 229 | **1** | 0 | `1` Ring Self-intersection `[80.54587, 16.27585]`; Census 2011 pop sum = `2,280,250`; `11` rows have `tot_p=0` (border/uninhabited). |
| `D_apsac_hydro_river_bbox` | 1 | 1 | 0 | 0 | Krishna River multipolygon touches 5 northern mandals (Thullur, Tadepalle, Mangalagiri, Duggirala, Kollipara). |
| `D_apsac_hydro_canals_bbox` | 17 | 8 | 0 | 0 | Covers 16/18 mandals (absent in Guntur West & Thullur). |
| `D_apsac_hydro_stream_bbox` | 1,893 | 728 | 0 | **1** | 1 exact duplicate geometry; covers 15/18 mandals (absent in Kollipara, Duggirala, Ponnur). |
| `D_apsac_hydro_tanks_data_bbox` | 67 | 30 | 0 | 0 | Detailed engineering attributes (84 fields incl. `ftl_m`, `mwl_m`), covers 9/18 mandals. |
| `D_apsac_hydro_tanks_nodata_bbox` | 1,328 | 712 | 0 | 0 | Covers 18/18 mandals. |
| `D_apsdma_reserve_forest_lgd506` | 6 | 6 | 0 | 0 | Legitimate presence in 4 northern mandals (Mangalagiri 4, Tadepalle 3, Tadikonda 2, Thullur 1). |
| `D_apsdma_krishna_flood_lgd506` | 109 | 109 | 0 | 0 | `7` rows null `dmv_code`/`dhabcode`; touches 6 river-corridor mandals (Thullur, Tadepalle, Kollipara, Duggirala, Mangalagiri, Tenali). |
| `D_apsdma_flood_zones_lgd506` | 7 | 7 | 0 | 0 | Coarse mandal hazard polygons intersecting 12/18 mandals (note: 6 southern/western mandals absent). |
| `E_apsac_sis_dp_lulc_10k_bbox` | 7,839 | 4,154 | **28** | 0 | `28` Ring Self-intersections in raw shapefile; covers 18/18 mandals; ~2012-16 NRSC vintage. |
| `E_apsdma_lulc_2015_16_lgd506` | 1,977 | 1,977 | **2** | 0 | `2` Ring Self-intersections; covers 18/18 mandals; 2015-16 vintage (9-10 yr lag vs 2024-25). |
| `F_apsac_guntur_ulb_govt_lands` | 1,858 | 1,858 | 0 | 0 | Total area `3,736.05 ha`; Telugu-classified (`m_name`: Guntur=1,521, Pedakakani=337); **NO legal vacancy/availability attribute**. |

---

## 3. Geographic Coverage Across 18 Mandals, Rural/Urban, Guntur East/West & ULB

1. **All 18 Mandals Complete (18/18):** `A_apsdma_schools_lgd506`, `B_apsdma_road_network_lgd506`, `B_apsac_vts_ap_road_bbox`, `B_apsac_pmgsy_road_drrp_bbox`, `C_apsdma_pop_mandal_lgd506`, `C_apsdma_pop_village_lgd506`, `D_apsac_hydro_tanks_nodata_bbox`, `E_apsac_sis_dp_lulc_10k_bbox`, `E_apsdma_lulc_2015_16_lgd506`, `ESA WorldCover 2021`, `WorldPop 2020`, and `WorldPop 2025 R2025A`.
2. **Rural-Only Mandals (`11` units with `urban_schools=0` in Stage 7):** Covered by official road networks, PMGSY DRRP (`1,000` lines), Census village polygons, LULC 10K/50K, WorldCover 10m, and WorldPop 1km — **but 0% covered by `Guntur_ULB_Govt_Lands` (except boundary touches in Pedakakani/Vatticherukuru/Chebrolu/Medikonduru/Prathipadu/Tadikonda)**.
3. **Urban & Mixed Units (`GNT_EW`, `Tenali`, `Mangalagiri`, `Ponnur`, `Tadepalle`, `Pedakakani`):** Census village layer flags `17` Urban units (pop `1,142,058.0`) vs `208` Rural units (pop `1,138,192.0`).
4. **Guntur East vs Guntur West Split Check:** APSDMA `schools` uses non-LGD labels `Guntur Urban` (`313`) and `Guntur Rural` (`205`). Spatial intersection against Stage 7 LGD polygons shows **`33` `Guntur Urban` points fall inside `Guntur West`** and **`6` `Guntur Rural` points fall inside `Guntur East`**. This independently validates Stage 7's `GNT_EW` combined analytical unit.
5. **Guntur & Pedakakani ULB Govt Lands (`1,858` polygons, `3,736.05 ha`):** Attributes report `Guntur` (`1,521`) and `Pedakakani` (`337`) only; spatially they lie predominantly in `Guntur West` (`865`), `Guntur East` (`682`), and `Pedakakani` (`376`) with minor shared-border touches. Dominant Telugu classes are `డొంక` (`789`), `శికం` (`490`), `వంక` (`154`), `రైల్వేస్` (`135`), `ప్రభుత్వ భూమి` (`105`), `ఖారీజు ఖాతా` (`62`), and `శ్మశానం` (`33`). **None of these polygons can be labelled vacant, unencumbered, or legally available.**

---

## 4. Raster Validation Summary (`EPSG:32644` Clipped Metrics)

- **ESA WorldCover 2021 (10m):** Raw tile `N15E078` (`36,000 × 36,000`, `EPSG:4326`); Guntur metric subset `7,600 × 7,100 px` at `10 m` (`EPSG:32644`). Strictly physical land cover — never land tenure.
- **WorldPop 2020 (1km) & WorldPop 2025 R2025A (1km):** Metric subsets `76 × 71 px` at `1,000 m` (`EPSG:32644`); strictly modelled estimates, kept separate from Census 2011 (`2,200,291` mandal total).

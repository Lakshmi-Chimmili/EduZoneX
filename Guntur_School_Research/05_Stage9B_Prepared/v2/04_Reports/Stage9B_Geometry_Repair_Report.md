# Stage 9B — Vector Geometry Repair Report

All repairs were executed strictly on **derived copies** (`EPSG:32644`) inside `Guntur_Stage9B_Prepared.gpkg`. Original Stage 9A raw downloads and Stage 7 GeoPackage files remain untouched.

## Summary of Repaired Layers

| Derived Layer | Source File | Raw Count | Derived Count | Removed / Split | Invalid Before (Guntur Subset / Raw Total) | Invalid After | Geom Type Before -> After | Metric Area / Length Change |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| `pop_census2011_village_repaired` | `C_apsdma_pop_village_lgd506.esrijson` | 229 | 229 | 0 | 1 / 1 | 0 | Polygon -> Polygon | 241,605.6476 ha -> 241,605.6476 ha (abs diff: 0.0000 m²) |
| `lulc_apsac_sisdp_10k_repaired` | `E_apsac_sis_dp_lulc_10k_bbox.esrijson` | 7,839 | 4,154 | 0 | 15 / 28 | 0 | MultiPolygon, Polygon -> MultiPolygon, Polygon | 418,454.5057 ha -> 418,454.5057 ha (abs diff: 0.0000 m²) |
| `lulc_apsdma_50k_2015_16_repaired` | `E_apsdma_lulc_2015_16_lgd506.esrijson` | 1,977 | 1,977 | 0 | 2 / 2 | 0 | Polygon -> Polygon | 250,373.5926 ha -> 250,373.5926 ha (abs diff: 0.0000 m²) |
| `con_hydro_streams_dedup` | `D_apsac_hydro_stream_bbox.esrijson` | 1,893 | 728 | 0 | 0 / 0 | 0 | LineString, MultiLineString -> LineString, MultiLineString | 1,153.3773 km -> 1,153.3773 km (dups removed in Guntur: 0; outside-Guntur bbox dup: [88444]) |

## Per-Layer Technical Details

1. **`pop_census2011_village_repaired`**: Repaired `1` Ring Self-intersection via `shapely.make_valid` + polygon part extraction. Feature count unchanged (`229`), `0` invalid geometries remaining, area change `0.0000 m²`.
2. **`lulc_apsac_sisdp_10k_repaired`**: Intersected `7,839` raw bbox features (`28` invalid total) with Stage 7's 18-mandal dissolved boundary (`4,154` features), repairing all `15` Guntur-intersecting Ring Self-intersections via `shapely.make_valid` (the other `13` raw invalid polygons fell outside Guntur in neighboring districts). All `4,154` Guntur features remain valid (`0` invalid).
3. **`lulc_apsdma_50k_2015_16_repaired`**: Repaired `2` Ring Self-intersections on the `1,977` Guntur features via `shapely.make_valid`. `0` invalid geometries remain.
4. **`con_hydro_streams_dedup`**: Checked exact WKB duplicate geometries both across the `1,893` raw bbox segments (`objectid=88444` outside Guntur) and the `728` Guntur-intersecting segments (`0` duplicates inside Guntur). All `728` Guntur stream geometries are retained with `0` duplicates and `0` invalid geometries.

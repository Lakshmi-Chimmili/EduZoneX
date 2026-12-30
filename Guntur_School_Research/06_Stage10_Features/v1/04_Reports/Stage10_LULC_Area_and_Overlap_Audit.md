# Stage 10 — LULC Area, Overlap & Boundary Clipping Audit

**District Dissolved Reference Area (`EPSG:32644`):** **`241,605.6474 ha`** (`2,416.0565 km²`).  
**Key Resolution:** The `418,454.5057 ha` sum reported in Stage 9B for `lulc_apsac_sisdp_10k_repaired` was **NOT** district land area or polygon self-overlap — it was **outside-boundary spillover (`+176,848.8584 ha`)** from `184` regional polygons extending into neighboring Palnadu, Bapatla, and Krishna districts because Stage 9B filtered using spatial `intersects` rather than boundary clipping.

---

## 1. Feature-Area Sum vs Dissolved Union vs Clipped Coverage

| Metric | `lulc_apsac_sisdp_10k_repaired` (1:10K) | `lulc_apsdma_50k_2015_16_repaired` (1:50K) |
| :--- | ---: | ---: |
| **Intersecting Feature Count** | `4,154` | `1,977` |
| **Features Extending Outside Guntur** | `184` | `73` |
| **Unclipped Feature-Area Sum** | `418,454.5057 ha` | `250,373.5926 ha` |
| **Outside-Boundary Spillover** | `176,848.8584 ha` | `45,712.5950 ha` |
| **Clipped Feature-Area Sum (Guntur)** | **`241,605.6473 ha`** | `204,660.9976 ha` |
| **Clipped Dissolved Union Area (Guntur)** | **`241,605.6436 ha`** | `204,633.5094 ha` |
| **District Boundary Coverage (%)** | **`100.0000%`** | **`84.6973%`** *(missing `36,972.14 ha`!)* |
| **Internal Overlap Excess (Clipped Sum - Union)** | `0.0036 ha` (`0` pairs >1 m²) | **`27.4882 ha`** (`2` pairs >1 m²) |
| **Exact Geom / Thematic Duplicates** | `0` / `0` | `0` / `0` |

---

## 2. Clipped Guntur Area by Class (`ha`) & Comparison with ESA WorldCover 2021 (10m)

- **SIS-DP 10K (Clipped Guntur Total = `241,605.65 ha`):**
  - Agricultural land: `204,918.51 ha`
  - Built up: `19,680.93 ha`
  - Water bodies: `12,355.88 ha`
  - Wastelands: `3,801.67 ha`
  - Forest: `848.65 ha`
- **APSDMA 50K 2015–16 (Clipped Guntur Total = `204,661.00 ha`, incomplete `84.70%`):**
  - Agricultural Land: `175,303.30 ha`, Built Up: `20,604.49 ha`, Waterbodies: `6,432.95 ha`, Wastelands: `1,599.96 ha`, Forest: `664.56 ha`, Wetlands: `55.74 ha`.
- **ESA WorldCover 2021 (`10 m` inside 18 mandals, `wc21_total_ha = 241,605.81 ha`):**
  - Cropland: `187,228.96 ha`, Built-up: `15,712.00 ha`, Tree cover: `25,709.95 ha`, Permanent water: `3,348.88 ha`, Bare/sparse: `2,564.05 ha`, Grassland: `1,472.35 ha`, Shrubland: `5,492.75 ha`, Herbaceous wetland: `76.87 ha`.

**Stage 10 Engineering Rule:** Use **ESA WorldCover 2021 (`10 m`)** as the `VERIFIED` physical land-cover source (`100%` coverage, `2021` vintage), use **clipped SIS-DP 10K** only as `PROVISIONAL` historical (~2012–16) context, and avoid `lulc_apsdma_50k_2015_16` in spatial sums due to its `15.30%` spatial coverage gap (`36,972 ha`) and `27.49 ha` internal overlap.

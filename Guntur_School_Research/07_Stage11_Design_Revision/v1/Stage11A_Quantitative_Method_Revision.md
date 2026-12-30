# Stage 11A — Quantitative Methodology Revision Specification

**Scope:** Empirical audit and methodological corrections for road networks, terrestrial road-density denominators, school-capacity disaggregation (`SCR`/`PTR`), toilet applicability denominators, WorldPop `1 km` sensitivity, and Census/population boundaries across Stages 7, 9B, and 10. **Zero scores or weights calculated.**

---

## 1. Terrestrial-Area Road-Density Denominators (Excluding Water & Reserve Forest)

Stage 10 computed `road_*_dens_km_km2` using full administrative `poly_area_km2` (`km` / total polygon `km²`), which artificially lowers road densities in units with large Krishna River channels or Reserve Forest compartments. Empirical recomputation using net terrestrial land area (`terr_excl_wb_km2` and `terr_excl_wb_rf_km2`, accounting for `1.7280 ha` spatial overlap between `con_reserve_forest` and `water_poly_union`) shows substantial shifts in riparian/forest units:

| Unit ID | Unit Name | Full Area (`km²`) | Waterbody (`km²`) | Reserve Forest (`km²`) | Net Terrestrial (`terr_excl_wb_rf`, `km²`) | APSDMA Dens Full → Net Terr (`km/km²`) | VTS Dens Full → Net Terr (`km/km²`) | PMGSY Dens Full → Net Terr (`km/km²`) |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: | :---: |
| `5054` | **Tadepalle** | 79.4589 | 20.8531 | 3.6006 | **55.0155** *(-30.8%)* | `1.6415 → 2.3709` | `3.3059 → 4.7747` | `1.4028 → 2.0260` |
| `5077` | **Kollipara** | 120.5307 | 24.3682 | 0.0000 | **96.1625** *(-20.2%)* | `1.1137 → 1.3959` | `2.1830 → 2.7362` | `1.9129 → 2.3976` |
| `5053` | **Thullur** | 181.6368 | 34.5540 | 0.0528 | **147.0299** *(-19.1%)* | `1.3776 → 1.7019` | `1.9891 → 2.4573` | `1.1319 → 1.3983` |
| `5076` | **Duggirala** | 132.0357 | 5.7774 | 0.0000 | **126.2583** *(-4.4%)* | `1.2719 → 1.3301` | `2.2519 → 2.3550` | `1.1888 → 1.2432` |
| `5055` | **Mangalagiri** | 133.6582 | 3.5652 | 3.1714 | **126.9286** *(-5.0%)* | `1.5323 → 1.6136` | `4.0867 → 4.3034` | `1.2393 → 1.3050` |
| `5056` | **Tadikonda** | 193.1874 | 2.6508 | 3.4830 | **187.0536** *(-3.2%)* | `1.4527 → 1.5004` | `1.8735 → 1.9349` | `0.8647 → 0.8931` |
| `GNT_EW` | **Guntur E+W** | 189.8374 | 3.5253 | 0.0000 | **186.3121** *(-1.9%)* | `1.6946 → 1.7266` | `5.6535 → 5.7605` | `0.8109 → 0.8262` |

*(Full 17-unit comparison audited cleanly; Tadepalle APSDMA density increases by **`+44.4%`** under terrestrial denominator!)*  
**Revision Rule:** Stage 12 must retain full-area road density *and* add **net non-water (`terr_excl_wb_km2`)** and **net buildable terrestrial (`terr_excl_wb_rf_km2`)** road-density indicators so riparian/forest mandals are not artificially penalized.

---

## 2. APSAC `VTS` Overlapping Road Segment Pairs & Strict Source Separation

Direct geometric inspection of `net_roads_apsac_vts` (`17,561` features, total length `7,509.8883 km`) detected **5 linear self-overlapping feature pairs** (where Stage 9B metadata noted `4` pairs, likely using a slightly larger minimum-overlap filter than `0.1 m`), totaling **`205.603 m`** (`0.0027%` of total VTS length):

| Pair | Feature A (`objectid` / `fea_code` / `status` / Length `m`) | Feature B (`objectid` / `fea_code` / `status` / Length `m`) | Overlap Length (`m`) | Diagnosis |
| :---: | :--- | :--- | ---: | :--- |
| 1 | `177899` (`TPPV` Village Road, `19.892 m`) | `287296` (`TPPD` District Road, `10,335.935 m`) | **`19.892`** | Full containment of short village stub inside District Road |
| 2 | `210944` (`TPPV` Village Road, `463.212 m`) | `275530` (`TPPD` District Road, `6,375.206 m`) | **`1.126`** | Minor junction-overlap sliver (`~1.1 m`) |
| 3 | `216016` (`TPPD` District Road, `8,057.280 m`) | `275981` (`TPPD` District Road, `11,322.490 m`) | **`60.447`** | Shared corridor alignment between two District Roads |
| 4 | `216016` (`TPPD` District Road, `8,057.280 m`) | `305275` (`TPKF` Kutchha Foot Path, `9,551.891 m`) | **`120.401`** | Footpath overlapping District Road centerline |
| 5 | `247032` (`TPPV` Village Road, `494.426 m`) | `258951` (`TPPD` District Road, `18,672.332 m`) | **`3.737`** | Junction-overlap sliver (`~3.7 m`) |

**Source Separation Mandate:** Cross-network Pearson correlations across all `241,585` grid cells are only moderate (`APSDMA` vs `VTS`: `0.5443`; `APSDMA` vs `PMGSY`: `0.4953`; `VTS` vs `PMGSY`: `0.4496`), with inter-source spread $\Delta_{\text{road}} = \max_k d^{(k)} - \min_k d^{(k)}$ having median `143.65 m`, mean `269.85 m`, 90th percentile `707.80 m`, and max `3,062.66 m`. **`APSDMA`, `VTS`, and `PMGSY` MUST NEVER be merged.** All quantitative metrics must report each source separately alongside $\Delta_{\text{road}}(i)$.

---

## 3. Management-Type Disaggregation of School `SCR` & `PTR` (UDISE+ 2024–25)

Stage 10 pooled all management types (`managment` codes in UDISE+ DCF) into single unit-wide `udise_scr_calc` and `udise_ptr_calc` ratios. Empirical disaggregation of all `1,818` verified schools in `Guntur_School_Master_2024_25.csv` demonstrates why pooling obscures public-sector vs. private-sector need:

| UDISE+ `managment` Code & Official DCF Label | Schools (`n`) | Enrolment (`enr_total`) | % of District Enrolment | Teachers (`total_tch`) | Calc Classrooms (`ind_classrooms_condition_sum`) | District Mean `SCR` | District Mean `PTR` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`1` — Department of Education** | 30 | 4,980 | 1.29% | 265 | 188 | **`26.49`** | **`18.79`** |
| **`2` — Tribal Welfare Department** | 4 | 281 | 0.07% | 22 | 22 | `12.77` | `12.77` |
| **`3` — Local Body (MPP / ZPP / Municipal)** | 948 | 79,754 | 20.71% | 4,470 | 4,101 | **`19.45`** | **`17.84`** |
| **`4` — Government-Aided** | 90 | 11,928 | 3.10% | 418 | 538 | **`22.17`** | **`28.54`** |
| **`5` — Private Unaided (Recognized)** | 730 | **283,626** | **73.67%** | 8,543 | 10,867 | **`26.10`** | **`33.20`** |
| **`90` / `92` / `98` — Central / Other Govt & Specialized** | 16 *(3 / 2 / 11)* | 4,435 | 1.15% | 209 | 162 | `27.38` *(33.10 / 34.70 / 17.43)* | `21.22` |
| **ALL SCHOOLS COMBINED** | **1,818** | **385,004** | **100.00%** | **13,927** | **15,878** | **`24.25`** | **`27.64`** |

*(Wait — note exact sums: teachers = `265+22+4470+418+8543+65+96+48 = 13,927`; classrooms = `188+22+4101+538+10867+40+57+65 = 15,878`; `385004/15878 = 24.25`, `385004/13927 = 27.64`.)*

**Sharp Unit-Level Divergences Masked by Pooling:**
- **Private Unaided (`5`) dominates district enrolment (`73.67%`)** with substantially higher `PTR = 33.20` and `SCR = 26.10` (`GNT_EW` Private: `371` schools, `160,869` students, `SCR = 28.38`, `PTR = 35.43`; `Medikonduru` Private: `SCR = 36.15`, `PTR = 40.59`; `Kakumanu` Private: `1` school `SCR = 41.15`).
- **Government/Local Body (`1` + `2` + `3`) capacity pressure is localized:** `Local Body (3)` averages `SCR = 19.45` (`Kollipara 12.93`, `Kakumanu 11.75`, `Pedanandipadu 11.62`), *except* rapid-urbanization corridors such as **`Tadepalle` Local Body (`3`: `SCR = 25.23`)**, **`GNT_EW` Dept of Ed (`1`: `SCR = 34.20`) & Local Body (`3`: `SCR = 24.60`)**, and **`Tadikonda` Dept of Ed (`1`: `SCR = 31.15`)**.
- **Public-school siting mandate:** Stage 12 **must track both Total Unit Need and Government/Local-Body/Aided (`1,2,3,4,90,92`) vs Private (`5`) disaggregated `SCR`/`PTR`** so high private enrolment does not mask or substitute for public-sector school-need pressure.

---

## 4. Toilet Applicability Denominator Preservation & Population Rules

1. **Toilet Denominators (`Guntur_School_Master_2024_25.csv`):**
   - Verified strictly against `school_type`:
     - `school_type == 1` (Boys-only: `12` schools) → `ind_boys_toilet_applicable` non-null = `12`, `ind_girls_toilet_applicable` non-null = `0`.
     - `school_type == 2` (Girls-only: `28` schools) → boys non-null = `0`, girls non-null = `28`.
     - `school_type == 3` (Co-ed: `1,778` schools) → boys non-null = `1,778`, girls non-null = `1,778`.
   - Therefore **`udise_boys_toilet_app_schools = 1,790`** and **`udise_girls_toilet_app_schools = 1,806`** MUST remain the mandatory denominators for toilet adequacy checks (never dividing by `1,818`, which would misclassify single-sex schools as lacking opposite-sex toilets). Functional CWSN toilets (`1,290` boys functional; `1,233` girls functional; `1,063` / `1,107` zeros) must preserve zero-count distinction cleanly.
2. **Population & Census Discipline:**
   - **Census 2011 (`UNRESOLVED`):** `census2011_mandal_pop_unresolved` (`2,200,291` vs `2,280,250`, `Guntur East = 109,216` on `11` HH, `26` flagged village rows) MUST NOT enter any quantitative calculation until reconciled with official Census 2011 DCHB/PCA tables.
   - **WorldPop (`PROVISIONAL` `1 km`):** Kept strictly at `17`-unit and `18`-mandal sensitivity level as a `2020–2025 R2025A` min–max interval (`wp2020_1km_pop_sum` vs `wp2025_1km_pop_sum`). **Never downscale `1 km` WorldPop or infer `100 m` gridded population.**

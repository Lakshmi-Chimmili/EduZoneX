# IND-D04 Hydrological Disagreement Empirical Audit (`LIM-03`)

- **Authoritative Source:** `10_Stage13_Execution/v1/03_Sensitivity/stage13_sens07_ind_d04_hydro_disagreement_11596.csv`
- **Total Disagreement Cells:** `11,596` of `243,931` (`4.75%`)
- **Legal / Regulatory Status:** `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`; `ind_d04_ftl_unverified = True`

## 1. Directional Decomposition

| Disagreement Direction | Cell Count | Share of 11,596 | Diagnostic Physical / GIS Meaning |
|---|---:|---:|---|
| `WC21_WATER_WET_0_APSAC_POS` | `10,094` | `87.05%` | Mapped APSAC waterbody/hydrology vector present (`in_hydro_waterbody == 1`), while ESA WorldCover 2021 clipped water + wetland = `0%` (typically dry seasonal tank beds, minor drains/canals `<10 m`, or shaded/cropped margins). |
| `WC21_WATER_WET_POS_APSAC_0` | `1,502` | `12.95%` | ESA WorldCover 2021 clipped optical water/wetland `> 0%`, while `in_hydro_waterbody == 0` (typically flooded paddy fields, aquaculture ponds, unmapped borrow pits, or ephemeral surface water). |

## 2. Boundary-Class Distribution

- `COMPLETE_INTERIOR`: `10,988` cells (`94.76%`)
- `BOUNDARY_CENTROID_OUT`: `337` cells (`2.91%`)
- `BOUNDARY_CENTROID_IN`: `271` cells (`2.34%`)

## 3. Highest-Disagreement Analysis Units

| Unit ID | Unit Name | Total Disagreement | `WC21=0, APSAC=1` | `WC21>0, APSAC=0` |
|---|---|---:|---:|---:|
| `5053` | Thullur | `1,937` | `1,749` | `188` |
| `5077` | Kollipara | `1,477` | `1,461` | `16` |
| `5054` | Tadepalle | `1,339` | `1,157` | `182` |
| `GNT_EW` | Guntur East + Guntur West (Combined Urban-Agglomeration Unit) | `776` | `679` | `97` |
| `5055` | Mangalagiri | `706` | `582` | `124` |

## 4. Mandatory Non-Claim & Track 2 Closure Requirement

- Under `SYM-R03` (precedence `3`), any `100 m` cell with positive clipped optical water/wetland (`1,113` non-APSAC-waterbody cells remaining after `SYM-R02`) is already routed to `Surface-Water & Wetland Screening Class` rather than the candidate pool.
- Optical WorldCover water/wetland does **not** certify Full Tank Level (`FTL`), Maximum Flood Level (`MFL`), or AP WALTA buffers, and conversely `0%` optical water in a mapped APSAC tank/stream polygon (`10,094` cells) does **not** permit development on dry seasonal tank beds.
- **Closure Gate:** `REQ-S14-02` certified Irrigation & Water Resources Dept FTL/MFL shapefiles plus field WALTA verification under `WP14-06`.

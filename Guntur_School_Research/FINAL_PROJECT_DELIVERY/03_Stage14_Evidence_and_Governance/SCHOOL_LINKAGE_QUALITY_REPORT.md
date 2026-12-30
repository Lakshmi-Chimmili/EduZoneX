# School Institutional Identity Linkage Quality Audit (`LIM-10`)

- **Non-Spatial Demand Registry:** Stage 13 Batch 1 `stage13_udise_5stratum_schools.csv` (`UDISE+` 2024–25, `1,818` verified school records)
- **Spatial GIS Point Layer:** Stage 4/7 `A_apsdma_schools_lgd506` (`APSDMA`, `1,790` school point features; `28` net difference `= +1.56%`)
- **Governance Policy:** **Zero automated string-similarity or spatial-proximity forced joins are permitted.** All Stage 13 and Stage 14 Track 1 analyses keep `SCR`/`PTR` at the `17` analysis-unit level (`UDISE+`) strictly separated from `APSDMA` point locations.

## 1. Empirical Root Causes of the `1,818` vs `1,790` Discrepancy

1. **Combined Urban Unit (`GNT_EW`) Asymmetry:** `GNT_EW` (Guntur East `6833` + Guntur West `5074`) accounts for `+71` schools (`UDISE+ = 589` vs `APSDMA = 518` — split as `286` Guntur East + `232` Guntur West spatially), reflecting dense co-located urban aided/unaided campuses, missing GPS attributes in `APSDMA`, or post-snapshot UDISE+ urban registrations.
2. **Small Rural/Peri-Urban Divergences:** Only `3` of `17` analysis units match identically (`5054` Tadepalle `75=75`, `5056` Tadikonda `62=62`, `5081` Prathipadu `55=55`); 12 rural units show slightly higher `APSDMA` legacy counts (`-1` to `-7`), likely reflecting merged/closed/rationalized legacy school points (`15` *Madarsa Unrecognized*, `2` *NCLP* in `APSDMA`) still present in the older spatial snapshot.
3. **Schema Mismatch (`school_cod` vs `udise_code`):** `APSDMA` contains `school_cod`, legacy mandal/district codes, and free-text `school_nam`, but cannot be validated against UDISE+ institutional records without `DEO Guntur` / `Samagra Shiksha` authoritative ID reconciliation.

## 2. Unit-by-Unit Count Comparison (`17` Units, Unjoined)

| Unit ID | Unit Name | `UDISE+` Count | `APSDMA` Points | `Delta (UDISE - APSDMA)` |
|---|---|---:|---:|---:|
| `5053` | Thullur | `56` | `60` | `-4` |
| `5054` | Tadepalle | `75` | `75` | `+0` |
| `5055` | Mangalagiri | `126` | `129` | `-3` |
| `5056` | Tadikonda | `62` | `62` | `+0` |
| `5072` | Phirangipuram | `66` | `67` | `-1` |
| `5073` | Medikonduru | `66` | `71` | `-5` |
| `5075` | Pedakakani | `69` | `76` | `-7` |
| `5076` | Duggirala | `71` | `69` | `+2` |
| `5077` | Kollipara | `56` | `59` | `-3` |
| `5078` | Tenali | `204` | `210` | `-6` |
| `5079` | Chebrolu | `64` | `68` | `-4` |
| `5080` | Vatticherukuru | `49` | `51` | `-2` |
| `5081` | Prathipadu | `55` | `55` | `+0` |
| `5082` | Pedanandipadu | `43` | `47` | `-4` |
| `5083` | Kakumanu | `46` | `47` | `-1` |
| `5084` | Ponnur | `121` | `126` | `-5` |
| `GNT_EW` | Guntur East + Guntur West (Combined Urban-Agglomeration Unit) | `589` | `518` | `+71` |

## 3. Track 2 Closure Gate

- Execute `REQ-S14-05` (`DEO Guntur`, `Samagra Shiksha AP`) to obtain the official `UDISE`–`APSDMA` school crosswalk and the official `Guntur East` vs `Guntur West` institutional split before `WP14-04` or `WP14-07` parcel-scale demand catchment modeling.

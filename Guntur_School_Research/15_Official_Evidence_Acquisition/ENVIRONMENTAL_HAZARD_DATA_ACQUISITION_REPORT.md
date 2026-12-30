# Environmental, Flood, Hydrology & Terrain Acquisition Report (OEA-HAZ-01, OEA-HAZ-02, OEA-ENV-01, OEA-DEM-01)

- **Scope:** APSDMA Sept-2024 Flood Inundation (`LIM-01`), Certified Irrigation FTL/MFL & WALTA Buffers (`LIM-03` / `IND-D04`), AP Forest Sec. 4/20 & MoEFCC ESZ + Uppalapadu Sanctuary (`LIM-02`), and Bare-Earth DTM / Indian MSL Benchmarks (`LIM-08`).
- **Core Scientific Safeguard:** Absence of APSDMA Flood2024 or ESZ GIS data (`HTTP 499` / `NOT_VERIFIED`) **NEVER** proves absence of flood or ecological risk.

## 1. Evidence Inventory & Exact Statuses

| Evidence ID | Dataset | Acquisition Status | Verification Status | Critical Upstream Diagnostic Resolved by This Acquisition |
|---|---|---|---|---|
| `OEA-HAZ-01` | APSDMA Sept-2024 Flood Inundation Extent & Depth (`LIM-01`) | `BLOCKED_BY_AUTHORIZATION` | `UNAVAILABLE` | Stage 9A recorded `HTTP 499 Token Required`. Current proxy relies only on Stage 9B coarse river/mandal flood layers. Covered by `LTR_07` & `RTI_03`. |
| `OEA-HAZ-02` | Irrigation Certified FTL/MFL & WALTA Schedules (`LIM-03`) | `REQUEST_DRAFT_READY` | `UNAVAILABLE` | Resolves **`11,596`** `IND-D04` disagreement cells (`10,094` APSAC-only optical dry tanks/channels + `1,502` WorldCover-only water cells). Covered by `LTR_08` & `RTI_05`. |
| `OEA-ENV-01` | Forest Sec. 4/20 GIS + MoEFCC ESZ Polygons + Uppalapadu Confirmation (`LIM-02`) | `BLOCKED_BY_AUTHORIZATION` | `REJECTED_OR_RESTRICTED` (`UNRESOLVED` / `Uppalapadu_ESZ_NOT_VERIFIED`) | Pre-2022 `S.O. 2632(E)` and `S.O. 4373(E)` PDFs cover undivided Guntur only; APSAC ESZ layers returned `HTTP 499`; Uppalapadu ESZ applicability = `NOT_VERIFIED`. Covered by `LTR_09`, `LTR_10`, `RTI_04`. |
| `OEA-DEM-01` | Bare-Earth DTM / LiDAR & Indian MSL Vertical Datum (`LIM-08`) | `REQUEST_DRAFT_READY` | `UNAVAILABLE` (`Copernicus_DSM_PROVISIONAL_ONLY`) | Local Copernicus GLO-30 is a surface **DSM** (`17.12%` mean bias, `EPSG:3855` unresolved vs Indian MSL); HEM/WBM/EDM/FLM auxiliary bands cannot substitute for certified DTM. Covered by `LTR_12` (SoI Form A-1 / NRSC Bhuvan). |

## 2. Prepared Requisitions & RTI Instruments (`DEPT-07`..`DEPT-10`, `DEPT-12`)

- [LTR_07_APSDMA_Flood_and_Hazard.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_07_APSDMA_Flood_and_Hazard.md) & [RTI_03_APSDMA_Flood2024_Reports_And_GIS_Availability.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/RTI_REQUEST_DRAFTS/RTI_03_APSDMA_Flood2024_Reports_And_GIS_Availability.md)
- [LTR_08_Irrigation_Water_Resources_FTL_WALTA.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_08_Irrigation_Water_Resources_FTL_WALTA.md) & [RTI_05_Irrigation_Certified_FTL_MFL_Waterbody_List.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/RTI_REQUEST_DRAFTS/RTI_05_Irrigation_Certified_FTL_MFL_Waterbody_List.md)
- [LTR_09_AP_Forest_Department_DFO_Guntur.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_09_AP_Forest_Department_DFO_Guntur.md), [LTR_10_MoEFCC_ESZ_Authority.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_10_MoEFCC_ESZ_Authority.md) & [RTI_04_Forest_MoEFCC_Uppalapadu_ESZ_Status.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/RTI_REQUEST_DRAFTS/RTI_04_Forest_MoEFCC_Uppalapadu_ESZ_Status.md)

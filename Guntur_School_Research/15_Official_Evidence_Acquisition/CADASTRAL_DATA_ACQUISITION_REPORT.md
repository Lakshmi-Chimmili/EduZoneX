# Cadastral Data Acquisition Report (OEA-CAD-01, OEA-CAD-02, OEA-CAD-03)

- **Scope:** Survey Boundaries, Village Cadastral Polygons, Field Measurement Books (FMB), and CORS Resurvey Land Parcel Maps (LPM) across all 18 reconstituted mandals of Guntur District.
- **Current Stage 13 / Track 1 Coverage:** `0%` verified district-wide parcel polygons (`Cadastral Polygons Acquired = 0%`).

## 1. Evidence Inventory & Exact Statuses

| Evidence ID | Dataset | Acquisition Status | Verification Status | Scope & Blocking Limitation |
|---|---|---|---|---|
| `OEA-CAD-01` | Guntur District Village Cadastral Polygons & Survey Boundaries (`bhunaksha.ap.gov.in`) | `REQUEST_DRAFT_READY` | `UNAVAILABLE` | Public Bhunaksha NIC GeoServer renders individual plot/village PDF only; zero bulk district shapefile/GPKG or public REST download. Covered by `LTR_01`, `LTR_03`. |
| `OEA-CAD-02` | FMB Sketches & CORS Resurvey LPMs + Survey-to-LPM Crosswalk (`meebhoomi.ap.gov.in` / CSS&LR) | `REQUEST_DRAFT_READY` | `UNAVAILABLE` | Legacy survey/subdivision vs resurvey LP numbers cannot be safely matched without CSS&LR crosswalk table; FMB road/*Donka* widths missing. Covered by `LTR_01`, `RTI_01`. |
| `OEA-CAD-03` | Stage 9B Partial ULB Govt-Land Extract (`opt_ulb_govt_lands_unverified`, `1,858` polygons / `3,736.05 ha`) | `NOT_AVAILABLE` (as operational cadastral layer) | `UNVERIFIED` (`RETIRED_NON_OPERATIONAL`) | Covers **2 of 18 mandals only** (Guntur `1,521` + Pedakakani `337`); contains `789` *Donka* and `490` *Sikam* plus Railway/Burial/DKT features; **zero** district-wide validity or vacancy proof. |

## 2. Official Acquisition Route & Safeguards

1. **Responsible Authorities:** Commissioner of Survey, Settlements & Land Records (`CSS&LR`), Andhra Pradesh; NIC Bhunaksha Unit; District Survey Office & District Collector, Guntur.
2. **Permissible Procedure (`DEPT-01` & `DEPT-03`):**
   - Submit signed institutional request [LTR_01_AP_Survey_Settlements_Land_Records.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_01_AP_Survey_Settlements_Land_Records.md) endorsed by District Collector requisition [LTR_03_District_Collector_Guntur.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_03_District_Collector_Guntur.md).
   - Request village-level vector polygons (GPKG/Shapefile, `EPSG:32644` or `EPSG:4326` with CRS metadata), CORS resurvey village status roster, certified Survey-No-to-LPM crosswalk CSV, and FMB public *Donka* / road widths.
   - Companion procedural RTI prepared in [RTI_01_CSSLR_Resurvey_LPM_And_Village_Map_Status.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/RTI_REQUEST_DRAFTS/RTI_01_CSSLR_Resurvey_LPM_And_Village_Map_Status.md) (resurvey rollout & certified extract norms without private PII).
3. **Prohibitions Observed:** Zero automated scraping, CAPTCHA bypassing, or bulk server harvesting of `bhunaksha.ap.gov.in` or `meebhoomi.ap.gov.in`. Stage 9B `1,858`-polygon ULB layer remains strictly retired (`RETIRED_NON_OPERATIONAL`).

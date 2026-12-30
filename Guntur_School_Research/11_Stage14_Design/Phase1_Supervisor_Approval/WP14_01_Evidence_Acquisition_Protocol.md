# `WP14-01` — External Evidence Acquisition Protocol

- **Package ID:** `STAGE14-P1-SUP-01`
- **Status:** **PROPOSED PROTOCOL — NOT AUTHORIZED / NOT EXECUTED**
- **Upstream Lock:** Frozen Stage 13 Baseline & `11_Stage14_Design/Initial_Readiness_Review/` (read-only)

---

## 1. Objective & Permitted Scope

`WP14-01` establishes controlled, auditable intake of **external missing or unverified primary evidence** required to close the gaps logged in `Stage14_Evidence_Gap_Register.csv`. Permitted activities (only after explicit `AUTH-S14-P1`):
1. Preparing formal institutional data requisition logs and recording official agency correspondences/approvals without fabricating permissions.
2. Retrieving publicly gazetted official legal documents (`G.O.Ms.No.20`, `G.O.120 dt. 13.07.2025` from `dtcp.ap.gov.in`; public MoEFCC ESZ gazettes; ORGI Census 2011 PCA/DCHB tables; ESA Copernicus `HEM`/`WBM` auxiliary masks).
3. Ingesting formally released datasets from competent government agencies (`MA&UD/DTCP/APCRDA`, `CCLA/CSS&LR/IGRS`, `APSDMA/APSAC`, `Water Resources`, `AP Forest Dept.`, `SoI/NRSC`, `Samagra Shiksha/DEO Guntur`).
4. Preserving raw bit-identical source files in an immutable staging tree and writing cryptographic ingestion receipts.

**Strictly Prohibited in `WP14-01`:** Bypassing HTTP 499 / authentication walls, scraping unauthorized portals, renaming internal attributes, modifying raster pixels, interpolating missing values, cross-matching school codes, or reading raw acquisitions directly into downstream analysis without passing `WP14-02`.

---

## 2. Approved Source Categories & Custody Domains

All acquisitions must map one-to-one to the `8` authoritative custody domains (details in [Stage14_Phase1_Agency_Access_Matrix.csv](file:///C:/Guntur_School_Research/11_Stage14_Design/Phase1_Supervisor_Approval/Stage14_Phase1_Agency_Access_Matrix.csv)):
1. **Legal Gazettes & Zoning Rules (`LEGAL`):** `MA&UD Dept. / DTCP / APCRDA` (`G.O.401`, `180`, `175`, `145`, `7`, `20`, `G.O.120 dt. 13.07.2025`, and official APCRDA/Master Plan GIS zoning layers).
2. **Land Ownership & Revenue (`TENURE`):** `CCLA / Revenue Dept. / IGRS AP` (Webland Adangal/Pahani, 1-B ROR, Sec. 22A Prohibited Register, Encumbrance status, Alienation records).
3. **Cadastral & Administrative Geometry (`CADASTRAL`):** `CSS&LR / Revenue Survey / LGD` (Bhunaksha/FMB village survey-number polygons & `2,416.06 km2` vs `2,443–2,447 km2` boundary audit).
4. **Flood & Hydrology (`HYDRO`):** `APSDMA / APSAC / AP Water Resources Dept.` (Sept-2024 Flood inundation raster/extent, return-period layers, Irrigation-certified FTL maps & canal ROW widths).
5. **Environment & Forestry (`ENV`):** `MoEFCC / AP Forest Dept. / APSAC` (Wildlife/ESZ gazette polygons, Section 4/20 Reserve Forest compartment maps).
6. **Terrain & Auxiliary Masks (`TERRAIN`):** `ESA Copernicus / SoI / NRSC / APCRDA` (COP-DEM `HEM`/`WBM`/`EDM`/`FLM` auxiliary masks district-wide; bare-earth LiDAR DTM where officially released — Stage 12B GLO-30 stays `DSM`).
7. **School Registry Crosswalk (`SCHOOLS`):** `Dept. of School Education / Samagra Shiksha AP / DEO Guntur` (official UDISE+ `1,818` <-> APSDMA `1,790` institutional crosswalk & `GNT_EW` `6833`/`5074` mandal split).
8. **Census & Reorganization Records (`CENSUS`):** `ORGI / DCO AP / AP Gazetteer` (official Census 2011 PCA/DCHB District/Mandal/Town/Village tables + 2022 Palnadu/Bapatla bifurcation orders for forensic audit of the `79,959` gap).

---

## 3. Target Storage, File Naming, Versioning & Provenance Standard

Future execution (when authorized) must stage raw files strictly outside Stage 13 under:
`12_Stage14_Execution/v1/01_Raw_Intake/<DOMAIN>/<AGENCY_OR_PORTAL>/<ACQ_ID>_v<NN>/`

- **Deterministic Naming Convention:** `<ACQ_ID>__<CUSTODIAN>__<DATASET_SLUG>__<REF_DATE_OR_CYCLE>__v<NN>.<ext>` (ASCII lowercase/uppercase safe characters, zero spaces).
- **Mandatory Companion Sidecar (`<ACQ_ID>_receipt.json`)** for every acquired item recording:
  - `acq_id`, `gap_id` (from `Stage14_Evidence_Gap_Register.csv`), `domain`, `custodian_agency`, `access_mechanism` (`OFFICIAL_AGENCY_TRANSFER` / `PUBLIC_OFFICIAL_PORTAL` / `FORMAL_RTI_OR_ARCHIVE_RELEASE`)
  - `official_permission_ref` (sanction memo / letter / public gazette URI — **`NONE_VERIFIED` if absent; never fabricated**)
  - `retrieval_timestamp_utc`, `source_reference_date`, `source_version`, `file_name`, `size_bytes`, `sha256`
  - `geographic_coverage_claimed`, `crs_declared`, `scale_or_resolution_declared`, `operator_or_script_id`
- **Append-Only Acquisition Ledger:** `12_Stage14_Execution/v1/01_Raw_Intake/WP14_01_Ingestion_Ledger.csv` + `WP14_01_Raw_Intake_SHA256_Manifest.csv`. Overwriting or silent replacement of a previously hashed intake file is strictly forbidden; re-deliveries increment `v02`, `v03` while preserving `v01`.

---

## 4. Access Permissions, Stop Conditions & Escalation

- **No Implied Permission:** Having a portal URL (`dtcp.ap.gov.in`) or prior Stage 9A partial layer never implies agency permission for restricted datasets (`CCLA`, `IGRS`, `APSDMA HTTP 499`, `APSAC PROTECTED HTTP 499`, `DEO`). Restricted tracks remain in state `AWAITING_INSTITUTIONAL_PERMISSION` until formal written release or verified public gazette status is recorded.
- **Immediate `WP14-01` Stop Conditions:** Any HTTP 403/404/499 block, unreadable/corrupt archive, missing provenance metadata, mismatch between requested gazette GO number and downloaded PDF title (analogous to the Stage 12A `apgov` `G.O.223`/`G.O.4` mismatch), or any attempt to scrape/bypass authentication triggers immediate halt on that item and escalation in `WP14_01_Escalation_Log.csv`.

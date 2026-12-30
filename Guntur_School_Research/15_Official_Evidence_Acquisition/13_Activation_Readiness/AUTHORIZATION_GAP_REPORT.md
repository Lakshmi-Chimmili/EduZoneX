# Authorization Gap Report — Moving From Track 1 Screening to Parcel-Level Execution

- **Current Governing Authorizations (Unmodified):**
  - `AUTH-S14-P1_Final.json` (`WP14-01`, `WP14-02` public scope ONLY)
  - `AUTH-S14-INC02_Final.json` (bounded public Inc02)
  - `AUTH-S14-ACT-A-01.json` (14 Activity A public archive targets)
  - `AUTH-S14-UI-DEV-01_Final.json` (Read-Only WebGIS & Track 1 research ONLY)
- **Active Prohibited Flags Across All Configs:**
  `restricted_access_authorized = False`, `legal_activation_authorized = False`, `legal_transcription_authorized = False`, `parcel_execution_authorized = False`, `candidate_parcel_generation_authorized = False`, `suitability_scoring_authorized = False`.
- **Prohibited Work Packages:** `WP14-03` through `WP14-09`.

## Exact Additional Authorizations Required

| Approval Gate | Trigger / Prerequisite Before Signing | Flags / WPs Unlocked Upon Approval | Target Guard Package |
|---|---|---|---|
| **GATE-01 (`HUM-DEC-01`)** | User visible browser CAPTCHA retrieval for `LGD-2026`, `G.O.120` AP Gazette, & District Gazettes `485–487` | Completes public administrative & Gazette corroboration inside `WP14-01/02` | `v1.5` |
| **GATE-02 (`HUM-DEC-02/03`)** | Named appointments + COI declarations for `REV-SLOT-A`, `REV-SLOT-B`, & `REV-SLOT-ADJ` | `legal_transcription_authorized = True` (for `G.O.4`, `273`, `175`, `145` visual tables only) | `v1.5 / v1.7` |
| **GATE-03 (`HUM-DEC-04/05`)** | Named PI/Supervisor signatories & dispatch approval for `INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_01..12` + eligible `RTI_01..08` | Authorizes formal submission of external requests (`REQ-S14-01..06`); does NOT alter analysis outputs yet | `v1.5 / v1.7` |
| **GATE-04 (`HUM-DEC-06` + Written Agency Releases)** | Written custodian MOUs / certified official releases from CSS&LR, CCLA, IGRS, APSDMA, Irrigation, Forest, SoI, DEO | `restricted_access_authorized = True` (strictly per received dataset batch inside isolated intake) | `v1.7` |
| **GATE-05 (`AUTH-WP14-03`–`06`)** | Verified legal transcriptions + certified hazard/FTL/ESZ/DTM + human legal review sign-off | `legal_activation_authorized = True` for eligible verified rules only (`SYM-R01` / APBR / Sec. 22A) | `v1.7` |
| **GATE-06 (`AUTH-WP14-07`–`08`)** | Verified FMB cadastral polygons + CCLA/IGRS tenure + `WP14-03`–`06` closure | `parcel_execution_authorized = True` (`FEASIBLE`, `FEASIBLE_WITH_CONDITIONS`, `NOT_FEASIBLE`, `PENDING_VERIFICATION` parcel outputs) | `v1.8` |

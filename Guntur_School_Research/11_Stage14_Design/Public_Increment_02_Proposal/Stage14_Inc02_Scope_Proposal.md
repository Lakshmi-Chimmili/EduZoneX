# Stage 14 Phase 1 — Revised Public Increment 02 Design & Authorization Proposal (`PROP-02`)

- **Proposal ID:** `STAGE14-INC02-PROP-02` (supersedes `STAGE14-INC02-PROP-01`, preserved in `_v1_backup/`)
- **Generated (UTC):** `2026-12-11T15:47:25.571272+00:00`
- **Execution Authorization Status:** **`execution_authorized = false` (DESIGN-ONLY REVISION — ZERO DOWNLOADS OR EXECUTION STARTED)**
- **Protected Baselines Verified Unchanged:** Stage 13 (`37/37` + `38/38`), `AUTH-S14-P1_Final.json`, Public Increment 01 (`16/16` raw + `7/7` verification + `11/11` correction manifests), and `v1.5` Runtime Guards (`8/8` tests).

---

## 1. Proposed Public-Only First Execution Scope (If Separately Authorized)

When explicitly authorized by the supervisor (`AUTH-S14-P1-INC02` or equivalent), **Public Increment 02 (`INC02_PUBLIC`)** is strictly bounded to four public-only workstreams (`WP14-01` & `WP14-02` only; zero restricted institutional access):
1. **ORGI Census 2011 Resumable Official Downloads (`INC02-CEN-01` & `INC02-CEN-03`):**
   - Retrieve `DH_2011_2817_PART_A_DCHB_GUNTUR.pdf` (`28,526,480` B) and `DH_2011_DCHB_Village_Release_2800.xlsx` (`53,742,618` B) from verified `censusindia.gov.in` endpoints (`HTTP 200`, `Accept-Ranges: bytes`).
   - Enforce HTTP `206` Range validation, `Content-Range` boundary/total-size validation, exact final byte sizes, resume chunk integrity, and final SHA-256 verification. **Zero acceptance of incomplete files.**
   - Preserve original source identity/versions and retain both files **`QUARANTINED`** (`DEMAND_USE_PROHIBITED = True`) for reference reconciliation ONLY — never altering the 18-mandal population dataset or resolving the `79,959` discrepancy automatically.
2. **Official Local Government Directory Export (`INC02-LGD-2026`):**
   - Probe and retrieve current official Guntur district-mandal-village hierarchy from `lgdirectory.gov.in`.
   - **Mandatory Disclaimer:** Current LGD codes and hierarchy **do NOT independently establish the legal history or effective date (`04.04.2022`) of the 2022 reorganization**.
3. **Public MoEFCC/Parivesh ESZ Gazette Notification Retrieval (`INC02-ESZ-GAZETTE`):**
   - Separate public official MoEFCC/Parivesh gazette PDF retrieval from restricted GIS boundaries (`INC02-ESZ-RF-GIS` stays `RESTRICTED_HOLD`).
   - Include `INC02-ESZ-GAZETTE` only if official identity and public accessibility are verified; never treat a Gazette PDF as a substitute for authoritative GIS geometry.
4. **Individual Official-Source Investigation for Government Orders & Reorganization Gazettes:**
   - Independently investigate and log exact official retrieval outcomes (bounded retry cap, stopping cleanly on 404/TLS/dynamic-UI failures without TLS bypass or third-party mirrors) for each individual target:
     - **8 Individual APBR Government Orders:** `INC02-GO-401`, `INC02-GO-180`, `INC02-GO-175`, `INC02-GO-145`, `INC02-GO-7`, `INC02-GO-120` (dt. `13.07.2025`), `INC02-GO-4` (dt. `09.01.2025` — digital-native inquiry ONLY), `INC02-GO-273` (dt. `19.12.2025` — digital-native inquiry ONLY).
     - **3 Individual Reorganization Gazettes:** `INC02-REORG-186`, `INC02-REORG-187`, `INC02-REORG-188` (all dt. `02.04.2022`, Gazettes `485/486/487`).
   - **Prohibition on Scanned Table Transcription:** For `INC02-GO-4` and `INC02-GO-273`, checking for a digital-native edition is completely distinct from scanned legal-table transcription, which **remains strictly prohibited** until independent reviewers are formally assigned (`DEC-S14-P1-04`).

---

## 2. Strictly Excluded Targets & Downstream Boundaries (`PENDING_SEPARATE_AUTHORIZATION`)

- **`RESTRICTED_HOLD` (Excluded from Public Increment 02):** `INC02-FLD-2024` (`APSDMA/Flood` `HTTP 499`), `INC02-FTL-IRR` (`Irrigation Certified FTL`), `INC02-ESZ-RF-GIS` (`APSAC/PROTECTED HTTP 499` & `Forest Dept. Sec 4/20`), and `INC02-DTM-CERT` (`SoI`/`NRSC`/`APCRDA` LiDAR DTM / DGPS).
- **Prohibited Activities:** Accessing restricted portals/accounts, bypassing TLS/HTTP 499, trusting unofficial mirrors, transcribing `G.O.4`/`G.O.273` tables, activating legal rules (`INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`), creating candidate parcels, scoring/ranking, or starting `WP14-03` through `WP14-09`.

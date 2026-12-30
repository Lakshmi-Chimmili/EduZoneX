# Guntur School-Need & Feasibility Research Project — Master Completion Plan

- **Task ID:** `GUNTUR-PROJECT-ACCELERATED-COMPLETION-01`
- **Generated (UTC):** `2026-12-11T18:41:55.763705+00:00`
- **Workspace Root:** `C:\Guntur_School_Research\`
- **Baseline Integrity Verified:** Stage 13 Master Manifest `37/37` + `batch_7_DONE.json` (`ACCEPT BATCH 7`); `48` active manifests / `387` checks (`0` mismatches).

---

## 1. Audited Current Project State (Direct On-Disk Evidence)

| Project Tier / Asset | Verified State | Key Quantitative Facts Observed on Disk |
|---|---|---|
| **Stages 1–12B v2 Spatial Core** | Complete (`EPSG:32644`) | `Guntur_Stage12B_Prepared_v2.gpkg` (`17` analysis units, `18` mandals, `243,931` 100m grid cells); `Guntur_Stage9B_Prepared.gpkg` (`19` layers); `Guntur_Spatial_Evidence_Validated.gpkg` (`1,790` unlinked APSDMA school points). |
| **Stage 13 Execution (`33` prod + `4` QA)** | **CLOSED (`ACCEPT BATCH 7`)** | `1,818` UDISE+ schools, `385,004` total enrolment (`MGMT_1_GOVT_LOCAL`: `982` schools / `85,015` enr / SCR `19.7205` / PTR `17.8716`; `MGMT_3_PRIVATE_UNAIDED`: `730` schools / `283,626` enr / SCR `26.0998` / PTR `33.1998`; `ALL_STRATA`: SCR `24.2476` / PTR `27.6444`); WorldPop 1 km `1,863,176.9` (2020) -> `1,909,023.6` (2025). |
| **Batch 6 Evidence Completeness (`IND-F04/F05`)** | Verified `243,931/243,931` cells | Every grid cell satisfies `2+2+1+1+2 = 8`; systemic flags locked: `FLOOD2024_HTTP499_UNAVAILABLE=True`, `ESZ_HTTP499_UNAVAILABLE=True`, `CENSUS_79959_UNRESOLVED=True`, `LEGAL_6AMEND_INCOMPLETE=True`, `TENURE_UNVERIFIED_DISTRICTWIDE=True`, `BARE_EARTH_DTM_UNAVAILABLE=True`. |
| **Stage 14 Phase 1 (`INC01/02/ActA`)** | Closed `ACCEPT_WITH_CONDITIONS` | `40` verified public raw files (`37` unique SHA-256; `14` distinct statutory instruments; `47` evidence rows: `18` verified tech-only, `11` provisional, `3` unresolved, `3` quarantined, `12` not acquired); `SEQ-01` role structure clarified (`3` core + `1` optional non-blocking adviser). |
| **Local Development Tooling** | Verified Windows Runtime | **QGIS Python 3.12 (`pandas 3.1.0`, `pyarrow 26.0.0`, `geopandas 1.2.0`, `shapely 2.2.0`, `pyogrio 0.13.0`, `reportlab 5.1.0`, `matplotlib 3.11.2`, `http.server`, `sqlite3`)** available; **`node`/`npm`/`pnpm` NOT installed** on host. |

---

## 2. Fastest Scientifically Defensible Route to Completion (Dual-Track Strategy)

Waiting for external restricted government data releases (`CCLA/Webland`, `IGRS Sec. 22A`, `CSS&LR FMB`, `APSDMA Flood2024`, `Irrigation FTL`, `Forest/APSAC ESZ`, `SoI bare-earth DTM`) and field DGPS inspection (`WP14-05`–`WP14-08`) carries a multi-month external SLA. Treating those restricted dependencies as prerequisites to closing the research screening study and interactive GIS platform would stall completion unnecessarily.

**Dual-Track Completion Architecture:**
1. **Track 1 — Accelerated Screening-Level Completion (Rapid Core Delivery, Zero Restricted Dependencies):**
   - Delivers **Workstream B** (reproducible 5-category quantitative-symbolic screening architecture built strictly on frozen Stage 13 `243,931` cells without invented weights/cutoffs/legal rules), **Workstream C & D** (interactive Web GIS SPA integrated 1:1 with verified Stage 13/12B outputs once separate UI Amendment `AUTH-S14-UI-DEV-01` is approved), **Workstream E** (independent full-stack QA audit), and **Workstream F** (15-section IEEE manuscript with verified tables, sensitivity diagnostics, and complete limitation disclosures).
   - Preserves **100% scientific defensibility**: search corridors are explicitly bounded to zone screening, missing Flood2024/ESZ/DTM/tenure evidence is visually surfaced as mandatory verification gates (never zero risk), Census remains quarantined, school layers remain unlinked, and zero unimplemented neural-network claims appear.
2. **Track 2 — Parallel Institutional Upgrade (`WP14-03`–`WP14-09` Modular Extension):**
   - Dispatches `REQ-S14-01..06` (`SEQ-03`) in parallel alongside user CAPTCHA retrieval (`SEQ-02`) and scan verification (`SEQ-01`). When future agency datasets arrive (`SEQ-04+`), they plug modularly into the same screening database and Web GIS layer schema without blocking Track 1 completion.

---

## 3. Work Executed Immediately in Turn 1 (Eligible Prior to New Approvals)

Beyond the 8 requested planning/architecture files and the separate UI authorization amendment (`AUTH-S14-UI-DEV-01_Draft.json`), the following eligible foundational execution outputs were completed in this turn:
1. **`PROJECT_DATA_INTEGRATION_INVENTORY.csv`:** Reconciles all `33` Stage 13 files + `11` canonical GeoPackage layers (`44` integration rows) with exact SHA-256 digests, CRS, feature/row counts, join keys, and display rules.
2. **`PROJECT_SCREENING_STRATA_DIAGNOSTIC.csv`:** Computes the exact mutually exclusive partition of all `243,931` grid cells:

| Stratum ID | Observable Stage 13 Structural Rule (`N = 243,931`) | Cells (`n`) | % of Grid | Proposed Track-1 Category |
|---|---|---:|---:|---|
| `STRAT-01` | Direct Physical Feature Overlay (RF / Krishna Flood / Waterbody / Canal / Stream) | `49,463` | `20.28%` | Constraint-Affected Area (Pending WP14-03/06 Statutory Verification) |
| `STRAT-02` | IND-D04 Hydro Optical Water/Wetland Disagreement (Outside Core Phys) | `1,113` | `0.46%` | Constraint-Affected Area (Unresolved Optical-Water Verification Required) |
| `STRAT-03A` | Stage 9B Coarse Mandal Flood Zone Only (Open Land > 0%, No Core Phys/D04) | `60,144` | `24.66%` | Potential Search Area — Additional Evidence Required (Mandal Flood Screening Disclosure) |
| `STRAT-03B` | Stage 9B Coarse Mandal Flood Zone Only (0% Open Land, Built/Tree/Water Cover) | `3,966` | `1.63%` | Insufficient Evidence / Non-Open Cover (Mandal Flood Disclosure + 0% Open Land) |
| `STRAT-04` | No Core Phys/D04/Mandal Flood + Open Cover > 0% + Mapped Road Edge d_min = 0m | `37,183` | `15.24%` | Priority Search Corridor Candidate Pool (Pending Need Overlay & WP14-03..08 Evidence) |
| `STRAT-05` | No Core Phys/D04/Mandal Flood + Open Cover > 0% + Mapped Road Edge d_min > 0m | `86,357` | `35.40%` | Potential Search Area — Additional Evidence Required (Non-Road-Adjacent Terrestrial) |
| `STRAT-06` | No Core Phys/D04/Mandal Flood + 0% Open Cover (Dense Built/Tree Cover Only) | `5,705` | `2.34%` | Insufficient Evidence / Non-Open Terrestrial Cover (0% Clip Open Land) |

3. **`PROJECT_SYMBOLIC_SCREENING_ARCHITECTURE.md` & `PROJECT_IEEE_PAPER_BLUEPRINT.md`:** Lock the exact 5-category symbolic rules (zero invented weights/scores/legal exclusions) and complete 15-section IEEE paper traceability map.

---

## 4. Immediate Supervisor Decisions Needed to Unlock Track 1 Execution

1. **Approve `AUTH-S14-UI-DEV-01` (`PROJECT_UI_AUTHORIZATION_AMENDMENT_PROPOSAL.md`):** Unlocks `ui_application_development_authorized = true` strictly for screening-zone visualization & reporting (`parcel/legal/scoring/restricted` flags stay `FALSE`). **Immediately enables Workstream C + D build (`TSK-012` + `TSK-013`).**
2. **Confirm Symbolic Priority Corridor Boolean (`PROJECT_SYMBOLIC_SCREENING_ARCHITECTURE.md`):** Confirms exact non-arbitrary thresholdless screening rule (`TSK-011`).
3. **Optional Track-1 Accelerators:** Decide whether to run `SEQ-01` in `SIMULATION_ONLY` mode (`TSK-007`), run user browser CAPTCHA session `SEQ-02` (`TSK-008`), and approve `SEQ-03` submission (`TSK-009`) to initiate external SLAs in parallel.

# Stage 14 — Phase 1 Supervisor Authorization Proposal (`WP14-01` & `WP14-02` Only)

- **Package ID:** `STAGE14-P1-SUP-01`
- **Generated (UTC):** `2026-12-11T15:04:16.886548+00:00`
- **Authorization State:** **`AWAITING EXPLICIT SUPERVISOR AUTHORIZATION — WP14-01 AND WP14-02 NOT YET EXECUTED`**
- **Frozen Baselines Verified:** Stage 13 (`37/37` Master Manifest, `38/38` `batch_7_DONE.json`, `ACCEPT BATCH 7`) & Stage 14 Initial Readiness Review (`8/8` deliverables + manifest intact)

---

## 1. Purpose & Proposed Phase 1 Scope

This proposal requests supervisor authorization **solely** for **Phase 1 of Stage 14**, comprising two pre-analytical work packages:
1. **`WP14-01` — External Evidence Acquisition:** Controlled intake, institutional request tracking, public-gazette retrieval, and cryptographic registration of missing external legal, revenue/cadastral, hazard/hydrological, environmental, terrain, school-crosswalk, and Census provenance sources into an isolated raw intake directory.
2. **`WP14-02` — Source Validation:** Strict read-only authenticity verification, cryptographic hashing, dual-reviewer image transcription of scanned legal tables (`G.O.Ms.No.4` and `G.O.Ms.No.273`), CRS/datum standardization checks, geometry/topology validation, attribute/vintage/coverage/scale verification, deduplication, and four-state disposition tagging (`ACCEPTED_FOR_DOWNSTREAM_WP`, `PROVISIONAL_WITH_CAVEATS`, `QUARANTINED`, `REJECTED`).

**Phase 1 is strictly bounded.** Completion of `WP14-01` and `WP14-02` delivers an audited, cryptographically locked **Stage 14 Raw & Validated Source Registry** ready for downstream `WP14-03..WP14-09`. It does **not** authorize legal-rule activation (`WP14-03`), administrative/school/Census reconciliation modeling (`WP14-04`), land availability determinations (`WP14-05`), hazard clearance (`WP14-06`), candidate parcel construction (`WP14-07`), or parcel feasibility assessment (`WP14-08`).

---

## 2. Explicit Resolution of Five Initial Readiness Review Observations

1. **`G.O.Ms.No.20 (04.02.2025)` & Revision `G.O.Ms.No.120 (13.07.2025)` — Local Absence vs. Online Availability:**
   - **Local State:** Absent from `08_Stage12_Revised_Preparation/v1/01_Raw_Downloads/legal_gazettes/` (`Stage12A_Revision_Open_Issues.md`).
   - **Observed Online Availability:** Stage 12A-Revision reported HTTP 200 live links for `G.O.Ms.No.20` (`04.02.2025`) and `G.O.Ms.No.120` (`13.07.2025`) on `dtcp.ap.gov.in` (whereas `goir.ap.gov.in` returned HTTP 404).
   - **Phase 1 Treatment:** Do **not** cite `G.O.20` as verified. `WP14-01` must download the official PDFs from `dtcp.ap.gov.in` with full HTTP/source provenance logging; `WP14-02` must independently verify digital file integrity, SHA-256 hash, publication header, signatures, and textual completeness before marking its acquisition record valid.
2. **`G.O.Ms.No.4 (09.01.2025)` & `G.O.Ms.No.273 (19.12.2025)` — Dual-Reviewer Visual Transcription & Adjudication:**
   - **Observed Defect:** Stage 12A-Revision (`Stage12A_Revision_Legal_OCR_Audit.md`) proved raw Windows WinRT OCR fails on scanned tables (`G.O.4` pp. 9, 12 dropped/misaligned Table 18 and Rule 167 setbacks `7 m`; `G.O.273` pp. 5, 6, 8, 9, 11, 15 dropped Table 14 column 3 `9*`/`9**`, scrambled merged cells in Table 17, dropped `18**` footnotes, omitted `9 m.` in Rule 167 Note 1, and converted `10%` to `100/0`).
   - **Phase 1 Treatment:** Automated OCR parsing of numeric legal tables is **strictly prohibited**. `WP14-02` mandates **independent dual-reviewer visual transcription** directly from the high-resolution extracted page images into structured CSV transcripts, followed by **independent third-reviewer or supervisor adjudication** of any mismatch (`0` unresolved discrepancies permitted). Transcription verification establishes *text fidelity only* (`TRANSCRIBED_TEXT_VERIFIED`) and keeps `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.
3. **Census 2011 (`IND-B04`) `79,959` Discrepancy & WorldPop Tier 2 Lock:**
   - The unresolved **79,959** district population discrepancy (`2,280,250` village sum vs `2,200,291` mandal sum, plus Guntur East `109,216` population / `11` households artifact) remains **`QUARANTINED` (`DEMAND_USE_PROHIBITED = True`)** throughout Phase 1.
   - `WP14-01/WP14-02` may acquire and validate the official ORGI Primary Census Abstract (PCA), Guntur District Census Handbook (DCHB), and 2022 Palnadu/Bapatla district reorganization gazettes for documentary provenance only. Arbitrary adjustment, proportional scaling, or synthetic imputation is strictly prohibited. **`WorldPop (1 km)` remains Tier 2 evidence** (`0` downscaling to `100 m`).
4. **School-Location Linkage Prohibition (`1,818` UDISE+ vs. `1,790` APSDMA):**
   - **Forced matching is strictly prohibited.** No probabilistic, fuzzy-name, string-similarity, coordinate-proximity, or cardinality-forcing match may join the `1,818` UDISE+ 2024–25 records (including `589` unresolved `GNT_EW` urban mandal records across LGD `6833` / `5074`) with the `1,790` APSDMA `school_cod` points.
   - `ind_a13b_udise_unlinked = True` remains intact in Phase 1. `WP14-01` may only seek an official written crosswalk from DEO Guntur / Samagra Shiksha AP; any provided crosswalk undergoes schema/cardinality audit in `WP14-02` before reconciliation work in `WP14-04`.
5. **Three-Tier Readiness Separation:**
   - **Architecture & Governance Readiness (`READY WITH CONDITIONS`):** Stage 14 phased workflow `WP14-01..WP14-09` and Phase 1 guardrails are specified and ready for decision.
   - **Phase 1 Evidence Acquisition & Validation Readiness (`PENDING_SUPERVISOR_AUTH`):** `WP14-01` and `WP14-02` await explicit `AUTH-S14-P1` and required external institutional permissions/open decisions (`DEC-S14-P1-01..06`).
   - **Parcel Execution Readiness (`NOT READY / HARD-BLOCKED`):** `WP14-07..WP14-08` cannot execute until `WP14-03..WP14-06` close all legal, tenure, cadastral, FTL/Flood2024, ESZ/RF, and bare-earth DTM gaps under subsequent supervisor authorizations.

---

## 3. Explicit Phase 1 Exclusions (Mandatory Prohibitions)

During `WP14-01` and `WP14-02`, all actors and scripts are **strictly prohibited** from:
1. Activating any legal rule, zoning restriction, or statutory setback/buffer (`legal_rule_status` stays `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`).
2. Claiming or inferring that any government or private land parcel is vacant, unencumbered, transferable, or available.
3. Determining land ownership, Section 22A status, or encumbrance without authoritative CCLA Webland/Adangal/1-B and IGRS EC records.
4. Interpreting missing flood, FTL, Reserve Forest, or ESZ evidence (`HTTP 499`, missing files, uncertified GIS layers) as absence of risk.
5. Converting or mislabeling the Copernicus `30 m` DSM (`Stage 12B v2`) as a bare-earth DTM.
6. Reconciling Census 2011 totals by arbitrary adjustment, deletion, or statistical scaling (`79,959` gap stays quarantined).
7. Assigning suitability scores, MCDA weights, ranks, percentiles, or binary cutoffs/thresholds.
8. Generating candidate school-land parcels or making parcel-level suitability/buildability claims.
9. Modifying any file in `10_Stage13_Execution/`, `09_Stage13_Design/`, `08_Stage12_Revised_Preparation/`, or `11_Stage14_Design/Initial_Readiness_Review/`.

---

## 4. Required Decisions Before Issuing `AUTH-S14-P1`

Refer to [Stage14_Phase1_Open_Decisions.csv](file:///C:/Guntur_School_Research/11_Stage14_Design/Phase1_Supervisor_Approval/Stage14_Phase1_Open_Decisions.csv) (`DEC-S14-P1-01..06`):
- **`DEC-S14-P1-01` (`CRITICAL_GATE`):** Grant explicit bounded authorization `AUTH-S14-P1` for **`WP14-01` & `WP14-02` only** (explicitly keeping `WP14-03..WP14-09` blocked).
- **`DEC-S14-P1-02` (`CRITICAL_GATE`):** Confirm formal institutional requisition signatories & authorization mechanism for restricted portals/records (CCLA Webland/FMB/IGRS, APSDMA Flood2024, Water Resources certified FTL, MoEFCC/Forest Sec 4/20 & ESZ, DEO UDISE+ crosswalk).
- **`DEC-S14-P1-03` (`MAJOR`):** Approve partial-phase execution rule allowing public/open downloads (`G.O.20`, `COP-DEM HEM/WBM`, `ORGI PCA/DCHB`) and dual-reviewer `G.O.4`/`G.O.273` transcription immediately upon `AUTH-S14-P1` while agency-gated tracks await formal release (`HOLD_PENDING_RELEASE`).
- **`DEC-S14-P1-04` (`MAJOR`):** Confirm dual-reviewer staffing/role separation and adjudication authority for `G.O.4` and `G.O.273` scanned table transcription.
- **`DEC-S14-P1-05` (`MODERATE`):** Confirm archival requisition strategy (DTCP library / APCRDA / RTI) for older missing GOs (`401`, `180`, `175`, `145`, `7`) given `goir.ap.gov.in` HTTP 404.
- **`DEC-S14-P1-06` (`MODERATE`):** Approve future isolated Phase 1 execution workspace structure (`12_Stage14_Execution/v1/01_Raw_Intake/` & `02_Validated_Sources/`) and read-only lock checks on Stage 13 (`v1.5` Phase 1 preflight guard).

---

**`AWAITING EXPLICIT SUPERVISOR AUTHORIZATION — WP14-01 AND WP14-02 NOT YET EXECUTED.`**

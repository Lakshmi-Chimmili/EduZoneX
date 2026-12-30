# Stage 14 — Phase 1 Supervisor Decision & Bounded Authorization Proposal (`S14-PHASE1-SUPERVISOR-DECISION-PACKAGE-01`)

- **Project:** Guntur School-Need and Feasibility Zone Screening
- **Package Task ID:** `S14-PHASE1-SUPERVISOR-DECISION-PACKAGE-01`
- **Generated Timestamp (UTC):** `2026-12-11T16:52:03.794987+00:00`
- **Runtime Guards (`v1.5`):** `verify_phase1_preflight()` = `PASSED` (`15` frozen files); `8/8` unit tests verified
- **PROPOSAL STATUS:** **PROPOSAL ONLY — CREATES ZERO NEW EXECUTION AUTHORITY.** All execution booleans under `AUTH-S14-P1` remain strictly **`false`** (`restricted_access_authorized = false`, `legal_activation_authorized = false`, `parcel_execution_authorized = false`, `candidate_parcel_generation_authorized = false`, `suitability_scoring_authorized = false`), and `WP14-03` through `WP14-09` remain **PROHIBITED**.

---

## 1. Executive Summary

This supervisor decision package operationalizes the recommendations of `S14-GAP-RESOLUTION-STRATEGY-01` into formal draft governance artifacts ready for explicit supervisor sign-off—without executing any retrieval, request submission, transcription, or downstream processing. Across four proposed Category A governance tracks, it specifies: (A) bounded archive, RTI, and user-interactive public retrieval (`14` targets), (B) formal draft institutional data requisition packages (`REQ-S14-01` through `REQ-S14-06`, **not sent**), (C) a blind dual-reviewer visual transcription protocol for scanned `G.O.4` & `G.O.273` (`DEC-S14-P1-04`), and (D) strict evidence-protection and non-substitution controls.

---

## 2. Background & Existing Authorization Baseline

- **Stage 13 Baseline:** Accepted & frozen (`37/37` master manifest, `38/38` `batch_7_DONE.json`, `ACCEPT BATCH 7`), preserving `IND-B04` Census quarantine (`79,959` gap), `1,818` UDISE+ vs `1,790` APSDMA isolation, `GNT_EW` split ambiguity, HTTP `499` Flood2024/ESZ gaps, `DSM_NOT_DTM`, `11,596`-cell `IND-D04` hydro disagreement, unverified land tenure/vacancy (`IND-F03` retired), and `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.
- **Stage 14 Phase 1 (`AUTH-S14-P1`):** Bounded `WP14-01`/`WP14-02` public-track work executed across `INC01_PUBLIC` (`16` raw files + Governance Correction) and `INC02_PUBLIC` (`6` raw PDFs + `6` receipts), audited via `AUD-S14-INC02-01` (`ACCEPT_WITH_CONDITIONS`) and closed via `DEC-S14-INC02-01` (`ACCEPTED_WITH_CONDITIONS` + archival-only `DEC-S14-INC02-DEV-01`), followed by `Consolidated_Evidence_Review_01` (`42` unique targets), `Clarification_Audit`, and `Gap_Resolution_Strategy_01`.

---

## 3. Justification for Avoiding Another Automated HTTP Increment (`PUBLIC_INCREMENT_03_NOT_YET_JUSTIFIED`)

Automated Python/CLI HTTP acquisition loops have exhausted viable static public endpoints across Guntur Stage 14 gaps:
1. `lgdirectory.gov.in` (`INC02-LGD-2026`): Gated across homepage, directory download, and district report by interactive CAPTCHA (`BLOCKED_BY_CAPTCHA`).
2. `guntur.ap.gov.in`: TLS certificate expired (`CERTIFICATE_VERIFY_FAILED`; TLS bypass strictly banned).
3. `goir.ap.gov.in`: Dynamic JS UI returning `0` static PDF links for historical `G.O.401/180/175/145/7`, `G.O.120` Gazette copy, or `2022` Reorganization Gazettes.
4. `dtcp.ap.gov.in`: `gos_circular.html` returns `HTTP 404`; static latest-update archive holds only current/recent uploads (live `G.O.4` and `G.O.273` confirmed bit-identical to Stage 12A image scans).
5. `censusindia.gov.in` NADA (`INC02-CEN-03`, `53.74` MB): Exhibits a server-side `HTTP 206` off-by-one defect (`Content-Length: 1,048,575` vs `bytes=0-1048575`) + connection reset, and full `HTTP 200` streaming truncated at `85.7%` (`326.62s`).
6. Core tenure (`CCLA/IGRS`), cadastral (`FMB`), hazard (`Flood2024`/`FTL`), forest/ESZ (`APSAC`/`DFO`), school crosswalk (`DEO`), and bare-earth DTM (`SoI`/`NRSC`) datasets do not exist publicly.

---

## 4. Proposed Bounded Activities (Pending Explicit Supervisor Authorization)

1. **Activity A — Official Archive & Interactive Retrieval (`S14_Official_Archive_Retrieval_Plan.csv`):** Bounded tracking & retrieval of `G.O.401, 180, 175, 145, 7`, `G.O.120` Gazette proof, separate `G.O.186/187/188` vs `Gazette 485/486/487` primary copies (relation currently `UNRESOLVED`), interactive user-driven `LGD-2026`, and assembly specification for the contemporary village-to-mandal crosswalk.
2. **Activity B — Institutional Data Requisition Preparation (`S14_Institutional_Request_Approval_Package.csv`):** Draft specifications ONLY for `REQ-S14-01` through `REQ-S14-06` preserving their assigned agencies & scope (`GAP-01/02/03/04/05/06/07/08/09/10`). Zero emails or portal submissions allowed without authorization.
3. **Activity C — Legal Transcription Governance (`S14_Legal_Transcription_Reviewer_Protocol.md`):** Formal appointment framework (`Reviewer A`, `Reviewer B`, `Independent 3rd Adjudicator`) and zero-OCR visual protocol for scanned `G.O.4` (`pp. 9, 12`) & `G.O.273` (`pp. 5, 6, 8, 9, 11, 15`), preserving `INC01-LEG-01` as `TECHNICALLY_VERIFIED — LEGAL_STATUS_REQUIRES_CONFIRMATION`.
4. **Activity D — Evidence Governance (`S14_Evidence_Governance_and_Acceptance_Protocol.md`):** Binding evidence-handling rules clarifying that `TECHNICALLY_ACCEPTED_FOR_SPECIFIED_PURPOSE` never proves legal validity, ownership, vacancy, transferability, or parcel suitability.

---

## 5. Agency, Signatory & Legal Transcription Governance Summary

- Detailed institutional custody and required signatories are specified per request package in `S14_Institutional_Request_Approval_Package.csv` and `S14_Open_Decisions_and_Required_Signatories.csv` (covering District Collector Guntur, CCLA/CSS&LR, IGRS, APSDMA/APSAC, CE Water Resources/Irrigation, PCCF/DFO Guntur, MoEFCC, MA&UD/DTCP/APCRDA/Printing Dept., ORGI/DCO AP, DEO Guntur/Samagra Shiksha AP, and SoI/NRSC).
- Scanned legal table transcription remains **prohibited until `DEC-S14-P1-04`** appoints three independent individuals (`Reviewer A`, `Reviewer B`, `3rd Adjudicator`), preserving `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.

---

## 6. Evidence Protection Controls

All `12` domain locks documented in `S14_Evidence_Governance_and_Acceptance_Protocol.md` remain enforceable unconditionally: Census Part A archival-only `QUARANTINED` (`INC02-AC-02` `HTTP 206` NOT PASSED, `DEMAND_USE_PROHIBITED = True`, `79,959` unresolved), `CEN-03` `NOT_ACQUIRED`, ESZ Gazettes pre-2022 text-only (`2021-10-18` Gazette date separated from `2020-08` URL path), `Uppalapadu = NOT_VERIFIED`, Copernicus 30m `DSM_NOT_DTM`, `HEM` `UNRESOLVED`, `EPSG:3855` != Indian MSL, `11,596`-cell `IND-D04` disagreement unresolved, UDISE+/APSDMA unlinked, and restricted layers in `RESTRICTED_HOLD`.

---

## 7. Proposed Authorization Structure & Explicit Exclusions (`S14_Proposed_Authorization_Matrix.csv`)

- **Current Authorization Booleans (Unchanged — All `false` for Downstream/Restricted Scope):**
  - `restricted_access_authorized = false`
  - `legal_activation_authorized = false`
  - `parcel_execution_authorized = false`
  - `candidate_parcel_generation_authorized = false`
  - `suitability_scoring_authorized = false`
- **Category A (Proposed for Separate Bounded Authorization ONLY — NOT Automatically Authorized):** Archive/interactive retrieval, institutional request submission approval (`REQ-S14-01..06`), transcription reviewer appointment (`DEC-S14-P1-04`), and WP14-02 provenance planning.
- **Category B (Requires Separate Future Authorization Post-Evidence Receipt):** Actual restricted dataset ingestion/validation, legal consolidation (`WP14-03`), administrative/Census/school crosswalks (`WP14-04`), tenure verification (`WP14-05`), hazard/terrain validation (`WP14-06`).
- **Category C (Remain Strictly Prohibited):** Candidate parcel construction (`WP14-07`), parcel ownership/vacancy/availability conclusions, parcel suitability calculations (`WP14-08`), suitability scoring/weighting/ranking, statutory buffer activation, and final site selection (`WP14-09`).

---

## 8. Required Supervisor Decisions & Stop Conditions

- Supervisor decisions required (`DEC-S14-STRAT-01`, `DEC-S14-PKG-01/02`, `DEC-S14-P1-02/04/05`, `DEC-S14-02..06`) are tabulated in `S14_Open_Decisions_and_Required_Signatories.csv`.
- **Mandatory Stop Conditions:** Halt immediately on any attempt to download files without new increment authorization, send draft request letters before approval, bypass CAPTCHA/TLS/HTTP-499, run OCR on G.O.4/273 numeric tables, alter quarantined Census totals, infer ESZ/vacancy/availability, activate statutory setbacks, generate parcels, or mutate any Stage 12/13/14 baseline file.

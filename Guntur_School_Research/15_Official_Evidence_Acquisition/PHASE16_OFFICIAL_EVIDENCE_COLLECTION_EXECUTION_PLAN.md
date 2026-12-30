# Phase 16 — Official Evidence Collection & Intake Execution Plan

- **Project:** Guntur District Parcel-Level School Land Feasibility Assessment System
- **Workspace Root:** `C:\Guntur_School_Research\15_Official_Evidence_Acquisition\`
- **Governing Posture:** **PREPARATORY EXECUTION PLAN ONLY — ZERO SUBMISSIONS, ZERO PAYMENTS, ZERO CAPTCHA BYPASS, LEGAL RULES STRICTLY `INACTIVE`.**
- **Immutable Baselines Protected:**
  - Stage 13 (`37/37` manifest / `38/38` DONE marker), Stage 14 baselines (`AUTH-S14-P1_Final.json`, `AUTH-S14-INC02_Final.json`, `AUTH-S14-ACT-A-01.json`, `AUTH-S14-UI-DEV-01_Final.json`)
  - Read-Only WebGIS ([`13_WebGIS_App/`](file:///C:/Guntur_School_Research/13_WebGIS_App/), `43/43` routes, `11/11` views incl. fail-closed `View 11`)
  - IEEE Research Manuscript ([`14_Research_Outputs/06_IEEE_Manuscript/`](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/), `24` files — untouched)

---

## 1. Execution Scope & Hard Prohibitions

1. **No Autonomous Submissions or Payments:** No letter (`LTR_01`–`LTR_12`), RTI (`RTI_01`–`RTI_08`), Form A-1, or fee payment may be transmitted without explicit user approval under **`HUM-DEC-04`** and **`HUM-DEC-05`**.
2. **Honest Evidence Accounting:** Zero restricted datasets have been received (`0%` Cadastral polygons, `0%` Webland/CCLA, `0%` IGRS Sec. 22-A/EC, `0%` APSDMA Flood2024, `0%` Irrigation FTL, `0%` Forest/ESZ GIS, `0%` Bare-Earth DTM). Every target dataset stays `UNAVAILABLE` / `NOT_RECEIVED` until physical receipt, SHA-256 logging, and `validate_parcel_intake.py` verification succeed.
3. **Legal Rules Remain Inactive:** All `12` structured rules ([`LEGAL_RULE_STRUCTURED_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/12_Legal_Review/LEGAL_RULE_STRUCTURED_REGISTER.csv)) stay `PENDING_HUMAN_LEGAL_REVIEW` and `INACTIVE` until `HUM-DEC-02/03`, `HUM-DEC-07` (`WP14-03`), and qualified legal review sign off.

---

## 2. Dataset Dependency Graph & Prioritization Rationale

Individual parcel feasibility (`FEASIBLE` / `FEASIBLE_WITH_CONDITIONS` / `NOT_FEASIBLE` vs fail-closed `PENDING_VERIFICATION`) cannot run on isolated attributes without a common spatial and statutory key. **Cadastral boundaries (`OEA-CAD-01`) and official survey/subdivision-to-LPM identifiers (`OEA-CAD-02`) are Priority #1:**

```text
[WAVE 0: HUM-DEC-01 (LGD-2026 + 18-Mandal Village Roster + G.O.120 + Gazettes 485-487)]
          |
          +--> [WAVE 1: LTR_03 Collector Umbrella] ---> [LTR_04 RDOs] ---> [LTR_05 18 Tahsildars]
          |          |                                                                |
          |          +--> [LTR_01 CSS&LR: Village Cadastral Polygons + FMB + LPM     |
          |                      + Survey-to-LPM Crosswalk (OEA-CAD-01/02)] <---------+
          |                      |
          |                      +=== PRIMARY SPATIAL & COMPOSITE KEY ===+
          |                      |   parcel_uid = village_lgd|survey_no|subdiv_no
          |                      v
          |        +-------------+---------------+------------------+------------------+
          |        |                             |                  |                  |
          |        v                             v                  v                  v
          |  [LTR_02: ROR-1B &            [LTR_06: IGRS        [LTR_07/08:        [LTR_09/10/12:
          |   Adangal (OEA-OWN)]           Sec.22A & EC]        Flood2024 & FTL]   Forest/ESZ/Zoning/DTM]
          |
          +--> [WAVE 1B (Parallel): LTR_11 DEO Guntur + Samagra Shiksha (1,818 <-> 1,790 School Crosswalk + CEN-03)]
          +--> [WAVE 2/3 (Independent Citizen Channel): RTI_01..RTI_08 (Rs. 10/- non-PII AP/Central RTI Act 2005)]
```

**Why Cadastral Polygons & Survey/LPM IDs Must Come First:**
- **ROR-1B (`OEA-OWN-01`) & Adangal (`OEA-OWN-02`):** Keyed exclusively by `village_lgd|survey_no|subdiv_no`; without the CSS&LR polygon + CORS Survey-to-LPM crosswalk, legacy surveys cannot be mapped safely to resurveyed LP numbers (`validate_parcel_intake.py` enforces strict `1:1` joins with zero ambiguous guessing).
- **Section 22-A & SRO Encumbrance Certificates (`OEA-LEG-01`):** Sub-Registrar search fees should only be incurred on validated candidate survey/subdivision extents to avoid wasted expenditure across non-viable polygons.
- **Flood2024, FTL/MFL (`11,596` `IND-D04` cells), Forest, ESZ, Planning Zoning & DTM:** Can be requested and ingested in **Wave 2** concurrently with cadastral processing, then overlaid onto validated `EPSG:32644` parcel geometries once `OEA-CAD-01` arrives.
- **DEO Crosswalk (`OEA-EDU-01`):** Fully independent of cadastral geometry; runs immediately in **Wave 1B Parallel**.

---

## 3. Direct Submission vs Institutional Authorization Matrix (All 12 Letters & 8 RTIs)

Full row-by-row checklist: [`SUBMISSION_PRIORITIZED_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_PRIORITIZED_CHECKLIST.csv) (`20` items).

### A. Directly Submissible by User / Citizen Applicant (No Collector Order Needed; Explicit User Approval + Rs. 10 Fee Only)
Under Section 3 & Section 6(1) of the Right to Information Act, 2005 and AP RTI Rules 2005 (`G.O.Ms.No.454 GAD`), all **8 RTI drafts** seek strictly non-PII public/institutional records (`Sec. 8(1)(j)` compliant) and can be filed directly once approved by the user:
- **Wave 1 Citizen RTIs:** `RTI_01` (CSS&LR resurvey village status & fee rules), `RTI_02` (CCLA/Collectorate BSO 24 availability criteria), `RTI_06` (IGRS Sec. 22-A notification index/criteria) -> `https://rtionline.ap.gov.in/` (**Rs. 10/-** each; BPL exempt).
- **Wave 2 Citizen RTIs:** `RTI_03` (APSDMA Flood2024 public reports & GIS SOP), `RTI_04` (Dual RTI: MoEFCC ESZ CPIO via `https://rtionline.gov.in/` + DFO Guntur PIO via `https://rtionline.ap.gov.in/`, **Rs. 10/-** each), `RTI_05` (Irrigation Guntur notified FTL/MFL inventory), `RTI_08` (DTCP/APCRDA/Printing zoning list & `G.O.120` Gazette details).
- **Wave 3 Backup RTI:** `RTI_07` (DEO Guntur school list & `GNT_EW` East `6833` / West `5074` attribution — trigger if `LTR_11` exceeds 21 days).

### B. Directly Submissible by Research PI / Supervisor (Post `HUM-DEC-04/05`, Without Collector Prerequisite)
- **`LTR_11` (DEO Guntur / Samagra Shiksha AP):** Educational research crosswalk (`1,818` vs `1,790` non-PII school IDs).
- **`LTR_08` (Water Resources / Irrigation Guntur Circle):** Technical FTL/MFL/WALTA request citing `11,596` `IND-D04` cells.
- **`LTR_10` (MoEFCC ESZ Division, New Delhi):** Clarification of pre-2022 `S.O. 2632(E)` / `S.O. 4373(E)` & Uppalapadu status.
- **`LTR_12` *Part A* (DTCP Mangalagiri / APCRDA / GMC):** Master Plan zoning GIS & utility serviceability norms.

### C. Strictly Requires Institutional Forwarding, Collector Endorsement, MOU, or Statutory Form A-1
- **`LTR_03` (District Collector, Guntur):** Institutional umbrella sanction; requires **HoD / Academic Supervisor forwarding letter + institutional ID**.
- **`LTR_01` (CSS&LR):** Requires **HoD forwarding + Collector endorsement (`LTR_03`)** + statutory copy charges upon official demand notice.
- **`LTR_02` (CCLA AP):** Webland is officer-restricted; requires **Head of Institution + formal non-PII academic NDA**.
- **`LTR_04` (RDOs Guntur & Tenali) & `LTR_05` (18 Tahsildars):** **Cascade subordinate requests**; DO NOT dispatch until `LTR_03` District Collector endorsement is received (and ideally after `OEA-CAD-01` isolates candidate Govt survey numbers).
- **`LTR_06` (IGRS AP):** Bulk Sec. 22-A & SRO certified ECs require **Commissioner IGRS permission** + statutory SRO search fee approval.
- **`LTR_07` (APSDMA/APSAC) & `LTR_09` (AP Forest / APSAC):** APSAC endpoints returned `HTTP 499 Token Required` / `PROTECTED`; require **formal institutional MOU / agency token (`GATE-04`)**.
- **`LTR_12` *Part B* (Survey of India AP&T GDC & NRSC Bhuvan):** Requires signed **SoI `Form A-1`**, academic undertaking, academic concession/sheet fee approval (~Rs. 3,300–9,900 reference unless waived by MoU), and NRSC researcher registration.

---

## 4. Human-Review Workflow (`HUM-DEC-01` through `HUM-DEC-05`)

Structured workflow table: [`HUM_DEC_01_TO_05_HUMAN_REVIEW_WORKFLOW.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/HUM_DEC_01_TO_05_HUMAN_REVIEW_WORKFLOW.csv).

1. **`HUM-DEC-01` (`SEQ-02` User Browser CAPTCHA):** User runs visible browser sessions on `https://apegazette.cgg.gov.in/` (Extraordinary Gazettes `485, 486, 487` + `G.O.120` Gazette) and `https://lgdirectory.gov.in/` (`LGD-2026` + 18-mandal Guntur revenue village directory), places unmodified downloads into `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/SEQ02_User_Interactive_01/`, and logs SHA-256 sidecars + outcome (`ACQUIRED_BIT_VERIFIED` or `NOT_ACQUIRED`). Never bypass TLS warning on `guntur.ap.gov.in`.
2. **`HUM-DEC-02` (`SEQ-01` Panel Appointment):** Principal Investigator / Supervisor names 4 real individuals (`REV-SLOT-A`, `REV-SLOT-B`, `REV-SLOT-ADJ`, `REV-SLOT-SPEC`) with verified affiliations and 4 signed COI forms for `G.O.4`, `G.O.273`, `G.O.175`, and `G.O.145`.
3. **`HUM-DEC-03` (`SEQ-01` Transcription Execution):** Supervisor signs `AUTH-PROPOSAL-SEQ01` (`legal_transcription_authorized = True` strictly for double-blind visual table transcription — **zero numeric OCR**; `legal_activation_authorized` stays `False`). Reviewer A & B submit independently before Adjudicator resolves differences.
4. **`HUM-DEC-04` (`SEQ-03` Signatory & Recipient Channel Verification):** User & Research Supervisor fill real `[PI/Supervisor Name]`, `[Department & Institute]`, `[Indian Citizen Applicant]` fields and verify inward registry / PIO channels across Wave 1–3 targets without inventing officer details.
5. **`HUM-DEC-05` (`SEQ-03` Explicit Dispatch & Fee Authorization):** User issues explicit itemized written authorization selecting which letters (`LTR_01..12`) and RTIs (`RTI_01..08`) to send and approving any statutory Rs. 10/- RTI or copy fees. Immediately record dispatch reference in the tracking register below.

---

## 5. Receipt-Tracking Register (`SUBMISSION_RECEIPT_TRACKING_REGISTER.csv`)

A 20-row tracking ledger [`SUBMISSION_RECEIPT_TRACKING_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_RECEIPT_TRACKING_REGISTER.csv) (`TRK-LTR_01`..`TRK-LTR_12` and `TRK-RTI_01`..`TRK-RTI_08`) is pre-initialized to `dispatch_status = NOT_SUBMITTED` and `quarantine_or_validation_status = UNAVAILABLE`. For every approved dispatch, the operator logs:
- `signatory_name`, `human_approval_ref`, `submission_date_utc`, `dispatch_or_portal_ref`, `inward_tapal_or_ack_no`, `fee_paid_inr`, `fee_receipt_no`, `sla_due_date` (+30 days statutory under RTI Act Sec. 7(1); +15–21 working days for institutional letters), `followup_1_date`, `followup_2_date`, `response_status`, `received_batch_dir`, `received_sha256`, and `quarantine_or_validation_status`.

---

## 6. Official-Data Intake & Technical Verification Checklist (All 11 Dataset Families + Crosswalks)

Detailed checklist: [`OFFICIAL_DATA_INTAKE_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/OFFICIAL_DATA_INTAKE_CHECKLIST.csv). Summary of mandatory checks inside [`10_Received_Official_Data/`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/10_Received_Official_Data/) before any dataset may leave `RECEIVED_PENDING_VERIFICATION`:

| # | Dataset Family | Dependency Prerequisites | Mandatory Intake, CRS & Quality Checks (`validate_parcel_intake.py` & Specialist Audit) | Mandatory Legal / Scientific Safeguard |
|---|---|---|---|---|
| 1 | **Village Cadastral Polygons & Crosswalk** (`OEA-CAD-01/02`) | `HUM-DEC-01` LGD village roster | Non-empty valid geometry, `EPSG:32644`, unique `village_lgd\|survey_no\|subdiv_no`, `0` interior overlaps `> 1.0 m^2`, `<= 5%` area diff vs recorded extent, inside official boundary | Survey geometry never implies Govt ownership or vacancy |
| 2 | **FMB** (`OEA-CAD-02`) | Verified `OEA-CAD-01` village/survey key | Surveyor seal, extract date, boundary measurements reconcile `<= 5%` with polygon, extract legal *Donka* road width | Pixel road proximity never proves legal ROW without FMB width |
| 3 | **LPM** (`OEA-CAD-02`) | `RTI_01` resurvey status + Survey-to-LPM crosswalk CSV | Verify CORS resurvey village completion, exact `1:1` or documented subdivision split mapping, `0` orphan IDs | Never drop legacy unmatched surveys; retain `PENDING_VERIFICATION` |
| 4 | **ROR-1B** (`OEA-OWN-01`) | `OEA-CAD-01/02` + `GATE-04` CCLA approval | Strict `1:1` `ownership_1to1_linkage` check (`ambiguous_own_rows == 0`), valid revenue year | Strip/quarantine private pattadar PII; non-PII audit only |
| 5 | **Adangal / Pahani** (`OEA-OWN-01/02`) | `OEA-CAD-01` + `LTR_03` Collector endorsement + `ROR-1B` | Signed Tahsildar/CCLA roll, check BSO class (`Sikam`, `Smashan`, `Vanka`, `Donka`, `DKT` -> flag/veto under `LEG-CLS-01`) | *Prabhutva Bhumi* / *Kharij Khata* NEVER equals physical vacancy |
| 6 | **Section 22-A** (`OEA-LEG-01`) | `OEA-CAD-01` survey keys + IGRS release | Clause `22A(1)(a)-(e)` classification check, `registration_1to1_linkage`, SRO jurisdiction check | Partial or missing survey roll stays `PENDING_VERIFICATION` |
| 7 | **EC** (`OEA-LEG-01`) | Shortlisted `OEA-CAD-01` + `ROR-1B` + SRO fee approval | Digitally signed `Form 15/17` PDF, >= 30-year span, query date <= 30 days pre-allotment, extent match | **Clear/Nil EC NEVER proves clear title** (`OEA-LEG-02` still required) |
| 8 | **Flood2024** (`OEA-HAZ-01`) | APSDMA/APSAC MOU & token (`GATE-04`) | `EPSG:32644/4326`, Sept-2024 timestamps, inundation depth units (`m`/`cm`), NoData specs, 18-mandal extent | Missing Flood2024 (`HTTP 499`) NEVER implies zero flood risk |
| 9 | **FTL / MFL** (`OEA-HAZ-02`) | Cross-check vs `11,596` `IND-D04` cells; overlay `OEA-CAD-01` | CE/SE Irrigation seal, closed waterbody/canal polygons, explicit **Indian MSL** benchmark tie | Unverified optical dry tanks stay `PENDING_VERIFICATION` (`LEG-FTL-01`) |
| 10 | **ESZ** (`OEA-ENV-01`) | Clarify vs `S.O. 2632(E)` & `S.O. 4373(E)` | MoEFCC KML/GIS polygons + active Gazette issue + written Uppalapadu ruling | Pre-2022 PDFs NEVER clear `Uppalapadu_ESZ_NOT_VERIFIED` |
| 11 | **Forest** (`OEA-ENV-01`) | APSAC `PROTECTED` grant / DFO release (`GATE-04`) | Sec. 4 vs Sec. 20 Gazette attribute, boundary pillar coordinates, topology vs Stage 9B RF mask | FCA 1980 restrictions remain `INACTIVE_PHYSICAL_ONLY` until certified |
| 12 | **DTM** (`OEA-DEM-01`) | SoI `Form A-1` / NRSC registration; pair with `OEA-HAZ-01/02` | Bare-earth ground classification (`<= 1-5 m`), `EPSG:32644`, certified **Indian MSL** tie & RMSE report | Copernicus DSM (`17.12%` bias, `EPSG:3855`) & aux bands never substitute |

---

## 7. Phase 16 Completion Criteria

Phase 16 (**Collection & Intake**) is complete ONLY when ALL of the following hold simultaneously:
1. `HUM-DEC-01` through `HUM-DEC-05` are signed with real named signatories/operators and zero invented credentials.
2. Every approved request in [`SUBMISSION_PRIORITIZED_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_PRIORITIZED_CHECKLIST.csv) has logged dispatch, fee, and acknowledgment proof in [`SUBMISSION_RECEIPT_TRACKING_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_RECEIPT_TRACKING_REGISTER.csv).
3. Received files pass SHA-256 read-only intake locking inside [`10_Received_Official_Data/`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/10_Received_Official_Data/) and separate supervisor **`GATE-04` (`HUM-DEC-06`)** grants `restricted_access_authorized = True` per batch.
4. Priority `#1` datasets (**`OEA-CAD-01/02` Cadastral Polygons, FMB, LPM & Crosswalk**) pass [`validate_parcel_intake.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/validate_parcel_intake.py) with zero topology/key errors, followed by verified `OEA-OWN`, `OEA-LEG`, `OEA-HAZ`, `OEA-ENV`, and `OEA-DEM` intake checks (`VERIFIED` granted strictly per checked file).
5. **Legal Rules Still Locked:** Legal rules remain `INACTIVE` until `WP14-03` (`HUM-DEC-07`) and qualified human legal review complete — only then may `GATE-05`/`GATE-06` propose `legal_activation_authorized` or `parcel_execution_authorized` upgrades.

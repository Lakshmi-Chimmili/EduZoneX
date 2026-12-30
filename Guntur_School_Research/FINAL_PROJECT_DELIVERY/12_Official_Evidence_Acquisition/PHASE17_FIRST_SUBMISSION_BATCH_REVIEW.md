# Phase 17 — Controlled First Submission Batch Review Package

- **Governance State:** **`DRAFT_PENDING_APPROVAL` — ZERO LETTERS DISPATCHED, ZERO RTIs FILED, ZERO FEES PAID.**
- **Authorization Locks Active:** `restricted_access_authorized = False` | `legal_activation_authorized = False` | `legal_transcription_authorized = False` | `parcel_execution_authorized = False` | `candidate_parcel_generation_authorized = False` | `suitability_scoring_authorized = False` | `WP14-03`–`WP14-09 = PROHIBITED`.
- **Immutable Baselines Preserved:** WebGIS (`13_WebGIS_App/`), Stage 13 (`37/37` / `38/38`), Stage 14 baselines, and IEEE Manuscript (`14_Research_Outputs/06_IEEE_Manuscript/`, `24` files) remain untouched.

---

## 1. Scope & Cross-Register Audit Summary

Inspected the complete contents of [`LTR_01_AP_Survey_Settlements_Land_Records.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_01_AP_Survey_Settlements_Land_Records.md), [`LTR_03_District_Collector_Guntur.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_03_District_Collector_Guntur.md), [`RTI_01_CSSLR_Resurvey_LPM_And_Village_Map_Status.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/RTI_REQUEST_DRAFTS/RTI_01_CSSLR_Resurvey_LPM_And_Village_Map_Status.md), [`S14_Human_Approval_Decisions_Required.csv`](file:///C:/Guntur_School_Research/12_Stage14_Execution/v1/03_QA_Reports/Human_Approval_Bounded_Activity_Package_01/S14_Human_Approval_Decisions_Required.csv), [`SUBMISSION_PRIORITIZED_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_PRIORITIZED_CHECKLIST.csv), and [`SUBMISSION_RECEIPT_TRACKING_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_RECEIPT_TRACKING_REGISTER.csv).

**10 Concrete Findings Logged in [`PHASE17_DOCUMENT_CORRECTION_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/PHASE17_DOCUMENT_CORRECTION_REGISTER.csv):**
- **`COR-P17-01`:** Aligned unsubmitted Batch 1 status label to **`DRAFT_PENDING_APPROVAL`**.
- **`COR-P17-02`:** Flagged blank PI/Supervisor signatory, HoD forwarding officer, applicant, and date placeholders requiring `HUM-DEC-04` human entry (zero fabricated contacts).
- **`COR-P17-03`:** Separated State CSS&LR HQ vs District Survey Office (Guntur) dual-addressee line in `LTR_01`; verified postal/tapal destination still required under `HUM-DEC-04`.
- **`COR-P17-04`:** Refined reorganization citation from bundled `G.O.186/187/188` to precise **`G.O.Ms.No.186` dt. `02.04.2022` for Guntur (`18` mandals)** (noting `187` Bapatla / `188` Palnadu and pending Gazette `485` primary check).
- **`COR-P17-05`:** Resolved `LTR_03 -> LTR_01` endorsement dependency (explicit `Option A: Enclose LTR_03 Collector Endorsement` vs `Option B: HoD Forwarding Only`) and removed out-of-scope instruction telling CSS&LR to contact SoI.
- **`COR-P17-06`:** Added explicit **expired-TLS warning** (`SC14-P1-02`) on `https://guntur.ap.gov.in/` (physical Collectorate tapal / e-Office route only) and narrowed initial `LTR_03` scope to umbrella permission + Gazette `485`/village roster + survey/revenue forwarding (reserving parcel-level dispute checks for verified candidate surveys).
- **`COR-P17-07`:** Removed incorrect Central RTI URL (`rtionline.gov.in`) from AP State `RTI_01` (`https://rtionline.ap.gov.in/` only).
- **`COR-P17-08`:** Separated bundled dual PIO target (`CSS&LR` vs `AD Survey Guntur`) into single-PIO filing (`Sec. 6(1)`) and narrowed Item 2 cleanly to *public fee circulars and procedures* (`Sec. 8(1)(j)` safe).
- **`COR-P17-09`:** Added explicit numbered `Enclosures:` blocks to `LTR_03` and `LTR_01`.
- **`COR-P17-10`:** Documented Batch 1 (`LTR_03`, `LTR_01`, `RTI_01`) focus while leaving all remaining 17 requests (`LTR_02`, `LTR_04`–`LTR_12`, `RTI_02`–`RTI_08`) in their approved Wave 1–3 priority order.

---

## 2. Final Human-Readable Review Batch (`DRAFT_PENDING_APPROVAL`)

Clean corrected standalone review copies ready for user sign-off are stored in [`15_Phase17_First_Submission_Batch/`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/):

| Batch Order | Request ID | Authority & Pathway | Corrected Review Copy | Pending Human Action (`PHASE17_HUMAN_APPROVAL_CHECKLIST.csv`) |
|---|---|---|---|---|
| **1A** | **`LTR_03`** | District Collector & Magistrate, Guntur (`REQUIRES_INSTITUTIONAL_AUTHORIZATION` — Physical Inward Tapal / e-Office) | [`LTR_03_District_Collector_Guntur_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md) | Enter PI/Supervisor & HoD details (`P17-APP-01`), attach 4 enclosures, sign & approve dispatch (`P17-APP-03`). |
| **1B** | **`LTR_01`** | CSS&LR / AD Survey & Land Records, Guntur (`REQUIRES_INSTITUTIONAL_AUTHORIZATION` — HoD + Collector Endorsement) | [`LTR_01_CSSLR_Cadastral_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_01_CSSLR_Cadastral_REVIEW_COPY.md) | Choose State CSS&LR vs District Survey address, select `Option A` (`LTR_03` attached) or `Option B`, sign & approve (`P17-APP-04`). |
| **1C** | **`RTI_01`** | Single State PIO: AD Survey Guntur (`rtionline.ap.gov.in`) *(or CSS&LR State PIO)* (`CAN_SUBMIT_DIRECTLY_BY_USER_POST_APPROVAL`) | [`RTI_01_CSSLR_Resurvey_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/RTI_01_CSSLR_Resurvey_REVIEW_COPY.md) | Fill Indian Citizen applicant details, confirm single PIO target, approve **Rs. 10/-** fee (`P17-APP-05`). |

*Note:* Recommended companion user action **`HUM-DEC-01` (`SEQ-02` CAPTCHA sessions on `lgdirectory.gov.in` & `apegazette.cgg.gov.in`)** is tracked alongside Batch 1 (`P17-APP-02`) to supply `LGD-2026` village codes & Gazettes `485/486/487` cleanly without bypassing CAPTCHAs.

---

## 3. Prioritized Cadastral Evidence Targets (`PHASE17_CADASTRAL_EVIDENCE_RECEIPT_REGISTER.csv`)

All **7** foundational cadastral evidence items stay `NOT_RECEIVED` until official release, immutable archival in `10_Received_Official_Data/`, SHA-256 verification, and `RECEIVED_PENDING_VERIFICATION` -> [`validate_parcel_intake.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/validate_parcel_intake.py) checks:
1. `CAD-REC-01` — Official Village Cadastral Boundaries (18 Guntur Mandals)
2. `CAD-REC-02` — Survey Number & Subdivision Number Polygons
3. `CAD-REC-03` — FMB Sketches, Measurements & Public *Donka* Widths
4. `CAD-REC-04` — LPM Polygons & Village CORS Resurvey Completion Records
5. `CAD-REC-05` — Official Survey-Number / Subdivision-to-LPM Crosswalk
6. `CAD-REC-06` — Official Village & Mandal Identifiers (`LGD-2026`, Census & Gazette `485`)
7. `CAD-REC-07` — Parcel Area (`recorded_area_ha`) & CRS / Geodetic Metadata (`EPSG:32644` / `4326`)

---

## 4. Remaining Queue (`P3`–`P20` — Preserved in Existing Wave Order)

All remaining **17** items in [`SUBMISSION_PRIORITIZED_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_PRIORITIZED_CHECKLIST.csv) remain untouched in their Wave 1–3 priority order:
- **Wave 1 / 1B Remainder:** `LTR_02` (`P3`, CCLA), `LTR_06` (`P4`, IGRS), `LTR_11` (`P5`, DEO/Samagra Shiksha), `RTI_02` (`P7`, CCLA), `RTI_06` (`P8`, IGRS).
- **Wave 2 (Env / Hazard / Zoning / DTM):** `LTR_08` (`P9`), `LTR_07` (`P10`), `LTR_09` (`P11`), `LTR_10` (`P12`), `LTR_12` (`P13`), `RTI_03` (`P14`), `RTI_04` (`P15`), `RTI_05` (`P16`), `RTI_08` (`P17`).
- **Wave 3 (Gated Revenue / Backup):** `LTR_04` (`P18`, RDOs — gated by `LTR_03`), `LTR_05` (`P19`, 18 Tahsildars — gated by `LTR_03` & `LTR_04`), `RTI_07` (`P20`, DEO backup).

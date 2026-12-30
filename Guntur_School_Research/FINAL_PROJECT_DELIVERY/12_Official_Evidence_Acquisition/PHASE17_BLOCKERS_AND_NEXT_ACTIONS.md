# Phase 17 — Blockers & Next Actions (Human Approval Gate Before External Submission)

> **HARD STOP FOR HUMAN APPROVAL:** Per Phase 17 governance controls, **NO external letter has been dispatched, NO RTI has been filed, and NO fee has been paid.** Execution is paused at the human sign-off gate.

---

## 1. Current Blocking Items Before Batch 1 Can Be Submitted

| Blocker ID | Affected Target | Exact Missing Input / Governance Gate | Why It Blocks Now |
|---|---|---|---|
| **BLK-P17-01** | `LTR_03`, `LTR_01` | Named PI / Research Supervisor, Head of Department forwarding officer, verified institutional email/phone/address, and official institutional forwarding cover letter (`HUM-DEC-04`). | Letters carry `[NAME...]`, `[INSTITUTION...]`, and `[SIGNATURE]` placeholders; institutional details cannot be invented. |
| **BLK-P17-02** | `LTR_01` | Selection of verified postal/e-Office destination between State CSS&LR Head Office vs District Survey & Land Records Office (Collectorate Compound, Guntur - 522004), plus choice of **Option A** (wait for `LTR_03` Collector endorsement) vs **Option B** (dispatch concurrently). | Ensures tapal/registered post reaches the exact custodian responsible for 18-mandal vector shapefiles, FMBs, LPMs, and Survey-to-LPM crosswalks. |
| **BLK-P17-03** | `RTI_01` | Named Indian Citizen Applicant (postal address/contact), choice of **single PIO** (`AD Survey & Land Records, Guntur` recommended first via `https://rtionline.ap.gov.in/`, or separate `CSS&LR State PIO`), and explicit authorization to pay **Rs. 10/-** (or attach valid BPL proof). | RTI Act 2005 Sec. 6(1) requires one named citizen applicant and single public authority per Rs. 10/- filing. |
| **BLK-P17-04** | `LTR_03`, `LTR_01`, `RTI_01` | Explicit written user/supervisor sign-off (`HUM-DEC-05` / [`PHASE17_HUMAN_APPROVAL_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/PHASE17_HUMAN_APPROVAL_CHECKLIST.csv)) authorizing external transmission. | Mandatory governance rule: zero autonomous submission or fee payment. |
| **BLK-P17-05** | `SEQ-02` (`HUM-DEC-01`) | User-operated visible browser session for `apegazette.cgg.gov.in` (Gazettes `485/486/487`, `G.O.120`) and `lgdirectory.gov.in` (`LGD-2026` 18-mandal village roster). | Portals use visual CAPTCHAs that only a human operator may solve (`SC14-P1-03`); needed to verify Village LGD keys for `CAD-REC-06`. |
| **BLK-P17-06** | `guntur.ap.gov.in` | Expired HTTPS TLS certificate on `https://guntur.ap.gov.in/` (logged under `SC14-P1-02`). | Blocks automated/online district portal download; `LTR_03` must go physically/via e-Office to Collectorate Inward Registry, Collectorate Compound, Guntur - 522004. |

---

## 2. Exact Next Actions Required From User / Human Supervisor

To proceed cleanly without breaking any scientific or governance guard, provide explicit approval & inputs on the items below:

1. **Supply `HUM-DEC-04` Signatory & Recipient Details (`P17-APP-01`):**
   - PI / Research Supervisor Name, Designation, Department & Institute Address, Official Email, Phone
   - Head of Department (Forwarding Signatory) Name & Title
   - Indian Citizen Applicant Name & Address (for `RTI_01`) + fee eligibility (Rs. 10/- vs BPL exemption)
   - Preferred `LTR_01` addressee/route: `Option A` (`LTR_03` first -> attach Collector endorsement to `LTR_01`) vs `Option B` (`LTR_03` and `LTR_01` sent concurrently)
   - Preferred `RTI_01` single PIO: `AD Survey & Land Records, Guntur` (district village resurvey status & FMB norms) vs `CSS&LR State PIO` (or both as two Rs. 10/- filings)
2. **Sign Explicit Approval in [`PHASE17_HUMAN_APPROVAL_CHECKLIST.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/PHASE17_HUMAN_APPROVAL_CHECKLIST.csv) (`HUM-DEC-05`):**
   - Authorize printing/filing of [`LTR_03`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md), [`LTR_01`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_01_CSSLR_Cadastral_REVIEW_COPY.md), and [`RTI_01`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/RTI_01_CSSLR_Resurvey_REVIEW_COPY.md) + statutory Rs. 10/- fee. *(Note: Future CSS&LR copy/vector charges upon demand notice will remain subject to separate user fee approval.)*
3. **Optional Immediate Parallel Action (`HUM-DEC-01`):**
   - Run visible browser CAPTCHA downloads on `https://lgdirectory.gov.in/` and `https://apegazette.cgg.gov.in/` and save unmodified files to `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/SEQ02_User_Interactive_01/` for SHA-256 receipt logging.
4. **Post-Submission Logging:**
   - Once you submit Batch 1, provide inward tapal diary numbers, portal acknowledgment IDs, and dispatch timestamps so [`SUBMISSION_RECEIPT_TRACKING_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_RECEIPT_TRACKING_REGISTER.csv) (`TRK-LTR_03`, `TRK-LTR_01`, `TRK-RTI_01`) can be updated from `NOT_SUBMITTED` to active SLA tracking.
5. **Post-Receipt Cadastral Intake (`WP14-01/02` + `GATE-04`):**
   - Any released cadastral files will be stored read-only in [`10_Received_Official_Data/`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/10_Received_Official_Data/), SHA-256 hashed into [`PHASE17_CADASTRAL_EVIDENCE_RECEIPT_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/PHASE17_CADASTRAL_EVIDENCE_RECEIPT_REGISTER.csv) as **`RECEIVED_PENDING_VERIFICATION`**, and validated using [`validate_parcel_intake.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/validate_parcel_intake.py) — keeping all `12` legal rules **`INACTIVE`** until `WP14-03` (`HUM-DEC-07`).

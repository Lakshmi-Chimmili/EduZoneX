# Phase 17 — Final Pre-Submission Readiness & Evidence Acquisition Procedure

- **Stop Condition Active:** **AWAITING EXPLICIT HUMAN APPROVAL AND OFFICIAL EVIDENCE RECEIPT.**
- **Document Status Across Batch 1 (`LTR_03`, `LTR_01`, `RTI_01`):** **`DRAFT_PENDING_APPROVAL`** — zero signatures, zero emails/dispatches, zero fee payments, zero portal submissions executed.
- **Comparator Engine Status:** **DORMANT** ([`compare_cadastral_vs_baseline.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/compare_cadastral_vs_baseline.py) tested on synthetic cases only; will run strictly against approved received CSS&LR/competent-authority evidence).
- **Governance & Baseline Locks:** `legal_activation_authorized = False`, `restricted_access_authorized = False`, `parcel_execution_authorized = False`, `candidate_parcel_generation_authorized = False`, `suitability_scoring_authorized = False`, `WP14-03`–`WP14-09 = PROHIBITED`. Track-1 Stage 1–14 baselines, WebGIS (`13_WebGIS_App/`), and IEEE manuscript (`14_Research_Outputs/06_IEEE_Manuscript/`, `24` files) remain frozen and unmodified.

---

## 1. Frozen Phase 17 Baseline & Draft Checksums (Cryptographic Freeze)

All boundary reconciliation reports, comparator code/tests, and Batch 1 drafts are **frozen** at the exact SHA-256 digests below:

| Artifact Category | Frozen File Path (Relative to `15_Official_Evidence_Acquisition/`) | SHA-256 |
|---|---|---|
| **Reconciliation Report** | [`GUNTUR_BOUNDARY_AREA_RECONCILIATION.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/GUNTUR_BOUNDARY_AREA_RECONCILIATION.md) | `86e862cd3397f6d78a7cffd5e44838666dc1f17fc7ad378344dec066e41a81f6` |
| **Source & Mandal Comparison** | [`GUNTUR_BOUNDARY_SOURCE_COMPARISON.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/GUNTUR_BOUNDARY_SOURCE_COMPARISON.csv) | `c2316927d1fd8b7c67fe1d41ae2081d7e8e900a03bba10fad50848c5667a3b80` |
| **Geometry/CRS Validation** | [`GUNTUR_BOUNDARY_VALIDATION_REPORT.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/GUNTUR_BOUNDARY_VALIDATION_REPORT.md) | `1e90d8c60326e0d9dfa89a8e1703c0de2999efdadc6494eee6fed941f50537ae` |
| **Disposition Record** | [`PHASE17_BOUNDARY_RECONCILIATION_DISPOSITION.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/PHASE17_BOUNDARY_RECONCILIATION_DISPOSITION.md) | `429dc227488f3a210880e5659a1aab628b4769ae0defe348be4ec2cf23be8191` |
| **Boundary Comparator** *(Dormant)* | [`11_Evidence_Validation/compare_cadastral_vs_baseline.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/compare_cadastral_vs_baseline.py) | `2bde2f1434dac220016912090db6aa8893e59c173cf978c9516f193527794b96` |
| **Comparator Unit Tests** | [`11_Evidence_Validation/test_boundary_comparator.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/test_boundary_comparator.py) | `882ee0d3ee4efffbc3fceac23f8e0c6e3b226f0eea97b557ad19ede497ed2996` |
| **Parcel Intake Validator** | [`11_Evidence_Validation/validate_parcel_intake.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/validate_parcel_intake.py) | `835c19da14d5567f1d0c23e26ce7d0152fbcb34dccd78321339a8b8c5288b87b` |
| **Intake Unit Tests** | [`11_Evidence_Validation/test_parcel_intake.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/test_parcel_intake.py) | `04ba6d8aeb15dbda09712fa92f1fbc07dce73cc98baccc4e2aa0f7bd75c2f6dc` |
| **Draft Request `LTR_03`** | [`15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md) | `22f2cb7f77cc2c053bff9716a253ba9875ecd6f68fa94bffac498a354ebaee74` |
| **Draft Request `LTR_01`** | [`15_Phase17_First_Submission_Batch/LTR_01_CSSLR_Cadastral_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_01_CSSLR_Cadastral_REVIEW_COPY.md) | `2f0887cc1d7bda246f56b5f2429ab83dcd66158183263007ff12708625537352` |
| **Draft RTI `RTI_01`** | [`15_Phase17_First_Submission_Batch/RTI_01_CSSLR_Resurvey_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/RTI_01_CSSLR_Resurvey_REVIEW_COPY.md) | `b7c5dde4f920082868f845ce4dd9e86fb45dad63bcbe0eedd05728343b2ab3e4` |
| **Review Correction Log** | [`15_Phase17_First_Submission_Batch/PHASE17_REVIEW_COPY_CORRECTION_LOG.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/PHASE17_REVIEW_COPY_CORRECTION_LOG.md) | `2a5d6bcd0221fc6b961678af72b76851225e8b100766a7a99e815bee475d2845` |

---

## 2. Final Content-Only Review of `LTR_03` and `LTR_01`

### A. [`LTR_03_District_Collector_Guntur_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md) (`48` lines)
- **Recipient Designation:** Clear and concrete (`The District Collector & Magistrate, Guntur District, Collectorate Compound, Guntur - 522004`); explicitly directs delivery to physical Inward Registry / Collectorate e-Office and warns against bypassing TLS on `https://guntur.ap.gov.in/`.
- **Factual Accuracy & Boundary Consistency:** Verified clean. Distinguishes **`2,416.0565 km²` (`EPSG:32644` UTM 44N)** and **`2,417.7844 km²` (WGS 84 Geodesic)**, retains the **`29.2156 km²`** external residual (`2,447 km²` / `2,443 km²`) as `UNRESOLVED_PENDING_OFFICIAL_EVIDENCE`, preserves **Thullur** and **Tadepalle** riverine/*lanka* hypotheses cleanly, cites `G.O.Ms.No.186` dt. `02.04.2022`, prioritizes the `18`-mandal village roster + Gazette No. `485`, limits Collectorate endorsement to administrative forwarding/coordination, and scopes BSO 24 strictly to existing published guidance.
- **Attachments / Enclosures (`Lines 37–41`):** `4` listed items; before physical printing, attach printed HoD letter, researcher institutional ID, 1-page Track-1 Methodology Brief (`2,416.0565 km²` / `2,417.7844 km²`), and provisional `18`-mandal LGD table.
- **Placeholders Remaining (`DRAFT_PENDING_APPROVAL`):** `[PI / RESEARCH SUPERVISOR...]`, `[DEPARTMENT & INSTITUTION...]`, `[HEAD OF DEPARTMENT...]`, `[YYYY-MM-DD]`, `[ATTACHED UPON HUM-DEC-04]` (Enclosures 1–2), and `[SIGNATURE]` (`Lines 8–11, 38–39, 47–48`).

### B. [`LTR_01_CSSLR_Cadastral_REVIEW_COPY.md`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_01_CSSLR_Cadastral_REVIEW_COPY.md) (`58` lines)
- **Recipient Designation:** Splits State Head of Department (`Commissioner of Survey, Settlements & Land Records (CSS&LR), Govt. of AP`, **requires verified State HQ street/e-Office address under `HUM-DEC-04`**) from District Office (`Assistant Director, District Survey & Land Records Office, Collectorate Compound, Guntur - 522004`, confirm exact local room/designation).
- **Factual Accuracy & Boundary Consistency:** Verified clean. Preserves dual area wording (`2,416.0565 km²` UTM 44N / `2,417.7844 km²` WGS 84 Geodesic; external residual retained unresolved), retains all `5` cadastral components, separates public road / *Donka* measurement extracts (Item 6), treats Survey-to-LPM crosswalk as an existence inquiry (Item 5), accepts phased delivery and native formats/original CRS with transformation metadata, computes SHA-256 locally, and removes the blanket portal claim (`Line 9`).
- **Attachments / Enclosures (`Lines 47–51`):** `4` listed items; user must select `Option A` (`LTR_03` endorsement enclosed) vs `Option B` (`HoD` forwarding concurrently), plus print Target Schema sheet (`village_lgd`, `survey_no`, `subdiv_no`, `recorded_area_ha`, native CRS preservation) and signed non-PII Data Protection Undertaking.
- **Placeholders Remaining (`DRAFT_PENDING_APPROVAL`):** `[VERIFIED POSTAL / E-OFFICE ADDRESS]`, `[PI / RESEARCH SUPERVISOR...]`, `[DEPARTMENT & INSTITUTION...]`, `[YYYY-MM-DD]`, `[INSERT]` (`Option A`), `[ATTACHED UPON HUM-DEC-04]`, and `[SIGNATURE]` (`Lines 4, 7–8, 10–12, 44, 48–49, 57–58`).

---

## 3. Concise Human Approval Sheet (Required Before Any External Action)

| Approval Item | Action Required From Human / Signatory | Exact Decision Needed (`Check One / Fill`) | Required Signatures / Enclosures |
|---|---|---|---|
| **1. `HUM-DEC-04` Identity & Address Block** | Fill PI/Supervisor Name, Designation, Dept/Institute Address, Email, Phone; HoD Forwarding Officer; verified CSS&LR State HQ / Guntur Survey postal channel; Indian Citizen applicant details (for `RTI_01`). | `[ ] Completed on clean print copies` | Research PI + HoD Forwarding Officer |
| **2. Study-Area Disclosure Acceptance** | Confirm use of frozen Track-1 wording (`2,416.0565 km²` UTM / `2,417.7844 km²` Geodesic; `2,447`/`2,443 km²` retained unresolved) inside `LTR_03` & `LTR_01`. | `[ ] Accepted as drafted` | Research Supervisor |
| **3. `LTR_03` Dispatch Approval (`Priority 1`)** | Approve physical / e-Office submission of `LTR_03` to Collectorate Inward Registry, Guntur - `522004`. | `[ ] APPROVE   [ ] HOLD   [ ] REVISE` | HoD Forwarding + PI Signature (`HUM-DEC-05`) |
| **4. `LTR_01` Route & Dispatch Approval** | Select dispatching route for CSS&LR / AD Survey Guntur and authorize mailing (`no fee paid upfront`; statutory copy demand notices come back for separate approval). | `[ ] Option A (Post-LTR_03 Endorsement)`<br>`[ ] Option B (Concurrent w/ HoD Letter)`<br>`[ ] HOLD` | HoD Forwarding + PI Signature (`HUM-DEC-05`) |
| **5. `RTI_01` Target PIO & ₹10 Fee Approval** | Select single AP State PIO (`AD Survey Guntur` [Recommended] vs `CSS&LR State PIO`, or authorize two separate ₹10 filings via `rtionline.ap.gov.in`) and confirm live portal fee. | `[ ] AD Survey Guntur (₹10 subject to portal)`<br>`[ ] Separate CSS&LR State PIO`<br>`[ ] HOLD` | Indian Citizen Applicant (`HUM-DEC-05`) |
| **6. Optional `HUM-DEC-01` User Browser CAPTCHA** | Approve user visible browser downloads of `lgdirectory.gov.in` (`LGD-2026`) & `apegazette.cgg.gov.in` (Gazettes `485/486/487`, `G.O.120`). | `[ ] SCHEDULE USER SESSION   [ ] DEFER` | Browser Operator + Supervisor (`SEQ-02`) |

---

## 4. Exact Next Institutional Actions & Post-Receipt Procedure

1. **Upon Human Sign-Off:** User fills placeholders on clean copies of `LTR_03`, `LTR_01`, and `RTI_01`, executes approved dispatches/filings, pays any approved statutory ₹10 RTI fee on `https://rtionline.ap.gov.in/` (after confirming live portal fee), and logs dispatch dates, tapal/ack numbers, and SLA due dates into [`SUBMISSION_RECEIPT_TRACKING_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/14_Collection_Execution_Plan/SUBMISSION_RECEIPT_TRACKING_REGISTER.csv).
2. **Upon Receipt of Official Evidence (`GATE-04` / `HUM-DEC-06` Where Restricted):**
   - Archive original received files strictly **read-only** inside a dated batch folder under [`10_Received_Official_Data/`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/10_Received_Official_Data/).
   - Record **source authority, receipt date (UTC), official reference number, native CRS, village identifiers, and computed `SHA-256` digest** in [`PHASE17_CADASTRAL_EVIDENCE_RECEIPT_REGISTER.csv`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/PHASE17_CADASTRAL_EVIDENCE_RECEIPT_REGISTER.csv) marked **`RECEIVED_PENDING_VERIFICATION`**.
   - Execute dormant [`compare_cadastral_vs_baseline.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/compare_cadastral_vs_baseline.py) and [`validate_parcel_intake.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/validate_parcel_intake.py) ONLY on approved received files; retain all unmatched, ambiguous, invalid, or conflicting records (including river/*lanka* discrepancies) explicitly for human review without geometric guessing.
   - Maintain strict separation: **never infer ownership, legal availability, or parcel feasibility from geometric comparison**, keep all `12` legal rules **`INACTIVE`**, and keep candidate parcel generation, suitability scoring, and Track-1 edits prohibited until formal downstream authorizations.

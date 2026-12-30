# Stage 14 — `SEQ-01` Visual Review & Dual-Transcription Protocol (`AUTH-PROPOSAL-SEQ01`)

- **Prepared (UTC):** `2026-12-11T18:05:06.728414+00:00`
- **Authorization Status:** **`PROPOSED_NOT_ACTIVATED` (`legal_transcription_authorized = FALSE`, `legal_activation_authorized = FALSE`)**
- **Target Work Package Scope:** Bounded `WP14-02` Technical Source Validation Sub-track A ONLY (strictly separate from `WP14-03` legal interpretation).

---

## 1. Covered Immutable Source Scans (`6` Verified PDFs / `4` APBR Orders)

All SHA-256 digests below were re-verified directly against on-disk raw intake files before issuing this protocol:

| Scan ID | Order Identity | Raw Intake Path | Size | Pages | Verified SHA-256 | Provenance |
|---|---|---|---:|---:|---|---|
| `GO-4` | `G.O.Ms.No.4 (09.01.2025, Gazette 10.01.2025) — APBR 2017 6th Amendments` | `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Public_Increment_02/GOVT_ORDERS/INC02_GO_4__DTCP_AP__GO_Ms_No_4_Native_Check__2025-01-09.pdf` | `1,062,382` B | `15` | `54a0ebe4f2976cff8da1ed8ad75aa9a3c3262415d1852f0615367a5535976acb` | `DTCP AP / bit-identical to Stage 12A GO_Ms_No_4 scan` |
| `GO-273` | `G.O.Ms.No.273 (19.12.2025, Gazette 19.12.2025) — APBR 2017 9th Amendments` | `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Public_Increment_02/GOVT_ORDERS/INC02_GO_273__DTCP_AP__GO_Ms_No_273_Native_Check__2025-12-19.pdf` | `4,065,924` B | `17` | `ad9bfac951a90ce14dc2967386b3518994d5050b60f8ad0a19141beec133e07a` | `DTCP AP / bit-identical to Stage 12A GO_Ms_No_273 scan` |
| `GO-175-GOIR` | `G.O.Ms.No.175 (10.11.2022) — APBR 2017 4th Amendments (GOIR Scan)` | `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Activity_A_01/ACTA_GO_175__GOIR_MAUD__GO_Ms_No_175__2022-11-10.pdf` | `522,706` B | `10` | `d633d46e930ba67f9acb8796f59c7097eb5b8d6da25c611514135501a1012ef9` | `goir.ap.gov.in dgo.ashx?gid=491278` |
| `GO-175-DTCP` | `G.O.Ms.No.175 (10.11.2022) — APBR 2017 4th Amendments (DTCP Gazette Scan)` | `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Activity_A_01/ACTA_GO_175__MAUD_DTCP__GO_Ms_No_175__2022-11-10.pdf` | `3,113,757` B | `8` | `773f6ad61d2dc4261682c4d4a2d30725fde5e16a320c11915167a8dedb8357f2` | `dtcp.ap.gov.in/.../YIFYLVrc.pdf` |
| `GO-145-GOIR` | `G.O.Ms.No.145 (23.11.2023) — APBR 2017 5th Amendments (GOIR Scan)` | `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Activity_A_01/ACTA_GO_145__GOIR_MAUD__GO_Ms_No_145__2023-11-23.pdf` | `972,598` B | `8` | `3c898f919323e44a8c3b9d34b8355666d284ed23bf1442b1fe3499eeb79d8dcb` | `goir.ap.gov.in dgo.ashx?gid=495168` |
| `GO-145-DTCP` | `G.O.Ms.No.145 (23.11.2023 primary / DTCP HTML typo 23-12-2023) — APBR 2017 5th Amendments (DTCP Scan)` | `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Activity_A_01/ACTA_GO_145__MAUD_DTCP__GO_Ms_No_145__2023-12-23.pdf` | `1,028,212` B | `8` | `634c435e24893cff297c956e653224f977556219d4e08af764f9e7d14f4d1642` | `dtcp.ap.gov.in/.../Kk8ChXif.pdf` |

---

## 2. Strict Separation: Visual Transcription (`WP14-02`) vs. Legal Interpretation (`WP14-03`)

- **`SEQ-01` (`WP14-02`) Scope:** Verbatim visual reading of printed words, clause numbers, rule headings, table cell numbers, footnotes, and publication dates directly from lossless page renders of the `6` immutable scans above.
- **Strictly Excluded (`WP14-03` Prohibited):** Interpreting statutory applicability across APCRDA vs ULB vs GP boundaries, determining whether `G.O.120` legally supersedes `G.O.20`, encoding statutory setbacks into GIS buffers, altering `legal_rule_status` (stays `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`), or resolving `AUD-CLO-01` outside controlled `WP14-03`.

---

## 3. Reviewer Structure, Qualifications & Conflict-of-Interest (COI)

Defined in `S14_SEQ01_Reviewer_Appointment_Proposal.csv` (`4` pending slots — zero persons pre-assigned):
1. **`REV-SLOT-A` (Transcriber A)** & **`REV-SLOT-B` (Transcriber B):** Two independent analysts transcribing `G.O.4` (`pp. 1–15`, focusing on `pp. 9, 12` Table 18 & Rule 167) and `G.O.273` (`pp. 1–17`, focusing on `pp. 5, 6, 8, 9, 11, 15` Tables 14/17/18) under strict blind isolation. Automated numeric OCR (`WinRT`, `Tesseract`, or LLM table scraping) is **prohibited (`SC14-P1-06`)**.
2. **`REV-SLOT-ADJ` (Independent Third Adjudicator):** Compares locked submissions from `A` and `B`, inspects source renders for every disagreement or uncertainty flag, and produces the final reconciled transcript or `AMBIGUOUS_SCAN_HOLD`.
3. **`REV-SLOT-SPEC` (Specialist Visual Reviewer):** Performs page-by-page visual inspection & verbatim summary of `G.O.175` (`GOIR 10 pp.` vs `DTCP 8 pp.`) and `G.O.145` (`8 pp.`, verifying primary scan date `23.11.2023` against DTCP index typo `23-12-2023`), without activating rules.
- **Mandatory COI Declaration:** Every appointee must sign an independence & non-conflict declaration confirming zero undisclosed interest in Guntur school-land parcels and zero prior sharing of draft transcripts.

---

## 4. Required Page-Level Records & Source Preservation

1. **Original Scan Custody:** Read-only access only (`INC02_Raw_Intake` & `ACTA01_Raw_Intake` SHA-256 manifests remain immutable).
2. **Required Output Schemas (Upon Future Authorization Only):**
   - `page_transcription_record.csv`: `doc_id`, `raw_sha256`, `page_number`, `rule_or_table_ref`, `row_key`, `col_key`, `verbatim_cell_value`, `reviewer_id`, `uncertainty_flag` (`CLEAR` / `BLURRED` / `ILLEGIBLE`), `transcription_timestamp_utc`.
   - `discrepancy_and_adjudication_log.csv`: `diff_id`, `doc_id`, `page_number`, `cell_ref`, `reviewer_a_value`, `reviewer_b_value`, `diff_flag`, `adjudicator_decision` (`RESOLVED_A`, `RESOLVED_B`, `VERIFIED_BOTH_CORRECTION`, or `AMBIGUOUS_SCAN_HOLD`), `adjudicator_rationale`, `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.

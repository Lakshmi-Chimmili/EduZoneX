# Stage 14 — Legal Transcription Governance & Reviewer Protocol (`G.O.4` & `G.O.273`)

- **Proposal ID:** `S14-PHASE1-SUPERVISOR-DECISION-PACKAGE-01` (`Activity C`)
- **Prepared (UTC):** `2026-12-11T16:52:03.794987+00:00`
- **Execution Status:** **PROPOSAL / GOVERNANCE PROTOCOL ONLY — ZERO TRANSCRIPTION EXECUTED**
- **Mandatory Legal Lock:** `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`
- **`G.O.Ms.No.20` Status Lock:** **`TECHNICALLY_VERIFIED — LEGAL_STATUS_REQUIRES_CONFIRMATION`** *(per Clarification Audit Check A; live `G.O.120` recital remains legally unconfirmed until `WP14-03`)*

---

## 1. Covered Scanned Primary Instruments & Immutable Input Hashes

1. **`G.O.Ms.No.4` (`MA&UD (M) Dept.`, dated `09-01-2025`, Gazette `10-01-2025`, `15` image-only pages):**
   - Stage 12A / DTCP-parity scan hash: `54a0ebe4f2976cff8da1ed8ad75aa9a3c3262415d1852f0615367a5535976acb` (`1,062,382` B; `0` embedded text chars; bit-identical across Stage 12A `GO_Ms_No_4_2025_01_09_Building_Rules_Amendments.pdf` and `INC02-GO-4`).
   - **Mandatory Target Source Pages:** Pages **`9`** and **`12`** (including `Table 18` institutional/educational setbacks & `Rule 167` — plus full page-by-page verification of any embedded numeric rule tables across pp. `1–15`).
2. **`G.O.Ms.No.273` (`MA&UD (M) Dept.`, dated `19-12-2025`, Gazette `19-12-2025`, `17` image-only pages):**
   - Stage 12A / DTCP-parity scan hash: `ad9bfac951a90ce14dc2967386b3518994d5050b60f8ad0a19141beec133e07a` (`4,065,924` B; `0` embedded text chars; bit-identical across Stage 12A `GO_Ms_No_273_2025_12_19_Building_Rules_Amendments.pdf` and `INC02-GO-273`).
   - **Mandatory Target Source Pages:** Pages **`5, 6, 8, 9, 11, 15`** (including merged `Table 14`, `Table 17`, `Table 18`, High-Rise `>= 24m` & `Rule 54(3)(b)` provisions — plus full page audit across pp. `1–17`).

---

## 2. Required Roles, Qualifications & Independence (`DEC-S14-P1-04`)

| Role Slot | Appointment Status | Required Qualifications | Strict Independence Rule |
|---|---|---|---|
| **Reviewer A** | `[PENDING_SUPERVISOR_APPOINTMENT]` | Urban planning / municipal law researcher or senior technical analyst experienced in reading scanned Indian AP Gazette tabular layouts | Must inspect raw scan renders & produce signed Transcription A completely isolated from Reviewer B's output until blind lock. |
| **Reviewer B** | `[PENDING_SUPERVISOR_APPOINTMENT]` | Separate technical/legal analyst (distinct individual from Reviewer A) | Must work independently with zero access to Reviewer A's workbook/CSV prior to third-party diffing. |
| **Independent 3rd Adjudicator** | `[PENDING_SUPERVISOR_APPOINTMENT]` | Supervisor or senior AP urban/building-rule legal specialist independent of both Reviewers A & B | Resolves all cell diffs by direct visual inspection of original rendered scan images and signs adjudication log. |

---

## 3. Mandatory Method, Validation & Audit Trail Controls

1. **Automated OCR Numeric Parsing Prohibited (`SC14-P1-06`):** Running OCR (e.g., WinRT/Tesseract/LLM numeric table auto-extraction) to populate rule values is strictly banned. All table cells, headers, merged column spans, decimal points, `%` signs, road-width thresholds, and footnote qualifiers must be visually transcribed by Reviewers A and B.
2. **Source-Page Traceability:** Every transcribed table row and clause must record: `go_number`, `go_date`, `scan_sha256`, `pdf_page_number`, `rule_or_table_id`, `row_label`, `col_header`, `reviewer_a_value`, `reviewer_b_value`, `diff_flag`, `adjudicated_value`, `adjudicator_note`, and `footnote_scope`.
3. **Table & Numeric Validation:** Check merged cell alignment (`rowspan`/`colspan` fidelity), explicit units (`m`, `sq.m`, `%`, floors), exact comparator tokens (`<`, `<=`, `>=`), footnote exceptions, and zero silent rounding/gap-filling.
4. **Disagreement Resolution:** Automated diff flags every character/numeric discrepancy between Reviewer A and B (`diff_flag = TRUE`); the Independent 3rd Adjudicator inspects the raw page render alongside both entries and records a binding resolution reason (`AMBIGUOUS_SCAN_HOLD` if ink/scan resolution is unreadable).
5. **Immutable Hash Preservation & Non-Activation:** Original raw PDFs and extracted page PNG/TIFF renders are hashed pre- and post-transcription (`0` mutations allowed). Completed adjudication certifies *verbatim textual fidelity ONLY* — it does **not** activate any statutory buffer or override `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` until missing amendments (`G.O.401/180/175/145/7`) and `WP14-03` close.
6. **Final Acceptance Criteria:** (a) Named Reviewers A/B & Adjudicator formally appointed under `DEC-S14-P1-04`; (b) Separate supervisor authorization granted to execute transcription; (c) 100% blind dual coverage of all target pages; (d) 100% adjudication closure (`0` unresolved diffs or explicit `AMBIGUOUS_SCAN_HOLD`); (e) Immutable SHA-256 manifest signed; (f) `legal_rule_status` preserved `INACTIVE`.

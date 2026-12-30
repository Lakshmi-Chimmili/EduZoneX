# Stage 14 — `SEQ-02` User-Operated Public Retrieval Checklist (`AUTH-PROPOSAL-SEQ02`)

- **Prepared (UTC):** `2026-12-11T18:05:06.728414+00:00`
- **Authorization Status:** **`PROPOSED_NOT_ACTIVATED` (`execution_authorized = FALSE` for `SEQ-02`; zero automatic downloads performed here)**
- **Critical Governance Rules:**
  - **NO CAPTCHA BYPASS:** Only a human user in a standard visible browser may solve CAPTCHA prompts (`SC14-P1-03`).
  - **NO TLS BYPASS:** Never click through expired certificate warnings on `https://guntur.ap.gov.in/`.
  - **NO UNOFFICIAL MIRRORS:** Official government portals only (`apegazette.cgg.gov.in`, `lgdirectory.gov.in`).
  - **NON-EXISTENCE RULE:** Failed/unavailable lookups stay `NOT_ACQUIRED` and never establish non-existence.

---

## 1. Authorized Official Portals & Target Checklist

| Target ID | Document / Dataset Required | Exact Official Portal | Expected Format & Specific Check |
|---|---|---|---|
| `INC02-REORG-GAZ-485` | AP Extraordinary Gazette Notification No. `485` (`03.04.2022` / `G.O.Ms.No.186` Guntur 18 mandals) | `https://apegazette.cgg.gov.in/` | PDF — Verify exact Gazette Part-I Extraordinary Issue No. `485` inside downloaded PDF; do **not** assume parity with GOIR `G.O.186` without inspecting primary Gazette header. |
| `INC02-REORG-GAZ-486` | AP Extraordinary Gazette Notification No. `486` (`03.04.2022` / `G.O.Ms.No.187` Bapatla) | `https://apegazette.cgg.gov.in/` | PDF — Verify Gazette Issue No. `486` & district schedule. |
| `INC02-REORG-GAZ-487` | AP Extraordinary Gazette Notification No. `487` (`03.04.2022` / `G.O.Ms.No.188` Palnadu) | `https://apegazette.cgg.gov.in/` | PDF — Verify Gazette Issue No. `487` & district schedule. |
| `INC02-GO-120-GAZETTE-CHECK` | Published AP Extraordinary Gazette copy of `G.O.Ms.No.120` (`13.07.2025`, MA&UD SCS-2025) | `https://apegazette.cgg.gov.in/` | PDF — Confirm whether Gazette notification issued under Para 6 (`G.O.20` remains `TECHNICALLY_VERIFIED — LEGAL_STATUS_REQUIRES_CONFIRMATION` until `WP14-03`). |
| `INC02-LGD-2026-HIERARCHY` | Current LGD State `28` / Guntur District, Mandal & Sub-District Directory Export | `https://lgdirectory.gov.in/` | CSV/XLSX/PDF — Tag strictly as contemporary hierarchy **only** (never legal proof of 2022 split). |
| `ADMIN-VILLAGE-MANDAL-XWALK` *(Guntur gap)* | Current `18`-mandal Guntur Revenue Village / Village Panchayat Roster | `https://lgdirectory.gov.in/` *(Guntur District Village Directory download)* | CSV/XLSX — Closes Guntur gap caused by expired TLS on `guntur.ap.gov.in`; synthesis stays deferred to `WP14-04`. |

---

## 2. Step-by-Step User Manual Execution Checklist *(Execute ONLY After Written `AUTH-PROPOSAL-SEQ02` Approval)*

- [ ] **Step 1 — Confirm Authorization:** Obtain signed supervisor approval for `AUTH-PROPOSAL-SEQ02` before opening portals for project retrieval.
- [ ] **Step 2 — User Browser Session (`apegazette.cgg.gov.in`):** Open `https://apegazette.cgg.gov.in/` in a clean browser, manually solve the visual CAPTCHA, query Apr 2022 (`01-04-2022`..`10-04-2022`) Extraordinary Part-I Gazettes for `485`, `486`, `487` (`G.O.186/187/188`) and Jul–Aug 2025 (`13-07-2025`..`15-08-2025`) for `G.O.Ms.No.120`. Download original PDFs unmodified (or record screenshot/query result if unavailable).
- [ ] **Step 3 — User Browser Session (`lgdirectory.gov.in`):** Open `https://lgdirectory.gov.in/` (`downloadDirectory.do` / `State 28 - Andhra Pradesh` / `District Guntur`), manually solve portal CAPTCHA, and export: (a) District & Sub-District/Mandal directory, and (b) Village / Local Body directory covering Guntur (`6833` East, `5074` West, + `16` rural mandals).
- [ ] **Step 4 — Isolated Local Placement:** Place saved original files unmodified inside `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/SEQ02_User_Interactive_01/`. Do not rename or re-save PDFs in an editor.
- [ ] **Step 5 — Provenance Receipt Logging:** For **every** file (and every failed/zero-hit query), record:
  - exact `source_url` & portal query criteria,
  - `retrieval_timestamp_utc`,
  - exact `file_size_bytes` and computed `sha256`,
  - paired `.receipt.json` sidecar + raw SHA-256 manifest entry,
  - explicit outcome (`ACQUIRED_BIT_VERIFIED` or `NOT_ACQUIRED` with exact portal message).
- [ ] **Step 6 — Read-Only Post-Download Validation (`WP14-02`):** Verify `%PDF-` signature/page count or valid CSV/XLSX row parse & LGD codes (`18` Guntur mandals) without inferring legal effectiveness, altering quarantined Census, or executing `WP14-03/04`.

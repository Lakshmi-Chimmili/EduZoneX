# Stage 12A Legal Document Audit Report (Read-Only Acquisition Validation)

**Audit Timestamp:** 2026-12-10 14:01:43  
**Input Directory:** `C:\Guntur_School_Research\08_Stage12_Revised_Preparation\v1\01_Raw_Downloads\legal_gazettes\`  
**Total Files Audited:** 33 PDFs (0 encrypted, 0 corrupt; **6 files are image-only scans lacking OCR text layers**)  
**Constraint Notice:** No legal setbacks, buffers, or scoring rules were inferred from filenames or external snippets.

---

## 1. High-Level Classification (33 PDFs → 30 Unique Binaries)
- **Primary Legal Orders, Rules & Zoning Notifications (16 files / 13 unique binaries):**
  - *AP Building Rules, 2017 & Amendments:* 9 files (6 unique documents)
  - *Statewide Common Zoning Regulations:* 2 files (`G.O.Ms.No.216` [2025, superseded] and `G.O.Ms.No.157` [2026, active])
  - *Rural / Gram Panchayat Planning Rules:* 1 file (`G.O.Ms.No.67` [2002] compiled with `G.O.Ms.No.274` [2007])
  - *APCRDA Territorial & Capital City Zoning:* 2 files (`G.O.Ms.No.120` [2024] and `APCRDA_Zoning_Regulations_Capital_City.pdf` [2016])
  - *Draft / Administrative Orders:* 2 files (`Memo.No.2635884` [2025 draft notice] and `G.O.Ms.No.45` [2025 AIUDP safeguards approval])
- **Secondary Reference & Operational Documents (17 files / 17 unique binaries):**
  - APCRDA Resettlement Action Plans (English & Telugu summaries), Safeguards Monitoring Reports (1st & 2nd SSMR), CAC Minutes, Social Audit Action Plan, Procurement RFPs/SBDs, and 1 scanned Land Acquisition Award (`EXTRA_01_Award_01-2026_Undavalli.pdf`).

---

## 2. Verification of Target G.O. Documents (Task B.4)

| Target G.O. | Status | Verified Filename(s) | Issuing Dept. | Order Date | Gazette Publication Date | Text Layer / Rules Found |
|---|---|---|---|---|---|---|
| **G.O.Ms.No.119 (2017)** | **Located** (2 identical copies) | `GO_Ms_No_119_2017_03_28_AP_Building_Rules_2017.pdf` (`apgov_alt.pdf` is exact dup) | MA&UD (M) | `28.03.2017` | `28.03.2017` (ordered for Extraordinary Gazette) | Searchable (313 pp.); Rules 1–180 |
| **G.O.Ms.No.223 (2018)** | **Located** (**1 filename anomaly**) | `GO_Ms_No_223_2018_07_09_Consolidated_tudaap.pdf` *(Note: `..._apgov.pdf` is actually G.O.Ms.No.4 of 2025!)* | MA&UD (M) | `09.07.2018` | `09.07.2018` (Extraordinary Gazette; draft No.294 dt. `25.06.2018`) | Searchable (7 pp.); Rules 2(a), 3, 6, 53, 54, 57, 61, 66, 156, 167–169, 171, 178, 179 |
| **G.O.Ms.No.4 (2025)** | **Located** (3 identical scanned copies) | `GO_Ms_No_4_2025_01_09_Building_Rules_Amendments.pdf` (`APCRDA_Building_Rules...` & `GO_223_apgov` are exact dups) | MA&UD (M) | `09.01.2025` | `10.01.2025` (Extraordinary Gazette; draft No.746 dt. `17.12.2024`) | **Image-only scan** (15 pp., 0 text chars; OCR required for rule body) |
| **G.O.Ms.No.114 (2025)** | **Located** | `GO_Ms_No_114_2025_06_26_Building_Rules_Amendments.pdf` | MA&UD (M) | `26.06.2025` | `26.06.2025` (Extraordinary Gazette; drafts No.69 dt. `06.05.2025`, No.82 dt. `12.05.2025`) | Searchable (13 pp.); Rules 3, 6, 53, 57, 61, 66, 143, 167, 168, Annex-2 |
| **G.O.Ms.No.273 (2025)** | **Located** (scanned) | `GO_Ms_No_273_2025_12_19_Building_Rules_Amendments.pdf` | MA&UD (M) | `19.12.2025` | `19.12.2025` (Extraordinary Gazette; draft No.701 dt. `30.10.2025`) | **Image-only scan** (17 pp., 0 text chars; OCR required for rule body) |
| **G.O.Ms.No.161 (2026)** | **Located** | `GO_Ms_No_161_2026_07_29_Building_Rules_Amendments.pdf` | MA&UD (M) | `29.07.2026` | `29.07.2026` (Extraordinary Gazette; draft No.113 dt. `04.05.2026`) | Searchable (12 pp.); Rules 2, 3, 4, 6, 21, 52, 57, 62–64, 66, 103, 115, 167 |

---

## 3. Duplicate Detection (SHA-256 & Document Content)

1. **Duplicate Group A — SHA-256 `54a0ebe4f2976cff8da1ed8ad75aa9a3c3262415d1852f0615367a5535976acb` (1,062,382 bytes; 15 scanned pages; image SHA-256 `7c9e0805...`):**
   - `GO_Ms_No_4_2025_01_09_Building_Rules_Amendments.pdf`
   - `APCRDA_Building_Rules_Amendments_Notification.pdf`
   - `GO_Ms_No_223_2018_07_09_Building_Rules_Amendments_apgov.pdf` **(MISLABELED — page 1 scan confirms this is G.O.Ms.No.4 dated `09.01.2025`, not G.O.Ms.No.223 of 2018)**
2. **Duplicate Group B — SHA-256 `40dd341d38e43736d3e3b4b4440eaa3f5ea4ec395354cf1dabd2ef786fa4dd5c` (2,474,494 bytes; 313 text pages; content SHA-256 `19b52936...`):**
   - `GO_Ms_No_119_2017_03_28_AP_Building_Rules_2017.pdf`
   - `GO_Ms_No_119_2017_03_28_apgov_alt.pdf`

No additional content-identical pairs exist among the remaining 28 text-searchable or scanned files.

---

## 4. Applicable Rule Frameworks Across Study Area
1. **Urban / Development Authority Building Rules (`AP Building Rules, 2017` + Amendments):** `G.O.Ms.No.119 (2017)` as amended by `223 (2018)`, `4 (2025)`, `114 (2025)`, `273 (2025)`, and `161 (2026)`. Applies to Municipal Corporations, Municipalities, Nagar Panchayats, and UDA/APCRDA areas.
2. **Statewide Common Zoning Regulations:** `G.O.Ms.No.157 (17.07.2026)` (superseding `G.O.Ms.No.216` of `22.10.2025`). Explicitly directs that road widths, parking, industrial buffers, highway setbacks, and water-body buffers follow **AP Building Rules, 2017 and subsequent amendments**.
3. **APCRDA Jurisdiction & Capital City Zoning:** `G.O.Ms.No.120` (**dated `12.11.2024`**, mislabeled `2014` in filename) restores APCRDA jurisdiction (`8,352.69 sq. km.`). `APCRDA_Zoning_Regulations_Capital_City.pdf` (Feb 2016) governs the 217.23 sq. km. Amaravati Capital City area.
4. **Rural / Gram Panchayat Rules:** `G.O.Ms.No.67` (`26.02.2002`, with `G.O.Ms.No.274` of `12.06.2007`) governs Gram Panchayat areas **outside** UDA/APCRDA and notified Master Plan/Town Planning areas (Rule 1(3)–1(5)). Note: Under restored APCRDA boundaries, applicability between APBR 2017 and GP Rules depends on whether each rural Guntur mandal/village lies inside APCRDA/Master Plan limits.

---

## 5. Missing, Unreadable & Flagged Documents (Task B.8)
1. **Unreadable Without OCR (4 unique image-only scanned PDFs / 6 files):**
   - `GO_Ms_No_4_2025_01_09_Building_Rules_Amendments.pdf` (plus 2 exact duplicates; 15 pp.)
   - `GO_Ms_No_273_2025_12_19_Building_Rules_Amendments.pdf` (17 pp.)
   - `Memo_2635884_2025_05_06_Draft_Building_Rules_Amendments.pdf` (9 pp.; draft later finalized by G.O.Ms.No.114)
   - `EXTRA_01_Award_01-2026_Undavalli.pdf` (19 pp.; secondary acquisition award)
2. **Missing Intermediate Amendments Cited in `G.O.Ms.No.114` & `G.O.Ms.No.161`:**
   - `G.O.Ms.No.401`, MA&UD(M) Dept., dt. `15.11.2017`
   - `G.O.Ms.No.180`, MA&UD(M) Dept., dt. `01.10.2020`
   - `G.O.Ms.No.175`, MA&UD(M) Dept., dt. `10.11.2022`
   - `G.O.Ms.No.145`, MA&UD(M) Dept., dt. `23.11.2023`
   - `G.O.Ms.No.7`, MA&UD(M) Dept., dt. `20.01.2025`
   - `G.O.Ms.No.20`, MA&UD(M) Dept., dt. `04.02.2025`
3. **Metadata / Filename Anomalies:**
   - `GO_Ms_No_120_2014_11_12_CRDA_Extension.pdf` is dated **`12.11.2024`**, not `2014`.
   - `GO_Ms_No_223_2018_07_09_Building_Rules_Amendments_apgov.pdf` is a mislabeled duplicate of **`G.O.Ms.No.4` (`09.01.2025`)**.
   - `GO_Ms_No_67_2002_02_26_Gram_Panchayat_Rules.pdf` lacks Gazette publication date metadata in the compiled Word-to-PDF text.
   - `EXTRA_01_RAP-*_Updated.pdf` and `EXTRA_01_RPF_telugu_Executive_summary.pdf` (5 Telugu files) use legacy/non-standard Unicode font mappings in PDF text extraction (garbled characters), though they are secondary RAP/RPF summaries.

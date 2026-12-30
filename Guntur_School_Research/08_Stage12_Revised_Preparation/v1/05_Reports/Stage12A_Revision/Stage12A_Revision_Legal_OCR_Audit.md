# Stage 12A-Revision: Legal Document OCR Audit (`G.O.Ms.No.4` & `G.O.Ms.No.273`)

**Audit Timestamp:** 2026-12-10 14:13:26  
**OCR Engine:** Local Windows WinRT `Windows.Media.Ocr.OcrEngine` (`en-US`) run on page images extracted in scratch (originals untouched)  
**Visual Verification Method:** Direct side-by-side comparison of extracted OCR text against original scanned page images  
**Strict Guardrail:** No statutory distances, setbacks, or rules are activated or applied in this stage.

---

## 1. OCR Execution Summary

| Document | Source File | Pages | Image Resolution | Total OCR Lines | Total OCR Chars | Overall OCR Quality |
|---|---|---|---|---|---|---|
| **G.O.Ms.No.4 (09.01.2025)** | `GO_Ms_No_4_2025_01_09_Building_Rules_Amendments.pdf` *(identical SHA-256 to `APCRDA_Building_Rules...` & mislabeled `GO_Ms_No_223_..._apgov.pdf`)* | 15 | ~826 × 1175 px (lower-res scan) | 596 | 25,071 | **Moderate** (prose readable; Roman numerals & dense tables have character/column errors) |
| **G.O.Ms.No.273 (19.12.2025)** | `GO_Ms_No_273_2025_12_19_Building_Rules_Amendments.pdf` | 17 | ~1652 × 2357 px (higher-res scan) | 903 | 33,111 | **High on prose / Low on merged tables** (`%` -> `100/0`; multi-row merged tables drop or scramble cell values) |

---

## 2. `G.O.Ms.No.4` (`09.01.2025`, Gazette `10.01.2025`) — Page Inventory & Verified Findings

**Header Verified (pp. 1–3 images):** `G.O.Ms.No.4`, MA&UD (M) Dept., Dated `09.01.2025`; Draft published in AP Extraordinary Gazette No. 746 dt. `17.12.2024`; Final Notification published in Extraordinary AP Gazette dt. `10.01.2025`; signed by K. Kanna Babu, Secretary to Government (FAC).

### Page Metrics
| Page | Extracted Image | Resolution | Lines | Chars |
|---|---|---|---|---|
| 1 | `page_01_0.jpg` | 829×1177 | 71 | 2493 |
| 2 | `page_02_0.jpg` | 826×1177 | 43 | 2449 |
| 3 | `page_03_0.jpg` | 826×1175 | 35 | 1799 |
| 4 | `page_04_0.jpg` | 827×1176 | 35 | 1902 |
| 5 | `page_05_0.jpg` | 827×1175 | 30 | 1655 |
| 6 | `page_06_0.jpg` | 827×1176 | 33 | 1714 |
| 7 | `page_07_0.jpg` | 826×1173 | 32 | 1696 |
| 8 | `page_08_0.jpg` | 826×1176 | 28 | 1515 |
| 9 | `page_09_0.jpg` | 826×1172 | 79 | 1380 |
| 10 | `page_10_0.jpg` | 826×1173 | 38 | 1479 |
| 11 | `page_11_0.jpg` | 826×1175 | 29 | 1537 |
| 12 | `page_12_0.jpg` | 826×1175 | 62 | 1291 |
| 13 | `page_13_0.jpg` | 826×1175 | 33 | 1565 |
| 14 | `page_14_0.jpg` | 826×1173 | 32 | 1797 |
| 15 | `page_15_0.jpg` | 827×1175 | 16 | 799 |

### Operative Scope Identified (Pending Table Verification Before Any Rule Activation)
- **pp. 3–4 (Items I–II):** Rule 2(17)(h) (High-Rise definition > 18 m incl. stilt), Rule 2(87) (Group Development Scheme ≥ 4000 sq.m), Rule 2(133)(a) (Podium Parking), Rule 3 (Railway/Defence manual self-compliance without prior NOC; Structural Engineer signing > 10 m; 10%/5% mortgage in Rule 3(20)(d); online portal/SLAs; AP RERA OC compliance).
- **pp. 5–7 (Items III–VII):** Rule 6 (cellar/stilt for ≥ 500 sq.m plots; natural slope exception), Rule 32 (Helipad > 200 m), Rule 53 (access pathways `3.6 m` / `6 m` / `9 m`; Master Plan road widening equal on both sides), Rule 54 (Defence/Railway NOC removal), Rule 55 (poultry farms 1 km from habitations).
- **pp. 8–11 (Items VIII–XII):** Rule 57 (Table-17 Row-7; Fire NOC > 18 m; 2m×2m transformer; baby feeding room), Rule 61 (swimming pool ≤ 15% of tot-lot), Rule 62 (High Rise > 18 m), Rule 66 (Table-18 High-Rise road width/setbacks; balcony 2 m / TDR; Environmental Deck ≥ 10 floors), Rule 70 (Podium Parking: max 15 m height, min 4000 sq.m, 7 m / 9 m setbacks).
- **pp. 11–15 (Items XIII–XVII):** Rule 167 (TDR in-situ/additional built-up area & concessions), Rule 169 (ULB/UDA TDR committees), Rule 178(5) (Shelter fee residential-only), Rules 56/159/160 (NREDCAP -> APSECM), Annexure-1 (Structural Engineer qualifications).

### Verified OCR Errors & Uncertain Passages (`G.O.Ms.No.4`, Checked vs. Images pp. 1, 2, 5, 6, 9, 10, 12)
- **Page 1–2 (Header/Refs):** `7th` misread as `701`; `Lr.No.` -> `ur.No.`; `Mangalagiri` -> `Mangatagiri`/`Mangalgirj`; `https://goir.ap.gov.in` -> `https://qoir.amgov.in`; `10.01.2025` dropped on p.2 line 8.
- **Page 3–13 (Item Roman Numerals):** `I.` -> `r.`; `II.` -> `11.`; `III.` -> `111.`; `XII.` -> `xn.`; `XIV.` -> `xrv.`.
- **Page 9 (Table 18 — High Rise):** Visually verified 12 height rows (`≤21`, `21–24`, `24–27`, `27–30`, `30–35`, `35–40`, `40–45`, `45–50`, `50–55`, `55–70`, `70–120`, `>120`). OCR misread `-` in row 1 col 1 as `1` and omitted `40` in col 2, misaligning the `35–40` / `40–45` rows.
- **Page 12 (Rule 167(2)(ii) Tables):**
  - *Table (a) Non-High Rise:* Row 3 road width `9 to below 18` was misread as `g to below 18`; Note 1 truncated `9 m.` at end of line.
  - *Table (b) High Rise TDR:* OCR read `Apove` for `Above 30` and **dropped the first setback value (`7`) in col 4**, shifting `8, 9, 12, 16` up by one row! Image confirms: `12m / Up to 30m -> 7m`; `18m / 30–36m -> 8m`; `24m / 36–51m -> 9m`; `30m / 51–70m -> 12m`; `30m / >70m -> 16m`.
- **Page 13–14:** `169(5)` sub-rule number dropped in OCR `(2) in sub-rule following Clause (f)`.

---

## 3. `G.O.Ms.No.273` (`19.12.2025`, Gazette `19.12.2025`) — Page Inventory & Verified Findings

**Header Verified (pp. 1–3 images):** `G.O.Ms.No.273`, MA&UD (M) Dept., Dated `19-12-2025`; Draft published in AP Extraordinary Gazette No. 701 dt. `30.10.2025`; Final Notification published in Extraordinary AP Gazette dt. `19.12.2025`; signed by S. Suresh Kumar, Principal Secretary to Government.

### Page Metrics
| Page | Extracted Image | Resolution | Lines | Chars |
|---|---|---|---|---|
| 1 | `page_01_0.jpg` | 1652×2362 | 49 | 2363 |
| 2 | `page_02_0.jpg` | 1652×2357 | 47 | 2291 |
| 3 | `page_03_0.jpg` | 1649×2360 | 38 | 2000 |
| 4 | `page_04_0.jpg` | 1652×2354 | 41 | 2288 |
| 5 | `page_05_0.jpg` | 1652×2357 | 51 | 1872 |
| 6 | `page_06_0.jpg` | 1652×2354 | 45 | 2033 |
| 7 | `page_07_0.jpg` | 1649×2354 | 45 | 2852 |
| 8 | `page_08_0.jpg` | 1655×2352 | 105 | 880 |
| 9 | `page_09_0.jpg` | 1649×2357 | 102 | 572 |
| 10 | `page_10_0.jpg` | 1652×2352 | 46 | 2468 |
| 11 | `page_11_0.jpg` | 1649×2357 | 82 | 1482 |
| 12 | `page_12_0.jpg` | 1652×2349 | 45 | 2482 |
| 13 | `page_13_0.jpg` | 1649×2354 | 43 | 2391 |
| 14 | `page_14_0.jpg` | 1649×2354 | 42 | 2142 |
| 15 | `page_15_0.jpg` | 1649×2357 | 53 | 1792 |
| 16 | `page_16_0.jpg` | 1655×2352 | 42 | 1971 |
| 17 | `page_17_0.jpg` | 1652×2362 | 27 | 1232 |

### Operative Scope Identified (Pending Table Verification Before Any Rule Activation)
- **pp. 3–4 (Items I–IV):** Rule 2(17)(h) (**High-Rise threshold raised from 18 m to `24 m` or more** incl. stilt), Rule 2(55) (APECSBC & APENS 2024), Rule 3(10)(d) (G.O.Ms.No.211 dt. `08.10.2025`; Fire NOC option before reaching 24 m), Rule 6(1)(a) (1.5 m balcony where setback ≥ 3 m for ≤ 18 m height), Rule 21 (Fire NOC applicability).
- **pp. 5–7 (Items V–VII):** Rule 53 (Table-14 road widths; Category-A existing-road concessions), Rule 54(3)(b) (**Electricity Tower lines**: green belt of tower-base width + 9 m roads on either side or green belt in addition to 10% open space with TDR), Rule 56 (APECSBC / APENS 2024 mandatory > 4000 sq.m).
- **pp. 8–12 (Items VIII–XI):** Rule 57 (Table-17 setbacks & heights up to 24 m non-high-rise; Fire norms ≥ 18 m), Rule 61 (10% organized open space / RWA affidavit), Rule 62 (High Rise ≥ 24 m), Rule 66 (Table-18 High Rise starting `24–30 m`; 1 m setback transfer up to 30 m; 10% open space min width 4.5 m; Skywalks & Sky Parks).
- **pp. 13–17 (Items XII–XVIII & Annexures):** Rule 103(8), Rule 139, Rule 140, Rule 145 (Green Building incentives), Rule 165, Rule 167 (TDR concessions updated for ≤ 24 m Non-High Rise), Annexure-1 (LTP licensing, 3-yr validity), Annexure-6 (ECSBC/ENS 2024).

### Verified OCR Errors & Uncertain Passages (`G.O.Ms.No.273`, Checked vs. Images pp. 1, 2, 5, 6, 8, 9, 11, 15)
- **Page 5–6 (Table 14 — Minimum Road Width):** Windows OCR **completely dropped** the column `(3)` values: **`9*`** (Category A, p.5) and **`9**`** (Category B1, p.6)! Verified directly from images.
- **Page 6, 10, 11, 14 (`%` Symbol):** OCR repeatedly misread `10%` as `100/0` (pp. 6, 10, 11, 14).
- **Page 8–9 (Table 17 — Minimum Setbacks & Height):** Because Table 17 has vertically merged cells across 7 columns, Windows OCR linearized cells out of row order and dropped `18**` in `Sl.No. 8` and `Sl.No. 9` on p.9. Image inspection is mandatory to read Table 17 accurately; raw OCR text must **not** be parsed automatically for Table 17.
- **Page 11 (Table 18 — High Rise ≥ 24 m):** OCR mangled column header `(4)` (`Two or more` -> `wo or mor`, `to single road` -> `o single road`) and dropped dashes (`-`) in rows 50–55 m through >120 m. Image confirms: `24–30 m` (12 m single road, blank col 4, `8 m` setback); `30–35 / 35–40 / 40–45` (`24` single / `18` two+ roads); `45–50` (`30` / `24`); `>50` (`30` / `-`).
- **Page 15 (Rule 167(2)(ii)(a) & Note 1):** OCR omitted `9 m.` at the end of Note 1 (`TDR floors are not allowed in case of existing road width is less than 9 m.`) and split table column headers awkwardly.

---

## 4. Audit Verdict on Scanned Legal PDFs
1. **Usability:** After OCR + targeted visual verification, the substantive text of both `G.O.Ms.No.4 (2025)` and `G.O.Ms.No.273 (2025)` is now readable and audited.
2. **Table Restriction:** Any numeric values from scanned tables (especially `G.O.4` pp. 9, 12 and `G.O.273` pp. 5, 6, 8, 9, 11, 15) **must be read from the verified page images**, never from unverified raw OCR text.
3. **Remaining Un-OCR'd Files:** `Memo_2635884_2025_05_06_Draft_Building_Rules_Amendments.pdf` (draft notice finalized by `G.O.Ms.No.114`) and `EXTRA_01_Award_01-2026_Undavalli.pdf` (secondary acquisition award) remain scanned-only; neither was requested for OCR in Stage 12A-Revision.

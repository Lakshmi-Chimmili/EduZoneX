# Final Project Demonstration & Deliverables Guide (`AUTH-S14-UI-DEV-01`)

- **Project:** An Explainable, Constraint-Aware Quantitative–Symbolic Geospatial Framework for School-Need and Feasibility Zone Screening (Guntur District, Andhra Pradesh)
- **Root Workspace:** `C:\Guntur_School_Research\`
- **Host Runtime:** QGIS 3.44.16 Python 3.12 (`C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat`) + Google Chrome / Modern Browser + MS PowerPoint (for `.pptx`)

---

## 1. Master Deliverable Directory Map
1. **IEEE Manuscript, BibTeX, Overleaf Zip, Preview PDF & Figures ([06_IEEE_Manuscript/](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/)):**
   - LaTeX source & BibTeX (16 IEEE sections): [Guntur_School_Screening_IEEE_Manuscript.tex](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/Guntur_School_Screening_IEEE_Manuscript.tex) + [references.bib](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/references.bib) (`15` keys incl. `agrawal2026rte`) + [compile_ieee_latex.bat](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/compile_ieee_latex.bat) + [Overleaf_LaTeX_Package.zip](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/Overleaf_LaTeX_Package.zip) + [OVERLEAF_COMPILATION_INSTRUCTIONS.md](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/OVERLEAF_COMPILATION_INSTRUCTIONS.md)
   - Markdown source: [Guntur_School_Screening_IEEE_Manuscript.md](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/Guntur_School_Screening_IEEE_Manuscript.md)
   - Non-LaTeX formatted preview PDF: [Guntur_School_Screening_Manuscript_Preview_ReportLab.pdf](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/Guntur_School_Screening_Manuscript_Preview_ReportLab.pdf) *(Note: local `pdflatex`/`bibtex` absent on host; upload `Overleaf_LaTeX_Package.zip` to Overleaf or run `compile_ieee_latex.bat` on TeX Live / MiKTeX for compiled IEEEtran two-column PDF).*
   - 300-DPI Publication Figures (`figures/`): `fig0_methodology_workflow.png` and `fig1` through `fig5` (`6` figures) generated via [generate_ieee_figures.py](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/generate_ieee_figures.py).
2. **Presentation Deck ([07_Final_Delivery_Package/](file:///C:/Guntur_School_Research/14_Research_Outputs/07_Final_Delivery_Package/)):**
   - 15-Slide Student-Defense `16:9` PowerPoint: [Guntur_School_Screening_Presentation.pptx](file:///C:/Guntur_School_Research/14_Research_Outputs/07_Final_Delivery_Package/Guntur_School_Screening_Presentation.pptx) (`8` embedded verified figures/screenshots; built cleanly by [build_presentation_and_preview_pdf.py](file:///C:/Guntur_School_Research/14_Research_Outputs/scripts/build_presentation_and_preview_pdf.py)).
3. **Interactive Read-Only Web GIS Application ([13_WebGIS_App/](file:///C:/Guntur_School_Research/13_WebGIS_App/)):**
   - One-Click Windows Launcher: [run_webgis.bat](file:///C:/Guntur_School_Research/13_WebGIS_App/run_webgis.bat)
   - Backend & Data Compiler: [server.py](file:///C:/Guntur_School_Research/13_WebGIS_App/server.py), [compile_webgis_data.py](file:///C:/Guntur_School_Research/13_WebGIS_App/compile_webgis_data.py)
   - Frontend Assets (`static/`): `index.html`, `app.js`, `fallback_charts_map.js`, `styles.css`
   - Compiled Map & SQLite Data (`data/`): `grid_cells.sqlite` (`151.27 MB`, read-only URI), `dashboard_payload.json`, `12` GeoJSON vector layers, `3` WGS84 PNG overlays (including two-tone directional `ind_d04_disagree_wgs84.png`).
   - Consolidated Delivery Package: `C:\Guntur_School_Research\FINAL_PROJECT_DELIVERY\` (`17` organized deliverables + `FINAL_DELIVERY_SHA256_Manifest.csv`).
4. **Quantitative, Symbolic & Scoring GIS Outputs (`14_Research_Outputs/`):**
   - `01_Quantitative_Analysis/`: `11` CSV files (`17` units, `18` mandals, `5` strata, `SENS-01/02/03/06` extracts).
   - `02_Symbolic_Screening/`: `symbolic_screening_grid_243931.parquet` (`243,931` cells + `7` diagnostic fields), `symbolic_screening_units_17.csv`, `symbolic_screening_mandals_18.csv`, `symbolic_rule_register.csv`, `symbolic_screening_sensitivity.csv`, `symbolic_r06_alternative_comparison.csv`, `SYM_R06_METHODOLOGY_DECISION_REPORT.md`.
   - `03_Scoring_Methodology_Evaluation/`: `scoring_methodology_comparison_matrix.csv`, `experimental_synthetic_scoring_demo.csv`, `SCORING_METHODOLOGY_FEASIBILITY_ASSESSMENT.md`.
5. **Audit, Validation Reports & Unresolved Issues (`04_Methodology_and_Governance/` & `05_Validation_and_Audit/`):**
   - [COMPLETION_GAP_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/COMPLETION_GAP_REPORT.md)
   - [FINAL_METHODOLOGY_VALIDATION_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/FINAL_METHODOLOGY_VALIDATION_REPORT.md)
   - [FINAL_WEBGIS_TEST_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/FINAL_WEBGIS_TEST_REPORT.md)
   - [FINAL_QUANTITATIVE_AND_SYMBOLIC_AUDIT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/FINAL_QUANTITATIVE_AND_SYMBOLIC_AUDIT.md)
   - [FINAL_MANUSCRIPT_CONSISTENCY_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/FINAL_MANUSCRIPT_CONSISTENCY_REPORT.md)
   - [FINAL_UNRESOLVED_ISSUES_REGISTER.csv](file:///C:/Guntur_School_Research/14_Research_Outputs/04_Methodology_and_Governance/FINAL_UNRESOLVED_ISSUES_REGISTER.csv) & [FINAL_UNRESOLVED_LIMITATIONS.md](file:///C:/Guntur_School_Research/14_Research_Outputs/04_Methodology_and_Governance/FINAL_UNRESOLVED_LIMITATIONS.md)
   - [FINAL_PROJECT_ACCEPTANCE_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/FINAL_PROJECT_ACCEPTANCE_REPORT.md)
   - Cryptographic Manifests: [13_WebGIS_App_SHA256_Manifest.csv](file:///C:/Guntur_School_Research/13_WebGIS_App/13_WebGIS_App_SHA256_Manifest.csv) & [14_Research_Outputs_SHA256_Manifest.csv](file:///C:/Guntur_School_Research/14_Research_Outputs/14_Research_Outputs_SHA256_Manifest.csv).

---

## 2. Step-by-Step Live & Offline Demonstration Sequence
1. **Launch Server:** Double-click `C:\Guntur_School_Research\13_WebGIS_App\run_webgis.bat` (or run via CLI: `"C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat" "C:\Guntur_School_Research\13_WebGIS_App\server.py" --host 127.0.0.1 --port 8765`). Browser opens `http://127.0.0.1:8765/`.
2. **Walk Through Live Modules (`1` -> `10`):**
   - **View 1 (`Project Overview`):** Highlight separated SCR (`19.72` vs `26.10`) & PTR (`17.87` vs `33.20`) denominators, `APSDMA SCHOOL POINTS — UNLINKED (1,790)`, `Provisional Candidate Pool (37,183)`, 5-category bar chart (`Excluded Area = 0 [0.00%]`), and Scope Notice.
   - **View 2 (`Interactive GIS Map`):** Enable `Roads: APSDMA`, `1,790` unlinked APSDMA points, and `Reserve Forest`; click directly over a road line to demonstrate simultaneous descriptive popup + real-time SQLite `100 m` Cell Inspector displaying all 7 separated diagnostic fields.
   - **View 3 (`School-Need Dashboard`):** Select `Guntur East (6833)` in the left Mandal Filter to show live parent-unit resolution (`GNT_EW`) and composite disclosure banner.
   - **View 6 (`Screening Results`):** Toggle `VAR-A` vs `VAR-B` (`60,144` coarse-flood shift) vs `VAR-C`, and review the `SYM-R06` `ALT-0`–`ALT-7` comparison table.
   - **View 7 (`Methodology & Validation`):** Show the emerald `YES` feasibility badge for Constraint-First screening vs naive AHP Top-3 synthetic constraint failures.
   - **View 9 (`Export Centre`):** Download any of the `13` validated CSV datasets (`ind_d04_units`, `ulb_govt_diag`, `legal_lim07`, `school_linkage_17`, etc.) or a unit-scoped ReportLab PDF.
3. **Offline / Air-Gapped Verification:** Disconnect internet or block `unpkg.com`/`cdn.jsdelivr.net` in DevTools and reload `http://127.0.0.1:8765/` — maps and charts switch automatically to `OfflineCanvasGIS` while preserving SQLite cell querying.
4. **Verify Cryptographic Integrity:** Run `"C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat" "C:\Guntur_School_Research\14_Research_Outputs\scripts\finalize_all_manifests.py"` to confirm `0` mismatches across all workspace manifests and `12/12` (`v1.5` 8/8 + `v1.6` 4/4) runtime guard tests.

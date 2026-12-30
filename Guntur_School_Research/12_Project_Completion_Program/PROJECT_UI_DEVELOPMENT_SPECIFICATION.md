# Interactive Web-GIS Development Specification (Workstream C & D)

- **Authorization Prerequisite:** **DO NOT WRITE APPLICATION CODE UNTIL `AUTH-S14-UI-DEV-01` IS APPROVED BY USER/SUPERVISOR.**
- **Target Isolation Directory (Post-Approval):** `13_WebGIS_App/` (outside frozen `10_Stage13_Execution/`, `11_Stage14_Design/`, `12_Stage14_Execution/`).

---

## 1. Host-Verified Technology Stack (Zero Unnecessary Installs)

Host audit confirmed **`node` / `npm` / `pnpm` are NOT installed**, while **QGIS 3.44.16 Python 3.12 (`pandas 3.1.0`, `pyarrow 26.0.0`, `geopandas 1.2.0`, `shapely 2.2.0`, `pyogrio 0.13.0`, `jinja2 3.1.6`, `reportlab 5.1.0`, `sqlite3`, `http.server`)** is installed and verified operational.

- **Recommended Architecture:**
  - **Pre-Build / Data Compiler (QGIS Python):** Deterministically compiles validated Stage 13 CSV/Parquet tables and `EPSG:32644 -> EPSG:4326` reprojected GeoJSON overlays (`units_17.geojson`, `mandals_18.geojson`, `apsdma_schools_1790.geojson`, `roads_{apsdma,vts,pmgsy}.geojson`, `constraints_{rf,kflood,water,canal,stream,mandalflood}.geojson`, plus spatial-indexed SQLite / tiled 100 m screening grid JSON chunks by `mandal_lgd` / `analysis_unit_id` to keep browser rendering sub-second across `243,931` cells!).
  - **Local API & Static Server (Python `http.server` / ThreadingHTTPServer):** Serves static SPA assets + dynamic filtered JSON endpoints + real-time **CSV** & **ReportLab PDF** export endpoints (`/api/export/csv`, `/api/export/pdf`). Runs with one click via `run_webgis.bat` (`C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat`).
  - **Frontend SPA (Modern Vanilla ES Modules + Self-Contained/Offline-Cached Leaflet + Chart.js + Responsive CSS Grid):** Zero Node/bundler fragility, zero build breakage on Windows, fast GPU/Canvas Leaflet rendering (`L.canvas()` for 243k/chunked cells & 1,790 school markers), responsive dark/light clean slate layout.

---

## 2. Responsive Layout & 6 Core Application Modules

- **Shell:** Left navigation sidebar (`240px` collapsible: 6 module views) + Main Interactive Viewport + Right Layer/Filter/Evidence Inspector (`340px` collapsible) + Persistent Top Governance Status Bar (`SCREENING ONLY — PARCEL TENURE & LEGAL RULES INACTIVE`).
- **6 Required Feature Modules:**
  1. **Project Dashboard (`/`):** KPI cards (`1,818` UDISE+ schools, `385,004` enrolment, `1,790` unlinked APSDMA points, `17` analysis units, `18` mandals, `243,931` grid cells), management breakdown chart (`Govt Local`, `Pvt Unaided`, `Aided`, `Central`, `Unrecognized`), WorldPop `2020 -> 2025` interval summary, 8-construct evidence completeness breakdown, and persistent Blocker/Limitation summary cards (`HTTP 499`, `79,959` Census quarantine, `DSM != DTM`, `GNT_EW` split).
  2. **Interactive GIS Map (`/map`):** Boundary toggles (`district`, `17 analysis units`, `18 mandals`), verified `1,790` APSDMA school points (popup shows coordinate provenance & explicitly marks `Unlinked to UDISE+ row-ID`), Tier-2 WorldPop choropleth, clipped ESA WorldCover 2021 summary, 3 **separate** road toggles (`APSDMA`, `VTS`, `PMGSY`), Copernicus DSM terrain slope/bias deciles, physical constraint overlays (`Reserve Forest`, `Krishna Flood`, `Hydro Waterbodies/Canals/Streams`, `11,596 IND-D04 disagreement cells`, coarse `Mandal Flood Zone`), and the **5 Symbolic Screening Categories** rendered at unit/mandal & zoom-in cell detail (`L.canvas()`). Clicking any zone opens the **Reason & Evidence Chain** drawer.
  3. **School-Need Analysis (`/school-need`):** Management-specific SCR & PTR (`IND-A01`, `IND-A03`) charts & sortable tables comparing Govt `{1,2,3}` (`SCR 19.72`, `PTR 17.87`) vs Private Unaided (`SCR 26.10`, `PTR 33.20`), rural/urban disaggregation (`324`-row matrix), infrastructure deficits (`toilets`, `CWSN`, `ramps/handrails` dual-denominator `IND-A09`, `drinking water`, `ICT contradictions`, `HS lab`, `playground IND-A10d`), `SENS-01` & `SENS-02` sensitivity charts, and `1` BPL / `390` Minority / `868` CWSN sparse-omission warnings + `GNT_EW` urban-split flag.
  4. **Feasibility Screening (`/screening`):** Interactive breakdown of the 5 output categories (`Priority Search Corridor`, `Potential Search Area — Additional Evidence Required`, `Constraint-Affected Area`, `Insufficient Evidence`, `Excluded Area`), unit/mandal area counts, per-category boolean rule trace, mandatory next-step institutional requirements (`WP14-03`–`08`), and explicit anti-parcel disclaimer banner.
  5. **Evidence & Methodology Panel (`/evidence`):** Filterable matrix built directly from `PROJECT_DATA_INTEGRATION_INVENTORY.csv` & Stage 14 `47`-row consolidated evidence register showing: source agency, year, resolution/scale, CRS, SHA-256 checksum, verification badge (`Verified` / `Provisional` / `Unresolved` / `Missing/HTTP 499` / `Quarantined-Restricted`), processing method, known caveats, and validation date.
  6. **Reports & Exports (`/reports`):** On-demand mandal/unit summaries, aggregated school-need reports (strictly respecting sparse-cell/PII disclosure controls), spatial screening summary tables, validated **CSV download**, **ReportLab PDF summary report download** (auto-embedding governance disclosures & SHA provenance), and **Methodology & Limitations markdown/PDF export**.

---

## 3. UI Verification Gate (Workstream E Test Plan)

Before closing Workstream D/E, automated tests must verify:
- Every dashboard total matches `stage13_udise_5stratum_units_17.csv`, `stage13_ind_a01_to_a12_summary.csv`, `stage13_f04_f05_grid_243931.parquet` (`1,818` schools, `385,004` enr, `1,790` APSDMA points, `243,931` cells).
- CRS round-trip geometry validity (`EPSG:32644 -> EPSG:4326`) within Guntur bbox.
- All filters, mandal selectors, layer toggles, and CSV/PDF download endpoints return HTTP 200 with valid non-empty schemas and persistent caveats.

# Final Web GIS Test Report (`13_WebGIS_App/`)

- **Test Execution Date (UTC):** `2026-12-13` (Final Phase 13 Parcel-Readiness & Evidence Acquisition Sync)
- **Launch Entry Point:** `C:\Guntur_School_Research\13_WebGIS_App\server.py` / `run_webgis.bat` (`http://127.0.0.1:8765/`)
- **Live Browser Engine:** `C:\Program Files\Google\Chrome\Application\chrome.exe --headless=new` (`1440×960` & `1280×800`, CDP WebSocket)

---

## 1. Overall Verdict: **`PASSED — ALL 43 GET ROUTES, 11 VIEWS, RESPONSIVE DESKTOP CHECKS, EXPORTS, OFFLINE MODE, UI-AUD-01..04, PARCEL FAIL-CLOSED GATE & SQLITE SHA INVARIANCE VERIFIED`**

## 2. Live HTTP & Export Matrix
- **Windows Batch Launcher (`UI-AUD-03`):** Quoted `title "..."` eliminates shell warnings cleanly.
- **Complete Route Matrix (`43 / 43` HTTP `200`, `1 / 1` HTTP `204`, `4 / 4` Error/RO Codes):**
  - Core UI & API: `/`, `/index.html`, `/styles.css`, `/app.js`, `/fallback_charts_map.js`, `/api/overview`, `/api/cell?lat=16.3067&lon=80.4365` (`inside`), `/api/cell?lat=10.0&lon=70.0` (`outside`), `/api/parcel?mandal_lgd=6833&village=Guntur&survey_no=102&subdiv_no=1A` (`PENDING_VERIFICATION`) -> all `200 OK`; `/favicon.ico` -> `204 No Content`.
  - All `12` GeoJSON vector layers & `3` raster PNG overlays (including updated two-tone directional `ind_d04_disagree_wgs84.png`): all `200 OK`.
  - All `16` CSV Exports (`units_need`, `mandals_pop`, `road_acc`, `land_env`, `symbolic_units`, `symbolic_mandals`, `symbolic_rules`, `symbolic_r06_alternatives`, `ind_d04_units`, `ulb_govt_diag`, `legal_lim07`, `school_linkage_17`, `master_official_evidence`, `legal_rule_register`, `dept_requests`, `provenance`): all `200 OK`.
  - All `3` Scoped ReportLab PDFs (`district`, `GNT_EW`, `5053`): all `200 OK` (`%PDF-1.4`).
  - Read-Only & Error Handling: `POST /api/overview` -> `501`, invalid `/api/cell?lat=abc&lon=80` -> `400`, `/api/export/csv?dataset=nonexistent` -> `404`, `/missing_asset.js` -> `404`.
- **Total Bytes Served Across 43 Live GET Routes:** `8,315,663` bytes.

## 3. SQLite Read-Only SHA-256 Invariance Proof
- `grid_cells.sqlite` SHA-256 **Before** Probe + Browser Suite: `10b5ad53d8d84c64338ae24ff4a56d488c25ae08a44ebcdccc7e70c7390f05c3`
- `grid_cells.sqlite` SHA-256 **After** Probe + Browser Suite: `10b5ad53d8d84c64338ae24ff4a56d488c25ae08a44ebcdccc7e70c7390f05c3`
- **Invariant Verified:** **`TRUE`** (`?mode=ro` protects SQLite bit-identically).

## 4. Headless Chrome Browser Audit Results (`1440×960` & `1280×800`)
- **Modules Loaded:** All **`11 / 11`** views loaded cleanly (`0` JS runtime exceptions, `0` `/favicon.ico` 404 errors).
- **Resolved Checks:** `ui_aud_01_cell_inspector_loaded = true`, `ui_aud_02_yes_badge_class = "badge b-ver"`, `ui_aud_04_mandal_filter_unit_rows = 1`, `ui_aud_04_gnt_ew_banner = true`, `view5_ind_d04_and_lim04_shown = true` (`10,094` / `1,502` / `1,858`), `responsive_1280x800_no_overflow = true`, `view10_parcel_readiness_and_legal_cats_shown = true`, `view11_parcel_tab_and_banner_ok = true`, `offline_canvas_map_ok = true`.
- **Visual Checks:** [08_land_env_ind_d04.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/08_land_env_ind_d04.png), [09_governance_parcel_legal_readiness.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/09_governance_parcel_legal_readiness.png), [10_parcel_readiness_and_intake.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/10_parcel_readiness_and_intake.png), and [02_interactive_map.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/02_interactive_map.png) visually inspected and confirmed crisp.

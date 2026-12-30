# Guntur School-Need & Spatial Screening Web GIS — User & Launch Guide

- **Application Root:** `C:\Guntur_School_Research\13_WebGIS_App\`
- **Authorization:** `AUTH-S14-UI-DEV-01` (Read-Only Screening & Evidence Visualization Only)
- **Verified Host Runtime:** QGIS 3.44.16 Python 3.12 (`C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat`) — zero Node.js installation required.

---

## 1. Prerequisites & Offline Capability
- **Runtime:** QGIS 3.44.16 (already installed at `C:\Program Files\QGIS 3.44.16\`) providing Python 3.12, `pandas`, `pyarrow`, `geopandas`, `shapely`, `pyogrio`, `reportlab`, and `sqlite3`.
- **Map & Chart Rendering:** Uses Leaflet `1.9.4` + Chart.js `4.4.3` via CDN when online, AND automatically falls back to built-in zero-dependency HTML5 Canvas GIS & Bar Chart renderers (`static/fallback_charts_map.js`) when offline or behind a restricted proxy.

---

## 2. Launching the Application on Windows
### Option A — One-Click Batch Launcher
Double-click or run in Windows Command Prompt / PowerShell outside restricted sandboxes:
```bat
C:\Guntur_School_Research\13_WebGIS_App\run_webgis.bat
```
*(Opens `http://127.0.0.1:8765/` in your default browser and starts `server.py`.)*

### Option B — Manual CLI Launch
```bat
"C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat" "C:\Guntur_School_Research\13_WebGIS_App\server.py" --host 127.0.0.1 --port 8765
```
Then navigate to: `http://127.0.0.1:8765/`

---

## 3. Rebuilding Derived Web-GIS Data (Reproducibility)
To deterministically recompile `13_WebGIS_App/data/` (all GeoJSONs, WGS84 PNG overlays, `grid_cells.sqlite`, and `dashboard_payload.json`) from frozen Stage 13 + Stage 12B/9B + `14_Research_Outputs/` sources:
```bat
"C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat" "C:\Guntur_School_Research\13_WebGIS_App\compile_webgis_data.py"
```

---

## 4. Application Modules & Interactive Controls
1. **Left Sidebar Filters:** Filter across `17` Analysis Units, `18` Mandals, or free-text search; updates tables, charts, and scoped PDF reports live.
2. **10 Views:** `1. Project Overview`, `2. Interactive GIS Map` (toggle boundaries, `1,790` unlinked APSDMA schools, separate `APSDMA`/`VTS`/`PMGSY` roads, RF, floods, `IND-D04`, DSM bias, 243,931-cell symbolic overlay, + click anywhere to query SQLite 100 m cell attributes), `3. School-Need Dashboard`, `4. Population & Accessibility`, `5. Land & Environment`, `6. Screening Results` (`VAR-A`/`VAR-B`/`VAR-C` sensitivity toggle), `7. Methodology & Validation`, `8. Data Provenance`, `9. Export Centre` (live CSV & ReportLab PDF exports), `10. Limitations & Governance`.

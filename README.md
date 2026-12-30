# EduZoneX — Explainable & Constraint-Aware School-Need Assessment and Zone Screening

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![WebGIS](https://img.shields.io/badge/WebGIS-Leaflet%201.9.4%20%7C%20Chart.js%204.4.3-green)
![Methodology](https://img.shields.io/badge/Methodology-GIS%20%7C%20AHP%20%7C%20Symbolic%20XAI-orange)

**EduZoneX** is a spatial decision-support and quantitative research framework for school-need assessment and constraint-aware zone screening, implemented and validated for **Guntur District, Andhra Pradesh, India**.

---

## Problem Statement & Objectives
Equitable school planning requires balancing student demand, transport accessibility, and demographic growth against physical and legal land constraints. Traditional GIS-AHP weighted overlays can allow high demand scores to mask hard environmental exclusions (e.g., floodplains, reserved forests, waterbodies) and lack cell-level auditability.

**Core Objectives:**
- Harmonize multi-source educational, demographic, road, and environmental datasets onto a standardized **100 m grid** (`243,931` cells in `EPSG:32644`).
- Separate **Track 1** non-compensatory constraint-first symbolic screening (`SYM-R01`–`SYM-R07`) with deterministic rule-trace **Explainable AI (XAI)** from **Track 2** post-gating **AHP** prioritization (`CR = 0.018 < 0.10`).
- Deliver transparent, reproducible, read-only decision support via a **10-module WebGIS application** (`AUTH-S14-UI-DEV-01`).

---

## Key Features
- **10-Module Read-Only WebGIS (`13_WebGIS_App/server.py`):**
  1. Project Overview (district KPIs & governance status)
  2. Interactive GIS Map (layer toggles + live SQLite 100 m cell query)
  3. School-Need Dashboard (SCR/PTR across 17 analysis units & management strata)
  4. Population & Accessibility (WorldPop 2020–2025 + separate APSDMA, VTS, PMGSY roads)
  5. Land & Environment (Copernicus DSM slope, ESA WorldCover, `IND-D04` cross-check)
  6. Screening Results (`VAR-A` Baseline, `VAR-B` Precautionary, `VAR-C` Physical Exclusion)
  7. Methodology & Validation (Track 1 vs. Track 2 evaluation)
  8. Data Provenance (47-item Stage 14 evidence register)
  9. Export Centre (live CSV & ReportLab PDF exports)
  10. Limitations & Governance (quarantined Census overcount & legal gates)
- **IEEE Conference Research Paper (`IEEE_Research_Paper/main.tex`):** Complete Overleaf-compatible `IEEEtran` LaTeX manuscript with inline `tikz` diagrams.

---

## Technologies Used
| Layer | Technologies |
| :--- | :--- |
| **Backend & Spatial** | Python 3.12+, `pandas`, `geopandas`, `shapely`, `pyogrio`, `sqlite3`, `reportlab` |
| **Frontend WebGIS** | HTML5, CSS3, JavaScript, Leaflet 1.9.4, Chart.js 4.4.3, Offline Canvas Fallback |
| **Research & Paper** | LaTeX (`IEEEtran`), `tikz`, `matplotlib`, `numpy` |

---

## Project Structure
```text
Guntur_School_Research/
├── Guntur_School_Research/
│   ├── 13_WebGIS_App/              # Read-only WebGIS server (server.py, static/, data/)
│   ├── 14_Research_Outputs/        # Quantitative CSVs, Symbolic Screening, Scoring & Audit
│   ├── 15_Official_Evidence_Acquisition/
│   ├── 16_IEEE_Validation_And_Comparison/
│   └── FINAL_PROJECT_DELIVERY/
├── IEEE_Research_Paper/            # Self-contained IEEEtran LaTeX paper (main.tex)
├── .gitignore
└── README.md
```

---

## Running Locally

### 1. Prerequisites
- Python 3.12+ (e.g., Anaconda or QGIS Python) with `pandas` and `reportlab` installed.

### 2. Rebuild Derived WebGIS Data (Optional)
Large binary SQLite/raster files are excluded from Git; to regenerate `grid_cells.sqlite` and derived layers locally:
```bash
python Guntur_School_Research/13_WebGIS_App/compile_webgis_data.py
```

### 3. Start the WebGIS Server
```bash
python Guntur_School_Research/13_WebGIS_App/server.py --host 127.0.0.1 --port 8765
```
Open **http://127.0.0.1:8765/** in your browser.

---

## Team & Contributors
- **U. Usharani** (`uurgsr@gmail.com`) — *Department of Allied Computer Science, Vignan's Lara Institute of Technology & Science*
- **K. Bhargavi** (`kurapati608@gmail.com`) — *Department of Allied Computer Science, Vignan's Lara Institute of Technology & Science*
- **J. Goutham Kumar** (`gowthamkumarjonnadula@gmail.com`) — *Department of Allied Computer Science, Vignan's Lara Institute of Technology & Science*
- **B. Koteswararao** (`koteswararaob062@gmail.com`) — *Dept. of Allied Computer Science, Vignan's Lara Institute of Technology & Science*
- **K. Ganesh** (`kannetisidhu2@gmail.com`) — *Dept. of Allied Computer Science, Vignan's Lara Institute of Technology & Science*

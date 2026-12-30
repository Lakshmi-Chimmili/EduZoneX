# Independent End-to-End Methodology, Screening & Web-GIS Validation Report

- **Generated (UTC):** `2026-12-13T17:08:57.031370+00:00`
- **Authorization Baseline:** `AUTH-S14-UI-DEV-01` (`v1.5` & `v1.6` guards `PASSED`)
- **Final Validation Verdict:** **`ALL 10/10 CHECKS PASSED`**

---

## Validation Summary Table (`validation_checks_register.csv`)

| Check ID | Category | Description | Status | Observed Evidence |
|---|---|---|---|---|
| `VAL-01` | Governance | v1.5 & v1.6 Preflight Integrity | **`PASS`** | `{"preflight_status": "PASSED", "v15_preflight": "PASSED", "authorization_id": "AUTH-S14-UI-DEV-01", "ui_application_development_authorized": true, "symbolic_screening_research_authorized": true, "protected_files_verified": 17}` |
| `VAL-02` | Quantitative | School & WorldPop Source Reconciliation | **`PASS`** | `UDISE=1818/385004, APSDMA=1790, WP25=1909023.6` |
| `VAL-03` | Symbolic Logic | 243,931-cell Mutual Exclusivity & Governance Locks | **`PASS`** | `counts={'Potential Search Area — Additional Evidence Required': 146501, 'Constraint-Affected Area': 50576, 'Priority Search Corridor': 37183, 'Insufficient Evidence': 9671}; legal_inact=True; missing_preserved=True` |
| `VAL-04` | Aggregation | 17-Unit & 18-Mandal Cell Count Conservation | **`PASS`** | `u17_sum=243931, m18_sum=243931, prio=37183` |
| `VAL-05` | Spatial/CRS | EPSG:4326 Display GeoJSON Validity & Bounds Check | **`PASS`** | `bounds=[80.1213, 15.9809, 80.8039, 16.591], u17_valid=True, pts=1790` |
| `VAL-06` | Web UI Server | Static 10-Module SPA & Offline Canvas Fallback Assets | **`PASS`** | `index=3211 B, app.js=61211 B, fallback=8415 B` |
| `VAL-07` | Web UI API | SQLite query_nearest_cell Inside & Outside Grid | **`PASS`** | `inside_id=GNT100M_R314_C337, class=Insufficient Evidence; outside=None` |
| `VAL-08` | Exports | CSV Export Dataset (symbolic_units, 17 units + header) | **`PASS`** | `lines=18` |
| `VAL-09` | Exports | ReportLab PDF Export Generator (District & Unit Scoped) | **`PASS`** | `district_bytes=4257, gnt_ew_bytes=4255, sig=%PDF-1.4` |
| `VAL-10` | Guards | Unit Test Suites v1.5 (8/8) & v1.6 (4/4) | **`PASS`** | `v1.5: OK; v1.6: OK` |

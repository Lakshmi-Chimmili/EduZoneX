"""Independent End-to-End Validation Suite for Stage 14 UI, Symbolic Screening, and Quantitative Outputs."""

import csv
import datetime
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())
import geopandas as gpd
import pandas as pd

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution" / "v1"
APP_DIR = ROOT / "13_WebGIS_App"
RES14 = ROOT / "14_Research_Outputs"
VAL_DIR = RES14 / "05_Validation_and_Audit"
V15_DIR = ROOT / "11_Stage14_Design/Execution_Plan/v1.5_Stage14_Phase1_Guards"
V16_DIR = ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards"

sys.path.insert(0, str(V16_DIR))
import stage14_v16_runtime_guards as v16  # noqa: E402


def main() -> None:
    VAL_DIR.mkdir(parents=True, exist_ok=True)
    checks = []

    def record(cid: str, category: str, desc: str, passed: bool, detail: str) -> None:
        checks.append({
            "check_id": cid,
            "category": category,
            "description": desc,
            "status": "PASS" if passed else "FAIL",
            "observed_evidence": detail,
        })
        if not passed:
            raise AssertionError(f"{cid} FAILED: {detail}")

    # 1. Runtime guards v1.5 + v1.6
    pf16 = v16.verify_v16_preflight(ROOT)
    record("VAL-01", "Governance", "v1.5 & v1.6 Preflight Integrity", pf16["preflight_status"] == "PASSED", json.dumps(pf16))

    # 2. Direct Source-to-Output Reconciliation
    src_u17 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_udise_5stratum_units_17.csv")
    src_t2 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_tier2_base_spatial_units_mandals.csv")
    payload = json.loads((APP_DIR / "data/dashboard_payload.json").read_text(encoding="utf-8"))
    k = payload["kpis"]

    sch_ok = (k["udise_schools"] == int(src_u17["total_schools"].sum()) == 1818)
    enr_ok = (k["udise_enrolment"] == int(src_u17["enr_total"].sum()) == 385004)
    aps_ok = (k["apsdma_verified_points"] == int(src_t2.loc[src_t2["tier_scope"] == "LGD_MANDAL_18", "apsdma_unlinked_schools_n"].sum()) == 1790)
    wp_ok = abs(k["wp2025_pop"] - float(src_t2.loc[src_t2["tier_scope"] == "LGD_MANDAL_18", "wp2025_1km_pop_sum"].sum())) < 0.2
    record("VAL-02", "Quantitative", "School & WorldPop Source Reconciliation", sch_ok and enr_ok and aps_ok and wp_ok,
           f"UDISE={k['udise_schools']}/{k['udise_enrolment']}, APSDMA={k['apsdma_verified_points']}, WP25={k['wp2025_pop']}")

    # 3. Symbolic grid mutual exclusivity & non-legalized exclusion invariants
    sgrid = pd.read_parquet(RES14 / "02_Symbolic_Screening/symbolic_screening_grid_243931.parquet")
    cls_counts = sgrid["screening_class"].value_counts().to_dict()
    valid_sum = (len(sgrid) == 243931 and sum(cls_counts.values()) == 243931)
    no_excl = cls_counts.get("Excluded Area", 0) == 0
    legal_inact = set(sgrid["legal_rule_status"].unique()) == {"INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS"}
    no_parcel = set(sgrid["parcel_suitability_implied"].unique()) == {False}
    missing_preserved = bool(sgrid["FLOOD2024_HTTP499_UNAVAILABLE"].all() and sgrid["ESZ_HTTP499_UNAVAILABLE"].all())
    record("VAL-03", "Symbolic Logic", "243,931-cell Mutual Exclusivity & Governance Locks",
           valid_sum and no_excl and legal_inact and no_parcel and missing_preserved,
           f"counts={cls_counts}; legal_inact={legal_inact}; missing_preserved={missing_preserved}")

    # 4. Unit & Mandal aggregation parity
    su17 = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_units_17.csv")
    sm18 = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_mandals_18.csv")
    agg_ok = (
        len(su17) == 17 and len(sm18) == 18
        and int(su17["total_cells_n"].sum()) == 243931
        and int(sm18["total_cells_n"].sum()) == 243931
        and int(su17["n_priority_search_corridor"].sum()) == 37183
        and int(sm18["n_priority_search_corridor"].sum()) == 37183
    )
    record("VAL-04", "Aggregation", "17-Unit & 18-Mandal Cell Count Conservation", agg_ok,
           f"u17_sum={int(su17['total_cells_n'].sum())}, m18_sum={int(sm18['total_cells_n'].sum())}, prio={int(su17['n_priority_search_corridor'].sum())}")

    # 5. GeoJSON CRS & Geometry Validity
    u_gj = gpd.read_file(APP_DIR / "data/units_17.geojson")
    m_gj = gpd.read_file(APP_DIR / "data/mandals_18.geojson")
    s_gj = gpd.read_file(APP_DIR / "data/apsdma_schools_1790.geojson")
    b = u_gj.total_bounds  # minx, miny, maxx, maxy
    crs_ok = (
        str(u_gj.crs) == "EPSG:4326" and str(m_gj.crs) == "EPSG:4326" and str(s_gj.crs) == "EPSG:4326"
        and len(u_gj) == 17 and len(m_gj) == 18 and len(s_gj) == 1790
        and u_gj.geometry.is_valid.all() and m_gj.geometry.is_valid.all()
        and (80.0 <= b[0] <= 80.5) and (15.8 <= b[1] <= 16.3) and (80.5 <= b[2] <= 81.0) and (16.3 <= b[3] <= 16.8)
    )
    record("VAL-05", "Spatial/CRS", "EPSG:4326 Display GeoJSON Validity & Bounds Check", crs_ok,
           f"bounds={b.round(4).tolist()}, u17_valid={bool(u_gj.geometry.is_valid.all())}, pts={len(s_gj)}")

    # 6. Direct In-Process Verification of Web UI Server Logic (SPA Static Assets, /api/cell SQLite Query, CSV Map, ReportLab PDF)
    # Note: Windows sandbox blocks TCP loopback socket bind/connect ([WinError 10013]); live HTTP port 8765 binds via run_webgis.bat outside sandbox.
    sys.path.insert(0, str(APP_DIR))
    import server as web_srv  # noqa: E402

    html_bytes = (APP_DIR / "static/index.html").read_bytes()
    js_bytes = (APP_DIR / "static/app.js").read_bytes()
    fb_bytes = (APP_DIR / "static/fallback_charts_map.js").read_bytes()
    html_ok = b"Guntur School Screening GIS" in html_bytes and len(js_bytes) > 5000 and b"OfflineCanvasGIS" in fb_bytes
    record("VAL-06", "Web UI Server", "Static 10-Module SPA & Offline Canvas Fallback Assets", html_ok,
           f"index={len(html_bytes)} B, app.js={len(js_bytes)} B, fallback={len(fb_bytes)} B")

    c_in = web_srv.query_nearest_cell(16.3067, 80.4365)
    c_out = web_srv.query_nearest_cell(10.0, 70.0)
    cell_api_ok = c_in is not None and c_in["legal_rule_status"] == "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS" and c_out is None
    record("VAL-07", "Web UI API", "SQLite query_nearest_cell Inside & Outside Grid", cell_api_ok,
           f"inside_id={c_in.get('cell_id') if c_in else None}, class={c_in.get('screening_class') if c_in else None}; outside={c_out}")

    csv_path = web_srv.CSV_DATASET_MAP["symbolic_units"]
    csv_txt = csv_path.read_text(encoding="utf-8")
    csv_ok = csv_path.exists() and len(csv_txt.strip().splitlines()) == 18
    record("VAL-08", "Exports", "CSV Export Dataset (symbolic_units, 17 units + header)", csv_ok, f"lines={len(csv_txt.strip().splitlines())}")

    pdf_dist = web_srv.build_pdf_bytes("district")
    pdf_unit = web_srv.build_pdf_bytes("GNT_EW")
    pdf_ok = pdf_dist.startswith(b"%PDF-") and len(pdf_dist) > 2500 and pdf_unit.startswith(b"%PDF-")
    record("VAL-09", "Exports", "ReportLab PDF Export Generator (District & Unit Scoped)", pdf_ok,
           f"district_bytes={len(pdf_dist)}, gnt_ew_bytes={len(pdf_unit)}, sig={pdf_dist[:8].decode(errors='ignore')}")

    # 7. Unit tests v1.5 and v1.6 re-run cleanly
    u15 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(V15_DIR), "-p", "test_*.py"], capture_output=True, text=True, check=True)
    u16 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(V16_DIR), "-p", "test_*.py"], capture_output=True, text=True, check=True)
    record("VAL-10", "Guards", "Unit Test Suites v1.5 (8/8) & v1.6 (4/4)", True,
           f"v1.5: {u15.stderr.strip().splitlines()[-1]}; v1.6: {u16.stderr.strip().splitlines()[-1]}")

    pd.DataFrame(checks).to_csv(VAL_DIR / "validation_checks_register.csv", index=False)

    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rep = f"""# Independent End-to-End Methodology, Screening & Web-GIS Validation Report

- **Generated (UTC):** `{now_utc}`
- **Authorization Baseline:** `AUTH-S14-UI-DEV-01` (`v1.5` & `v1.6` guards `PASSED`)
- **Final Validation Verdict:** **`ALL {len(checks)}/{len(checks)} CHECKS PASSED`**

---

## Validation Summary Table (`validation_checks_register.csv`)

| Check ID | Category | Description | Status | Observed Evidence |
|---|---|---|---|---|
""" + "\n".join(f"| `{c['check_id']}` | {c['category']} | {c['description']} | **`{c['status']}`** | `{c['observed_evidence']}` |" for c in checks) + "\n"
    (VAL_DIR / "INDEPENDENT_VALIDATION_REPORT.md").write_text(rep, encoding="utf-8")
    print(json.dumps({"status": "ALL_VALIDATION_CHECKS_PASSED", "checks_passed": len(checks)}, indent=2))


if __name__ == "__main__":
    main()

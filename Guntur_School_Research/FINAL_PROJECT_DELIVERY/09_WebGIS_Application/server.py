"""Read-only Local Web GIS HTTP Server for Guntur School-Need & Spatial Screening."""

import argparse
import csv
import io
import json
import mimetypes
import sqlite3
import urllib.parse
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
STATIC_DIR = APP_DIR / "static"
ROOT = APP_DIR.parent
RES14 = ROOT / "14_Research_Outputs"

PAYLOAD = json.loads((DATA_DIR / "dashboard_payload.json").read_text(encoding="utf-8"))
DB_URI = (DATA_DIR / "grid_cells.sqlite").as_uri() + "?mode=ro"

CSV_DATASET_MAP = {
    "units_need": RES14 / "01_Quantitative_Analysis/quant_school_need_units_17.csv",
    "mandals_pop": RES14 / "01_Quantitative_Analysis/quant_population_worldpop_mandals_18.csv",
    "road_acc": RES14 / "01_Quantitative_Analysis/quant_road_accessibility_units_17.csv",
    "land_env": RES14 / "01_Quantitative_Analysis/quant_terrain_lulc_env_units_17.csv",
    "symbolic_units": RES14 / "02_Symbolic_Screening/symbolic_screening_units_17.csv",
    "symbolic_mandals": RES14 / "02_Symbolic_Screening/symbolic_screening_mandals_18.csv",
    "symbolic_rules": RES14 / "02_Symbolic_Screening/symbolic_rule_register.csv",
    "symbolic_sensitivity": RES14 / "02_Symbolic_Screening/symbolic_screening_sensitivity.csv",
    "symbolic_r06_alternatives": RES14 / "02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv",
    "scoring_comparison": RES14 / "03_Scoring_Methodology_Evaluation/scoring_methodology_comparison_matrix.csv",
    "provenance": ROOT / "12_Project_Completion_Program/PROJECT_DATA_INTEGRATION_INVENTORY.csv",
    "stage14_evidence": ROOT / "12_Stage14_Execution/v1/03_QA_Reports/Activity_A_Closure_Reconciliation_01/S14_Updated_Consolidated_Evidence_Register.csv",
    "ind_d04_units": RES14 / "04_Methodology_and_Governance/ind_d04_disagreement_by_unit.csv",
    "ulb_govt_diag": RES14 / "04_Methodology_and_Governance/req_s14_01_ulb_govt_layer_summary.csv",
    "legal_lim07": RES14 / "04_Methodology_and_Governance/LEGAL_REVIEW_AND_CLOSURE_REGISTER_LIM07.csv",
    "school_linkage_17": RES14 / "04_Methodology_and_Governance/school_linkage_unit_comparison_17.csv",
    "master_official_evidence": ROOT / "15_Official_Evidence_Acquisition/MASTER_OFFICIAL_EVIDENCE_REGISTER.csv",
    "legal_rule_register": ROOT / "15_Official_Evidence_Acquisition/12_Legal_Review/LEGAL_RULE_STRUCTURED_REGISTER.csv",
    "dept_requests": ROOT / "15_Official_Evidence_Acquisition/DEPARTMENT_WISE_REQUEST_REGISTER.csv",
}


def query_nearest_cell(lat: float, lon: float) -> dict | None:
    conn = sqlite3.connect(DB_URI, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(
            """
            SELECT *, ((lat - ?) * (lat - ?) + (lon - ?) * (lon - ?)) AS d2
            FROM grid_cells
            WHERE lat BETWEEN ? AND ? AND lon BETWEEN ? AND ?
            ORDER BY d2 ASC
            LIMIT 1
            """,
            (lat, lat, lon, lon, lat - 0.0025, lat + 0.0025, lon - 0.0025, lon + 0.0025),
        )
        row = cur.fetchone()
        if row is None:
            return None
        d = dict(row)
        d.pop("d2", None)
        return d
    finally:
        conn.close()


def build_pdf_bytes(scope: str = "district") -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=32, leftMargin=32, topMargin=32, bottomMargin=32)
    styles = getSampleStyleSheet()
    story = []

    kpis = PAYLOAD["kpis"]
    gov = PAYLOAD["governance"]

    story.append(Paragraph("<b>Guntur District School-Need & Spatial Screening Summary Report</b>", styles["Title"]))
    story.append(Paragraph(f"Authorization: {gov['authorization_id']} | Scope: {scope} | CRS: {gov['analysis_crs']} (analysis), {gov['display_crs']} (web display)", styles["Normal"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph(f"<font color='#b91c1c'><b>MANDATORY GOVERNANCE NOTICE:</b> {gov['banner']}</font>", styles["Normal"]))
    story.append(Spacer(1, 12))

    # Section 1: KPI summary
    story.append(Paragraph("<b>1. Verified District & School-Need Indicators (Stage 13 Baseline)</b>", styles["Heading2"]))
    kpi_rows = [
        ["Indicator", "Observed Value", "Source / Disclosure"],
        ["UDISE+ Schools / Enrolment", f"{kpis['udise_schools']:,} / {kpis['udise_enrolment']:,}", "Stage 13 Batch 1 clean 5-stratum (17 units)"],
        ["APSDMA School Points — Unlinked", f"{kpis['apsdma_verified_points']:,} unlinked pts", "Identity linkage to UDISE+ pending DEO crosswalk (REQ-S14-05)"],
        ["District SCR / PTR (All Strata)", f"{kpis['all_scr']} / {kpis['all_ptr']}", "Clean 5-stratum denominator"],
        ["Govt Local Bodies SCR / PTR", f"{kpis['govt_scr']} / {kpis['govt_ptr']}", "982 schools / 85,015 enrolment"],
        ["Private Unaided SCR / PTR", f"{kpis['priv_scr']} / {kpis['priv_ptr']}", "730 schools / 283,626 enrolment"],
        ["WorldPop 1 km (2020 -> 2025)", f"{kpis['wp2020_pop']:,.0f} -> {kpis['wp2025_pop']:,.0f}", "Tier-2 1 km resolution (0 m 100 m downscaling)"],
        ["Census 2011 Status", "QUARANTINED (+79,959 gap)", "DEMAND_USE_PROHIBITED = True"],
    ]
    t1 = Table(kpi_rows, colWidths=[165, 130, 225])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t1)
    story.append(Spacer(1, 12))

    # Section 2: Screening 5-class breakdown
    story.append(Paragraph("<b>2. Explainable Symbolic Screening Results (VAR-A Non-Compensatory Baseline)</b>", styles["Heading2"]))
    s_units = pd.DataFrame(PAYLOAD["units_17"])
    if scope != "district":
        sub_u = s_units[s_units["analysis_unit_id"] == scope]
        if sub_u.empty:
            s_m = pd.DataFrame(PAYLOAD["mandals_18"])
            sub_u = s_m[s_m["mandal_lgd"].astype(str) == str(scope)]
    else:
        sub_u = s_units

    if not sub_u.empty:
        tot = int(sub_u["total_cells_n"].sum())
        c1 = int(sub_u["n_priority_search_corridor"].sum())
        c2 = int(sub_u["n_potential_search_area_additional_evidence_required"].sum())
        c3 = int(sub_u["n_constraint_affected_area"].sum())
        c4 = int(sub_u["n_insufficient_evidence"].sum())
        c5 = 0
        scr_rows = [
            ["Output Class", "Cells (100 m)", "% Share", "Required Evidence / Governance Disclosure"],
            ["1. Provisional Candidate Pool (SYM-R06 VAR-A)", f"{c1:,}", f"{100*c1/tot:.2f}%", "NOT vacant/govt land or verified corridor; requires CCLA tenure, access/ROW, Flood2024, FTL, ESZ & DTM"],
            ["2. Potential Search Area — Addl Evidence", f"{c2:,}", f"{100*c2/tot:.2f}%", "Requires Flood2024, ESZ, DTM, ROW & tenure verification"],
            ["3. Constraint-Affected Area", f"{c3:,}", f"{100*c3/tot:.2f}%", "Mapped RF/Flood/Hydro/IND-D04 disagreement (legal buffers INACTIVE)"],
            ["4. Insufficient Evidence", f"{c4:,}", f"{100*c4/tot:.2f}%", "0% open cover + missing Flood2024/ESZ/DTM/tenure"],
            ["5. Excluded Area (0 Legally Activated)", f"{c5:,}", "0.00%", "0 active exclusions does NOT mean no legal restrictions exist (pending WP14-03)"],
            ["TOTAL VALIDATED CELLS", f"{tot:,}", "100.00%", "100% mutually exclusive deterministic assignment"],
        ]
        t2 = Table(scr_rows, colWidths=[165, 70, 55, 230])
        t2.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ]))
        story.append(t2)
        story.append(Spacer(1, 12))

    # Section 3: Limitations
    story.append(Paragraph("<b>3. Unresolved Limitations & Non-Claim Safeguards</b>", styles["Heading2"]))
    lims = [
        "1. Missing Flood2024 & ESZ (HTTP 499) layers and unverified FTL (11,596 IND-D04 cells) are NEVER treated as zero risk.",
        "2. Copernicus 30 m DSM is surface elevation (DSM_NOT_DTM); HEM remains UNRESOLVED and EPSG:3855 does not imply Indian MSL.",
        "3. District-wide parcel ownership, Sec. 22A status, encumbrance, and physical vacancy remain UNVERIFIED (WP14-05/08 required).",
        "4. APBR statutory rules & setbacks remain INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS.",
    ]
    for ln in lims:
        story.append(Paragraph(ln, styles["Normal"]))
        story.append(Spacer(1, 3))

    doc.build(story)
    return buf.getvalue()


class WebGISHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = urllib.parse.urlparse(path).path
        if clean.startswith("/data/"):
            return str((DATA_DIR / clean[len("/data/"):]).resolve())
        rel = "index.html" if clean in ("", "/") else clean.lstrip("/")
        return str((STATIC_DIR / rel).resolve())

    def _send_json(self, obj: dict, status: int = 200) -> None:
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/favicon.ico":
            self.send_response(HTTPStatus.NO_CONTENT)
            self.end_headers()
            return

        if parsed.path == "/api/overview":
            self._send_json(PAYLOAD)
            return

        if parsed.path == "/api/cell":
            try:
                lat = float(qs["lat"][0])
                lon = float(qs["lon"][0])
            except (KeyError, ValueError):
                self._send_json({"error": "Invalid lat/lon query parameters"}, 400)
                return
            cell = query_nearest_cell(lat, lon)
            if cell is None:
                self._send_json({"found": False, "message": "Click falls outside Guntur 243,931-cell 100 m screening grid."})
            else:
                self._send_json({"found": True, "cell": cell})
            return

        if parsed.path == "/api/parcel":
            mandal_lgd = (qs.get("mandal_lgd") or [""])[0].strip()
            village = (qs.get("village") or [""])[0].strip()
            survey_no = (qs.get("survey_no") or [""])[0].strip()
            subdiv_no = (qs.get("subdiv_no") or [""])[0].strip() or "MAIN"
            if not survey_no:
                self._send_json({"error": "survey_no query parameter is required"}, 400)
                return
            m_obj = next((m for m in PAYLOAD["mandals_18"] if str(m["mandal_lgd"]) == str(mandal_lgd)), None)
            u_obj = next((u for u in PAYLOAD["units_17"] if m_obj and u["analysis_unit_id"] == m_obj["analysis_unit_id"]), None)
            self._send_json({
                "parcel_uid": f"{mandal_lgd or 'UNSPEC'}|{village or 'UNSPEC'}|{survey_no}|{subdiv_no}",
                "parcel_decision": "PENDING_VERIFICATION",
                "eligible_decision_classes": ["FEASIBLE", "FEASIBLE_WITH_CONDITIONS", "NOT_FEASIBLE", "PENDING_VERIFICATION"],
                "legal_rule_status": PAYLOAD["governance"].get("legal_status_banner", "LEGAL RULES: INACTIVE — PENDING OFFICIAL EVIDENCE AND APPROVAL"),
                "cadastral_boundary_status": "UNAVAILABLE — CSS&LR Bhunaksha/FMB/LPM polygons not yet acquired (LTR_01 DRAFT READY)",
                "ownership_tenure_status": "UNAVAILABLE — CCLA Webland / 1-B ROR / Adangal / Vacancy unverified (LTR_02..05 DRAFT READY)",
                "registration_sec22a_status": "UNAVAILABLE — IGRS Encumbrance Certificate & Sec. 22-A verification pending (LTR_06 DRAFT READY)",
                "evidence_completeness": "0/9 parcel-scale requirements verified (Missing Flood2024, FTL, ESZ, DTM, FMB, Webland, Sec.22A, APBR)",
                "environmental_constraints_status": "INCOMPLETE — Missing Flood2024 (HTTP 499), Irrigation FTL (11,596 IND-D04), Forest/ESZ GIS & Uppalapadu status",
                "road_accessibility_status": "UNVERIFIED LEGAL ROW — Separate APSDMA/VTS/PMGSY centerlines held; FMB public road width required",
                "educational_need_context": f"Unit {u_obj['analysis_unit_id']} ({u_obj['analysis_unit_name']}): Govt SCR={u_obj['ind_a01_scr_govt_123']}, Pvt SCR={u_obj['ind_a01_scr_priv_5']} (UDISE+ unlinked to APSDMA)" if u_obj else "District-level UDISE+ (1,818) & WorldPop 1 km verified; select valid mandal_lgd for unit context.",
                "evidence_provenance": "15_Official_Evidence_Acquisition/MASTER_OFFICIAL_EVIDENCE_REGISTER.csv (FAIL-CLOSED_NO_FABRICATED_CLEARANCE)",
                "audit_trail": "Read-only query under AUTH-S14-UI-DEV-01; parcel_execution_authorized=False; missing evidence never treated as zero risk.",
                "document_references_and_dates": "Stage 12A APBR (2017-2026: G.O.4/273/175/145 scans unreviewed; G.O.120 2025-07-13 CAPTCHA-gated); Reorg G.O.186 (2022-04-02).",
            })
            return

        if parsed.path == "/api/export/csv":
            ds = (qs.get("dataset") or ["units_need"])[0]
            fpath = CSV_DATASET_MAP.get(ds)
            if not fpath or not fpath.exists():
                self._send_json({"error": f"Unknown dataset {ds!r}"}, 404)
                return
            raw = fpath.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="guntur_{ds}.csv"')
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if parsed.path == "/api/export/pdf":
            scope = (qs.get("scope") or ["district"])[0]
            pdf_bytes = build_pdf_bytes(scope=scope)
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", f'attachment; filename="guntur_screening_report_{scope}.pdf"')
            self.send_header("Content-Length", str(len(pdf_bytes)))
            self.end_headers()
            self.wfile.write(pdf_bytes)
            return

        super().do_GET()

    def log_message(self, fmt: str, *args) -> None:
        return  # Keep console clean


def main() -> None:
    parser = argparse.ArgumentParser(description="Guntur School-Need & Spatial Screening Local Web GIS Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    srv = ThreadingHTTPServer((args.host, args.port), WebGISHandler)
    print(f"Guntur Web GIS Server listening on http://{args.host}:{args.port}/ (READ-ONLY AUTH-S14-UI-DEV-01)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()

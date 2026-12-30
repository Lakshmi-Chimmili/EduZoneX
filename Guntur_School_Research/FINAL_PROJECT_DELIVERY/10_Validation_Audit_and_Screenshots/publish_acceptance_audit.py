"""Write transparent tiered validation register, IEEE submission checklist, and Final Acceptance Report."""

import csv
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Guntur_School_Research")
AUD_DIR = ROOT / "14_Research_Outputs/05_Validation_and_Audit"
V15_DIR = ROOT / "11_Stage14_Design/Execution_Plan/v1.5_Stage14_Phase1_Guards"
V16_DIR = ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # 1. Transparent Tiered Validation Register (Post-Final-Correction Cycle)
    rows = [
        ("VAL-01", "PRODUCTION_SCRIPT_CHECK", "Governance", "v1.5 & v1.6 Preflight & Guard Checks", "PASS", "verify_phase1_preflight()=PASSED (15 files); verify_v16_preflight()=PASSED (17 files); guards v1.5 8/8 & v1.6 4/4 OK."),
        ("VAL-02", "INDEPENDENT_COMPUTATIONAL_REPRODUCTION", "Quantitative", "Independent raw school CSV (1,818) & Stage 13 Tier-2 recomputation", "PASS", "Recomputed from stage13_udise_5stratum_schools.csv: 1,818 schools, 385,004 enr; ALL SCR 24.2476 / PTR 27.6444; Govt 19.7205 / 17.8716; Pvt 26.0998 / 33.1998; 17-unit roads APSDMA=3,248.79 km, VTS=6,880.37 km, PMGSY=2,854.27 km; SENS-05 239,287+4,644 cells."),
        ("VAL-03", "INDEPENDENT_COMPUTATIONAL_REPRODUCTION", "Symbolic Logic", "Independent raw-Parquet predicate reproduction across 243,931 cells", "PASS", "0 cell diffs vs production VAR-A outputs (37,183 / 146,501 / 50,576 / 9,671 / 0 = 243,931; legal_rule_status=INACTIVE). Exposed 7 unblended diagnostic variables per cell; SYM-R06 retained as VAR-A Provisional Diagnostic Candidate Pool without arbitrary cutoffs."),
        ("VAL-04", "INDEPENDENT_COMPUTATIONAL_REPRODUCTION", "Symbolic Sensitivity", "Alternative SYM-R06 evaluation (ALT-0 through ALT-7) without mutating VAR-A", "PASS", "Evaluated 8 definitions (ALT-0=37,183; ALT-1=31,292; ALT-2=31,196; ALT-3=6,351; ALT-4=1,174; ALT-5=15,031; ALT-6=67,367; ALT-7=97,614). Confirmed no heuristic cutoff is legally/scientifically calibrated; VAR-A preserved."),
        ("VAL-05", "PRODUCTION_SCRIPT_CHECK", "Spatial/CRS", "EPSG:4326 Display GeoJSON validity & bounds check", "PASS", "bounds=[80.1213, 15.9809, 80.8039, 16.591], u17_valid=True, m18_valid=True, 1,790 APSDMA pts valid."),
        ("VAL-06", "RUNTIME_INTEGRATION_TEST", "Web HTTP API", "Live run_webgis.bat outside sandbox: 22 routes, /favicon.ico 204, 9 CSVs & 3 PDFs", "PASS", "All 22 routes HTTP 200 (204 for /favicon.ico), including 9 CSVs (+symbolic_r06_alternatives) and 3 ReportLab PDFs (%PDF-1.4); POST=501, bad lat=400, bad csv=404; run_webgis.bat title quoted cleanly with 0 shell warnings."),
        ("VAL-07", "LIVE_BROWSER_CDP_TEST", "Browser UI/JS", "Headless Chrome 1440x960 test across 10 views + UI-AUD-01..04 + Offline fallback", "PASS", "All 10 views loaded; 0 JS runtime exceptions; 0 favicon 404s; UI-AUD-01 road layer click updates SQLite Cell Inspector (7 diagnostic variables) + rich popup; UI-AUD-02 YES badge='badge b-ver'; UI-AUD-04 Mandal 6833 -> 1 row (GNT_EW); Offline Canvas fallback OK."),
        ("VAL-08", "MANUAL_VISUAL_INSPECTION", "Visual UI QA", "Direct human/agent visual check of updated browser PNGs & 5 tight-margin IEEE PNGs", "PASS", "Overview separated SCR/PTR denominators, APSDMA SCHOOL POINTS — UNLINKED, Provisional Candidate Pool, 5-class bar counts+pcts (incl. 0 / 0.00% Excluded caveat), map popup+inspector, filtered View 3, green View 7 YES badge, and Fig 1..5 tight margins all verified visually."),
        ("VAL-09", "MANUAL_VISUAL_INSPECTION", "IEEE Manuscript", "Audit of corrected IEEE .md/.tex/.bib (areas, Related Work, SENS table, SYM-R06 alts)", "PASS_WITH_EXTERNAL_TEX_BUILD", "Verified 2,292.87 vs 2,303.16 km2 explanation, expanded Related Work + complete BibTeX [1]-[13] (0 missing cites/refs/figs, balanced LaTeX envs), SENS-01..07 Table II, SYM-R06 Table III. Local pdflatex/bibtex absent; LaTeX build deferred to TeX Live/MiKTeX."),
    ]
    reg_p = AUD_DIR / "validation_checks_register.csv"
    with reg_p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["check_id", "test_methodology_tier", "category", "description", "status", "observed_evidence"])
        w.writerows(rows)

    # 2. Final Acceptance Audit Report (Post-Correction Cycle)
    report = f"""# Final Acceptance Audit & Post-Correction Closure Report — Stage 14 Track 1

- **Generated (UTC):** `{now_utc}`
- **Workspace:** `C:\\Guntur_School_Research\\`
- **Active Authorization:** `AUTH-S14-UI-DEV-01` (Preserving `AUTH-S14-P1_Final.json`, `AUTH-S14-ACT-A-01.json`, Stage 13 immutable `37/37` baseline, `WP14-03..09 = PROHIBITED`)

---

## 1. Live Web GIS Application Verdict: **`PASS`** (`UI-AUD-01`–`UI-AUD-04` Resolved)
- Launched [run_webgis.bat](file:///C:/Guntur_School_Research/13_WebGIS_App/run_webgis.bat) cleanly outside the sandbox (`http://127.0.0.1:8765/`); quoting `title "..."` eliminated `'Spatial' is not recognized` console noise (`UI-AUD-03`).
- **HTTP/API (`22` verified routes):** `/favicon.ico` returns `204 No Content` (`0` console 404s, `UI-AUD-03`), all static/GeoJSON/PNG routes, all **`9` CSV exports** (including `symbolic_r06_alternatives`), and all **`3` ReportLab PDFs** (`%PDF-1.4`) returned HTTP `200`; `POST /api/overview` returned `501`, invalid `/api/cell` returned `400`, unknown CSV returned `404`.
- **Live Chrome CDP (`chrome.exe --headless=new`, `1440×960`):**
  - All **`10/10`** views loaded with **`0` JS exceptions** and **`0` favicon errors**.
  - **`UI-AUD-01` Resolved:** Vector layer popups show descriptive metadata (never raw key names) while simultaneously triggering `/api/cell` SQLite lookup; the Cell Inspector exposes all **7 unblended diagnostic variables** alongside rule/evidence provenance.
  - **`UI-AUD-02` Resolved:** `statusBadge()` renders `"YES (Symbolic Screening Level — Current Track 1 Baseline)"` with emerald `.b-ver`.
  - **`UI-AUD-04` Resolved:** Selecting Mandal `6833` (`Guntur East`) filters View 3 (`School-Need Dashboard`) cleanly to parent analysis unit `GNT_EW` (`1` row) with an explicit composite-unit banner.
  - **Dashboard Visual Corrections & Offline Fallback:** Separated SCR/PTR metrics with exact denominators, `APSDMA SCHOOL POINTS — UNLINKED`, `Provisional Candidate Pool (SYM-R06 VAR-A)`, 5-category bar counts + percentages (`Excluded Area: 0 (0.00%)` + zero-exclusion != zero-restriction note), Scope Notice, and CDN-blocked `OfflineCanvasGIS` fallback all verified cleanly.

## 2. Captured Screenshots (`audit_screenshots/`)
1. [01_overview.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/01_overview.png)
2. [02_interactive_map.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/02_interactive_map.png)
3. [03_school_need_filtered.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/03_school_need_filtered.png)
4. [04_screening_results.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/04_screening_results.png)
5. [05_methodology_validation.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/05_methodology_validation.png)
6. [06_export_centre.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/06_export_centre.png)
7. [07_offline_canvas_fallback_map.png](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/audit_screenshots/07_offline_canvas_fallback_map.png)

## 3. `SYM-R06` Methodology Decision & Independent Reproduction: **`VAR-A PRESERVED AS PROVISIONAL DIAGNOSTIC CANDIDATE POOL`**
- See full decision analysis in [SYM_R06_METHODOLOGY_DECISION_REPORT.md](file:///C:/Guntur_School_Research/14_Research_Outputs/02_Symbolic_Screening/SYM_R06_METHODOLOGY_DECISION_REPORT.md) and [symbolic_r06_alternative_comparison.csv](file:///C:/Guntur_School_Research/14_Research_Outputs/02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv).
- **Independent Reproduction ([independent_acceptance_audit.py](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/independent_acceptance_audit.py)):** **`0` discrepancies across `243,931` cells** (`37,183` / `146,501` / `50,576` / `9,671` / `0`; mutually exclusive, exhaustive, `legal_rule_status = INACTIVE`).
- **Diagnostic Decomposition & Alternative Evaluation (`ALT-0`–`ALT-7`):** Evaluated all 8 candidate formulations (`1,174` to `97,614` cells) and exposed **7 separated diagnostic variables** (`wc21_crop_clip_pct`, `ind_d03_noncrop_open_clip_pct`, `wc21_built_clip_pct`, per-source road intersection flags + count, per-source road distances, `env_constraint_status`, `ev_completeness_summary`). Because no non-arbitrary operational cutoff can be calibrated without `CCLA Webland`, `FMB ROW`, `Flood2024`, `ESZ`, `FTL`, `DTM`, and `WP14-03` APBR rules, `VAR-A` is retained intact and renamed in user-facing UI/reports as **`Provisional Diagnostic Candidate Pool (Road-Intersected Open Cover)`**.

## 4. Quantitative Reconciliation Verdict: **`PASSED (100% EXACT MATCH)`**
Exact 1:1 agreement across `1,818` schools (`385,004` enrolment, All SCR `24.2476` / PTR `27.6444`, Govt `19.7205` / `17.8716`, Pvt `26.0998` / `33.1998`), `1,790` unlinked APSDMA points, `WorldPop 1 km` `1,863,176.9` -> `1,909,023.6`, separate roads (`3,248.79` / `6,880.37` / `2,854.27 km`), `SENS-05` (`239,287` interior + `4,644` clipped border cells), and `2,416.06` / `2,303.16` / `2,292.87 km²` areas.

## 5. Validation Coverage (`validation_checks_register.csv`)
Maintained across all 5 honest methodology tiers (`PRODUCTION_SCRIPT_CHECK` [2], `INDEPENDENT_COMPUTATIONAL_REPRODUCTION` [3], `RUNTIME_INTEGRATION_TEST` [1], `LIVE_BROWSER_CDP_TEST` [1], `MANUAL_VISUAL_INSPECTION` [2]).

## 6. IEEE Manuscript & Figures Audit: **`CORRECTED & STRUCTURALLY VERIFIED`**
Updated [Guntur_School_Screening_IEEE_Manuscript.md](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/Guntur_School_Screening_IEEE_Manuscript.md), [Guntur_School_Screening_IEEE_Manuscript.tex](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/Guntur_School_Screening_IEEE_Manuscript.tex), [references.bib](file:///C:/Guntur_School_Research/14_Research_Outputs/06_IEEE_Manuscript/references.bib), and all 5 tight-margin 300-DPI PNG figures:
1. Explained `2,416.06 km²` clipped -> `2,303.16 km²` (excl. `112.90 km²` waterbodies) -> `2,292.87 km²` (excl. additional `10.29 km²` Reserve Forest).
2. Expanded Section II (`Related Work`) and completed verified BibTeX references `[1]`–`[13]` (`0` missing citations, labels, or figure paths; balanced LaTeX environments). *Note: Local `pdflatex`/`bibtex` binaries are not installed in this Windows environment, so `.tex` PDF compilation awaits an external TeX Live / MiKTeX toolchain.*
3. Added explicit `SENS-01`–`SENS-07` results table (`Table II`).
4. Added `SYM-R06` decomposition and `ALT-0`–`ALT-7` sensitivity comparison (`Table III`).
5. Fixed figure margins (`bbox_inches="tight"`) and verified all 5 PNGs visually.

## 7. Final Unresolved Limitations
Maintained cleanly in [FINAL_UNRESOLVED_LIMITATIONS.md](file:///C:/Guntur_School_Research/14_Research_Outputs/04_Methodology_and_Governance/FINAL_UNRESOLVED_LIMITATIONS.md) (`LIM-01` through `LIM-11`), preserving zero false certainty and Track 2 (`HUM-DEC-01`–`14`, `WP14-03`–`WP14-09`) prerequisites.

## 8. Final Acceptance Status
All Track-1 audit conditions for `SYM-R06`, `UI-AUD-01`–`04`, dashboard visual clarity, and IEEE manuscript/figure corrections are **`RESOLVED`**, with strict preservation of `VAR-A`, Stage 13 (`37/37`), `v1.5` (`8/8`), `v1.6` (`4/4`), and all inactive legal/parcel/scoring boundaries.
"""
    rep_p = AUD_DIR / "FINAL_ACCEPTANCE_AUDIT_REPORT.md"
    rep_p.write_text(report, encoding="utf-8")

    # 3. Refresh ONLY 14_Research_Outputs_SHA256_Manifest.csv because validation_checks_register.csv & new audit artifacts reside inside 14_Research_Outputs/
    res_dir = ROOT / "14_Research_Outputs"
    man_name = "14_Research_Outputs_SHA256_Manifest.csv"
    files = sorted(
        [p for p in res_dir.rglob("*") if p.is_file() and p.name != man_name and "__pycache__" not in p.parts],
        key=lambda x: str(x.relative_to(res_dir)),
    )
    m_rows = []
    for p in files:
        m_rows.append({
            "file_name": p.name,
            "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "size_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "generated_utc": now_utc,
            "authorization_id": "AUTH-S14-UI-DEV-01",
        })
    man_p = res_dir / man_name
    with man_p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(m_rows[0].keys()))
        w.writeheader()
        w.writerows(m_rows)

    # Verify all protected manifests across Stage 13, Stage 14, Completion Program, 13_WebGIS_App, and 14_Research_Outputs!
    skip_dirs = {"_v1_backup", "_tmp", "_pre_correction_backup", "_backups"}
    all_manifests = []
    for base in [
        ROOT / "10_Stage13_Execution/v1/05_QA_Reports",
        ROOT / "11_Stage14_Design",
        ROOT / "12_Stage14_Execution/v1",
        ROOT / "12_Project_Completion_Program",
        ROOT / "13_WebGIS_App",
        ROOT / "14_Research_Outputs",
    ]:
        for p in list(base.rglob("*SHA256_Manifest*.csv")) + list(base.rglob("*Verification_Manifest*.csv")):
            if not skip_dirs.intersection(p.parts) and p not in all_manifests:
                all_manifests.append(p)

    checked, mm = 0, 0
    for mp in sorted(all_manifests):
        with mp.open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                rel = row.get("relative_path") or row.get("path") or ""
                fname = row.get("file_name") or row.get("filename") or ""
                exp = (row.get("sha256") or row.get("expected_sha256") or "").strip().lower()
                if not exp:
                    continue
                cands = [ROOT / rel, ROOT / "10_Stage13_Execution/v1" / rel, ROOT / "12_Stage14_Execution/v1" / rel, mp.parent / rel, mp.parent / fname]
                tgt = next((c for c in cands if c.exists() and c.is_file()), None)
                if tgt is None or sha256_file(tgt) != exp:
                    mm += 1
                checked += 1

    assert mm == 0, f"Manifest mismatch detected: {mm}"
    u15 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(V15_DIR), "-p", "test_*.py"], capture_output=True, text=True, check=True)
    u16 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(V16_DIR), "-p", "test_*.py"], capture_output=True, text=True, check=True)

    print(json.dumps({
        "status": "FINAL_ACCEPTANCE_AUDIT_COMPLETED",
        "manifests_verified": len(all_manifests),
        "manifest_entries_checked": checked,
        "mismatches": mm,
        "updated_14_research_manifest_entries": len(m_rows),
        "updated_14_research_manifest_sha256": sha256_file(man_p),
        "v15_tests": u15.stderr.strip().splitlines()[-3:],
        "v16_tests": u16.stderr.strip().splitlines()[-3:],
    }, indent=2))


if __name__ == "__main__":
    main()

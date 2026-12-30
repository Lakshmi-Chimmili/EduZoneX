"""Build 10-slide 16:9 PPTX presentation (pure-stdlib OOXML) and ReportLab manuscript review PDF + TeX batch script."""

import json
import struct
import textwrap
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(r"C:\Guntur_School_Research")
RES14 = ROOT / "14_Research_Outputs"
APP = ROOT / "13_WebGIS_App"
MS_DIR = RES14 / "06_IEEE_Manuscript"
PKG_DIR = RES14 / "07_Final_Delivery_Package"


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", data[16:24])
    return int(w), int(h)


def build_pptx(out_pptx: Path) -> None:
    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    SW, SH = 12192000, 6858000  # 16:9 widescreen (13.333 in x 7.5 in)

    # Verified live metrics loaded directly from committed outputs
    payload = json.loads((APP / "data/dashboard_payload.json").read_text(encoding="utf-8"))
    k = payload["kpis"]
    alts = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv")
    alt_map = {r["alternative_id"]: f"{int(r['resulting_cell_count']):,} ({r['pct_of_243931_grid']:.2f}%)" for _, r in alts.iterrows()}

    slides_spec = [
        {
            "title": "Evidence-Grounded Quantitative & Symbolic School Screening",
            "subtitle": "Guntur District, Andhra Pradesh (18 Mandals, 17 Units, 243,931 Grid Cells) | Track-1 Baseline (AUTH-S14-UI-DEV-01)",
            "bullets": [
                "Title: An Explainable, Constraint-Aware Quantitative-Symbolic Geospatial Framework for School-Need & Feasibility Screening",
                "Zero fabricated weights/scores; Statutory APBR exclusions INACTIVE (WP14-03..09 pending external releases)",
                "Stage 13 Baseline Preserved: ACCEPT BATCH 7 (37/37 SHA-256 Master Manifest; 38/38 Completion Marker)",
                "Deliverables: Quantitative & Symbolic Tables, Read-Only WebGIS, 16-Section IEEE Source, Audit Suite & 15-Slide Defense",
            ],
            "footer": "MANDATORY DISCLOSURE: Screening zones identify diagnostic candidates only - NOT verified parcel availability, ownership, or site suitability.",
            "img": None,
        },
        {
            "title": "1. Problem Statement & Why Traditional GIS/MCDA Fails",
            "subtitle": "Six systematic failure modes observed in naive educational suitability pipelines",
            "bullets": [
                "Management Pooling (SENS-01): Pooling Govt & Private Unaided schools masks localized public SCR/PTR shortages.",
                "Compensatory MCDA Masking: Additive WLC/AHP lets road proximity mask flood, waterbody, or statutory prohibitions.",
                "Null-as-Safe Fallacy: Missing APSDMA Flood2024 & ESZ (HTTP 499) datasets silently default to zero hazard risk.",
                "Reorganization & Terrain Bias: Census 2011 (+79,959 gap) and Copernicus DSM (17.12% canopy/built bias) distort ground truth.",
            ],
            "footer": "Controlled synthetic check: Naive AHP-WLC admits 3 hard-constraint-violating parcels into Top-3 without constraint gating.",
            "img": None,
        },
        {
            "title": "2. Research Motivation, Objectives & Governance Locks",
            "subtitle": "Designing a reproducible, uncertainty-preserving Track-1 decision support pipeline",
            "bullets": [
                "Objective 1: Quantify clean 5-stratum UDISE+ (2024-25) capacity & accessibility without forced joins.",
                "Objective 2: Enforce 8-construct evidence completeness (V+P+U+X+NA == 8) on every entity & grid cell.",
                "Objective 3: Partition 243,931 cells deterministically via non-compensatory precedence rules (SYM-R01..R06).",
                "Governance Locks: restricted_access, legal_activation, parcel_execution & suitability_scoring stay FALSE.",
            ],
            "footer": "AUTH-S14-UI-DEV-01 preserves AUTH-S14-P1_Final.json, AUTH-S14-ACT-A-01.json & runtime guards (v1.5 8/8, v1.6 4/4).",
            "img": RES14 / "06_IEEE_Manuscript/figures/fig5_stage14_evidence_dispositions.png",
        },
        {
            "title": "3. Study Area & Validated Multi-Source Datasets",
            "subtitle": "Reconstituted Guntur District (G.O.Ms.No.186/187/188, 02.04.2022) in Native EPSG:32644",
            "bullets": [
                "Clipped Footprint: 2,416.06 km2 | Excl. Waterbodies: 2,303.16 km2 (-112.90 km2) | Excl. WB+RF: 2,292.87 km2 (-10.29 km2).",
                "Administrative Geometry: 18 LGD Mandals mapped to 17 Analysis Units (GNT_EW = 6833 + 5074 urban parity).",
                f"Schools & Population: {k['udise_schools']:,} UDISE+ schools ({k['udise_enrolment']:,} enrolment) & WorldPop 1 km (1,909,023.6 in 2025).",
                "EO & Vectors: Clipped ESA WorldCover 10m v200, Copernicus GLO-30 DSM (2.68M px), 3 separate road layers & 47 Stage 14 items.",
            ],
            "footer": "Zero 100 m downscaling of 1 km WorldPop data; APSDMA (1,790 pts) kept unlinked from UDISE+ (1,818).",
            "img": RES14 / "06_IEEE_Manuscript/figures/fig1_study_area_units_apsdma.png",
        },
        {
            "title": "4. Data Cleaning, Quarantine & Spatial Reconciliation",
            "subtitle": "Eliminating edge inflation, stale census artifacts & premature record joins",
            "bullets": [
                "Census 2011 Quarantine (IND-B04): Legacy village sum (2,280,250) exceeds mandal baseline (2,200,291) by +79,959 -> PROHIBITED.",
                "Border Clipping (SENS-05): Exact vector clipping across 4,644 border cells (4,409 centroid -0.25 pp; 235 subpixel -1.68 pp).",
                "School Identity Separation (LIM-10): +28 net delta (1,818 UDISE+ vs 1,790 APSDMA; +71 in GNT_EW) -> zero fuzzy/spatial auto-join.",
                "Partial ULB Govt Layer (LIM-04): 1,858 polygons (3,736.05 ha) only in Guntur/Pedakakani (incl. 789 Donka/490 Sikam) -> retired.",
            ],
            "footer": "Dual-denominator & missing-row counts preserved cleanly (BPL=1, Minority=390, CWSN=868 never coerced to zero).",
            "img": None,
        },
        {
            "title": "5. Quantitative School-Need Findings (Clean 5-Stratum SCR/PTR)",
            "subtitle": f"{k['udise_schools']:,} Institutions Serving {k['udise_enrolment']:,} Learners Without Pooled Distortion",
            "bullets": [
                "MGMT_1_GOVT_LOCAL (982 schools, 85,015 enr): SCR = 19.72 (4,311 cls) | PTR = 17.87 (4,757 tch).",
                "MGMT_2_GOVT_AIDED (90 schools, 11,928 enr): SCR = 22.17 | PTR = 28.54.",
                "MGMT_3_PRIVATE_UNAIDED (730 schools, 283,626 enr): SCR = 26.10 | PTR = 33.20.",
                "Pooled Distortion (ALL_STRATA): Shifts SCR -> 24.25 & PTR -> 27.64; alters rank order (rho = 0.8676 SCR / 0.8431 PTR).",
                "Conditional Gap Masking (SENS-02): Ramp-conditioned handrail deficit is 29.20% vs naive all-school rate 7.70%.",
            ],
            "footer": "Unit Govt SCR spans 11.62 to 25.68 (GNT_EW); Private SCR reaches 41.15 (Kakumanu 5083).",
            "img": RES14 / "06_IEEE_Manuscript/figures/fig2_mgmt_scr_ptr_comparison.png",
        },
        {
            "title": "6. Terrain DSM Bias, Hydro Disagreement & Road Spread",
            "subtitle": "Empirical proof against uncalibrated EO & merged-road assumptions",
            "bullets": [
                "Copernicus 30 m DSM Bias (LIM-08): 17.12% mean built+tree bias (rho = 0.6334 vs slope); 155,762 decile-0 zero-bias cells.",
                "Vertical Datum Unresolved: EPSG:3855 (EGM2008) & missing HEM lineage do NOT verify Indian MSL bare-earth DTM.",
                "IND-D04 Hydro Disagreement (11,596 cells; LIM-03): 10,094 (87.05%) APSAC vector-only vs 1,502 (12.95%) WorldCover optical-only.",
                "Unmerged Road Spread (SENS-06; LIM-05): APSDMA (3,248.79 km), VTS (6,880.37 km), PMGSY (2,854.27 km) -> mean spread 262.69 m.",
            ],
            "footer": "d_min == 0 m confirms 100 m geometric line hit ONLY, NOT legal public Right-of-Way (FMB required).",
            "img": None,
        },
        {
            "title": "7. Proposed Quantitative-Symbolic Architecture & 8-Construct Gate",
            "subtitle": "Three strictly decoupled analytical tiers governed by cryptographic provenance",
            "bullets": [
                "Tier 1 (UDISE+ 17 Units) -> Tier 2 (WorldPop 1 km, Roads, 3 Area Denoms) -> Tier 3 (100 m Grid, N = 243,931).",
                "8-Construct Completeness Invariant: Verified (V=2) + Provisional (P=2) + Unresolved (U=1) + Unavailable (X=1) + N/A (NA=2) == 8.",
                "Strict Metadata Separation: record_metadata_validation_status never promotes technical records to legal or tenure clearance.",
                "Hard Precedence Order avoids compensatory score trade-offs between hazard uncertainty and proximity.",
            ],
            "footer": "Fig. 0 illustrates full data flow, runtime guard verification, Read-Only WebGIS & Track-2 Closure Gates.",
            "img": RES14 / "06_IEEE_Manuscript/figures/fig0_methodology_workflow.png",
        },
        {
            "title": "8. Non-Compensatory Symbolic Rules (SYM-R01 to SYM-R06)",
            "subtitle": "Explainable logical predicates executed deterministically across all 243,931 cells",
            "bullets": [
                "SYM-R01 (Prio 1 -> Excluded Area): L_active(g) == 1 (Currently 0 cells; APBR G.O.119-273 legally INACTIVE).",
                "SYM-R02 (Prio 2 -> Constraint-Affected): Mapped Reserve Forest, Krishna Flood, or Hydro Polygon overlap (49,463 cells).",
                "SYM-R03 (Prio 3 -> Constraint-Affected): IND-D04 hydro disagreement or WorldCover water/wetland > 0% (+1,113 = 50,576).",
                "SYM-R04 (Prio 4 -> Insufficient Evidence): Clipped open cover <= 0% under missing Flood2024/ESZ/DTM (9,671 cells).",
                "SYM-R05A/B (Prio 5-6 -> Potential Search) & SYM-R06 (Prio 7 -> Provisional Pool): 146,501 off-road/flood vs 37,183 road-hit.",
            ],
            "footer": "Zero cell-level heuristic weighting; every grid cell exposes exact rule_id & evidence_gate.",
            "img": None,
        },
        {
            "title": "9. Five-Category Screening Partition & SYM-R06 Deep Audit",
            "subtitle": "Full VAR-A spatial outcome & 7 separated diagnostic disclosures on candidate cells",
            "bullets": [
                "1. Provisional Diagnostic Candidate Pool (SYM-R06): 37,183 cells (15.24%) - NOT vacant/govt land or verified corridor.",
                "2. Potential Search Area - Addl Evidence: 146,501 (60.06%) | 3. Constraint-Affected: 50,576 (20.73%) | 4. Insufficient: 9,671 (3.96%).",
                "SYM-R06 Critical Audit (LIM-06): 78.92% (29,344) crop-only cover; 5,881 <50% open; 2,719 >=50% built; 8,802 hit all 3 roads.",
                "Mitigation Applied: Retains VAR-A intact alongside 7 non-blended cell diagnostic columns (no arbitrary threshold substitution).",
            ],
            "footer": "0.00% Excluded Area reflects INACTIVE legal status and does NOT certify zero statutory prohibitions.",
            "img": RES14 / "06_IEEE_Manuscript/figures/fig3_symbolic_screening_5class_grid.png",
        },
        {
            "title": "10. Sensitivity Studies (SENS-01..07) & SYM-R06 Alternatives",
            "subtitle": "Testing governance variants (VAR-A/B/C) & 8 reformulations (ALT-0..ALT-7)",
            "bullets": [
                "VAR-B Precautionary Variant: Moves 60,144 coarse flood cells to Insufficient Evidence; VAR-A pool stays stable (37,183).",
                f"ALT-0 (VAR-A): {alt_map['ALT-0']} | ALT-1 (>=50% open, <50% built): {alt_map['ALT-1']} | ALT-2: {alt_map['ALT-2']}.",
                f"Non-Crop Strict Filters: ALT-3 (noncrop>0) = {alt_map['ALT-3']} | ALT-4 (>=25% noncrop) = {alt_map['ALT-4']} | ALT-5 (>=2 rds) = {alt_map['ALT-5']}.",
                f"Proximity Bounds: ALT-6 (<=100 m, >=50% open) = {alt_map['ALT-6']} | ALT-7 (<=250 m) = {alt_map['ALT-7']}.",
            ],
            "footer": "All 13 SENS-01..07 contracts pass exact row locks (54, 6, 180, 35, 6, 120, 9, 18, 48, 6, 144, 252, 11,596).",
            "img": RES14 / "06_IEEE_Manuscript/figures/fig4_symbolic_sensitivity_variants.png",
        },
        {
            "title": "11. Interactive Read-Only Web GIS & Offline Capabilities",
            "subtitle": "13_WebGIS_App: 10 modular views, sub-5ms SQLite cell lookup, two-tone D04 & HTML5 Canvas fallback",
            "bullets": [
                "Live Stack: Python HTTP server (server.py), Read-Only SQLite (?mode=ro, 151 MB), WGS84 GeoJSON & raster overlays.",
                "Enhanced Legends & Closures: Two-tone IND-D04 PNG (10,094 Orange vs 1,502 Cyan) + View 4/5/6/9 LIM disclosure warnings.",
                "Simultaneous Road + Cell Inspection: Road/polygon clicks trigger instant /api/cell query displaying 7 diagnostics & 8-construct gate.",
                "Offline Resilience & Exports: Zero-CDN HTML5 Canvas mode + 13 live CSV dataset routes + scoped ReportLab PDF generation.",
            ],
            "footer": "Verified across 1280x800 & 1440x960 headless Chrome CDP sessions with 0 console errors & invariant SQLite SHA-256.",
            "img": RES14 / "05_Validation_and_Audit/audit_screenshots/02_interactive_map.png",
        },
        {
            "title": "12. Comparison with Base Paper (Agrawal & Gupta 2026) & MCDA",
            "subtitle": "Advancing Indian RTE GIS siting from heuristic buffers/WLC to audited symbolic screening",
            "bullets": [
                "Agrawal & Gupta (2026 ISPRS): 326 Bara villages, Census 2011 unquarantined, 475 GPS points manual DISE join, 1km/3km buffers.",
                "Our District Scale (3.2x Area): 2,416 km2 / 243,931 cells, Census 2011 quarantined (+79,959), zero forced school joins.",
                "Against Compensatory MCDA (AHP/WLC/TOPSIS): Prevents trade-offs masking Flood2024/ESZ gaps & quantifies 8-construct uncertainty.",
                "Production Trade-off: Preserves honest provisional boundaries rather than emitting overconfident rankings on missing FMB/DTM data.",
            ],
            "footer": "Exact base citation verified directly from uploaded ISPRS Archives Vol. XLVIII-4/W19-2025, pp. 5-13 (2026).",
            "img": None,
        },
        {
            "title": "13. Validation, Independent Audits & Reproducibility Chain",
            "subtitle": "Zero-diff analytical replay, runtime guard tests & full workspace/delivery SHA-256 manifests",
            "bullets": [
                "Stage 13 Immutability: ACCEPT BATCH 7 (37/37 Master Manifest + 38/38 batch_7_DONE.json untouched).",
                "Zero-Diff Replay (run_final_quant_sym_sens_audit.py): 0/243,931 grid mismatches, 8-construct invariant 100% pass.",
                "Manuscript & Package Checks: 40/40 empirical tokens verified across 16-sec .tex/.md, 15 BibTeX refs & Overleaf zip.",
                "WebGIS Regression: 39 HTTP GET 200 (+favicon 204), 10/10 Chrome views, CSV/PDF binary checks, invariant SQLite digest.",
            ],
            "footer": "Clean backups preserved under C:\\Guntur_School_Research\\_backups\\master_completion_cycle\\.",
            "img": RES14 / "05_Validation_and_Audit/audit_screenshots/01_overview.png",
        },
        {
            "title": "14. Critical Limitations, Track-2 Prerequisites & Conclusion",
            "subtitle": "Transparent engineering roadmap from Track-1 screening to Track-2 parcel clearance",
            "bullets": [
                "Track 2 External Data Holds (LIM-01..05, 08..10): CCLA Webland/Sec.22A/FMB (REQ-S14-01), Flood2024/FTL (02), ESZ (03), DTM (06), DEO (05).",
                "Human Governance Gates (LIM-07, LIM-09): HUM-DEC-01 (CAPTCHA LGD/Gazettes 485-487) & HUM-DEC-02/03 (4 APBR scans).",
                "Toolchain Note (LIM-11): Upload Overleaf_LaTeX_Package.zip to Overleaf or run compile_ieee_latex.bat with MiKTeX/TeX Live.",
                "Conclusion: Rigorous Track-1 quantitative-symbolic framework + WebGIS ready for immediate planning & Track-2 handoff.",
            ],
            "footer": "Complete delivery bundle archived in C:\\Guntur_School_Research\\FINAL_PROJECT_DELIVERY\\ with SHA-256 manifest.",
            "img": None,
        },
    ]

    def txt_p(s: str, size_pt: int = 13, bold: bool = False, color_hex: str = "F1F5F9") -> str:
        return (
            f'<a:p><a:pPr marL="180000" indent="-180000" spcAft="90000"><a:buChar char="&#x2022;"/></a:pPr>'
            f'<a:r><a:rPr lang="en-US" sz="{size_pt*100}" b="{"1" if bold else "0"}" dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f'<a:latin typeface="Segoe UI"/></a:rPr><a:t>{escape(s)}</a:t></a:r></a:p>'
        )

    def box_xml(sid: int, name: str, x: int, y: int, cx: int, cy: int, paras_xml: str, fill_hex: str | None = None, border_hex: str | None = None) -> str:
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if fill_hex else "<a:noFill/>"
        ln_xml = f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{border_hex}"/></a:solidFill></a:ln>' if border_hex else "<a:ln><a:noFill/></a:ln>"
        return (
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{fill_xml}{ln_xml}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="91440" tIns="68580" rIns="91440" bIns="68580"/><a:lstStyle/>{paras_xml}</p:txBody></p:sp>'
        )

    def pic_xml(sid: int, rId: str, x: int, y: int, cx: int, cy: int) -> str:
        return (
            f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="img_{sid}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rId}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
        )

    with zipfile.ZipFile(out_pptx, "w", zipfile.ZIP_DEFLATED) as z:
        n_slides = len(slides_spec)
        media_idx = 0
        slide_overrides = "\n".join(
            f'<Override PartName="/ppt/slides/slide{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            for i in range(n_slides)
        )
        z.writestr("[Content_Types].xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
  <Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
{slide_overrides}
</Types>""")

        z.writestr("_rels/.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>""")

        sld_id_list = "\n".join(f'    <p:sldId id="{256+i}" r:id="rId{i+2}"/>' for i in range(n_slides))
        pres_rels = "\n".join(
            f'  <Relationship Id="rId{i+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i+1}.xml"/>'
            for i in range(n_slides)
        )
        z.writestr("ppt/presentation.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" saveSubsetFonts="1">
  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
  <p:sldIdLst>
{sld_id_list}
  </p:sldIdLst>
  <p:sldSz cx="{SW}" cy="{SH}" type="screen16x9"/>
  <p:notesSz cx="{SH}" cy="{SW}"/>
</p:presentation>""")

        z.writestr("ppt/_rels/presentation.xml.rels", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
{pres_rels}
</Relationships>""")

        z.writestr("ppt/theme/theme1.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="GunturDarkSlate">
  <a:themeElements>
    <a:clrScheme name="Guntur">
      <a:dk1><a:srgbClr val="0F172A"/></a:dk1><a:lt1><a:srgbClr val="F8FAFC"/></a:lt1>
      <a:dk2><a:srgbClr val="1E293B"/></a:dk2><a:lt2><a:srgbClr val="CBD5E1"/></a:lt2>
      <a:accent1><a:srgbClr val="38BDF8"/></a:accent1><a:accent2><a:srgbClr val="10B981"/></a:accent2>
      <a:accent3><a:srgbClr val="F59E0B"/></a:accent3><a:accent4><a:srgbClr val="EF4444"/></a:accent4>
      <a:accent5><a:srgbClr val="A855F7"/></a:accent5><a:accent6><a:srgbClr val="64748B"/></a:accent6>
      <a:hlink><a:srgbClr val="38BDF8"/></a:hlink><a:folHlink><a:srgbClr val="94A3B8"/></a:folHlink>
    </a:clrScheme>
    <a:fontScheme name="Segoe"><a:majorFont><a:latin typeface="Segoe UI"/></a:majorFont><a:minorFont><a:latin typeface="Segoe UI"/></a:minorFont></a:fontScheme>
    <a:fmtScheme name="Basic"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>
  </a:themeElements>
</a:theme>""")

        z.writestr("ppt/slideMasters/slideMaster1.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="0F172A"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
  <p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
  <p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>
</p:sldMaster>""")

        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>""")

        z.writestr("ppt/slideLayouts/slideLayout1.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">
  <p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
</p:sldLayout>""")

        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>""")

        for idx, s in enumerate(slides_spec, start=1):
            has_img = s["img"] is not None and s["img"].exists()
            title_xml = f'<a:p><a:r><a:rPr lang="en-US" sz="2400" b="1" dirty="0"><a:solidFill><a:srgbClr val="F8FAFC"/></a:solidFill><a:latin typeface="Segoe UI"/></a:rPr><a:t>{escape(s["title"])}</a:t></a:r></a:p>'
            sub_xml = f'<a:p><a:r><a:rPr lang="en-US" sz="1250" dirty="0"><a:solidFill><a:srgbClr val="38BDF8"/></a:solidFill><a:latin typeface="Segoe UI"/></a:rPr><a:t>{escape(s["subtitle"])}</a:t></a:r></a:p>'
            header = box_xml(2, "Header", 457200, 274320, 11277600, 914400, title_xml + sub_xml, fill_hex="162032", border_hex="334155")

            b_paras = "".join(txt_p(b, size_pt=13 if has_img else 15) for b in s["bullets"])
            body_w = 5700000 if has_img else 11277600
            body = box_xml(3, "Body", 457200, 1340000, body_w, 4650000, b_paras, fill_hex="162032", border_hex="334155")

            foot_p = f'<a:p><a:r><a:rPr lang="en-US" sz="1050" b="1" dirty="0"><a:solidFill><a:srgbClr val="FDE68A"/></a:solidFill><a:latin typeface="Segoe UI"/></a:rPr><a:t>{escape(s["footer"])}</a:t></a:r></a:p>'
            footer = box_xml(4, "Footer", 457200, 6160000, 11277600, 440000, foot_p, fill_hex="7F1D1D", border_hex="EF4444")

            shapes = header + body + footer
            rel_extra = ""
            if has_img:
                media_idx += 1
                mname = f"media_{media_idx}.png"
                z.writestr(f"ppt/media/{mname}", s["img"].read_bytes())
                pw, ph = png_size(s["img"])
                max_w, max_h = 5300000, 4650000
                scale = min(max_w / pw, max_h / ph)
                dcx, dcy = int(pw * scale), int(ph * scale)
                dx = 6380000 + (max_w - dcx) // 2
                dy = 1340000 + (max_h - dcy) // 2
                shapes += pic_xml(5, "rId2", dx, dy, dcx, dcy)
                rel_extra = f'\n  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{mname}"/>'

            z.writestr(f"ppt/slides/slide{idx}.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="0F172A"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>
  <p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>{shapes}</p:spTree></p:cSld>
</p:sld>""")

            z.writestr(f"ppt/slides/_rels/slide{idx}.xml.rels", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>{rel_extra}
</Relationships>""")


def build_preview_pdf(out_pdf: Path) -> None:
    md_text = (MS_DIR / "Guntur_School_Screening_IEEE_Manuscript.md").read_text(encoding="utf-8")
    styles = getSampleStyleSheet()
    st_warn = ParagraphStyle("WarnHdr", parent=styles["Normal"], fontSize=8.5, textColor=colors.HexColor("#991b1b"), backColor=colors.HexColor("#fef2f2"), borderPadding=5)
    st_h1 = ParagraphStyle("MH1", parent=styles["Title"], fontSize=14, leading=17, spaceAfter=8)
    st_h2 = ParagraphStyle("MH2", parent=styles["Heading2"], fontSize=11, leading=13, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#0f172a"))
    st_p = ParagraphStyle("MP", parent=styles["Normal"], fontSize=9.2, leading=12.5, spaceAfter=4)

    doc = SimpleDocTemplate(str(out_pdf), pagesize=A4, leftMargin=40, rightMargin=40, topMargin=36, bottomMargin=36)
    story = [
        Paragraph("<b>NON-LATEX REPORTLAB PREVIEW EDITION:</b> pdflatex/bibtex are absent on this Windows host. Compile <i>Guntur_School_Screening_IEEE_Manuscript.tex</i> + <i>references.bib</i> on TeX Live, MiKTeX, or Overleaf for camera-ready IEEEtran two-column layout.", st_warn),
        Spacer(1, 10),
    ]
    in_table = False
    tbl_rows = []

    def flush_table() -> None:
        nonlocal tbl_rows, in_table
        if tbl_rows:
            cleaned = [r for r in tbl_rows if not all(set(c.strip()) <= set("-:") for c in r)]
            if cleaned:
                n_cols = max(len(r) for r in cleaned)
                cw = (7.0 * inch) / max(n_cols, 1)
                st_cell = ParagraphStyle("TC", parent=styles["Normal"], fontSize=6.8, leading=8.4)
                st_hdr = ParagraphStyle("TH", parent=styles["Normal"], fontSize=7.0, leading=8.5, textColor=colors.white)
                para_rows = []
                for r_i, row in enumerate(cleaned):
                    padded = row + [""] * (n_cols - len(row))
                    sty = st_hdr if r_i == 0 else st_cell
                    para_rows.append([Paragraph(escape(c), sty) for c in padded])
                t = Table(para_rows, colWidths=[cw] * n_cols, repeatRows=1)
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                story.append(t)
                story.append(Spacer(1, 6))
        tbl_rows = []
        in_table = False

    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            in_table = True
            cells = [c.strip().replace("**", "").replace("`", "") for c in s[1:-1].split("|")]
            tbl_rows.append(cells)
            continue
        if in_table:
            flush_table()
        if not s or s == "---":
            continue
        if s.startswith("!["):
            m_path = s.split("](")[-1].rstrip(")")
            img_p = MS_DIR / m_path
            if img_p.exists():
                pw, ph = png_size(img_p)
                max_w = 6.9 * inch
                story.append(RLImage(str(img_p), width=max_w, height=max_w * ph / pw))
                story.append(Spacer(1, 6))
            continue
        clean = escape(s.replace("**", "").replace("`", "").replace("$", ""))
        if s.startswith("# "):
            story.append(Paragraph(clean[2:], st_h1))
        elif s.startswith("## "):
            story.append(Paragraph(clean[3:], st_h2))
        elif s.startswith("### "):
            story.append(Paragraph(f"<b>{clean[4:]}</b>", st_p))
        else:
            story.append(Paragraph(clean, st_p))
    flush_table()
    doc.build(story)


def main() -> None:
    PKG_DIR.mkdir(parents=True, exist_ok=True)
    pptx_p = PKG_DIR / "Guntur_School_Screening_Presentation.pptx"
    prev_pdf_p = MS_DIR / "Guntur_School_Screening_Manuscript_Preview_ReportLab.pdf"
    bat_p = MS_DIR / "compile_ieee_latex.bat"

    build_pptx(pptx_p)
    build_preview_pdf(prev_pdf_p)
    bat_p.write_text(
        "@echo off\n"
        "cd /d \"%~dp0\"\n"
        "pdflatex -interaction=nonstopmode Guntur_School_Screening_IEEE_Manuscript.tex\n"
        "bibtex Guntur_School_Screening_IEEE_Manuscript\n"
        "pdflatex -interaction=nonstopmode Guntur_School_Screening_IEEE_Manuscript.tex\n"
        "pdflatex -interaction=nonstopmode Guntur_School_Screening_IEEE_Manuscript.tex\n",
        encoding="utf-8",
    )

    with zipfile.ZipFile(pptx_p, "r") as z:
        slides = [n for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        media = [n for n in z.namelist() if n.startswith("ppt/media/")]

    print(json.dumps({
        "pptx_path": str(pptx_p),
        "pptx_bytes": pptx_p.stat().st_size,
        "pptx_slides": len(slides),
        "pptx_embedded_images": len(media),
        "preview_pdf_path": str(prev_pdf_p),
        "preview_pdf_bytes": prev_pdf_p.stat().st_size,
        "preview_pdf_header": prev_pdf_p.read_bytes()[:8].decode(errors="ignore"),
        "compile_bat": str(bat_p),
    }, indent=2))


if __name__ == "__main__":
    main()

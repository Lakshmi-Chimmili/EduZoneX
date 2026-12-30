"""Generate 300-DPI IEEE Publication Figures directly from verified Stage 13 & Stage 14 datasets."""

import os
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution/v1"
RES14 = ROOT / "14_Research_Outputs"
FIG_DIR = RES14 / "06_IEEE_Manuscript/figures"


def generate_fig0_workflow() -> None:
    fig, ax = plt.subplots(figsize=(10.2, 5.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc, ec):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", facecolor=fc, edgecolor=ec, linewidth=1.3)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="top", fontsize=7.6, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h - 5.0, body, ha="center", va="top", fontsize=6.5, color="#1e293b", linespacing=1.25)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#334155"))

    # Column 1: Multi-Source Validated Inputs
    box(2, 35, 22, 16, "1. Multi-Source Inputs",
        "• UDISE+ (1,818; unlinked)\n• APSDMA Pts (1,790)\n• WorldPop 1 km (2020/25)\n• Census 2011 (Quarantined)\n• ESA WorldCover 10m (v200)\n• Copernicus DSM 30m", "#e0f2fe", "#0284c7")
    box(2, 13, 22, 17, "2. Separate Physics & Law",
        "• 3 Unmerged Roads (3.2k/6.9k/2.9k)\n• Reserve Forest & Hydro Polygons\n• IND-D04 Disagreement (11,596)\n• Flood2024 & ESZ (HTTP 499 Gap)\n• APBR G.O.119–273 (INACTIVE)\n• CCLA / FMB (REQ-S14-01 Pending)", "#fef3c7", "#d97706")

    # Column 2: Stage 13 Runtime Guards & Quantitative Tiers
    box(29, 34, 21, 17, "3. Quantitative Metrics",
        "• Tier 1: Clean 5-Stratum SCR/PTR\n  (Govt 19.72 / Priv 26.10 SCR)\n• Tier 2: 3-Denom Areas & 1 km WP\n  (2,416 / 2,303 / 2,293 km²)\n• 4,644 Clipped Border Cells\n• SENS-01..07 Empirical Checks", "#dcfce7", "#059669")
    box(29, 13, 21, 17, "4. Runtime & Audit Guards",
        "• Zero Forced Joins / No Pooling\n• DSM != DTM (17.12% Bias)\n• Zero WorldPop 100m Downscale\n• Batch 0–7 SHA-256 (37/37)\n• 8-Construct Completeness Gate\n  V+P+U+X+NA == 8 (All Cells)", "#f1f5f9", "#475569")

    # Column 3: Explainable Symbolic Reasoning
    box(55, 20, 21, 31, "5. Symbolic Grid (243,931 @ 100m)",
        "R01: Excluded Area (0; Inactive)\nR02–03: Constraint-Affected\n   (50,576; incl. 11,596 D04)\nR04: Insufficient Evid (9,671)\nR05A/B: Addl Evidence (146,501)\nR06: Provisional Candidate Pool\n   (VAR-A = 37,183; ALT-0..7 Audit)\n\n[Zero Suitability Scores]", "#ede9fe", "#7c3aed")

    # Column 4: Outputs & Track 2 Gate
    box(80, 35, 18, 16, "6. Read-Only WebGIS & QA",
        "• 10 Views + SQLite RO\n• Offline Canvas Fallback\n• CSV & ReportLab PDF\n• IEEE Manuscript (16 Sec)\n• 15-Slide Defense Deck", "#cffafe", "#0891b2")
    box(80, 13, 18, 17, "7. Track 2 Closure Gates",
        "• HUM-DEC-01: CAPTCHA\n• HUM-DEC-02/03: Scans\n• REQ-S14-01..06 Dispatch\n• Flood2024 / ESZ / FTL\n• DTM / CCLA -> WP14-03..09", "#fee2e2", "#dc2626")

    arrow(24.6, 43, 28.4, 43)
    arrow(24.6, 21.5, 28.4, 21.5)
    arrow(39.5, 30.6, 39.5, 33.4)
    arrow(50.6, 42, 54.4, 38)
    arrow(50.6, 21.5, 54.4, 29)
    arrow(76.6, 42, 79.4, 42)
    arrow(76.6, 24, 79.4, 22)

    ax.set_title("Fig. 0. End-to-End Evidence-Grounded Quantitative–Symbolic Screening & Governance Workflow (Track 1 Baseline)", fontsize=9.2, fontweight="bold", pad=6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig0_methodology_workflow.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 8.5, "axes.titlesize": 10, "axes.labelsize": 8.5})
    generate_fig0_workflow()

    # Fig 1: Study Area 17 Analysis Units + Unlinked APSDMA 1,790 School Points + Reserve Forest
    u = gpd.read_file(ROOT / "13_WebGIS_App/data/units_17.geojson")
    pts = gpd.read_file(ROOT / "13_WebGIS_App/data/apsdma_schools_1790.geojson")
    rf = gpd.read_file(ROOT / "13_WebGIS_App/data/overlay_reserve_forest.geojson")

    fig, ax = plt.subplots(figsize=(7.2, 5.4), dpi=300)
    u.plot(ax=ax, color="#f8fafc", edgecolor="#334155", linewidth=0.9)
    rf.plot(ax=ax, color="#15803d", alpha=0.55, edgecolor="#14532d", linewidth=0.6)
    pts.plot(ax=ax, color="#0284c7", markersize=2.5, alpha=0.75)
    for _, row in u.iterrows():
        c = row.geometry.centroid
        ax.text(c.x, c.y, row["analysis_unit_id"], fontsize=6.2, ha="center", va="center", color="#0f172a", fontweight="bold")
    ax.set_title("Fig. 1. Reconstituted Guntur District Study Area (17 Analysis Units, 1,790 Unlinked APSDMA Points)", pad=8)
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.legend(handles=[
        Patch(facecolor="#f8fafc", edgecolor="#334155", label="17 Analysis Units (18 Mandals)"),
        Patch(facecolor="#15803d", alpha=0.55, label="Reserve Forest Polygons"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0284c7", markersize=5, label="APSDMA School Points (1,790; Unlinked to UDISE+)"),
    ], loc="lower left", fontsize=7.0)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_study_area_units_apsdma.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)

    # Fig 2: Management-Stratum SCR & PTR Comparison (Clean Govt {1,2,3} vs Private {5})
    u17 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_school_need_units_17.csv").sort_values("ind_a01_scr_govt_123", ascending=False)
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.2), dpi=300, sharey=True)
    y = np.arange(len(u17))
    axes[0].barh(y - 0.18, u17["ind_a01_scr_govt_123"], height=0.35, color="#0d9488", label="Govt {1,2,3}")
    axes[0].barh(y + 0.18, u17["ind_a01_scr_priv_5"], height=0.35, color="#d97706", label="Private {5}")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(u17["analysis_unit_id"], fontsize=7)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Student-Classroom Ratio (SCR)")
    axes[0].set_title("(a) SCR Disaggregation Across 17 Units")
    axes[0].legend(fontsize=7)

    axes[1].barh(y - 0.18, u17["ind_a03_ptr_govt_123"], height=0.35, color="#0284c7", label="Govt {1,2,3}")
    axes[1].barh(y + 0.18, u17["ind_a03_ptr_priv_5"], height=0.35, color="#9333ea", label="Private {5}")
    axes[1].set_xlabel("Pupil-Teacher Ratio (PTR)")
    axes[1].set_title("(b) PTR Disaggregation Across 17 Units")
    axes[1].legend(fontsize=7)
    fig.suptitle("Fig. 2. UDISE+ (2024–25) Clean Management Stratum Comparison Without Pooled Distortion", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(FIG_DIR / "fig2_mgmt_scr_ptr_comparison.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)

    # Fig 3: Spatial Map of 5 Symbolic Screening Categories (from grid_243931 UTM44N rasterized cleanly)
    sgrid = pd.read_parquet(RES14 / "02_Symbolic_Screening/symbolic_screening_grid_243931.parquet", columns=["row_idx", "col_idx", "screening_class"])
    rmax, cmax = int(sgrid["row_idx"].max()) + 1, int(sgrid["col_idx"].max()) + 1
    img = np.ones((rmax, cmax, 3), dtype=np.float32)  # white bg
    cmap = {
        "Priority Search Corridor": (0.06, 0.72, 0.51),
        "Potential Search Area — Additional Evidence Required": (0.96, 0.62, 0.04),
        "Constraint-Affected Area": (0.94, 0.27, 0.27),
        "Insufficient Evidence": (0.39, 0.45, 0.55),
        "Excluded Area": (0.50, 0.11, 0.11),
    }
    for cname, rgb in cmap.items():
        m = (sgrid["screening_class"] == cname).to_numpy()
        if m.any():
            img[sgrid.loc[m, "row_idx"].to_numpy(), sgrid.loc[m, "col_idx"].to_numpy()] = rgb
    disp_names = {
        "Priority Search Corridor": "Provisional Candidate Pool (SYM-R06 VAR-A)",
        "Potential Search Area — Additional Evidence Required": "Potential Search Area — Addl Evidence",
        "Constraint-Affected Area": "Constraint-Affected Area",
        "Insufficient Evidence": "Insufficient Evidence",
        "Excluded Area": "Excluded Area (0 Legal Active)",
    }
    fig, ax = plt.subplots(figsize=(7.2, 5.6), dpi=300)
    ax.imshow(img, origin="upper")
    ax.set_title("Fig. 3. 100 m Symbolic Screening Partition (N = 243,931 Cells; Legal Rules INACTIVE)", pad=8)
    ax.axis("off")
    ax.legend(handles=[Patch(facecolor=v, label=f"{disp_names[k]} (n={int((sgrid['screening_class']==k).sum()):,})") for k, v in cmap.items()], loc="lower left", fontsize=6.6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_symbolic_screening_5class_grid.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)

    # Fig 4: Multi-Source Road Divergence & Sensitivity Variants
    sens_sym = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_sensitivity.csv")
    piv = sens_sym.pivot(index="variant_id", columns="screening_class", values="cell_count").fillna(0)
    fig, ax = plt.subplots(figsize=(7.8, 4.1), dpi=300)
    bottom = np.zeros(len(piv))
    short_labels = [v.replace("_BASELINE_NONLEGAL", "\n(VAR-A Baseline)").replace("_PRECAUTIONARY_COARSE_FLOOD", "\n(VAR-B Coarse Flood)").replace("_HYPOTHETICAL_PHYS_EXCL_DEMO", "\n(VAR-C Phys Excl Sens.)") for v in piv.index]
    for cname, rgb in cmap.items():
        vals = piv[cname].to_numpy() if cname in piv.columns else np.zeros(len(piv))
        ax.bar(np.arange(len(piv)), vals, bottom=bottom, color=rgb, label=disp_names[cname], width=0.50)
        bottom += vals
    ax.set_xticks(np.arange(len(piv)))
    ax.set_xticklabels(short_labels, fontsize=7.5)
    ax.set_ylabel("100 m Grid Cell Count (Total = 243,931)")
    ax.set_title("Fig. 4. Symbolic Screening Sensitivity Across Governance & Precaution Variants", fontsize=9.5, pad=8)
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=6.8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_symbolic_sensitivity_variants.png", dpi=300, bbox_inches="tight", pad_inches=0.10)
    plt.close(fig)

    # Fig 5: Stage 14 Consolidated Evidence Disposition Profile (47 Items)
    s14 = pd.read_csv(ROOT / "12_Stage14_Execution/v1/03_QA_Reports/Activity_A_Closure_Reconciliation_01/S14_Updated_Consolidated_Evidence_Register.csv")
    vc = s14["technical_disposition"].value_counts()
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=300)
    cols_ev = {"VERIFIED": "#10b981", "PROVISIONAL": "#f59e0b", "NOT_ACQUIRED": "#ef4444", "UNRESOLVED": "#a855f7", "QUARANTINED": "#64748b"}
    ax.bar(vc.index, vc.values, color=[cols_ev.get(x, "#38bdf8") for x in vc.index], width=0.55)
    ax.set_ylim(0, max(vc.values) * 1.18)
    for i, val in enumerate(vc.values):
        ax.text(i, val + 0.4, str(val), ha="center", fontsize=8, fontweight="bold")
    ax.set_ylabel("Consolidated Evidence Items (N = 47)")
    ax.set_title("Fig. 5. Stage 14 Phase 1 Technical Evidence Dispositions (Legal Rules Stay INACTIVE)", fontsize=9.5, pad=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_stage14_evidence_dispositions.png", dpi=300, bbox_inches="tight", pad_inches=0.10)
    plt.close(fig)

    print("GENERATED_6_IEEE_FIGURES_SUCCESSFULLY")


if __name__ == "__main__":
    main()

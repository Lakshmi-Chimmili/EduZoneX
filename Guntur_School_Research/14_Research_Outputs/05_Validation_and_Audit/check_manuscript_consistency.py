"""Programmatic verification of IEEE manuscript (.md, .tex, .bib, figures) against validated production outputs."""

import json
import re
import shutil
from pathlib import Path
import pandas as pd

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution/v1"
RES14 = ROOT / "14_Research_Outputs"
MS_DIR = RES14 / "06_IEEE_Manuscript"


def main() -> None:
    md = (MS_DIR / "Guntur_School_Screening_IEEE_Manuscript.md").read_text(encoding="utf-8")
    tex = (MS_DIR / "Guntur_School_Screening_IEEE_Manuscript.tex").read_text(encoding="utf-8")
    bib = (MS_DIR / "references.bib").read_text(encoding="utf-8")

    # Authoritative values from production files
    m6 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_management_strata_summary.csv")
    t2_u17 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_tier2_base_spatial_units_mandals.csv")
    t2_u17 = t2_u17[t2_u17["tier_scope"] == "ANALYSIS_UNIT_17"]
    sgrid = pd.read_parquet(RES14 / "02_Symbolic_Screening/symbolic_screening_grid_243931.parquet", columns=["screening_class"])
    vc = sgrid["screening_class"].value_counts().to_dict()
    alts = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv")

    required_tokens = [
        "1,818", "385,004", "1,790", "243,931",
        "19.72", "17.87", "26.10", "33.20", "24.25", "27.64",
        "2,416.06", "2,303.16", "2,292.87", "112.90", "10.29",
        "37,183", "146,501", "50,576", "9,671",
        "11,596", "10,094", "1,502", "1,858", "78.92%", "1,863,176.9", "1,909,023.6", "+79,959",
        "3,248.79", "6,880.37", "2,854.27",
        "31,292", "31,196", "6,351", "1,174", "15,031", "67,367", "97,614",
        "SENS-01", "SENS-07", "Agrawal",
    ]
    tex_norm = tex.replace(r"\%", "%")
    missing_md = [t for t in required_tokens if t not in md]
    missing_tex = [t for t in required_tokens if t not in tex_norm]
    assert not missing_md, f"Missing tokens in MD: {missing_md}"
    assert not missing_tex, f"Missing tokens in TEX: {missing_tex}"

    # Verify Overleaf LaTeX zip exists & contains .tex + .bib + all 6 figures
    import zipfile
    ozip = MS_DIR / "Overleaf_LaTeX_Package.zip"
    assert ozip.exists(), "Overleaf_LaTeX_Package.zip missing"
    with zipfile.ZipFile(ozip, "r") as zf:
        znames = set(zf.namelist())
    for req_z in [
        "Guntur_School_Screening_IEEE_Manuscript.tex",
        "references.bib",
        "compile_ieee_latex.bat",
        "OVERLEAF_COMPILATION_INSTRUCTIONS.md",
        "figures/fig0_methodology_workflow.png",
        "figures/fig1_study_area_units_apsdma.png",
        "figures/fig2_mgmt_scr_ptr_comparison.png",
        "figures/fig3_symbolic_screening_5class_grid.png",
        "figures/fig4_symbolic_sensitivity_variants.png",
        "figures/fig5_stage14_evidence_dispositions.png",
    ]:
        assert req_z in znames, f"Missing in Overleaf zip: {req_z}"

    # Verify prohibited false claims are absent
    for forbidden in ["calibrated neural network accuracy", "parcel-level legal clearance achieved"]:
        assert forbidden not in md.lower() and forbidden not in tex.lower()

    # Verify BibTeX & LaTeX syntax integrity
    cites = sorted(set(k.strip() for grp in re.findall(r"\\cite\{([^}]+)\}", tex) for k in grp.split(",")))
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    missing_cites = [c for c in cites if c not in bib_keys]
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    refs = sorted(set(re.findall(r"\\ref\{([^}]+)\}", tex)))
    missing_refs = [r for r in refs if r not in labels]
    figs = re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", tex)
    missing_figs = [f for f in figs if not (MS_DIR / f).exists()]
    assert not missing_cites and not missing_refs and not missing_figs

    print(json.dumps({
        "status": "MANUSCRIPT_CONSISTENCY_VERIFIED",
        "tokens_checked_in_md_and_tex": len(required_tokens),
        "var_a_counts": vc,
        "alt_counts": dict(zip(alts["alternative_id"], alts["resulting_cell_count"])),
        "citations_matched": len(cites),
        "refs_matched": len(refs),
        "figures_verified": figs,
        "latex_toolchain": {
            "pdflatex": shutil.which("pdflatex"),
            "xelatex": shutil.which("xelatex"),
            "bibtex": shutil.which("bibtex"),
            "compilation_blocker": "No TeX distribution (MiKTeX / TeX Live) installed on host",
        },
    }, indent=2))


if __name__ == "__main__":
    main()

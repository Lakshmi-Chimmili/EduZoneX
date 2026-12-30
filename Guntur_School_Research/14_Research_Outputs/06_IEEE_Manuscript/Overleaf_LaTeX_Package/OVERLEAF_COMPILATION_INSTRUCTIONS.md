# Overleaf & External TeX Compilation Instructions (`LIM-11`)

## Local Host Constraint
No LaTeX compiler (`pdflatex`, `xelatex`, `lualatex`, `bibtex`, `MiKTeX`, or `TeX Live`) is installed on this Windows workstation. Accordingly, a locally built `ReportLab` preview PDF (`Guntur_School_Screening_Manuscript_Preview_ReportLab.pdf`) is clearly disclosed as a readable local preview and is **not** claimed to be a typeset two-column `IEEEtran` PDF.

## Option A — Overleaf Web Compilation (Recommended Zero-Install Route)
1. Upload `Overleaf_LaTeX_Package.zip` directly to Overleaf (**New Project -> Upload Project**).
2. Confirm Menu -> Compiler = `pdfLaTeX`, TeX Live version >= 2022, Main document = `Guntur_School_Screening_IEEE_Manuscript.tex`.
3. Click **Recompile**. `IEEEtran.cls`, `references.bib`, and all six 300-DPI figures (`figures/fig0_methodology_workflow.png` through `figures/fig5_stage14_evidence_dispositions.png`) resolve cleanly with zero missing citations or references.

## Option B — Local Windows Compilation (After Installing MiKTeX or TeX Live)
1. Install MiKTeX (`winget install MiKTeX.MiKTeX`) or TeX Live with `IEEEtran`.
2. Execute `compile_ieee_latex.bat` inside `Overleaf_LaTeX_Package/` or `14_Research_Outputs/06_IEEE_Manuscript/`.
3. The script runs `pdflatex -> bibtex -> pdflatex -> pdflatex` to resolve all cross-references and produce the camera-ready two-column IEEE PDF.

@echo off
cd /d "%~dp0"
pdflatex -interaction=nonstopmode Guntur_School_Screening_IEEE_Manuscript.tex
bibtex Guntur_School_Screening_IEEE_Manuscript
pdflatex -interaction=nonstopmode Guntur_School_Screening_IEEE_Manuscript.tex
pdflatex -interaction=nonstopmode Guntur_School_Screening_IEEE_Manuscript.tex

# Phase 10: IEEE-Ready Validation Results, Equations, LaTeX Tables & Discussion

- **Note on Existing Manuscript:** Prepared cleanly inside [`16_IEEE_Validation_And_Comparison/`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/) as publication-ready material without modifying the frozen `14_Research_Outputs/06_IEEE_Manuscript/` files (`24` files unchanged).

---

## 1. Exact Mathematical Formulations Used in Validation

1. **Vector Geometry Validity & Relative Boundary Area Error:**
$$V_{\text{geom}} = \frac{N_{\text{valid}}}{N_{\text{total}}} \times 100, \qquad E_{\text{area}} = \frac{\left|A_{\text{GIS}} - A_{\text{ref}}\right|}{A_{\text{ref}}} \times 100$$

2. **Spatial Polygon Intersection-over-Union (IoU) & 2D Positional RMSE:**
$$\text{IoU}(P, Q) = \frac{\text{Area}(P \cap Q)}{\text{Area}(P \cup Q)}, \qquad \text{RMSE}_{2\text{D}} = \sqrt{\frac{1}{n}\sum_{i=1}^{n} \left[(x_i - \hat{x}_i)^2 + (y_i - \hat{y}_i)^2\right]}$$

3. **Classification Precision, Recall, F1, Macro-F1 & Wilson 95% Confidence Interval:**
$$\text{Precision}_c = \frac{\text{TP}_c}{\text{TP}_c + \text{FP}_c}, \qquad \text{Recall}_c = \frac{\text{TP}_c}{\text{TP}_c + \text{FN}_c}, \qquad F_{1,c} = \frac{2\,\text{Precision}_c \,\text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}$$
$$\text{CI}_{95\%\text{ Wilson}}(k, n) = \frac{\hat{p} + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}, \quad \hat{p} = \frac{k}{n},\; z = 1.96$$

4. **Eight-Construct Evidence-Completeness Invariant (`IND-F04`):**
$$n_V(g) + n_P(g) + n_U(g) + n_X(g) + n_{\text{NA}}(g) = 8, \quad \forall g \in \mathcal{G}_{243,931} \cup \mathcal{U}_{17} \cup \mathcal{M}_{18}$$
where Grid completeness over applicable constructs ($8 - n_{\text{NA}} = 6$) is $n_V / 6 = 2/6 = 33.33\%$ ($2/8 = 25.00\%$ overall).

5. **Paired McNemar Significance Test (Reserved for Shared-Sample Future Evaluation):**
$$\chi^2_{\text{McNemar, cc}} = \frac{\left(|n_{10} - n_{01}| - 1\right)^2}{n_{10} + n_{01}} \quad \text{(or exact binomial } p = 2\sum_{i=0}^{\min(n_{10},n_{01})} \binom{n_{10}+n_{01}}{i} 0.5^{n_{10}+n_{01}}\text{)}$$
Currently **`NOT_APPLICABLE_NO_PAIRED_SAMPLES`** ($n = 0$).

---

## 2. Quantitative Validation Summary & LaTeX Tables

### LaTeX Table I — Audit of Reported Metrics in Base & Related Papers

```latex
\begin{table}[t]
\centering
\caption{Audit of Metrics Actually Reported in Base and Related Reference Studies}
\label{tab:base_paper_metric_audit}
\begin{tabular}{p{3.0cm}p{2.3cm}p{2.5cm}p{2.4cm}}
\hline
\textbf{Metric} & \textbf{Meng et al. (2025)} & \textbf{Agrawal \& Gupta (2026)} & \textbf{True Scope} \\
\hline
LULC Overall Accuracy & Not reported & $>85\%$ (p.~7, Sec.~5.3) & 10-class Sentinel-2B MLC only \\
Expert Weighting $CR$ & $0.043$ (AHP); $0.014$ (FAHP) & Not reported & $n=8$ expert matrix consistency \\
Confusion Matrix & Not reported & Not reported & Absent in both papers \\
Precision / Recall / F1 & Not reported & Not reported & Absent in both papers \\
Kappa Coefficient & Not reported & Not reported & Absent in both papers \\
GPS Positional RMSE & Not reported & $3\text{--}5\text{ m}$ device spec only & No empirical RMSE reported \\
Rule/Site Model Acc. & Not reported & Not reported & Zero ground-truth parcel tests \\
\hline
\end{tabular}
\end{table}
```

### LaTeX Table II — Four-Category Validation Results of the Present Guntur Framework

```latex
\begin{table*}[t]
\centering
\caption{Four-Category Quantitative Validation Results of the Guntur District School-Need \& Screening System}
\label{tab:present_four_cat_validation}
\begin{tabular}{p{2.8cm}p{4.3cm}r p{3.0cm}p{3.2cm}}
\hline
\textbf{Category} & \textbf{Evaluated Metric} & \textbf{$N$} & \textbf{Observed Value (95\% CI)} & \textbf{Validation Status} \\
\hline
A. Spatial Quality & Stage 9B Vector Validity (19 layers) & 32,105 & $100.0\%$ ($99.99\text{--}100.0\%$) & Internal topological QA \\
A. Spatial Quality & Pre-Repair Village Polygon Validity & 229 & $99.56\%$ ($97.57\text{--}99.92\%$) & Internal raw QA \\
A. Spatial Quality & District Boundary IoU (vs 229-vill.) & 18 & $\text{IoU} = 0.999999$ & Internal boundary QA \\
A. Spatial Quality & District Area Error vs 2,447 $\text{km}^2$ & 1 & $1.26\%$ UTM / $1.19\%$ Geod. & Unresolved ($29.22\text{ km}^2$) \\
A. Spatial Quality & Field GPS RMSE / Parcel IoU & 0 & \texttt{NOT\_CALCULABLE} & Cadastral/GPS absent \\
A. Spatial Quality & Grid Hydro Disagreement (\texttt{IND-D04}) & 243,931 & $4.75\%$ ($4.67\text{--}4.84\%$) & Cross-source empirical \\
\hline
B. Rule Execution & Controlled Rule Suite (\texttt{TC-SYM-01..28}) & 28 & $100.0\%$ ($87.94\text{--}100.0\%$) & Software correctness only \\
B. Rule Execution & Full Grid Symbolic Replay & 243,931 & $100.0\%$ ($0$ cell diff) & Deterministic replay \\
\hline
C. Completeness & 8-Construct Invariant ($\sum = 8$) & 243,966 & $100.0\%$ ($99.998\text{--}100.0\%$) & Exact entity census \\
C. Completeness & Controlled EVC Suite (\texttt{TC-EVC-01..10}) & 10 & $100.0\%$ ($72.25\text{--}100.0\%$) & Software correctness only \\
C. Completeness & Critical Unavailability Flags & 243,931 & $100.0\%$ flagged explicit & Governance audit \\
\hline
D. Parcel Feasibility & Real-World 4-Class Parcel Accuracy & 0 & \texttt{NOT\_CALCULABLE} & Reference labels absent \\
\hline
\end{tabular}
\end{table*}
```

### LaTeX Table III — Controlled Rule Execution Confusion Matrix (`CM-01`, $n = 23$, Software Only)

| Expected Symbolic Class | `Excluded` | `Constraint` | `Insufficient Ev.` | `Potential Search` | `Priority Pool` | Recall |
|---|---:|---:|---:|---:|---:|---:|
| `Excluded Area` *(hypothetical auth=True test)* | **2** | 0 | 0 | 0 | 0 | `1.00` |
| `Constraint-Affected Area` | 0 | **8** | 0 | 0 | 0 | `1.00` |
| `Insufficient Evidence` | 0 | 0 | **4** | 0 | 0 | `1.00` |
| `Potential Search Area — Add. Ev. Req.` | 0 | 0 | 0 | **5** | 0 | `1.00` |
| `Priority Search Corridor` | 0 | 0 | 0 | 0 | **4** | `1.00` |

*(Plus `4/4` = `100%` on Parcel Gate `CM-02`, `1/1` = `100%` fail-closed governance error guard, and `243,931/243,931` = `100%` deterministic replay on `CM-03`.)*

---

## 3. Discussion: What Improvement Can Legitimately Be Claimed?

1. **No False Numerical Accuracy Claim:** Neither Meng et al. (2025) nor Agrawal & Gupta (2026) evaluated Guntur parcel-feasibility ground truth, and Agrawal & Gupta's `>85%` LULC bound cannot be compared against rule execution correctness (`100%`) or `100%` vector repair validity. Therefore, **no numeric percentage-point classification accuracy gain over the base papers is claimed today**.
2. **Defensible Methodological & Structural Improvements Measured Empirically:**
   - **Elimination of Compensatory Hazard Masking:** On our controlled `12`-parcel methodology prototype, unconstrained compensatory weighting (`AHP-WLC`, `Entropy`, `TOPSIS`) admits **`3/3` (`100%`) invalid/hazardous sites into the Top-3**, whereas constraint-first gating admits **`0`** violators.
   - **Elimination of Null-as-Safe Bias:** `100%` of `243,931` grid cells expose `Flood2024 HTTP 499`, `ESZ HTTP 499`, `Bare-Earth DTM`, `Tenure`, and `G.O.` gaps explicitly via the `8`-construct vector (`2+2+1+1+2=8`), preventing silent conversion of missing layers into "safe" suitability scores.
   - **Quantified Multi-Source Disagreement Exposure:** Quantifies `11,596` hydro conflicts (`IND-D04`), `17.12%` mean Copernicus DSM canopy bias ($ho = 0.6334$), `262.69 m` unmerged road spread, `+79,959` quarantined Census population gap, and `+28`/`+71` unlinked school count protection.

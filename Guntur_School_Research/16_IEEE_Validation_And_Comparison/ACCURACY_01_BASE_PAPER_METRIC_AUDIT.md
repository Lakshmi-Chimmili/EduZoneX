# Phase 1–2 Audit: Base Research Paper & Related ISPRS Reference Paper Metrics

- **Audit Principle:** Zero inferred metrics, zero cross-paper substitution, and exact source traceability. Missing base-paper values are marked explicitly as **`NOT REPORTED IN THE BASE PAPER`**.

---

## 1. Distinct Identification of the Two Papers

1. **Paper A — Original Methodological Base Paper (`Meng et al., 2025`):**
   - **Title:** *"Enhancing educational equity and sustainability: a fuzzy-based framework for optimal school site selection"*
   - **Authors & Venue:** Yifei Meng, Ruidun Chen, Xiao Huang, Yanhong Liu, Cong Fu, Yan Liu, Yuchen Li, and Yanqing Xu; *International Journal of Digital Earth*, Vol. 18, Issue 1 (2025), Article ID `2495735`, DOI `10.1080/17538947.2025.2495735` (indexed in White Rose Research Online `eprints.whiterose.ac.uk:229029`).
   - **Availability in Workspace:** Full manuscript PDF is **NOT stored locally** in `C:\Guntur_School_Research\`; verified bibliographic, methodological, and reported consistency/sensitivity metrics (`CR`, `n=8` experts, Henan Province middle school case) were retrieved via open-access repository/publisher summaries. Any unindexed metric not visible in accessible summaries is documented transparently below.
   - **Why It Is the Methodological Baseline:** Our project (`SCORING_METHODOLOGY_FEASIBILITY_ASSESSMENT.md`, `Stage11_Design`) directly evaluates and contrasts compensatory GIS-MCDA / AHP / Fuzzy-AHP suitability frameworks exemplified by Meng et al. (2025) against non-compensatory constraint-first symbolic screening.

2. **Paper B — Locally Supplied Related Indian RTE Geospatial Paper (`Agrawal & Gupta, 2026`):**
   - **Title:** *"GIS and Remote Sensing Based Integrated Geospatial Approach for Implementation of Right to Education Act: A Case Study from Rural India"*
   - **Authors & Venue:** Sonam Agrawal & Rajan Dev Gupta; *The International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences* (`ISPRS Archives`), Vol. XLVIII-4/W19-2025, pp. 5–13 (DOI `10.5194/isprs-archives-XLVIII-4-W19-2025-5-2026`).
   - **Availability in Workspace:** Full `9`-page PDF verified on disk (`media_1797064167772_97984a9f.pdf`) and cited inside `14_Research_Outputs/06_IEEE_Manuscript/references.bib` (`agrawal2026rte`).
   - **Role:** Closest domain-aligned Indian RTE school-mapping workflow (`Bara tehsil`, Prayagraj, UP — `326` villages, `743.60 sq. km`, `475` GPS schools), NOT substituted for Meng et al. (2025).

---

## 2. Exact Reported Metrics & What Each Value Actually Measures

### A. Meng et al. (2025, IJDE — Fuzzy GIS-MCDA / FAHP Baseline)

| Evaluation / Accuracy Metric | Reported Value / Content | What It Actually Measures | Source / Availability Note |
|---|---|---|---|
| **AHP Consistency Ratio (`CR`)** | **`0.043`** (`< 0.10`) | Logical transitivity consistency of `n = 8` expert pairwise comparison matrices in AHP | Publisher / White Rose abstract & index (`10.1080/17538947.2025.2495735`) |
| **FAHP Consistency Ratio (`CR`)** | **`0.014`** (`< 0.10`) | Improved pairwise consistency under `0.1–0.9` fuzzy judgment scale (`n = 8` experts) | Publisher / White Rose abstract & index (`eprints.whiterose.ac.uk:229029`) |
| **Weight Sensitivity Analysis** | Performed (qualitative/index shift check across weights) | Stability of middle-school suitability index across Henan Province (`>39%` unsuitable land identified) | Publisher / ResearchGate indexed summary |
| **Confusion Matrix** | `NOT REPORTED IN THE BASE PAPER` *(not reported in indexed validation methods)* | Multi-criteria site suitability model does not train/evaluate labeled ground-truth confusion classes | Verified absent in accessible study methodology summaries |
| **Overall Accuracy** | `NOT REPORTED IN THE BASE PAPER` | No independent binary/multi-class land-parcel accuracy reported | Same |
| **Producer's / User's Accuracy** | `NOT REPORTED IN THE BASE PAPER` | — | Same |
| **Precision / Recall / F1-Score** | `NOT REPORTED IN THE BASE PAPER` | — | Same |
| **Kappa Coefficient** | `NOT REPORTED IN THE BASE PAPER` | — | Same |
| **Independent Validation Sample Size (`n`)** | `NOT REPORTED IN THE BASE PAPER` *(panel `n = 8` experts is weighting sample only, not spatial site test `n`)* | — | Same |
| **GPS Positional Accuracy** | `NOT REPORTED IN THE BASE PAPER` | Provincial GIS MCDA study | Same |
| **Real-World Parcel / School-Site Validation Accuracy** | `NOT REPORTED IN THE BASE PAPER` | Suitability ranking (`FAHP-WLC`) has no out-of-sample approved-site ground truth | Same |

---

### B. Agrawal & Gupta (2026, ISPRS Archives — Audited All `9` Pages Verbatim)

- **Key Verbatim Quotation on LULC Accuracy (Journal Page `7`, PDF Page `3`, Section `5.3` *Creation of LULC Map: Classification of Sentinel-2B Images*):**
  > *"Gaussian maximum likelihood classifier is then used to carry out the supervised classification. This classifier assigns the class to each pixel based on the variance and covariance matrix. Accuracy assessment is necessary to perform to judge the quality of the classification. **The overall accuracy achieved is more than 85%.**"*

- **Key Verbatim Quotation on GPS Positional Equipment (Journal Page `6`, PDF Page `2`, Section `5.2`):**
  > *"Handheld GPS with 3-5 m accuracy is used. Juno 3B handheld GPS, manufactured by Trimble, is used for this purpose which is a rugged device that provides 3-5 m accuracy. The location of all the 475 schools is then collected, out of which, 204 schools fall in Jasra block while 271 schools in Shankargarh block."*

| Metric Checked | Exact Reported Value | What It Actually Measures & Critical Scope Warning | Exact PDF Page Citation |
|---|---|---|---|
| **Sentinel-2B LULC Overall Accuracy** | **`"more than 85%"`** (`>85%`, inexact bound) | Pixel-level Sentinel-2B (10 m, 4 bands) supervised Gaussian MLC classification across `10` LULC classes. **Does NOT measure school-need accuracy, RTE model accuracy, or parcel feasibility.** | Journal p. `7` (PDF p. `3`, Sec. `5.3`) |
| **Confusion Matrix** | **`NOT REPORTED IN THE BASE PAPER`** | No `10x10` LULC error matrix or RTE error matrix printed anywhere in pp. `5–13`. | Verified across PDF pp. `1–9` |
| **Producer's Accuracy** | **`NOT REPORTED IN THE BASE PAPER`** | Absent for all 10 LULC classes and RTE model. | Verified across PDF pp. `1–9` |
| **User's Accuracy** | **`NOT REPORTED IN THE BASE PAPER`** | Absent for all 10 LULC classes and RTE model. | Verified across PDF pp. `1–9` |
| **Precision** | **`NOT REPORTED IN THE BASE PAPER`** | — | Verified across PDF pp. `1–9` |
| **Recall** | **`NOT REPORTED IN THE BASE PAPER`** | — | Verified across PDF pp. `1–9` |
| **F1-Score** | **`NOT REPORTED IN THE BASE PAPER`** | — | Verified across PDF pp. `1–9` |
| **Kappa Coefficient** | **`NOT REPORTED IN THE BASE PAPER`** | — | Verified across PDF pp. `1–9` |
| **Independent Validation Sample Size (`n`)** | **`NOT REPORTED IN THE BASE PAPER`** | Neither training pixel count nor validation ROI/checkpoint sample size `n` is reported. | Verified across PDF pp. `1–9` |
| **GPS Positional Accuracy** | **Nominal hardware spec `3–5 m`** (`Trimble Juno 3B`, `475` schools); empirical RMSE **`NOT REPORTED IN THE BASE PAPER`** | Manufacturer spec of field device (`Sec. 5.2`); no independent checkpoint coordinate residual RMSE is measured. | Journal p. `6` (PDF p. `2`, Sec. `5.2`) |
| **Rule-Based School-Location Model Accuracy** | **`NOT REPORTED IN THE BASE PAPER`** | Identifies `42` primary (`>=300` pop, outside `1.00 km` buffer, `0` schools) & `4` upper primary (`>=800` pop, outside `3.00 km` buffer) villages (`pp. 9–11`), with zero ground-truth accuracy test or post-implementation audit. | Journal pp. `9–11` (PDF pp. `5–7`, Sec. `6–7`) |

---

## 3. Critical Scientific Guardrail Established

- **`>85%` in Agrawal & Gupta (2026)** applies **exclusively** to `10`-class Sentinel-2B land-cover classification (`Sec. 5.3`), and **`CR = 0.014` in Meng et al. (2025)** applies **exclusively** to expert judgment matrix consistency (`n = 8`). Neither value may be represented as school-need identification accuracy, rule-execution accuracy, or cadastral parcel-feasibility accuracy.

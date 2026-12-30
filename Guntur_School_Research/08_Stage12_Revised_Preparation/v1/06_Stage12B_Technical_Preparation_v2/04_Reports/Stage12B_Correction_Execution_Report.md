# Stage 12B Correction Execution Report (`v2`)

**Timestamp:** 2026-12-10 18:48:27  
**New Versioned Output Directory:** `08_Stage12_Revised_Preparation/v1/06_Stage12B_Technical_Preparation_v2/`  
**Original Files Status:** All Stage 1–12B `v1` and Stage 12B Targeted Audit files preserved completely unchanged (`0` overwrites, `0` deletions).

---

## Inventory of Changed, Copied, and Newly Generated Files

| File (`06_Stage12B_Technical_Preparation_v2/...`) | Action | Source / Basis | Correction Addressed |
|---|---|---|---|
| `01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Deg_30m_UTM44N_v2.tif` | **Copied pixel-bitwise + header re-tagged** | `v1/.../Slope_Deg_30m_UTM44N.tif` | `AUD-B2`: Removed `VERTICAL_DATUM=EGM2008`, set `SLOPE_UNITS=degree`, kept DSM caveat |
| `01_Processed_Rasters/Guntur_Copernicus_DSM_Slope_Pct_30m_UTM44N_v2.tif` | **Copied pixel-bitwise + header re-tagged** | `v1/.../Slope_Pct_30m_UTM44N.tif` | `AUD-B2`: Removed `VERTICAL_DATUM=EGM2008`, set `SLOPE_UNITS=percent`, kept DSM caveat |
| `02_Stage12B_GPKG/Guntur_Stage12B_Prepared_v2.gpkg` | **Rebuilt GeoPackage (`v2`)** | `v1` GPKG + raw Stage 9B/9A | `AUD-G1` (full `float64` distances, `14` road false zeros fixed, `6` `0.01m` clamps removed) & `AUD-F2` (`is_internal_mandal_border_cell` added; `mandal_lgd` unchanged) |
| `03_Scripts/stage12b_correction_v2.py` | **Newly generated script** | Approved Correction Plan | Reproducible `v2` build pipeline |
| `03_Scripts/stage12b_independent_qa_v2.py` | **Newly generated script** | Approved Validation Plan | `AUD-C1`: Standalone non-circular disk-based QA |
| `04_Reports/Stage12B_Feature_Dictionary_v2.xlsx` | **Newly generated Excel** | Read directly from `v2` GPKG | `AUD-G2`: Enumerates every literal column across all 4 GPKG layers (`77`, `8`, `117`, `78` incl. `geometry`) |
| `04_Reports/stage12b_dsm_district_stats_v2.csv` | **Newly generated CSV** | `v1` DSM + `v2` Slope TIFFs | `AUD-D1`: Separates `ALL_TOUCHED=FALSE` pixel-centre stats (`2,684,483` px) from `ALL_TOUCHED=TRUE` (`2,692,335` px) |
| `04_Reports/Stage12B_QA_Report_v2.md` | **Newly generated report** | `v2` audit & stats | `AUD-A1/A2`, `AUD-B1/B2`, `AUD-D1`, `AUD-F2`, `AUD-G1/G2` |
| `04_Reports/Stage12B_Correction_Execution_Report.md` | **Newly generated report** | `v2` execution | Execution record |
| `04_Reports/Stage12B_Correction_Validation_Report.md` | **Newly generated report** | Independent QA script | Independent validation evidence & pass/fail checks |
| `04_Reports/Stage12B_v2_Processing_Log.txt` | **Newly generated log** | `stage12b_correction_v2.py` | Stepwise execution log |
| `04_Reports/Stage12B_v2_SHA256_Manifest.csv` | **Newly generated manifest** | Pre-existing manifests + `v2` files | End-to-end SHA-256 verification |

*(Preserved Unchanged in `v1`: `Guntur_Copernicus_DSM_30m_UTM44N_EGM2008.tif` and all `12` `v1` files remain unaltered.)*

# Stage 12A-Revision: Open Issues for Supervisor Review

**Audit Timestamp:** 2026-12-10 14:13:27  
**Scope:** Blocking and non-blocking findings identified during Stage 12A-Revision before Stage 12B can begin.

---

## 1. Legal Completeness & Provenance Issues (Action Needed Before Rule Activation)
1. **Six Intermediate AP Building Rules (2017) Amendments Missing Locally:**
   - `G.O.Ms.No.401 (15.11.2017)`, `G.O.Ms.No.180 (01.10.2020)`, `G.O.Ms.No.175 (10.11.2022)`, `G.O.Ms.No.145 (23.11.2023)`, `G.O.Ms.No.7 (20.01.2025)`, and `G.O.Ms.No.20 (04.02.2025)`.
   - **Live Official PDF Confirmed:** `G.O.Ms.No.20 (04.02.2025)` (and its July 2025 revision `G.O.Ms.No.120 dt. 13.07.2025`) are live on `dtcp.ap.gov.in`.
   - **Portal Availability Gap:** `goir.ap.gov.in` returned HTTP 404, and `dtcp.ap.gov.in` homepage only retains recent 2024–2026 uploads; older GOs (`401`, `180`, `175`, `145`) and `G.O.7 (2025)` require targeted archive retrieval (e.g., TUDA / DTCP archive or supervisor-supplied PDFs).
   - **Highest Risk Gaps:** `G.O.Ms.No.180 (2020)` (Gram Panchayat permits in UDA areas) and `G.O.Ms.No.7 (2025)` (unverified early-2025 amendment).
2. **Duplicate & Mislabeled PDFs in `01_Raw_Downloads\legal_gazettes\`:**
   - `GO_Ms_No_223_2018_07_09_Building_Rules_Amendments_apgov.pdf` is actually a duplicate of `G.O.Ms.No.4 (09.01.2025)`. Exclude this file (plus `APCRDA_Building_Rules_Amendments_Notification.pdf` and `GO_Ms_No_119_2017_03_28_apgov_alt.pdf`) in Stage 12B+ indexing via a clean deduplicated manifest without deleting raw originals.
   - `GO_Ms_No_120_2014_11_12_CRDA_Extension.pdf` is dated `12.11.2024`, not `2014`.
3. **Scanned Tables Require Manual/Image-Verified Transcription Before Rule Coding:**
   - `G.O.Ms.No.4` (pp. 9, 12) and `G.O.Ms.No.273` (pp. 5, 6, 8, 9, 11, 15) had numeric/table errors in raw WinRT OCR (detailed in `Stage12A_Revision_Legal_OCR_Audit.md`). Any future rule matrix must cite the image-verified values, not raw OCR text.
4. **Rural vs. APCRDA Jurisdictional Boundary Mapping:**
   - Confirm exact spatial boundary between `G.O.Ms.No.120 (2024)` APCRDA jurisdiction (where APBR 2017 + `G.O.157` apply) vs. any remaining non-UDA Gram Panchayat pockets (where `G.O.Ms.No.67` applies) inside Guntur's 18 mandals.

---

## 2. Raster Data Issues (Action Needed in Stage 12B)
1. **DSM vs. DTM Surface Bias:** Copernicus GLO-30 includes buildings and tree canopy; slope/elevation derivatives in built-up Guntur mandals or dense plantations will reflect surface objects rather than bare earth. Supervisor should confirm whether GLO-30 DSM is accepted as-is (with documented limitation) or whether canopy/urban smoothing or supplementary bare-earth checks are desired.
2. **Coordinate Registration (`AREA_OR_POINT=Point`) & Reprojection:** Tiles are `EPSG:4326` point-registered (`79.9998611°E` origin). Stage 12B must honor pixel-is-point registration when mosaicking/reprojecting to `EPSG:32644` and aligning to the Stage 9B 100 m grid (`406100–479100 E`, `1766900–1834400 N`).
3. **NoData & Boundary Clipping:** Although 0 zero and 0 negative pixels fall inside `ref_district_boundary_18`, `NoData` is unset in the raw GeoTIFFs (`None`) and `8.81M` ocean/estuary pixels (`0.0` / `-1.5` m) lie outside Guntur in the same tiles. Stage 12B must assign an explicit `NoData` (e.g., `-9999.0`) when clipping/reprojecting to Guntur.
4. **Auxiliary Masks (`WBM`, `HEM`) Absent Locally:** Optional if Copernicus `HEM` (height error) is desired for uncertainty quantification (Stage 11A design), as local inland water masking can already use Stage 9B `con_hydro_*` layers.

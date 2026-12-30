# `WP14-02` — Source Validation & Disposition Protocol

- **Package ID:** `STAGE14-P1-SUP-01`
- **Status:** **PROPOSED PROTOCOL — NOT AUTHORIZED / NOT EXECUTED**
- **Precondition:** Formal `WP14-01` intake receipts + SHA-256 verification under authorized `AUTH-S14-P1`

---

## 1. Objective & Bounded Validation Scope

`WP14-02` performs **strictly non-analytical technical and documentary QA** on raw artifacts delivered by `WP14-01` and prepares read-only validated metadata/inputs for downstream `WP14-03..WP14-06`. `WP14-02` **validates what a source actually is**; it **never** activates statutory setbacks, fills gaps with zeroes, links UDISE+ to APSDMA without an institutional crosswalk, or repairs Census discrepancies.

Validated outputs (when authorized) write only to `12_Stage14_Execution/v1/02_Validated_Sources/` with immutable link-back to `01_Raw_Intake/` SHA-256 hashes.

---

## 2. Source Authenticity & Completeness Checks

1. **Cryptographic Bit-Parity:** Recompute SHA-256 of every raw file in `01_Raw_Intake/` against `WP14_01_Ingestion_Ledger.csv`; any mismatch triggers **`REJECTED`** and stop condition `SC14-P1-04`.
2. **Gazette & Header Verification (`LEGAL`):** Confirm exact G.O. number, issuing MA&UD/PR&RD/MoEFCC department, publication/draft/final gazette dates, page count continuity (zero missing pages), and signature block. Explicitly check for duplicate/mislabeled PDFs (`SHA-256` collision check against known Stage 12A corpus including `G.O.4` / mislabeled `apgov` `G.O.223`).
3. **Institutional Release Provenance (`RESTRICTED`):** Verify attached official release reference, extract date, revenue/mandal scope (`18/18` vs partial), and absence of watermark/draft-only disclaimers unless tracked explicitly as partial/provisional.

---

## 3. Dual-Reviewer Visual Transcription Protocol (`G.O.4` & `G.O.273`)

Because Stage 12A-Revision proved automated Windows WinRT OCR drops and scrambles critical legal tables (`G.O.4` pp. 9, 12; `G.O.273` pp. 5, 6, 8, 9, 11, 15):
1. **Strict OCR Ban for Numerical Tables:** Raw OCR text files must **never** be parsed programmatically to populate setback, height, road-width, FAR/TDR, or open-space parameters.
2. **Dual Independent Visual Transcription:** Two independent human reviewers (`Reviewer A` and `Reviewer B`) transcribe every table cell, row header, merged column span, symbol (`%`, `>=`, `-`), and footnote (`9*`, `9**`, `18**`) directly from high-resolution page images into separate structured CSV templates referencing `(doc_id, page_no, table_id, row_idx, col_idx)`.
3. **Automated Diff & Third-Reviewer Adjudication:** Run deterministic cell-by-cell diff between `Reviewer A` and `Reviewer B`. Every discrepancy—and all known critical pages (`G.O.4` pp. 9, 12; `G.O.273` pp. 5, 6, 8, 9, 11, 15)—must be adjudicated by an independent third reviewer/supervisor with signed rationale.
4. **Epistemic Boundary Tag:** Passing transcription assigns `transcription_status = TRANSCRIBED_TEXT_VERIFIED` while keeping `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` until `WP14-03`.

---

## 4. Spatial Reference, Geometry, Attribute & Temporal Validation

1. **Horizontal & Vertical CRS Validation:**
   - Every spatial vector/raster layer must declare a verified native CRS. All projected district QA derivatives normalize CRS verification against **`EPSG:32644` (WGS 84 / UTM Zone 44N)** and canonical Stage 13 `100 m` grid bounds (`406100–479100 E`, `1766900–1834400 N`).
   - Elevation/DTM layers must verify **vertical datum (`EPSG:3855` EGM2008 / orthometric MSL vs ellipsoid)**, **`AREA_OR_POINT`** metadata (`Point` vs `Area`), explicit `NoData` sentinel (`!= 0` ocean contamination), and RMSE benchmark metadata. Existing Stage 12B Copernicus GLO-30 stays flagged `SURFACE_TYPE = DSM_NOT_DTM`.
2. **Geometry & Topology Validation:** Verify `0` invalid/self-intersecting geometries (`ST_IsValid`), zero unclosed FMB rings, zero NaN/infinite coordinates, bounding-box containment within Guntur District (`+ buffer`), and exact polygonal area reconciliation (in `m2` / `km2` using geodesic & `EPSG:32644` checks).
3. **Attribute, Duplicate, Missingness, Coverage & Scale Audits:**
   - Verify expected schema, domain vocabularies, and preserve genuine `NULL` / `NOT_APPLICABLE` / `UNAVAILABLE` tokens without zero-filling.
   - Deduplicate records/geometries strictly with logged evidence (never silently drop non-identical records).
   - Quantify exact mandal coverage (`X / 18` LGD mandals) and spatial resolution/evidence grain (`SURVEY_PARCEL`, `POINT_COORD`, `RASTER_10M`, `RASTER_30M_DSM`, `RASTER_1KM_TIER2`, `MANDAL_AGGREGATE`) so coarse mandal layers cannot masquerade as parcel-level clearances.

---

## 5. Four-State Evidence Disposition Rules

Every source evaluated under `WP14-02` receives exactly one terminal disposition in `WP14_02_Validation_Ledger.csv`:
- **`ACCEPTED_FOR_DOWNSTREAM_WP`:** Authenticity, SHA-256, schema, CRS/datum, topology, scale tag, and dual-reviewer visual transcription (if scanned) all pass with zero unresolved critical/major defects. *Validates input integrity only; does not activate legal rules or verify land vacancy.*
- **`PROVISIONAL_WITH_CAVEATS`:** Authentic primary file with bounded, explicitly documented non-fatal limitations (e.g., partial mandal coverage `< 18/18`, mandal-scale only hazard polygon, or missing secondary metadata). Downstream WPs (`WP14-03..06`) must inherit its explicit caveat flag and stop before parcel clearance wherever coverage is missing.
- **`QUARANTINED`:** Authentic official file exhibiting internal arithmetic/entity contradictions requiring upstream forensic resolution (mandatory for Census 2011 `79,959` discrepancy and any unlinked `1,818` vs `1,790` school file). Prohibited from analytical demand/linkage calculation in Phase 1; statistical adjustment/scaling strictly forbidden.
- **`REJECTED`:** Failed SHA-256, corrupt file, unofficial/scraped source without provenance, ambiguous/missing CRS or vertical datum, topological failure unable to verify parcel identity, mislabeled duplicate (e.g., `apgov` `G.O.223` copy), or raw OCR table output without visual adjudication. Immediately quarantined from downstream pipelines and escalated.

---

## 6. Audit Logs & Reproducibility Standard

Every `WP14-02` run must write:
1. Immutable `WP14_02_Validation_Ledger.csv` (one row per raw asset + disposition + defect codes + `legal_rule_status = INACTIVE`).
2. `WP14_02_Transcription_Adjudication_Log.csv` (for scanned legal PDFs).
3. `WP14_02_Reproducibility_Manifest.json` recording pinned Python/GDAL/PyQGIS versions, script SHA-256 hashes, Stage 13 read-only checksum parity proof, and complete `WP14_02_Validated_SHA256_Manifest.csv`.

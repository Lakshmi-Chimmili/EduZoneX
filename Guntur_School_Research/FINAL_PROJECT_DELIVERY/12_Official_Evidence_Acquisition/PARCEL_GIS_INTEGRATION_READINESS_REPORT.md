# Parcel GIS Intake & Validation Readiness Report (Phase 10 Architecture)

- **Intake Directory & Protocol:** [INTAKE_IMMUTABILITY_PROTOCOL.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/10_Received_Official_Data/INTAKE_IMMUTABILITY_PROTOCOL.md)
- **Validation Engine:** [validate_parcel_intake.py](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/validate_parcel_intake.py) (`REQUIRED_CRS = "EPSG:32644"`)
- **Automated Verification Suite:** [test_parcel_intake.py](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/test_parcel_intake.py) (`2` deterministic synthetic unit tests: overlapping/duplicate rejection + clean valid GeoPackage pass; SHA-256 verification included).

## 1. Seven Deterministic Quality Checks Implemented Before Parcel Acceptance

1. **SHA-256 Intake Sealing:** Every officially delivered dataset enters `10_Received_Official_Data/<agency_batch>/` as **READ-ONLY**, accompanied by `sha256_file()` digest, source authority, receipt date, license/MOU terms, and CRS inspection.
2. **Required Schema Verification:** Enforces non-missing `village_lgd`, `survey_no`, and `subdiv_no`.
3. **CRS Harmonization Verification:** Validates `EPSG:32644` (reprojects to `EPSG:32644` for metric tolerance checks while retaining original CRS inspection flag).
4. **Geometry Validity & Non-Empty Check:** Flags invalid/self-intersecting, empty, or null geometries (`geometry_valid`).
5. **Unique Composite Key & Zero Overlap Check:** Constructs `parcel_uid = village_lgd|survey_no|subdiv_no`; rejects duplicate survey/subdivision identifiers and flags pairwise interior overlaps exceeding `1.0 m^2` (`parcel_overlaps_gt_1m2`) using spatial indexing.
6. **Recorded vs Polygon Area & Boundary Containment:** Flags `> 5%` (`area_rel_tol = 0.05`) deviation from official `recorded_area_ha` and tests representative points against official Guntur village/mandal boundary (`within_official_boundary`).
7. **Strict 1:1 Ownership & Sec. 22-A Linkage (No Forced Joins):** Joins CCLA ownership (`OEA-OWN-01`) and IGRS Sec. 22-A/EC (`OEA-LEG-01`) strictly on `1:1` `parcel_uid`. Duplicate join rows fail; unmatched parcels are marked unresolved (`unmatched_parcels_marked_unresolved`) and fail closed as `PENDING_VERIFICATION` — never dropped or silently guessed.

## 2. Live WebGIS Fail-Closed Readiness Gate (`View 11` & `/api/parcel`)

- `13_WebGIS_App/server.py` exposes `GET /api/parcel?mandal_lgd=...&village=...&survey_no=...&subdiv_no=...`, returning all 12 Phase 13 readiness attributes (`parcel_uid`, `parcel_decision`, `legal_rule_status`, `cadastral_boundary_status`, `evidence_completeness`, `ownership_tenure_status`, `registration_sec22a_status`, `environmental_constraints_status`, `road_accessibility_status`, `educational_need_context`, `evidence_provenance`, `audit_trail`, `document_references_and_dates`).
- Until real CSS&LR/CCLA/IGRS/APSDMA batches pass `validate_cadastral_parcel_dataset()` and `GATE-06` (`WP14-07/08`) unlocks `parcel_execution_authorized = True`, `/api/parcel` deterministically returns `parcel_decision = "PENDING_VERIFICATION"`.

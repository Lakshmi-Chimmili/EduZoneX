# Phase 17 — Boundary Reconciliation Disposition & Evidence Acquisition Record

- **Final Disposition Status:** **Boundary reconciliation technically documented; official cadastral extent pending authoritative evidence; Track-1 baseline preserved; parcel-level legal feasibility not yet activated.**
- **Residual Gap Disposition:** **`UNRESOLVED_PENDING_OFFICIAL_EVIDENCE`** (`29.2156 km²` WGS 84 Geodesic residual against `2,447 km²`; `25.2156 km²` against `2,443 km²`; `30.9435 km²` planar UTM 44N difference).

---

## 1. Preserved Dual Measurements & Unaltered Track-1 Baselines

| Measurement Method / Source | Exact Area (`km²`) | Governance Role | Modification Allowed? |
|---|---:|---|---|
| **Track-1 Planar Area (`EPSG:32644` WGS 84 / UTM Zone 44N)** | **`2,416.0565`** (`2,416.0564` in Stage 13 tabular summary) | Immutable Stage 2/9B/13 GIS baseline | **NO — PRESERVED UNCHANGED** |
| **Track-1 Ellipsoidal Area (WGS 84 Geodesic / `EPSG:6933` Equal Area)** | **`2,417.7844`** (`+1.7279 km²` projection scale difference) | Explicitly labelled true ellipsoidal equivalent stored alongside UTM | **NO — PRESERVED SEPARATELY** |
| **Official District Profile Summary (`2,447 km²` / `2,44,700 ha`)** | `2,447.00` | External profile citation (unverified vector limits) | Retained as unresolved reference |
| **Official Reorganization Statistical Summary (`2,443 km²` / `2,44,300 ha`)** | `2,443.00` | Secondary external summary (`4.00 km²` divergence from `2,447`) | Retained as unresolved reference |

- Zero polygons were stretched, shrunk, expanded, or replaced to force agreement with `2,447 km²` or `2,443 km²`.
- **Thullur (`181.64 km²` UTM / `181.77 km²` Geodesic vs `195.41 km²` cited; `-13.64 km²` gap)** and **Tadepalle (`76.89 km²` raw APSDMA mandal vs `79.46 km²` `10`-village union; `+2.57 km²`)** remain explicitly documented as **unresolved riverine / Krishna *lanka* boundary hypotheses** pending official evidence (while interior **Tadikonda** matches `193.19 km²`).

---

## 2. Prioritized Batch 1 Evidence Actions (`DRAFT_PENDING_APPROVAL`)

1. **`LTR_03` — District Collector, Guntur ([Review Copy](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_03_District_Collector_Guntur_REVIEW_COPY.md)):** Prioritized for the authoritative `18`-mandal revenue village & mandal roster, `G.O.Ms.No.186` / Extraordinary Gazette No. `485` confirmation, and non-restrictive administrative forwarding.
2. **`LTR_01` — CSS&LR / District Survey Office ([Review Copy](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/LTR_01_CSSLR_Cadastral_REVIEW_COPY.md)):** Prepared for official village cadastral boundaries, survey/subdivision polygons, FMBs (with separated *Donka* measurement request), LPM resurvey status/records, and survey-to-LPM crosswalk availability inquiry (phased delivery, native formats/CRS, local SHA-256).
3. **`RTI_01` — Single State PIO ([Review Copy](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/15_Phase17_First_Submission_Batch/RTI_01_CSSLR_Resurvey_REVIEW_COPY.md)):** Prepared under AP RTI Rules 2005 (`https://rtionline.ap.gov.in/`, ₹10/- subject to live portal confirmation) for village-wise CORS LPM/FMB completion roster and published fee/procedure circulars.
4. **Hard Hold Preserved:** Zero letters dispatched, zero RTIs filed, zero fees paid, and zero portal sessions initiated without explicit user approval (`HUM-DEC-04` / `HUM-DEC-05`).

---

## 3. Mandatory Post-Receipt Cadastral Comparison Protocol

Immediately upon official delivery of village/cadastral polygons under `LTR_01` / `LTR_03`:
1. Lock unmodified raw files read-only inside [`10_Received_Official_Data/`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/10_Received_Official_Data/) with SHA-256 checksums marked **`RECEIVED_PENDING_VERIFICATION`**.
2. Execute [`compare_cadastral_vs_baseline.py`](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/11_Evidence_Validation/compare_cadastral_vs_baseline.py) (`compare_official_vs_229_baseline`) against the immutable `229`-village layer (`pop_census2011_village_repaired`) to report **separately**:
   - **Additions** outside the `229`-village boundary (`additions_outside_229_utm44n_km2`),
   - **Omissions** inside the `229`-village boundary (`omissions_inside_229_utm44n_km2`),
   - **Internal overlaps** (`official_internal_overlap_pairs`, `official_internal_overlap_km2`),
   - **River / *lanka* tracts** (`river_lanka_tagged_features_n`, `river_lanka_tagged_utm44n_km2`), and
   - **Separate UTM 44N vs WGS 84 Geodesic area differences** (`by_mandal_summary` & district totals).
3. **Strict Non-Inference & Legal Lock:** Never infer land ownership, Govt vacancy, public access, legal availability, or parcel feasibility from any boundary-area reconciliation. Keep all `12` legal rules **`INACTIVE`** and `parcel_execution_authorized = False` until human legal review and `WP14-03`–`08` authorizations complete.

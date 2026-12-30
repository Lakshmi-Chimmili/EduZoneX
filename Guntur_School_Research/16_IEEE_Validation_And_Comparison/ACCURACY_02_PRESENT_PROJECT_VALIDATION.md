# Phases 3–7: Present Project Four-Category Quantitative Validation

- **Execution Engine:** [`run_full_ieee_validation.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/run_full_ieee_validation.py) + [`metrics_and_stats.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/metrics_and_stats.py) + [`symbolic_evaluator.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/symbolic_evaluator.py)
- **Full Structured Results:** [`ACCURACY_05_METRIC_RESULTS.csv`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/ACCURACY_05_METRIC_RESULTS.csv) (`15` metric records), [`ACCURACY_04_CONFUSION_MATRICES.csv`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/ACCURACY_04_CONFUSION_MATRICES.csv) (`3` matrices), [`ACCURACY_06_TEST_CASE_REGISTER.csv`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/ACCURACY_06_TEST_CASE_REGISTER.csv) (`38` test cases).
- **Non-Aggregation Principle:** Unrelated categories are evaluated strictly independently — **zero artificial composite accuracy percentage is manufactured**.

---

## Category A — Spatial Data Quality (Empirical Project Measurements)

| Metric ID | Measured Component | Sample (`N`) | Exact Calculated Result (`95% CI`) | Independent Validation? | Source Dataset & Limitation |
|---|---|---:|---|---|---|
| `CAT-A-01` | **Post-Repair Vector Geometry Validity (`19` Layers)** | `32,105` | **`100.0000%`** (`32,105/32,105`; Wilson `99.9880%–100.0%`), `0` invalid, `0` empty, `0` WKB dups, `19/19` `EPSG:32644` | `False` (Internal geometric QA) | [`Guntur_Stage9B_Prepared.gpkg`](file:///C:/Guntur_School_Research/05_Stage9B_Prepared/v2/01_Repaired_Constraints_GPKG/Guntur_Stage9B_Prepared.gpkg) (`sha256: 8faf480f...`); raw Stage 9A held `18` self-intersections repaired with `0.0000 m²` area delta. |
| `CAT-A-02` | **Pre-Repair 229-Village Geometry Validity** | `229` | **`99.5633%`** (`228/229`; Wilson `97.5684%–99.9229%`) | `False` | Raw [`C_apsdma_pop_village_lgd506.esrijson`](file:///C:/Guntur_School_Research/04_Spatial_Evidence/01_Raw_Downloads/vectors/C_apsdma_pop_village_lgd506.esrijson); `1` ring self-intersection fixed cleanly. |
| `CAT-A-03` | **APSDMA School Point Containment & Uniqueness** | `1,790` | **`100.0000%`** (`1,790/1,790`; Wilson `99.7859%–100.0%`), `0` dups, `100%` within district | `False` | [`A_apsdma_schools_lgd506.esrijson`](file:///C:/Guntur_School_Research/04_Spatial_Evidence/01_Raw_Downloads/vectors/A_apsdma_schools_lgd506.esrijson); internal containment only (**NOT** independent GPS RMSE). |
| `CAT-A-04` | **District Boundary IoU (Analytical vs Internal Sources)** | `18` / `229` | **`IoU = 0.999999`** vs `229`-village union; **`IoU = 0.998925`** vs raw `18`-mandal union (`0.003528 km²` vs `2.5980 km²` sym diff) | `False` | Internal cross-layer consistency (`Tadepalle` `+2.5732 km²` shift); strictly NOT parcel accuracy. |
| `CAT-A-05` | **District Area Error vs `2,447 km²` External Profile** | `1` (District) | **`1.2645%`** (`EPSG:32644` `2,416.0565 km²`) / **`1.1939%`** (`WGS84 Geodesic` `2,417.7844 km²`) | `False` | `29.2156 km²` geodesic residual retained as `UNRESOLVED_PENDING_OFFICIAL_EVIDENCE`; NOT parcel area error. |
| `CAT-A-06` | **Independent Surveyed Positional RMSE & Cadastral Parcel IoU / Area Error** | `0` | **`NOT_CALCULABLE`** | `False` | `0%` official cadastral polygons acquired (`OEA-CAD-01=UNAVAILABLE`) & `0` independent GPS field checkpoints. |
| `CAT-A-07` | **Physical Multi-Source Uncertainty Diagnostics (`243,931` Cells)** | `243,931` | **`4.7538%`** `IND-D04` hydro disagreement (`11,596/243,931`; Wilson `4.6701%–4.8390%`); **`17.12%`** mean DSM surface bias; **`262.69 m`** mean road spread | `False` (Cross-source diagnostic) | Stage 13 `batch4` / `SENS-04` / `SENS-06` / `SENS-07`; proves why DSM!=DTM & single-source road/water assumptions fail. |

---

## Category B — Rule Execution Correctness (Software Verification Only)

- **CRITICAL DISTINCTION:** Measures deterministic software/logic fidelity of [`symbolic_evaluator.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/symbolic_evaluator.py) and [`run_quantitative_and_symbolic.py`](file:///C:/Guntur_School_Research/14_Research_Outputs/scripts/run_quantitative_and_symbolic.py) — **NOT real-world site feasibility accuracy**.

| Metric ID | Test Scope | Sample (`N`) | Exact Result (`95% Wilson CI`) | Error Breakdown |
|---|---|---:|---|---|
| `CAT-B-01` | **Controlled Multi-Scenario Suite (`TC-SYM-01..28`)** | `28` | **`100.0000%` (`28/28`)** (`87.9357%–100.0%`) | `FP = 0`, `FN = 0`, Incorrect `PENDING_VERIFICATION = 0`; Missing-Evidence `100% (4/4)`; Conflict-Handling `100% (3/3)`; Governance Guard Fail-Closed `100% (2/2)` |
| `CM-01` | **Symbolic 5-Class Subset Confusion Matrix (`TC-SYM`)** | `23` | **`100.0000%`** (`Macro-F1 = 1.0`, `Weighted-F1 = 1.0`) | Support: `Excluded=2`, `Constraint-Affected=8`, `Insufficient Ev.=4`, `Potential Search=5`, `Priority Pool=4` |
| `CM-02` | **Parcel Fail-Closed 4-Class Gate Subset (`TC-SYM-17,18,20,21`)** | `4` | **`100.0000%`** (`4/4`; `0` false `FEASIBLE`) | Support: `FEASIBLE=0` (`N/A` zero-support handled safely), `FEASIBLE_WITH_CONDITIONS=1`, `NOT_FEASIBLE=1`, `PENDING_VERIFICATION=2` |
| `CAT-B-02` | **243,931-Cell Production Replay (`CM-03`)** | `243,931` | **`100.0000%` (`243,931/243,931`)** (`99.9984%–100.0%`) | `0` cell differences: `Excluded Area = 0`, `Constraint-Affected = 50,576`, `Insufficient Evidence = 9,671`, `Potential Search = 146,501`, `Priority Search Corridor = 37,183` |

![Symbolic Replay & Sensitivity](figures/fig_val1_symbolic_replay_and_variants.png)

---

## Category C — Evidence Completeness & Uncertainty Handling

- **8-Construct Invariant Pass Rate (`V + P + U + X + NA == 8`):**
  - Across **ALL `243,966` spatial entities** (`17` Analysis Units + `18` Mandals + `243,931` Grid Cells): **`100.0000%` (`243,966 / 243,966`, Wilson `99.9984%–100.0%`)**.
  - **100 m Grid (`N = 243,931`):** Uniformly `(V=2, P=2, U=1, X=1, NA=2) = 8` (`25.00%` verified across all 8; `33.33%` [`2/6`] across applicable constructs; `S1` & `S2` preserved strictly `NOT_APPLICABLE`).
  - **17 Analysis Units:** Uniformly `(V=3, P=3, U=1, X=1, NA=0) = 8` (`37.50%` verified).
  - **18 Mandals:** `16` rural mandals hold `(3, 3, 1, 1, 0) = 8` (`37.50%` verified), while **`Guntur East` (`6833`) & `Guntur West` (`5074`)** hold **`(2, 3, 2, 1, 0) = 8`** (`25.00%` verified, `S1=UNRESOLVED` due to unresolved UDISE+ ward split).
- **Missingness & Governance Flags (`243,931` cells):** `100.0%` (`243,931 / 243,931`) carry all `6` critical blocking flags (`FLOOD2024_HTTP499_UNAVAILABLE`, `ESZ_HTTP499_UNAVAILABLE`, `CENSUS_79959_UNRESOLVED`, `LEGAL_6AMEND_INCOMPLETE`, `TENURE_UNVERIFIED_DISTRICTWIDE`, `BARE_EARTH_DTM_UNAVAILABLE`) = `True`.
- **Stage 14 Consolidated Evidence Register (`47` records):** `18` (`38.30%`) `VERIFIED` *(technical document verification only, `technical_acceptance_only_not_legal_validity = True`)*, `12` (`25.53%`) `NOT_ACQUIRED`, `11` (`23.40%`) `PROVISIONAL`, `3` (`6.38%`) `UNRESOLVED`, `3` (`6.38%`) `QUARANTINED`.
- **Controlled Completeness Suite (`TC-EVC-01..10`):** **`100.0000%` (`10/10`, Wilson `72.2467%–100.0%`)**; **Provenance Traceability:** **`100.0000%`** (`243,966 / 243,966` non-null `source_provenance`); **Reproducibility:** **`100.0%`** across repeated runs.

![8-Construct Evidence Completeness](figures/fig_val2_evidence_construct_breakdown.png)

---

## Category D — Real-World Parcel-Feasibility Classification

- **Reported Result:** **`REAL-WORLD PARCEL-FEASIBILITY ACCURACY: NOT CALCULABLE — INDEPENDENT REFERENCE LABELS UNAVAILABLE`**
- **Root Audit Evidence (`0` Valid Reference Parcels):**
  - Cadastral polygons (`OEA-CAD-01`): `0%` acquired (`UNAVAILABLE`).
  - Official ROR-1B / Adangal / Sec. 22-A / Encumbrance Certificates: `0%` acquired.
  - Qualified human reviewer legal-completeness transcriptions (`G.O.4, 273, 175, 145`): `PENDING_HUMAN_DESIGNATION`.
  - Governance flags: `legal_activation_authorized = False`, `parcel_execution_authorized = False`, `suitability_scoring_authorized = False`.
  - Synthetic 12-parcel demo (`experimental_synthetic_scoring_demo.csv`) and Phase 10 unit fixtures (`test_parcel_intake.py`, `test_boundary_comparator.py`) are strictly synthetic software tests and are NEVER counted as real-world parcel validation.

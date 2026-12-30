# Phases 11–12: Automated Reproducibility Protocol, Limitations & Governance Verification

- **Execution Timestamp (UTC):** `2026-12-13T17:07:43.505262+00:00`
- **Platform & Environment:** Python `Windows-11-10.0.26300-SP0` | QGIS 3.44.16 Python 3.12 (`-B` zero-bytecode)
- **Random Seed Policy:** `100%` deterministic census & test-vector evaluation (zero stochastic sampling or RNG state required; repeat runs yield bit-identical CSV & JSON metrics).

---

## 1. Input Dataset Cryptographic Provenance (Read-Only)

| Dataset | Exact Role in Validation | SHA-256 Digest |
|---|---|---|
| [`Guntur_Stage9B_Prepared.gpkg`](file:///C:/Guntur_School_Research/05_Stage9B_Prepared/v2/01_Repaired_Constraints_GPKG/Guntur_Stage9B_Prepared.gpkg) | `19` vector layers (`32,105` features) Geometry/IoU/CRS QA | `8faf480f19b084ac8cfa7b833f55984609bdc6c25cd04efe176bc577b44e5633` |
| [`stage13_f04_f05_grid_243931.parquet`](file:///C:/Guntur_School_Research/10_Stage13_Execution/v1/04_Completeness/stage13_f04_f05_grid_243931.parquet) | `8`-construct invariant & missingness audit (`243,931` cells) | `3ccf7ca539f67b31719636996f4e7cf0ee5ee0cc9dab7dce82494c638bfa8574` |
| [`symbolic_screening_grid_243931.parquet`](file:///C:/Guntur_School_Research/14_Research_Outputs/02_Symbolic_Screening/symbolic_screening_grid_243931.parquet) | `243,931`-cell replay target (`CM-03` zero-diff matrix) | `d0689ee6a04c3705fd2a6ca785e5c0b4cca8ce0ce17ca823b788a3aa5eb1c843` |

---

## 2. Reproducible Script Inventory & Unit Test Guarantees

- [`metrics_and_stats.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/metrics_and_stats.py): Confusion matrix builder, per-class Precision/Recall/F1, Macro/Weighted F1, Wilson & Clopper-Pearson `95%` CIs, exact & continuity-corrected McNemar test, IoU, area error %, and 2D RMSE.
- [`symbolic_evaluator.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/symbolic_evaluator.py): Pure precedence evaluator (`SYM-R01`..`R06`), 8-construct validator, and fail-closed `4`-class parcel readiness gate.
- [`run_full_ieee_validation.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/run_full_ieee_validation.py): Generates `ACCURACY_04_CONFUSION_MATRICES.csv`, `ACCURACY_05_METRIC_RESULTS.csv`, `ACCURACY_06_TEST_CASE_REGISTER.csv`, `validation_run_metadata.json`, and two figures (`fig_val1`, `fig_val2`).
- [`test_ieee_validation_suite.py`](file:///C:/Guntur_School_Research/16_IEEE_Validation_And_Comparison/scripts/test_ieee_validation_suite.py): Verifies zero-support class handling (no div/0), retention of unmapped failed cases in denominators, explicit `NOT_CALCULABLE` on missing labels, CI bounds, RMSE/area error edge cases, and `38/38` test pass invariance.

---

## 3. Governance Restrictions Preserved Unchanged

```text
restricted_access_authorized = False
legal_activation_authorized = False
legal_transcription_authorized = False
parcel_execution_authorized = False
candidate_parcel_generation_authorized = False
suitability_scoring_authorized = False
```

- Zero legal rules changed (`12` legal rules in `15_Official_Evidence_Acquisition/` remain `PENDING_HUMAN_LEGAL_REVIEW` & `INACTIVE`).
- Zero candidate parcels generated; zero restricted government portals accessed; zero external submissions/payments executed; Track-1 Stage 13, Stage 14, Phase 17 readiness, WebGIS, and IEEE manuscript (`24` files) baselines preserved untouched.

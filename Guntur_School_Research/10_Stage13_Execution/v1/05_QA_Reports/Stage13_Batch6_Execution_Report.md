# Stage 13 Batch 6 — Execution & Independent QA Report (`IND-F04`, `IND-F05`)

- **Completed UTC:** `2026-12-11T14:01:32.242169+00:00`
- **Authorization:** **`AUTH-B6: AUTHORIZED — BATCH 6 ONLY`** (`IND-F04`, `IND-F05`; Batch 7 **NOT EXECUTED**)
- **Preflight & Runtime Guards:** `verify_batch6_preflight()` **`PASS`** (`15` Batch 0 manifests, `3/3` `v1.2` guards, `6/6` `batch_0..5_DONE.json` markers, `13/13` Batch 0–5/Audit/Reconciliation manifests, Batch 5 Audit verdict `ACCEPT BATCH 5`, post-`AUD-B4-01` Parquet verified, `4,644 = 4,409 + 235` border check); `Final_Decisions_Implementation` (`6/6`), `Decision_Closure` (`9/9`), `Batch6_PreExecution_Review` (`9/9`), and `v1.3` guard (`3/3`) manifests verified; static AST self-scans (`v1.3` & `v1.2`) **`PASS`** (`0` violations).
- **Final Batch 6 Status:** **`BATCH 6 COMPLETE — STOPPED BEFORE BATCH 7`**

---

## 1. Production Output Validation (`3/3 PASS`)

| Contract ID | Output Path (`10_Stage13_Execution/v1/...`) | Expected Rows | Observed Rows | Cols | Primary Key Unique | SHA-256 | QA Status |
|---|---|---:|---:|---:|---|---|---|
| `B6-OUT-01` | `04_Completeness/stage13_f04_f05_units_17.csv` | `17` | `17` | `29` | `True` (`17/17`) | `1680956627757354e104f95dc8a71e39212755eae7d1a53678816f162903e7ca` | `PASS` |
| `B6-OUT-02` | `04_Completeness/stage13_f04_f05_mandals_18.csv` | `18` | `18` | `30` | `True` (`18/18`) | `8b2057c1b5d0afa8803c186745cd9e5af3ed0940faed61f4912da7f3850d0e2a` | `PASS` |
| `B6-OUT-03` | `04_Completeness/stage13_f04_f05_grid_243931.parquet` | `243,931` | `243,931` | `49` | `True` (`243,931/243,931`) | `3ccf7ca539f67b31719636996f4e7cf0ee5ee0cc9dab7dce82494c638bfa8574` | `PASS` |

---

## 2. `IND-F04` Eight-Construct Evidence Completeness Results

- **Eight-Construct Invariant Verified (`100%` of records):** `ev_n_verified + ev_n_provisional + ev_n_unresolved + ev_n_unavailable + ev_n_not_applicable == 8` across all `17` units (`f04_u_res['eight_construct_invariant']`), all `18` mandals (`f04_m_res['eight_construct_invariant']`), and all `243,931` grid cells both pre-promotion (`f04_g_pre_res['eight_construct_invariant']`) and post-promotion (`f04_g_post_res['eight_construct_invariant']`).
- **Distribution by Spatial Tier:**
  - **Analysis Units (`17`):** All `17` rows = `(3 VERIFIED, 3 PROVISIONAL, 1 UNRESOLVED, 1 UNAVAILABLE, 0 NOT_APPLICABLE)`.
  - **LGD Mandals (`18`):** `16` non-GNT mandals = `(3, 3, 1, 1, 0)`; `6833` Guntur East & `5074` Guntur West = `(2, 3, 2, 1, 0)` with `ev_s1_udise_core_status == 'UNRESOLVED'`.
  - **100m Grid (`243,931`):** `S1` & `S2` = `'NOT_APPLICABLE'`; pre-promotion `4,644` border cells held `S4 = 'PROVISIONAL'` -> `(1, 3, 1, 1, 2)` and interior `239,287` held `(2, 2, 1, 1, 2)`. Following complete Batch 6 pre-promotion validation and `verify_s4_border_promotion_allowed(b6_authorized=True)` (`DEP-07`: Batch 3 `IND-D02` + Batch 5 `SENS-05` + `ACCEPT BATCH 5`), all `4,644` border cells were promoted cleanly to `S4 = 'VERIFIED'`, resulting in `243,931/243,931` cells at `(2, 2, 1, 1, 2)` with `ind_d02_border_s4_promoted_from_sens05 == True` strictly on the `4,644` border cells and `False` on `239,287` interior cells.
- **Border-Cell Reconciliation:** `239,287` interior + `4,644` border (`2,298` `BOUNDARY_CENTROID_IN` + `2,346` `BOUNDARY_CENTROID_OUT`; `4,409` `CLIPPED_10M_PIXEL_CENTERS` with `wc21_clip_px_n > 0` + `235` `SUBPIXEL_VECTOR_FALLBACK` with `wc21_clip_px_n == 0` and positive `wc21_clip_valid_area_m2 > 0`). Zero `wc21_clip_valid_area_m2` columns in production outputs; zero district-wide summation (`AUD-B3-01`).
- **Metadata Separation (`DEC-B6-01`):** `evidence_class` is absent from all three outputs; `record_metadata_validation_status = 'RECORD_METADATA_VALIDATED_NOT_EVIDENCE_PROMOTED'` strictly separates schema completeness from `S1..S8` evidence verification.

---

## 3. `IND-F05` Governance Caveats, Traceability & Scientific Safeguards

- **Systemic Blockers (`True` across `100%` of records in all `3` outputs):** `FLOOD2024_HTTP499_UNAVAILABLE`, `ESZ_HTTP499_UNAVAILABLE`, `CENSUS_79959_UNRESOLVED`, `LEGAL_6AMEND_INCOMPLETE`, `TENURE_UNVERIFIED_DISTRICTWIDE`, `BARE_EARTH_DTM_UNAVAILABLE`.
- **Mandatory Screening Caveat:** All `17`, `18`, and `243,931` records carry exact string `'Verification Required (Missing Hazard/ESZ Layer)'`.
- **Operational vs Traceability Sources (`DEC-B6-02`):** `stage13_f04_f05_grid_243931.parquet` uses Batch 4 post-`AUD-B4-01` `dsm_surface_cover_bias_pct` (`155,762` bin-0 zeros), `ind_c05_bias_decile` (`0..9`), `road_poly_source_spread_m`, `spread_decile_rank`, and the `6` active Batch 2 `straddle_*` fields (excluding retired `straddle_ulb_govt_footprint_unverified`), while retaining original unclipped `wc21_built_pct` and `wc21_tree_pct` separately for traceability without overwriting clipped bias or deciles.
- **Factual Tier-2 Flags:** `is_combined_analysis_unit == True` strictly on `'GNT_EW'`; `bpl_missing_row_count == 1` & `ind_f05_bpl_missing_flag == True` strictly on `'5054'` Tadepalle; `ind_f05_gnt_ew_urban_split_unresolved == True` strictly on `6833` & `5074`; `census_mandal_anomaly_flag` (`'NONE'` on `15`, descriptive flags on `5075`, `5083`, `6833`) preserved purely as descriptive governance metadata (`ind_b04_census_excluded == True` on `100%` of rows; `legal_rule_status == 'INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS'`).

---

## 4. Manifest Accounting Convention (`N` vs `N + 1`), Unresolved External Blockers & Stop Boundary

- **Manifest Accounting (`AUD-B4-04`, `AUD-B5-01`):** `Stage13_Batch6_SHA256_Manifest.csv` records `N = 7` output/QA files (`3` `04_Completeness/` production files + `4` Batch 6 execution/QA/lineage/provenance governance files). `_markers/batch_6_DONE.json` records `N + 1 = 8` entries (`7` manifest-listed artifacts PLUS `05_QA_Reports/Stage13_Batch6_SHA256_Manifest.csv` itself).
- **Unresolved Pre-Stage-14 Governance Conditions Preserved:** `HTTP 499` Flood2024 & ESZ unavailability, quarantined Census 2011 (`+79,959`), missing parcel tenure/vacancy, Copernicus DSM-not-DTM surface limitation, Guntur East/West (`6833`/`5074`) split, `mandal`-scale flood provenance (`AUD-B2-04`), and `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` legal rules (`AUD-B5-04`).
- **Stop Boundary:** **STOPPED after Batch 6.** Batch 7 (`batch_7_DONE.json` absent), suitability scoring, weighting, ranking, and statutory buffer activation remain **NOT EXECUTED**.

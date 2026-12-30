# Stage 13 Batch 6 — Controlled Design Clarification Record (`BATCH6-FINAL-DECISIONS-01`)

- **Record ID:** `DCR-B6-01`
- **Date:** `2026-12-11`
- **Authorization Context:** Design & Contract Finalization (`AUTH-B6` NOT GRANTED)
- **Immutability Guarantee:** Frozen baseline files under `09_Stage13_Design/v1.2/` were **NOT** edited, modified, or overwritten. This controlled record supplements Batch 6 execution governance cleanly.

---

## 1. Resolution of `Catalogue` Row 44 Unclipped Formula Conflict (`DEC-B6-02`)

### Upstream Document Variance
`Stage13_Indicator_Catalogue_v1.2.xlsx` Row 44 (`IND-F05`) cites the unclipped Stage 12B v2 / Batch 2 WorldCover formula `wc21_built_pct + wc21_tree_pct` alongside `bias_spread_deciles`.

### Binding Supervisor Resolution
In light of approved `D13-02` district-clipped border treatment, Dependency Register `DEP-13`, Batch 3 `IND-D02` (`stage13_ind_d02_wc21_clipped_243931.parquet`), Batch 4 `IND-C05` (`stage13_batch4_tier3_indicators_243931.parquet`), and accepted audit findings `AUD-B4-01` (tie-preserving zero-stratum deciles) and `AUD-B4-02` (district-clipped border shares correcting `1,463` border cells and shifting exact zero-bias cells from `155,406` to `155,762`), the **operational `IND-F05` covariates and empirical deciles are locked to Batch 4 post-`AUD-B4-01` outputs**:
- `dsm_surface_cover_bias_pct` (`float64`, equals `wc21_built_clip_pct + wc21_tree_clip_pct`)
- `ind_c05_bias_decile` (`int32`, tie-preserving `0..9` with `155,762` bin-0 zeros)
- `road_poly_source_spread_m` (`float64`, separated road networks)
- `spread_decile_rank` (`int32`, `1..10`)

The six active constraint `straddle_*` fields (`straddle_reserve_forest`, `straddle_krishna_flood`, `straddle_hydro_waterbody`, `straddle_hydro_canal`, `straddle_hydro_stream`, `straddle_flood_zone_mandal`) are sourced from `stage13_tier3_base_grid_243931.parquet`, explicitly excluding retired `IND-F03` `straddle_ulb_govt_footprint_unverified`.

### Traceability Retention Rule
The original unclipped Stage 12B v2 / Batch 2 Base Grid fields:
- `wc21_built_pct` (`int64`)
- `wc21_tree_pct` (`int64`)

are **preserved as separately named traceability/reconciliation columns** in `stage13_f04_f05_grid_243931.parquet` (`B6-OUT-03`) so any downstream reviewer can reconcile the `1,463` border-cell delta directly against Batch 2/Stage 12B. They **must never overwrite** `dsm_surface_cover_bias_pct` or `ind_c05_bias_decile`.

---

## 2. Exclusion of `evidence_class = VERIFIED` & Separation of Execution Metadata (`DEC-B6-01`)

To prevent misinterpreting tabular schema/file completeness as verification of underlying `S2`/`S5`/`S6`/`S7`/`S8` evidence constructs, generic `evidence_class = VERIFIED` is **excluded** from all three Batch 6 outputs. Record-level execution metadata is recorded separately in `record_metadata_validation_status` with the explicit non-promotional token `'RECORD_METADATA_VALIDATED_NOT_EVIDENCE_PROMOTED'`. The eight `ev_s1..ev_s8` construct statuses and five `ev_n_*` tallies summing to `8` remain strictly authoritative for evidence verification state.

---

## 3. Clarification of `1,818` Schools & `3`-File Output Scope (`DEC-B6-03`)

Batch 6 production outputs are strictly locked to `stage13_f04_f05_units_17.csv` (`17` rows), `stage13_f04_f05_mandals_18.csv` (`18` rows), and `stage13_f04_f05_grid_243931.parquet` (`243,931` rows). No school-level or separate 1-row district production table is authorized. All `1,818` school records remain accessible in upstream Batch 1 `10_Stage13_Execution/v1/01_Tier1_2_Tables/stage13_udise_5stratum_schools.csv` and are represented through approved Tier-2 `ev_s1_udise_core_status`, `bpl_missing_row_count`, `ind_f05_bpl_missing_flag`, and `ind_f05_gnt_ew_urban_split_unresolved` aggregations.

# Stage 13 Batch 6 — Three-File Scope Validation (`DEC-B6-03`)

- **Review ID:** `BATCH6-DEC-CLOSURE-01`
- **Date:** `2026-12-11`
- **Execution Authorization:** **NOT GRANTED**

---

## 1. Conditional Adoption of Three-File Output Architecture

Per `DEC-B6-03` and `Stage13_Dependency_Register.xlsx [Batch_Sequence_0_to_7]` Row 8, Batch 6 conditionally adopts the exact three-file co-persisted production layout under `10_Stage13_Execution/v1/04_Completeness/`:

1. `stage13_f04_f05_units_17.csv` — `17` rows (Primary Key: `analysis_unit_id`)
2. `stage13_f04_f05_mandals_18.csv` — `18` rows (Primary Key: `mandal_lgd`)
3. `stage13_f04_f05_grid_243931.parquet` — `243,931` rows (Primary Key: `cell_id`)

---

## 2. Verification of the `1,818` Schools Reference (`Catalogue R43`)

`Stage13_Indicator_Catalogue_v1.2.xlsx` Row 43 (`IND-F04`) field `Applicable_Population_or_Group` states:
> `"17 Units / 18 Mandals / 243,931 grid cells and 1,818 schools"`

Live verification against `Stage13_Evidence_Completeness_Framework_v1.2.md` Sec. 2 and Batch 1 `10_Stage13_Execution/v1/01_Tier1_2_Tables/stage13_udise_5stratum_schools.csv` (`1,818` rows) establishes:

1. **What `Stage13_Evidence_Completeness_Framework_v1.2.md` Sec. 2 defines:**
   `Framework_v1.2.md` defines the 8-construct vector `(ev_s1..ev_s8)` and exact integer tallies `(ev_n_verified..ev_n_not_applicable == 8)` **solely across three spatial levels**:
   - **Tier 2 Analysis Units (`17` rows):** `(3, 3, 1, 1, 0) == 8`
   - **Tier 2 LGD Mandals (`18` rows):** `16` non-GNT mandals `(3, 3, 1, 1, 0) == 8`; `6833` Guntur East & `5074` Guntur West `(2, 3, 2, 1, 0) == 8`
   - **Tier 3 100m Grid Cells (`243,931` rows):** pre-D02 `4,644` border `(1, 3, 1, 1, 2) == 8`; `239,287` interior and post-D02+SENS05 border `(2, 2, 1, 1, 2) == 8`
   No school-level (`1,818`-row) assignment rule for `S2..S8` or `IND-F05` systemic/spatial booleans exists in `Framework_v1.2.md` or `Methodology_Design_v1.2.md`.
2. **How the `1,818` schools are already represented in upstream + Batch 6 Tier 2 tables:**
   - All `1,818` validated school records are preserved at school grain in Batch 1 `stage13_udise_5stratum_schools.csv` (`589` in `GNT_EW`, `1` BPL omission in `5054` Tadepalle, `390` Minority omissions, `868` CWSN omissions).
   - At Tier 2 Unit grain (`stage13_f04_f05_units_17.csv`), school-data completeness enters explicitly via `ev_s1_udise_core_status == VERIFIED` and `bpl_missing_row_count` / `ind_f05_bpl_missing_flag` (plus `589` GNT East/West schools represented via `is_combined_analysis_unit == True` in `units_17` and `ev_s1_udise_core_status == UNRESOLVED` on `6833`/`5074` in `mandals_18`).
3. **Unresolved Contradiction Logged for Supervisor Resolution:**
   Because `Catalogue R43` literally lists `"and 1,818 schools"` while `Catalogue R44` mentions `"District-wide"` and `Dependency Register` locks strictly the `3` files above (`0` school-level file and `0` separate 1-row district file), **no silent omission is made**: `DEC-B6-03` remains open for formal supervisor confirmation that the `3`-file output layout suffices without creating an uncontracted `1,818`-school `IND-F04` table or 1-row district file.

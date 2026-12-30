# Stage 10 — Census 2011 & School Data Limitations Specification

## 1. Census 2011 Population Datasets (`UNRESOLVED` — Do Not Treat as Ground Truth)

Both `pop_census2011_mandal_flagged` (`2,200,291`) and `pop_census2011_village_repaired` (`2,280,250`) remain flagged `UNRESOLVED`. Neither is summed as a district population total in Stage 10 features.

### Fields & Records Requiring Verification Against Official Census 2011 DCHB / PCA
1. **`pop_census2011_mandal_flagged` (`source_table = new_ap_population_mandalwise`):**
   - Fields requiring PCA check: `mandal`, `mandalcode2011_legacy`, `lgd_code_mandal_legacy`, `total_number_household`, `total_population`, `males`, `females`, `revenue_division`.
   - Flagged records:
     - `Guntur East` (`lgd=6833`, `mandalcode2011='00000'`): **`109,216`** population on **`11` households** (while `Guntur West` already carries the full undivided 2011 Guntur Mandal total `779,289`).
     - `Pedakakani` (`5075`) & `Kakumanu` (`5083`): APSDMA legacy swapped `revenue_division` values (`Tenali` / `Guntur`).
2. **`pop_census2011_village_repaired` (`source_table = villagewise_population`, `229` rows):**
   - Fields requiring PCA check: `dmname`, `dvname`, `dmv_code`, `town_villa`, `ward`, `level`, `tru`, `no_hh`, `tot_p`, `tot_m`, `tot_f`, `p_06`, `p_sc`, `p_st`, `p_lit`.
   - `26` flagged anomalous rows (`13` duplicate `town_villa` codes across Mangalagiri/Tadepalle/Takkellapadu/Varagani/Chintalapudi/Godavarru; `2` `SUB-DISTRICT` aggregate rows in Tenali `75,094` & Ponnuru `63,504`; `11` zero-population units incl. `Forest`, `Koritapadu`, `R.Agraharam`, `Nidubrolu`, `Nowlur (Rural)`), plus swapped rural village codes (`Uppalapadu`, `Annavaram`, `Gottipadu`).

---

## 2. School Location Separation Rules (UDISE+ 2024–25 vs APSDMA Points)

- **Strict Isolation Maintained:** `1,818` UDISE+ 2024–25 schools (Stage 7) reside strictly at the **`17` analytical-unit level (`feat_analysis_units_17`)**, preserving `GNT_EW` (`589` schools) and preserving the missing BPL row (`bpl_missing_row_count = 1` in Tadepalle, never zero-filled).
- **APSDMA `schools` (`1,790` points) Kept Unlinked:** Only spatial count (`apsdma_unlinked_schools_n`) and raw cell proximity (`dist_apsdma_unlinked_school_m`) are recorded as `PROVISIONAL`. Zero UDISE+ enrolment or infrastructure attributes were assigned to APSDMA points, and zero points were matched to `pseudocode`s.

---

## 3. Statutory Buffers & Blocked Environmental Layers (`UNRESOLVED` / `UNAVAILABLE`)

- **No Invented Setbacks:** Zero arbitrary exclusion buffer widths were applied. Source geometries and raw Euclidean distances (`m`) are preserved in `Guntur_Stage10_Features.gpkg`.
- **Blocked Services (`HTTP 499 Token Required`):** `APSDMA/Flood`, `APSDMA/APSDMA2025`, and `APSAC/PROTECTED` remain `UNAVAILABLE`; absence of a feature in open layers is never interpreted as absence of environmental/legal constraints.

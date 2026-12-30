# Stage 14 Phase 1 — Increment 1 `WP14-02` Source Validation Report

- **Increment ID:** `INC01_PUBLIC`
- **Authorization:** `AUTH-S14-P1` (`WP14-01` & `WP14-02` public track ONLY; `restricted_access_authorized = false`)
- **Validation Timestamp (UTC):** `2026-12-11T15:38:50.450902+00:00`
- **Validation Scope:** `16` acquired bit-verified public files (`2` DTCP `G.O.Ms.No.20`, `12` COP-DEM auxiliary/XML/docs, `2` ORGI Census 2011 files) + `4` tracked non-acquired public targets.

---

## 1. Domain A — `G.O.Ms.No.20 (04.02.2025)` (`INC01-LEG-01` & `INC01-LEG-02`)

1. **Comparison of DTCP PDFs:**
   - **`INC01-LEG-01` (`qK6VbIst.pdf`, `89,309` B, `12` pages):** Text-searchable digital PDF (`2,524..948` chars/page, `0` embedded images). Header reads `G.O.MS.No. 20 Dated: 04-02-2025`, MA&UD (M) Dept., inserting **Chapter XIV (Rule 181 — Guidelines for Self Certified Building Permissions under Self Certification Scheme (SCS) – 2025)** and Annexures 9–11 into APBR 2017 (`G.O.Ms.No.119`). Unsigned `SECTION OFFICER` text block on p.2.
   - **`INC01-LEG-02` (`VMWhHid2.pdf`, `931,845` B, `12` pages):** Scanned image-only PDF (`0` extracted text chars, `1` image/page). Direct visual inspection of page 2 proves the **exact same `G.O.MS.No. 20` order** complete with handwritten `SECTION OFFICER` signature (`K. Roopa`) below `// FORWARDED BY ORDER //`.
   - **Relationship:** The two PDFs are **complementary versions of the same G.O.Ms.No.20 (04.02.2025)** (`INC01-LEG-01` provides clean searchable text; `INC01-LEG-02` provides signed circular corroboration).
   - **Substantive Scope & Limitations (`legal_rule_status = INACTIVE`):** Text explicitly states: *"As a first phase, only non-high-rise residential buildings are included in the scheme"* (`Low Risk buildings`). Educational/school buildings are **not** shown as covered under this residential phase. Further, the cited follow-up **`G.O.Ms.No.120 dt. 13.07.2025` (`INC01-REF-GO120JUL`)** returned `HTTP 404` on DTCP, and `G.O.Ms.No.20` itself cites missing intervening `G.O.401, 180, 175, 145, 7`. Dispositions: `INC01-LEG-01 = VERIFIED` (`ACCEPTED_FOR_DOWNSTREAM_WP -> WP14-03` archive review only), `INC01-LEG-02 = PROVISIONAL`, `INC01-REF-GO120JUL = NOT_ACQUIRED`.

---

## 2. Domain B — COP-DEM GLO-30 Auxiliary Products (`INC01-DEM-01..12`)

1. **Product Identity & Geometry Verified (`GDAL_PAM_ENABLED=NO`, zero mutation to raw files):**
   - Tiles **`N15_00_E080_00`** and **`N16_00_E080_00`** (`3600×3600`, `1 arcsec ~30 m`, `EPSG:4326`, `AREA_OR_POINT=Point`), matching Stage 12A/12B `DEM.tif` tile bounds.
   - `HEM.tif` (`Float32`, `NoData=-32767.0`, `UnitType=''`): N15 `0.1309..9.8462`; N16 `0.0903..9.0271` (interferometric 1-sigma height error mask).
   - `WBM.tif` (`Byte`, `NoData=None`): `0..3` (Water Body Mask); `EDM.tif` (`Byte`, `NoData=None`): `1..13` (N15) / `1..13` (N16) (Editing Mask); `FLM.tif` (`Byte`, `NoData=None`): `1..5` (Filling Mask).
2. **Vertical Reference Audit (`AMD-S14-P1-02`):**
   - Both ISO XML files declare horizontal `WGS84-G1150` and vertical `<gmd:verticalCRS>` **`EPSG:3855`** / datum `EPSG:1027` (**`EGM2008 geoid`**) with `<gml:axisAbbrev>H</gml:axisAbbrev>` in metres.
   - **Critical Gap:** The `.tif` files contain `UnitType=''` and 2D `EPSG:4326` only, and the XML `<gmd:lineage>` section is completely empty (`0` characters/process steps). Per `AMD-S14-P1-02`, **`EPSG:3855` is NOT assumed equal to Indian local MSL**, no silent elevation transforms were performed, and vertical transformation lineage / MSL datum tie for `HEM.tif` (`INC01-DEM-01/06`) and XML metadata (`INC01-DEM-05/10`) remains **`UNRESOLVED`**.
   - **Non-Substitution Lock (`AMD-S14-P1-01`):** None of `HEM`, `WBM`, `EDM`, or `FLM` may substitute for certified local bare-earth `DTM`, `APSDMA Flood2024`, Irrigation-certified `FTL`, or `ESZ`.

---

## 3. Domain C — ORGI Census 2011 Reference Evidence (`INC01-CEN-02`, `INC01-CEN-04`, Retries)

1. **Validated Retained Reference Files (`QUARANTINED` — Reconciliation Reference Only):**
   - **`INC01-CEN-02` (`DH_2011_2817_PART_B_DCHB_GUNTUR.pdf`, `5,018,882` B, `618` pages):** Official Series-29 Part XII-B DCHB Village & Town PCA for undivided 2011 Guntur District (`57` mandals, `11,391 sq. km.`, `4,887,813` total population, `1,652,738` urban population).
   - **`INC01-CEN-04` (`DH_2011_DCHB_Town_Release_2800.xlsx`, `1,683,230` B, `356` AP rows):** Contains `14` rows with `District Code = 548 (GUNTUR DISTRICT)`, whose town populations sum cleanly to **`1,652,738`** — matching Part XII-B verbatim!
2. **Quarantine Preserved & Missing Targets:**
   - Original counts were never altered; the **`79,959`** current 18-mandal discrepancy remains **`QUARANTINED` (`DEMAND_USE_PROHIBITED = True`)** and **WorldPop remains Tier 2**.
   - Bounded retries on **`INC01-CEN-01`** (`Part XII-A`, `28.5 MB`) and **`INC01-CEN-03`** (`AP Village Excel`, `53.7 MB`) timed out cleanly at `75.6s` (`159.17 KB/s`) and `77.2s` (`139.29 KB/s`) on `censusindia.gov.in`; partial files were removed cleanly and both are logged **`NOT_ACQUIRED`**.
   - **`INC01-REF-REORG2022`** (`G.O.Ms.No.186 dt. 02.04.2022`) failed automated `.gov.in` HTTPS verification (`guntur.ap.gov.in` expired SSL certificate; `goir.ap.gov.in` returned JS frontend with `0` PDF URLs) and is logged **`NOT_ACQUIRED`** without invoking unofficial mirrors.

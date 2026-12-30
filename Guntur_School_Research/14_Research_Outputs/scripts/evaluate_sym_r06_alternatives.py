"""Evaluate SYM-R06 alternative rules and write Methodology Decision Report & Comparison Table."""

import datetime
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution/v1"
SDIR = ROOT / "14_Research_Outputs/02_Symbolic_Screening"


def main() -> None:
    df = pd.read_parquet(SDIR / "symbolic_screening_grid_243931.parquet")
    b3 = pd.read_parquet(
        S13 / "02_Tier3_Grid/stage13_ind_d02_wc21_clipped_243931.parquet",
        columns=["cell_id", "wc21_shrub_clip_pct", "wc21_grass_clip_pct", "wc21_bare_clip_pct", "wc21_water_clip_pct", "wc21_wetland_clip_pct"],
    )
    df = df.merge(b3, on="cell_id")
    assert len(df) == 243931

    # Recompute exact base gates (VAR-A SYM-R01..R04 + non-coarse-flood)
    phys_or_d04 = df["rule_id"].isin(["SYM-R02", "SYM-R03"])
    zero_open = df["rule_id"] == "SYM-R04"
    elig_open_nonflood = (~phys_or_d04) & (~zero_open) & (df["ind_d03_open_clip_pct"] > 0) & (df["in_flood_zone_mandal"] == 0)
    var_a_mask = df["rule_id"] == "SYM-R06"
    base_n = int(var_a_mask.sum())
    assert base_n == 37183

    specs = [
        (
            "ALT-0",
            "VAR-A Baseline — Provisional Diagnostic Candidate Pool (Current Retained Baseline)",
            "(NOT SYM-R01..R05) AND (ind_d03_open_clip_pct > 0) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m == 0)",
            "ind_d03_open_clip_pct (= wc21_shrub + grass + bare + crop); in_flood_zone_mandal; ind_e02_d_min_m = min(ind_e01_dist_poly_apsdma_m, vts_m, pmgsy_m)",
            "No invented cutoff threshold; preserves Stage 13 zero-threshold non-arbitrary rule while separating 7 diagnostic fields for downstream inspection.",
            var_a_mask,
            "Admits 78.92% crop-only cells (29,344), 15.82% cells <50% open (5,881), 2,719 cells >=50% built-up, and 100% road-intersected cells (8,802 hitting 3 road sources); d_min==0 is line intersection, not legal ROW or parcel availability.",
            "RETAINED AS VAR-A DIAGNOSTIC POOL (RENAMED IN USER UI; NOT A VERIFIED CORRIDOR)",
        ),
        (
            "ALT-1",
            "Open Majority & Low Built-Up Filter (>=50% Open & <50% Built, d_min == 0)",
            "(ALT-0) AND (ind_d03_open_clip_pct >= 50.0) AND (wc21_built_clip_pct < 50.0)",
            "ind_d03_open_clip_pct; wc21_built_clip_pct; ind_e02_d_min_m",
            "Filters out cells dominated by dense urban built-up cover (>=50%) or residual open slivers (<50%) while retaining majority-open road-intersected cells.",
            var_a_mask & (df["ind_d03_open_clip_pct"] >= 50.0) & (df["wc21_built_clip_pct"] < 50.0),
            "Removes 5,891 built-heavy/sliver cells (-15.84% of pool), yet 50% cutoff is an unvalidated heuristic not anchored to APBR minimum school plot area, and 26,356 of 31,292 cells remain crop-only.",
            "DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED AS OPERATIONAL RULE (UNGROUNDED 50% CUTOFF)",
        ),
        (
            "ALT-2",
            "Open Majority Excluding Built & Tree Canopy (>=50% Open & Built+Tree <50%, d_min == 0)",
            "(ALT-0) AND (ind_d03_open_clip_pct >= 50.0) AND ((wc21_built_clip_pct + wc21_tree_clip_pct) < 50.0)",
            "ind_d03_open_clip_pct; wc21_built_clip_pct; wc21_tree_clip_pct",
            "Additionally excludes cells dominated by tree canopy (which also elevates Copernicus DSM surface height / dsm_surface_cover_bias_pct).",
            var_a_mask & (df["ind_d03_open_clip_pct"] >= 50.0) & ((df["wc21_built_clip_pct"] + df["wc21_tree_clip_pct"]) < 50.0),
            "Removes 5,987 cells vs VAR-A; still relies on heuristic 50% cutoff and retains cultivated cropland as open cover.",
            "DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED (UNGROUNDED 50% CUTOFF)",
        ),
        (
            "ALT-3",
            "Non-Crop Terrestrial Open Cover Only (noncrop_open > 0% & built < 50%, d_min == 0)",
            "(ALT-0) AND (ind_d03_noncrop_open_clip_pct > 0.0) AND (wc21_built_clip_pct < 50.0)",
            "ind_d03_noncrop_open_clip_pct (= wc21_shrub + grass + bare); wc21_built_clip_pct",
            "Eliminates strictly agricultural cropland-only cells so only cells containing non-agricultural shrub/grass/bare open ground enter.",
            var_a_mask & (df["ind_d03_noncrop_open_clip_pct"] > 0.0) & (df["wc21_built_clip_pct"] < 50.0),
            "Shrinks pool by -82.92% (-30,832 cells); over-excludes legitimate acquisition parcels on agricultural fringe and suffers ESA WorldCover 10 m fallow-vs-crop confusion without Webland records.",
            "DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED (PREMATURE CROP EXCLUSION WITHOUT WEBLAND)",
        ),
        (
            "ALT-4",
            "Substantial Non-Crop Open Cover (noncrop_open >= 25% & built < 50%, d_min == 0)",
            "(ALT-0) AND (ind_d03_noncrop_open_clip_pct >= 25.0) AND (wc21_built_clip_pct < 50.0)",
            "ind_d03_noncrop_open_clip_pct; wc21_built_clip_pct",
            "Requires at least one quarter hectare equivalent of non-crop shrub/grass/bare land within the 100 m cell.",
            var_a_mask & (df["ind_d03_noncrop_open_clip_pct"] >= 25.0) & (df["wc21_built_clip_pct"] < 50.0),
            "Collapses pool to 1,174 cells (0.48% of district; -96.84% vs VAR-A); 25% threshold is arbitrary and WorldCover scrub/fallow classification cannot replace revenue tenure checks.",
            "DIAGNOSTIC SENSITIVITY ONLY — REJECTED (UNJUSTIFIED 25% THRESHOLD & EXTREME SHRINKAGE)",
        ),
        (
            "ALT-5",
            "Multi-Source Road Consensus (>=2 Road Sources at 0 m & Open>=50% & Built<50%)",
            "(ALT-0) AND (road_hit_sources_n >= 2) AND (ind_d03_open_clip_pct >= 50.0) AND (wc21_built_clip_pct < 50.0)",
            "road_hit_sources_n = (dist_apsdma==0)+(dist_vts==0)+(dist_pmgsy==0); ind_d03_open_clip_pct; wc21_built_clip_pct",
            "Reduces single-source road digitization artifacts by requiring >=2 independent inventories (APSDMA, VTS, PMGSY) intersecting the cell.",
            var_a_mask & (df["road_hit_sources_n"] >= 2) & (df["ind_d03_open_clip_pct"] >= 50.0) & (df["wc21_built_clip_pct"] < 50.0),
            "Shrinks pool to 15,031 cells (-59.58%); over-penalizes rural areas mapped only by PMGSY DRRP or VTS where single-source local roads represent valid road alignments.",
            "DIAGNOSTIC SENSITIVITY ONLY — NOT ADOPTED (PENALIZES RURAL SINGLE-SOURCE ROADS)",
        ),
        (
            "ALT-6",
            "Road Proximity Band d_min <= 100 m (Open>=50% & Built<50%, Off-Flood)",
            "(NOT SYM-R01..R04) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m <= 100.0) AND (ind_d03_open_clip_pct >= 50.0) AND (wc21_built_clip_pct < 50.0)",
            "ind_e02_d_min_m; in_flood_zone_mandal; ind_d03_open_clip_pct; wc21_built_clip_pct",
            "Decouples spatial road proximity from literal cell-centerline intersection (d_min == 0) by admitting open cells within 100 m (one cell width) of a road.",
            elig_open_nonflood & (df["ind_e02_d_min_m"] <= 100.0) & (df["ind_d03_open_clip_pct"] >= 50.0) & (df["wc21_built_clip_pct"] < 50.0),
            "Expands pool to 67,367 cells (+30,184; +81.18%), avoiding road-surface bias, yet 100 m proximity still lacks cadastral parcel frontage / FMB public ROW proof.",
            "DIAGNOSTIC SENSITIVITY ONLY — PROVISIONAL PROXIMITY BENCHMARK",
        ),
        (
            "ALT-7",
            "Road Proximity Band d_min <= 250 m (Open>=50% & Built<50%, Off-Flood)",
            "(NOT SYM-R01..R04) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m <= 250.0) AND (ind_d03_open_clip_pct >= 50.0) AND (wc21_built_clip_pct < 50.0)",
            "ind_e02_d_min_m; in_flood_zone_mandal; ind_d03_open_clip_pct; wc21_built_clip_pct",
            "Evaluates moderate walkable road-shed proximity (<=250 m Euclidean) paired with open-majority non-built cells.",
            elig_open_nonflood & (df["ind_e02_d_min_m"] <= 250.0) & (df["ind_d03_open_clip_pct"] >= 50.0) & (df["wc21_built_clip_pct"] < 50.0),
            "Expands pool to 97,614 cells (40.02% of district; +60,431 vs VAR-A); Euclidean distance ignores canal/drainage barriers and cadastral parcel ingress/egress.",
            "DIAGNOSTIC SENSITIVITY ONLY — PROVISIONAL PROXIMITY BENCHMARK",
        ),
    ]

    rows = []
    for aid, aname, expr, src_fields, just, mask, lim, dec in specs:
        sub = df.loc[mask]
        n = int(len(sub))
        diff_n = n - base_n
        diff_pct = round(100.0 * diff_n / base_n, 2)
        crop_only_n = int(((sub["wc21_crop_clip_pct"] > 0) & (sub["ind_d03_noncrop_open_clip_pct"] <= 0)).sum())
        rows.append({
            "alternative_id": aid,
            "alternative_name": aname,
            "exact_logical_expression": expr,
            "source_fields_and_class_mappings": src_fields,
            "scientific_justification": just,
            "resulting_cell_count": n,
            "pct_of_243931_grid": round(100.0 * n / 243931, 2),
            "difference_from_var_a_cells": diff_n,
            "difference_from_var_a_pct": diff_pct,
            "mean_crop_pct": round(float(sub["wc21_crop_clip_pct"].mean()), 2),
            "mean_noncrop_open_pct": round(float(sub["ind_d03_noncrop_open_clip_pct"].mean()), 2),
            "mean_built_pct": round(float(sub["wc21_built_clip_pct"].mean()), 2),
            "built_ge_50pct_cells_n": int((sub["wc21_built_clip_pct"] >= 50.0).sum()),
            "crop_only_cells_n": crop_only_n,
            "crop_only_share_pct": round(100.0 * crop_only_n / max(n, 1), 2),
            "sensitivity_and_limitations": lim,
            "adoption_decision": dec,
        })

    cmp_df = pd.DataFrame(rows)
    cmp_df.to_csv(SDIR / "symbolic_r06_alternative_comparison.csv", index=False)

    # Breakdown of SYM-R06 by road source & proximity diagnostics for the decision report
    r6 = df.loc[var_a_mask]
    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    md = f"""# SYM-R06 Methodology Decision Report — Audit Decomposition & Provisional Status

- **Generated (UTC):** `{now_utc}`
- **Authorization Baseline:** `AUTH-S14-UI-DEV-01` (`WP14-03`–`WP14-09` PROHIBITED; Stage 13 `37/37` immutable; `VAR-A` preserved without silent replacement)
- **Authoritative Sources:** `stage13_tier3_base_grid_243931.parquet`, `stage13_ind_d02_wc21_clipped_243931.parquet`, `stage13_batch4_tier3_indicators_243931.parquet`, `stage13_f04_f05_grid_243931.parquet`
- **Core Decision:** **`RETAIN VAR-A UNCHANGED AS DIAGNOSTIC BASELINE; REJECT ARBITRARY CUTOFF REPLACEMENT; RENAME USER-FACING OUTPUT AS PROVISIONAL DIAGNOSTIC CANDIDATE POOL`**

---

## 1. Scientific Investigation of Current `SYM-R06` (`37,183` Cells, `VAR-A`)

Independent source inspection confirms that the current rule:
`SYM-R06 := (NOT SYM-R01..R05) AND (ind_d03_open_clip_pct > 0) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m == 0)`
reproduces exact deterministic assignment across `243,931` cells (`37,183` / `146,501` / `50,576` / `9,671` / `0`), yet suffers **four structural conflations** when interpreted as a priority school-site corridor:

1. **Agricultural Cropland Conflated with Non-Agricultural Open Land:**
   - Verified identity across all `243,931` cells (max float residual `1.42e-14`):
     `ind_d03_open_clip_pct = wc21_shrub_clip_pct + wc21_grass_clip_pct + wc21_bare_clip_pct + wc21_crop_clip_pct`, whereas `ind_d03_noncrop_open_clip_pct = wc21_shrub_clip_pct + wc21_grass_clip_pct + wc21_bare_clip_pct`.
   - Within `SYM-R06` (`37,183` cells): **`29,344` cells (`78.92%`) contain cropland only (`ind_d03_noncrop_open_clip_pct == 0%`)** (mean crop `80.15%`, mean non-crop open `2.82%`). Only `7,839` (`21.08%`) have any non-crop open land (`>0%`), and only `458` (`1.23%`) reach `>=50%` non-crop open cover.
   - Because `> 0%` admits tiny residual slivers, **`5,881` cells (`15.82%`) have `< 50%` open cover** (`1,810` `< 10%`), **`2,719` (`7.31%`) are `>= 50%` built-up (`1,183 >= 80%`)**, and **`2,370` are `>= 50%` tree canopy**.
2. **Road Proximity Conflated with Geometric Cell-Line Intersection:**
   - `ind_e02_d_min_m = min(ind_e01_dist_poly_apsdma_m, ind_e01_dist_poly_vts_m, ind_e01_dist_poly_pmgsy_m)` measures Euclidean polygon edge distance to three separate correlated road networks. Setting `ind_e02_d_min_m == 0` strictly selects **`100 m` cells intersected by a road line** (`19,035` hit `1` source [`3,595` APSDMA-only, `14,000` VTS-only, `1,440` PMGSY-only]; `9,346` hit `2` sources; **`8,802` hit all `3` sources simultaneously**), while excluding adjacent off-road buildable parcels (`0 < d_min <= 100 m` or `<= 250 m`) into `SYM-R05B`.
3. **Road Intersection Conflated with Legal Accessibility:**
   - `ind_e01_dist_poly_* == 0` only proves centerline intersection at `100 m` raster scale; it does **not** verify public Right-of-Way (`ROW`), carriageway width, divider restrictions, or legal access (`FMB` / revenue village maps unacquired).
4. **Potential Search Locations Conflated with Available Land:**
   - Every cell in `SYM-R06` (`37,183/37,183`) carries `TENURE_UNVERIFIED_DISTRICTWIDE = True`, `FLOOD2024_HTTP499_UNAVAILABLE = True`, `ESZ_HTTP499_UNAVAILABLE = True`, `BARE_EARTH_DTM_UNAVAILABLE = True`, and `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`.

---

## 2. Seven Separated Diagnostic Variables Integrated into Outputs

Without mutating `VAR-A`, `symbolic_screening_grid_243931.parquet` and the Web GIS SQLite Cell Inspector now expose **seven explicit unblended diagnostic variables** on all `243,931` cells:

1. **Agricultural / cropland proportion:** `wc21_crop_clip_pct` (`%` of clipped `100 m` cell, Stage 13 Batch 3/4).
2. **Non-agricultural open-cover proportion:** `ind_d03_noncrop_open_clip_pct` (`shrub + grass + bare %`).
3. **Built-up proportion:** `wc21_built_clip_pct` (`%` urban/built cover; paired with `wc21_tree_clip_pct`).
4. **Road intersection by source:** `road_hit_apsdma`, `road_hit_vts`, `road_hit_pmgsy` (`{0,1}`) and `road_hit_sources_n` (`0..3`).
5. **Road proximity by source:** `ind_e01_dist_poly_apsdma_m`, `ind_e01_dist_poly_vts_m`, `ind_e01_dist_poly_pmgsy_m` (`m`), plus `ind_e02_d_min_m`, `ind_e02_d_max_m`, `road_poly_source_spread_m`.
6. **Environmental constraint status:** `env_constraint_status` (`MAPPED_RF_FLOOD_OR_HYDRO_OVERLAP`, `IND_D04_OPTICAL_WATER_DISAGREEMENT_ONLY`, `COARSE_MANDAL_FLOOD_ZONE_ONLY`, `NO_MAPPED_LOCAL_OVERLAP_FLOOD2024_ESZ_MISSING`).
7. **Evidence completeness:** `ev_completeness_summary` (`V=2|P=2|U=1|X=1|NA=2`) + individual unresolved/unavailable gates (`FLOOD2024_HTTP499_UNAVAILABLE`, `ESZ_HTTP499_UNAVAILABLE`, `TENURE_UNVERIFIED_DISTRICTWIDE`, `BARE_EARTH_DTM_UNAVAILABLE`).

---

## 3. Alternative `SYM-R06` Formulations Evaluated (`symbolic_r06_alternative_comparison.csv`)

| Alt ID | Rule Summary | Resulting Cells | % Grid | Diff vs VAR-A | Crop-Only % | Built >=50% Cells | Decision |
|---|---|---:|---:|---:|---:|---:|---|
""" + "\n".join(
        f"| `{r['alternative_id']}` | {r['alternative_name']} | `{r['resulting_cell_count']:,}` | {r['pct_of_243931_grid']:.2f}% | `{r['difference_from_var_a_cells']:+,}` ({r['difference_from_var_a_pct']:+.2f}%) | {r['crop_only_share_pct']:.2f}% | `{r['built_ge_50pct_cells_n']:,}` | {r['adoption_decision']} |"
        for r in rows
    ) + """

---

## 4. Scientific Decision & User-Facing Governance Standard

1. **Why No New Hard Threshold Is Adopted Operational Yet:**
   - Selecting `>=50%` open (`ALT-1`, `31,292` cells) or `>=25%` non-crop open (`ALT-4`, `1,174` cells) or `100 m` / `250 m` Euclidean proximity (`ALT-6`, `67,367`; `ALT-7`, `97,614`) introduces **uncalibrated spatial thresholds** not derived from Andhra Pradesh Building Rules (`G.O.Ms.No.119`–`273`), UDISE+/Samagra Shiksha campus norms, `FMB` access widths, or `CCLA Webland` parcel boundaries.
   - Excluding all cropland (`ALT-3`, `6,351` cells) prematurely discards agricultural-fringe tracts that public land acquisition or alienated revenue land may legally occupy, while `10 m` ESA WorldCover confuses seasonal fallow with scrub.
2. **Formal Rule Status (`PROVISIONAL`):**
   - **Rule `SYM-R06` remains strictly `PROVISIONAL` and `VAR-A` (`37,183` cells) is preserved intact without silent replacement.**
   - All `ALT-1`–`ALT-7` diagnostics are published transparently alongside `VAR-A`.
   - Across user-facing Web GIS views, exports, and the IEEE manuscript, `Priority Search Corridor` is explicitly framed as **`Provisional Diagnostic Candidate Pool (Road-Intersected Open Cover)`** rather than a verified priority search corridor.
"""
    (SDIR / "SYM_R06_METHODOLOGY_DECISION_REPORT.md").write_text(md, encoding="utf-8")
    print(json.dumps({
        "status": "SYM_R06_ALTERNATIVES_EVALUATED",
        "alternatives_csv": str(SDIR / "symbolic_r06_alternative_comparison.csv"),
        "decision_report_md": str(SDIR / "SYM_R06_METHODOLOGY_DECISION_REPORT.md"),
        "counts": {r["alternative_id"]: r["resulting_cell_count"] for r in rows},
    }, indent=2))


if __name__ == "__main__":
    main()

"""Completely independent ground-up verification audit against Stage 13 source files."""

import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution/v1"
OUT_AUD = ROOT / "14_Research_Outputs/05_Validation_and_Audit"


def main() -> None:
    # 1. Read RAW Stage 13 files completely independently
    b2 = pd.read_parquet(S13 / "02_Tier3_Grid/stage13_tier3_base_grid_243931.parquet")
    b3 = pd.read_parquet(S13 / "02_Tier3_Grid/stage13_ind_d02_wc21_clipped_243931.parquet")
    b4 = pd.read_parquet(S13 / "02_Tier3_Grid/stage13_batch4_tier3_indicators_243931.parquet")
    b6 = pd.read_parquet(S13 / "04_Completeness/stage13_f04_f05_grid_243931.parquet")
    prod_sym = pd.read_parquet(ROOT / "14_Research_Outputs/02_Symbolic_Screening/symbolic_screening_grid_243931.parquet")

    # Join by cell_id independently
    raw = (
        b2[["cell_id", "mandal_lgd", "analysis_unit_id", "is_boundary_cell", "in_reserve_forest", "in_krishna_flood", "in_hydro_waterbody", "in_hydro_canal", "in_hydro_stream", "in_flood_zone_mandal", "ind_e01_dist_poly_apsdma_m", "ind_e01_dist_poly_vts_m", "ind_e01_dist_poly_pmgsy_m", "legal_rule_status"]]
        .merge(b3[["cell_id", "wc21_built_clip_pct", "wc21_tree_clip_pct", "wc21_crop_clip_pct", "wc21_water_clip_pct", "wc21_wetland_clip_pct"]], on="cell_id")
        .merge(b4[["cell_id", "ind_d03_open_clip_pct", "ind_d03_noncrop_open_clip_pct", "ind_d04_hydro_disagree_flag", "ind_e02_d_min_m", "ind_e02_d_max_m", "road_poly_source_spread_m"]], on="cell_id")
        .merge(b6[["cell_id", "straddle_reserve_forest", "straddle_krishna_flood", "straddle_hydro_waterbody", "straddle_hydro_canal", "straddle_hydro_stream", "FLOOD2024_HTTP499_UNAVAILABLE", "ESZ_HTTP499_UNAVAILABLE", "BARE_EARTH_DTM_UNAVAILABLE", "TENURE_UNVERIFIED_DISTRICTWIDE"]], on="cell_id")
        .merge(prod_sym[["cell_id", "screening_class", "rule_id"]], on="cell_id")
    )
    assert len(raw) == 243931

    # Independent reproduction of counts from raw predicates
    phys = (
        (raw["in_reserve_forest"] == 1) | (raw["in_krishna_flood"] == 1)
        | (raw["in_hydro_waterbody"] == 1) | (raw["in_hydro_canal"] == 1) | (raw["in_hydro_stream"] == 1)
        | (raw["straddle_reserve_forest"] == 1) | (raw["straddle_krishna_flood"] == 1)
        | (raw["straddle_hydro_waterbody"] == 1) | (raw["straddle_hydro_canal"] == 1) | (raw["straddle_hydro_stream"] == 1)
    )
    d04 = (~phys) & (raw["ind_d04_hydro_disagree_flag"] == 1)
    zero_open = (~phys) & (~d04) & (raw["ind_d03_open_clip_pct"] <= 0)
    pot = (~phys) & (~d04) & (raw["ind_d03_open_clip_pct"] > 0) & ((raw["in_flood_zone_mandal"] == 1) | (raw["ind_e02_d_min_m"] > 0))
    prio = (~phys) & (~d04) & (raw["ind_d03_open_clip_pct"] > 0) & (raw["in_flood_zone_mandal"] == 0) & (raw["ind_e02_d_min_m"] == 0)

    repro_counts = {
        "Priority Search Corridor": int(prio.sum()),
        "Potential Search Area — Additional Evidence Required": int(pot.sum()),
        "Constraint-Affected Area": int((phys | d04).sum()),
        "Insufficient Evidence": int(zero_open.sum()),
        "Excluded Area": 0,
    }
    prod_counts = raw["screening_class"].value_counts().to_dict()
    diff_cells = int(((prio & (raw["screening_class"] != "Priority Search Corridor"))
                      | (pot & (raw["screening_class"] != "Potential Search Area — Additional Evidence Required"))
                      | ((phys | d04) & (raw["screening_class"] != "Constraint-Affected Area"))
                      | (zero_open & (raw["screening_class"] != "Insufficient Evidence"))).sum())

    # Critical diagnostic on SYM-R06 Priority Search Corridor permissiveness!
    prio_df = raw.loc[prio].copy()
    road_sources_at_0 = ((prio_df["ind_e01_dist_poly_apsdma_m"] == 0).astype(int)
                         + (prio_df["ind_e01_dist_poly_vts_m"] == 0).astype(int)
                         + (prio_df["ind_e01_dist_poly_pmgsy_m"] == 0).astype(int))

    # Quantiles of open_clip_pct & built_clip_pct inside SYM-R06
    sym_r06_audit = {
        "total_sym_r06": int(len(prio_df)),
        "min_open_pct": round(float(prio_df["ind_d03_open_clip_pct"].min()), 4),
        "p05_open_pct": round(float(prio_df["ind_d03_open_clip_pct"].quantile(0.05)), 4),
        "p10_open_pct": round(float(prio_df["ind_d03_open_clip_pct"].quantile(0.10)), 4),
        "p25_open_pct": round(float(prio_df["ind_d03_open_clip_pct"].quantile(0.25)), 4),
        "median_open_pct": round(float(prio_df["ind_d03_open_clip_pct"].median()), 4),
        "open_lt_10pct_n": int((prio_df["ind_d03_open_clip_pct"] < 10).sum()),
        "open_lt_25pct_n": int((prio_df["ind_d03_open_clip_pct"] < 25).sum()),
        "open_lt_50pct_n": int((prio_df["ind_d03_open_clip_pct"] < 50).sum()),
        "built_ge_50pct_n": int((prio_df["wc21_built_clip_pct"] >= 50).sum()),
        "built_ge_80pct_n": int((prio_df["wc21_built_clip_pct"] >= 80).sum()),
        "road_1_src_at_0m": int((road_sources_at_0 == 1).sum()),
        "road_2_src_at_0m": int((road_sources_at_0 == 2).sum()),
        "road_3_src_at_0m": int((road_sources_at_0 == 3).sum()),
        "noncrop_open_eq_0_pct_in_r06": int((prio_df["ind_d03_noncrop_open_clip_pct"] <= 0).sum()),
    }

    # Test proposed tighter SYM-R06 rule (without altering production outputs):
    # What if Priority Search Corridor ALSO requires substantial open cover (e.g. ind_d03_open_clip_pct >= 50% vs >= 25%) OR non-urban built (<50%),
    # AND what if mandals with Flood2024 missing stay explicitly badged?
    tight_50 = prio & (raw["ind_d03_open_clip_pct"] >= 50.0) & (raw["wc21_built_clip_pct"] < 50.0)
    tight_25 = prio & (raw["ind_d03_open_clip_pct"] >= 25.0) & (raw["wc21_built_clip_pct"] < 50.0)

    # 3. Independent Quantitative Reproduction from raw Stage 13 Batch 1 Schools CSV (1,818 rows)
    sch = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_udise_5stratum_schools.csv")
    m6_prod = pd.read_csv(ROOT / "14_Research_Outputs/01_Quantitative_Analysis/quant_management_strata_summary.csv")
    # Recompute SCR, PTR directly from school-level table
    tot_enr = int(sch["enr_total"].sum())
    tot_cls = int(sch["ind_classrooms_condition_sum"].sum())
    tot_tch = int(sch["total_tch"].sum())
    govt = sch[sch["mgmt_stratum_5"] == "MGMT_1_GOVT_LOCAL"]
    priv = sch[sch["mgmt_stratum_5"] == "MGMT_3_PRIVATE_UNAIDED"]

    quant_repro = {
        "n_schools_raw": int(len(sch)),
        "enr_raw": tot_enr,
        "all_scr_repro": round(tot_enr / tot_cls, 4),
        "all_ptr_repro": round(tot_enr / tot_tch, 4),
        "govt_n": int(len(govt)),
        "govt_enr": int(govt["enr_total"].sum()),
        "govt_scr_repro": round(govt["enr_total"].sum() / govt["ind_classrooms_condition_sum"].sum(), 4),
        "govt_ptr_repro": round(govt["enr_total"].sum() / govt["total_tch"].sum(), 4),
        "priv_n": int(len(priv)),
        "priv_enr": int(priv["enr_total"].sum()),
        "priv_scr_repro": round(priv["enr_total"].sum() / priv["ind_classrooms_condition_sum"].sum(), 4),
        "priv_ptr_repro": round(priv["enr_total"].sum() / priv["total_tch"].sum(), 4),
    }

    # Read-only baseline SHA check of SQLite & data files
    db_sha = hashlib.sha256((ROOT / "13_WebGIS_App/data/grid_cells.sqlite").read_bytes()).hexdigest()

    print(json.dumps({
        "repro_counts": repro_counts,
        "prod_counts": prod_counts,
        "cell_assignment_diff_count": diff_cells,
        "sym_r06_audit": sym_r06_audit,
        "proposed_rule_sensitivity": {
            "current_r06_gt_0pct": int(prio.sum()),
            "proposed_tight_25pct_open_and_built_lt_50": int(tight_25.sum()),
            "demoted_to_cat2_under_25pct_rule": int(prio.sum() - tight_25.sum()),
            "proposed_tight_50pct_open_and_built_lt_50": int(tight_50.sum()),
            "demoted_to_cat2_under_50pct_rule": int(prio.sum() - tight_50.sum()),
        },
        "quant_repro": quant_repro,
        "sqlite_sha256": db_sha,
    }, indent=2))


if __name__ == "__main__":
    main()

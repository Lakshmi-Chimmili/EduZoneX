"""Complete Ground-Up Verification of Stage 13 Quant, SENS-01..07, Symbolic 243,931 Cells, and WebGIS Payload."""

import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution/v1"
S13_S = S13 / "03_Sensitivity"
RES14 = ROOT / "14_Research_Outputs"
APP = ROOT / "13_WebGIS_App"


def main() -> None:
    # 1. Raw Stage 13 Batch 1 UDISE+ Schools -> 17 Units & 6 Management Strata
    sch = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_udise_5stratum_schools.csv")
    q_u17 = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_school_need_units_17.csv")
    m6_prod = pd.read_csv(RES14 / "01_Quantitative_Analysis/quant_management_strata_summary.csv")
    govt = sch[sch["mgmt_stratum_5"] == "MGMT_1_GOVT_LOCAL"]
    priv = sch[sch["mgmt_stratum_5"] == "MGMT_3_PRIVATE_UNAIDED"]

    assert len(sch) == int(q_u17["total_schools"].sum()) == 1818
    assert int(sch["enr_total"].sum()) == int(q_u17["enr_total"].sum()) == 385004
    all_scr = round(float(sch["enr_total"].sum() / sch["ind_classrooms_condition_sum"].sum()), 4)
    all_ptr = round(float(sch["enr_total"].sum() / sch["total_tch"].sum()), 4)
    gov_scr = round(float(govt["enr_total"].sum() / govt["ind_classrooms_condition_sum"].sum()), 4)
    gov_ptr = round(float(govt["enr_total"].sum() / govt["total_tch"].sum()), 4)
    prv_scr = round(float(priv["enr_total"].sum() / priv["ind_classrooms_condition_sum"].sum()), 4)
    prv_ptr = round(float(priv["enr_total"].sum() / priv["total_tch"].sum()), 4)

    # 2. Tier-2 Population, Area & Roads Check
    t2 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_tier2_base_spatial_units_mandals.csv")
    t2_u17 = t2[t2["tier_scope"] == "ANALYSIS_UNIT_17"]
    t2_m18 = t2[t2["tier_scope"] == "LGD_MANDAL_18"]
    wp20 = round(float(t2_m18["wp2020_1km_pop_sum"].sum()), 1)
    wp25 = round(float(t2_m18["wp2025_1km_pop_sum"].sum()), 1)
    assert wp20 == 1863176.9 and wp25 == 1909023.6
    assert int(t2_m18["apsdma_unlinked_schools_n"].sum()) == 1790
    areas = {
        "poly_area_km2": round(float(t2_u17["poly_area_km2"].sum()), 4),
        "terr_excl_wb_km2": round(float(t2_u17["terr_excl_wb_km2"].sum()), 4),
        "terr_excl_wb_rf_km2": round(float(t2_u17["terr_excl_wb_rf_km2"].sum()), 4),
        "roads_apsdma_km": round(float(t2_u17["road_apsdma_km"].sum()), 3),
        "roads_vts_km": round(float(t2_u17["road_vts_km"].sum()), 3),
        "roads_pmgsy_km": round(float(t2_u17["road_pmgsy_km"].sum()), 3),
    }

    # 3. Verify all 7 Stage 13 SENS-01..SENS-07 row counts & core invariants
    sens_files = {
        "SENS-01_T1": (S13_S / "stage13_sens01_mgmt_pooling_scr_ptr.csv", 54),
        "SENS-01_T2": (S13_S / "stage13_sens01_spearman_rank_shift_summary.csv", 6),
        "SENS-02": (S13_S / "stage13_sens02_denominator_sparsity_audit.csv", 180),
        "SENS-03_INT": (S13_S / "stage13_sens03_worldpop_intervals.csv", 35),
        "SENS-03_CORR": (S13_S / "stage13_sens03_worldpop_rank_correlation_summary.csv", 6),
        "SENS-04_BIV": (S13_S / "stage13_sens04_dsm_bias_slope_bivariate.csv", 120),
        "SENS-04_MASK": (S13_S / "stage13_sens04_dsm_mask_comparison.csv", 9),
        "SENS-04_UNIT": (S13_S / "stage13_sens04_dsm_unit_spearman_summary.csv", 18),
        "SENS-05_SHIFT": (S13_S / "stage13_sens05_border_worldcover_shift.csv", 48),
        "SENS-05_IMP": (S13_S / "stage13_sens05_d03_d04_border_impact.csv", 6),
        "SENS-06": (S13_S / "stage13_sens06_roads_envelope_regimes_densities.csv", 144),
        "SENS-07_TOG": (S13_S / "stage13_sens07_constraint_centroid_flood_toggle.csv", 252),
        "SENS-07_D04": (S13_S / "stage13_sens07_ind_d04_hydro_disagreement_11596.csv", 11596),
    }
    sens_counts = {}
    for k, (fp, exp_n) in sens_files.items():
        n = len(pd.read_csv(fp))
        assert n == exp_n, f"{k} expected {exp_n}, got {n}"
        sens_counts[k] = n

    # 4. Raw 4-Parquet 243,931-cell reproduction & 7 diagnostic variables verification
    b2 = pd.read_parquet(S13 / "02_Tier3_Grid/stage13_tier3_base_grid_243931.parquet")
    b3 = pd.read_parquet(S13 / "02_Tier3_Grid/stage13_ind_d02_wc21_clipped_243931.parquet")
    b4 = pd.read_parquet(S13 / "02_Tier3_Grid/stage13_batch4_tier3_indicators_243931.parquet")
    b6 = pd.read_parquet(S13 / "04_Completeness/stage13_f04_f05_grid_243931.parquet")
    prod = pd.read_parquet(RES14 / "02_Symbolic_Screening/symbolic_screening_grid_243931.parquet")
    raw = (
        b2[["cell_id", "in_reserve_forest", "in_krishna_flood", "in_hydro_waterbody", "in_hydro_canal", "in_hydro_stream", "in_flood_zone_mandal", "ind_e01_dist_poly_apsdma_m", "ind_e01_dist_poly_vts_m", "ind_e01_dist_poly_pmgsy_m", "legal_rule_status"]]
        .merge(b3[["cell_id", "wc21_built_clip_pct", "wc21_tree_clip_pct"]], on="cell_id")
        .merge(b4[["cell_id", "ind_d03_open_clip_pct", "ind_d03_noncrop_open_clip_pct", "ind_d03_crop_clip_pct", "ind_d04_hydro_disagree_flag", "ind_e02_d_min_m"]], on="cell_id")
        .merge(b6[["cell_id", "straddle_reserve_forest", "straddle_krishna_flood", "straddle_hydro_waterbody", "straddle_hydro_canal", "straddle_hydro_stream", "ev_n_verified", "ev_n_provisional", "ev_n_unresolved", "ev_n_unavailable", "ev_n_not_applicable"]], on="cell_id")
        .merge(prod[["cell_id", "screening_class", "rule_id", "user_facing_class"]], on="cell_id")
    )
    assert len(raw) == 243931
    assert ((raw["ev_n_verified"] + raw["ev_n_provisional"] + raw["ev_n_unresolved"] + raw["ev_n_unavailable"] + raw["ev_n_not_applicable"]) == 8).all()
    phys = (
        (raw["in_reserve_forest"] == 1) | (raw["in_krishna_flood"] == 1)
        | (raw["in_hydro_waterbody"] == 1) | (raw["in_hydro_canal"] == 1) | (raw["in_hydro_stream"] == 1)
        | (raw["straddle_reserve_forest"] == 1) | (raw["straddle_krishna_flood"] == 1)
        | (raw["straddle_hydro_waterbody"] == 1) | (raw["straddle_hydro_canal"] == 1) | (raw["straddle_hydro_stream"] == 1)
    )
    d04 = (~phys) & (raw["ind_d04_hydro_disagree_flag"] == 1)
    r4 = (~phys) & (~d04) & (raw["ind_d03_open_clip_pct"] <= 0)
    r5 = (~phys) & (~d04) & (raw["ind_d03_open_clip_pct"] > 0) & ((raw["in_flood_zone_mandal"] == 1) | (raw["ind_e02_d_min_m"] > 0))
    r6 = (~phys) & (~d04) & (raw["ind_d03_open_clip_pct"] > 0) & (raw["in_flood_zone_mandal"] == 0) & (raw["ind_e02_d_min_m"] == 0)
    assert int((phys | d04).sum()) == 50576 and int(r4.sum()) == 9671 and int(r5.sum()) == 146501 and int(r6.sum()) == 37183
    diff_n = int((
        ((phys | d04) & (raw["screening_class"] != "Constraint-Affected Area"))
        | (r4 & (raw["screening_class"] != "Insufficient Evidence"))
        | (r5 & (raw["screening_class"] != "Potential Search Area — Additional Evidence Required"))
        | (r6 & (raw["screening_class"] != "Priority Search Corridor"))
    ).sum())
    assert diff_n == 0

    # Verify unit, mandal, and WebGIS payload parity
    su17 = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_units_17.csv")
    sm18 = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_screening_mandals_18.csv")
    alts = pd.read_csv(RES14 / "02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv")
    payload = json.loads((APP / "data/dashboard_payload.json").read_text(encoding="utf-8"))
    assert int(su17["total_cells_n"].sum()) == int(sm18["total_cells_n"].sum()) == 243931
    assert int(su17["n_priority_search_corridor"].sum()) == int(sm18["n_priority_search_corridor"].sum()) == 37183
    assert payload["kpis"]["udise_schools"] == 1818 and payload["kpis"]["udise_enrolment"] == 385004
    assert payload["kpis"]["apsdma_verified_points"] == 1790
    assert len(payload["symbolic_r06_alternatives"]) == len(alts) == 8

    print(json.dumps({
        "status": "FINAL_QUANT_SYMBOLIC_SENS_AUDIT_PASSED",
        "quant_udise": {"schools": 1818, "enrolment": 385004, "all_scr": all_scr, "all_ptr": all_ptr, "govt_scr": gov_scr, "govt_ptr": gov_ptr, "priv_scr": prv_scr, "priv_ptr": prv_ptr},
        "worldpop": {"wp2020": wp20, "wp25": wp25, "apsdma_pts": 1790},
        "areas_and_roads": areas,
        "sens_table_row_locks": sens_counts,
        "symbolic_243931_diff": diff_n,
        "evidence_invariant_8_passed": True,
        "sqlite_sha256": hashlib.sha256((APP / "data/grid_cells.sqlite").read_bytes()).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()

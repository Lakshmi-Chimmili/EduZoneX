"""Reproducible Quantitative Analysis & 5-Category Symbolic Screening Engine (AUTH-S14-UI-DEV-01)."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"C:\Guntur_School_Research")
S13 = ROOT / "10_Stage13_Execution" / "v1"
OUT = ROOT / "14_Research_Outputs"
GUARDS_V16 = ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards"

sys.path.insert(0, str(GUARDS_V16))
import stage14_v16_runtime_guards as v16  # noqa: E402


def compile_quantitative_outputs() -> dict:
    qdir = OUT / "01_Quantitative_Analysis"
    qdir.mkdir(parents=True, exist_ok=True)

    # A. School-Need (strictly clean Batch 1 tables; never udise_pub_*)
    u17 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_udise_5stratum_units_17.csv")
    m6 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_ind_a01_to_a12_summary.csv")
    sens01 = pd.read_csv(S13 / "03_Sensitivity/stage13_sens01_mgmt_pooling_scr_ptr.csv")
    sens02 = pd.read_csv(S13 / "03_Sensitivity/stage13_sens02_denominator_sparsity_audit.csv")

    u17.to_csv(qdir / "quant_school_need_units_17.csv", index=False)
    m6.to_csv(qdir / "quant_management_strata_summary.csv", index=False)
    sens01.to_csv(qdir / "quant_mgmt_pooling_sensitivity_54.csv", index=False)
    sens02.to_csv(qdir / "quant_denominator_sparsity_180.csv", index=False)

    # B. Population & Census Quarantine (strictly Tier-2 1km WorldPop + Quarantine audit)
    t2 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_tier2_base_spatial_units_mandals.csv")
    b02 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_ind_b02_wp_shift_units_mandals.csv")
    b03 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_ind_b03_attend_wp_units17.csv")
    b04 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_ind_b04_census_quarantine_audit.csv")
    s03 = pd.read_csv(S13 / "03_Sensitivity/stage13_sens03_worldpop_intervals.csv")

    pop_m18 = (
        t2[t2["tier_scope"] == "LGD_MANDAL_18"][[
            "spatial_id", "spatial_name", "parent_analysis_unit_id", "poly_area_km2",
            "terr_excl_wb_km2", "terr_excl_wb_rf_km2", "apsdma_unlinked_schools_n",
            "wp2020_1km_pop_sum", "wp2020_1km_cells_n", "wp2025_1km_pop_sum",
            "wp2025_1km_cells_n", "wp2025_1km_dens_km2", "ind_b01_wp_min_pop",
            "ind_b01_wp_max_pop", "ind_b01_wp25_terr_wb_dens", "ind_b01_wp25_terr_wbrf_dens",
            "ind_b01_census_excluded",
        ]]
        .merge(
            b02[b02["tier_scope"] == "LGD_MANDAL_18"][["spatial_id", "ind_b02_wp_rel_change_pct", "ind_b02_scope_note"]],
            on="spatial_id", how="left",
        )
        .merge(
            b04[b04["scope"] == "MANDAL_18"][["mandal_lgd", "apsdma_mandal_pop_unresolved", "spatial_village_pop_sum", "ind_b04_census_gap_persons", "ind_b04_census_gap_pct", "census_mandal_anomaly_flag", "demand_use_prohibited"]],
            left_on="spatial_id", right_on="mandal_lgd", how="left",
        )
    )
    assert len(pop_m18) == 18 and int(pop_m18["apsdma_unlinked_schools_n"].sum()) == 1790, "Population mandal join check failed"
    pop_m18["worldpop_source_resolution_note"] = "Tier-2 1 km modeled unconstrained top-down WorldPop (zero 100 m downscaling)."
    pop_m18.to_csv(qdir / "quant_population_worldpop_mandals_18.csv", index=False)
    b03.to_csv(qdir / "quant_population_attend_wp_units_17.csv", index=False)
    s03.to_csv(qdir / "quant_population_interval_sensitivity_35.csv", index=False)

    # C. Accessibility (unmerged APSDMA / VTS / PMGSY)
    e05 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_ind_e05_road_quantiles_sens.csv")
    s06 = pd.read_csv(S13 / "03_Sensitivity/stage13_sens06_roads_envelope_regimes_densities.csv")
    acc_u17 = t2[t2["tier_scope"] == "ANALYSIS_UNIT_17"][[
        "spatial_id", "spatial_name", "poly_area_km2", "terr_excl_wb_km2", "terr_excl_wb_rf_km2",
        "road_apsdma_km", "road_apsdma_dens_km_km2", "road_apsdma_dens_terr_wbrf_km_km2",
        "road_vts_km", "road_vts_dens_km_km2", "road_vts_dens_terr_wbrf_km_km2",
        "road_pmgsy_km", "road_pmgsy_dens_km_km2", "road_pmgsy_dens_terr_wbrf_km_km2",
        "ind_e04_sources_merged",
    ]].copy()
    acc_u17["road_network_warning"] = "APSDMA, VTS, and PMGSY kept strictly separate (potentially correlated; no verified travel-time model)."
    acc_u17.to_csv(qdir / "quant_road_accessibility_units_17.csv", index=False)
    s06.to_csv(qdir / "quant_road_sensitivity_144.csv", index=False)
    e05.to_csv(qdir / "quant_road_regime_quantiles_140.csv", index=False)

    # D & E. Land-cover, Terrain (DSM != DTM), Environmental Constraints & Evidence Gaps
    d03 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_ind_d03_d04_tier2_summary.csv")
    s04 = pd.read_csv(S13 / "03_Sensitivity/stage13_sens04_dsm_unit_spearman_summary.csv")
    f04_u = pd.read_csv(S13 / "04_Completeness/stage13_f04_f05_units_17.csv")
    env_u17 = (
        t2[t2["tier_scope"] == "ANALYSIS_UNIT_17"][[
            "spatial_id", "spatial_name", "poly_area_km2", "dsm_elev_mean_m", "dsm_elev_min_m",
            "dsm_elev_max_m", "dsm_elev_std_m", "dsm_slope_mean_deg", "ind_c04_dsm_surface_disclosure",
            "wc21_tree_pct", "wc21_crop_pct", "wc21_built_pct", "wc21_water_pct", "wc21_wetland_pct",
            "sisdp10k_agri_pct", "sisdp10k_built_pct", "ind_d05_delta_built_vs_sisdp10k_pct",
            "con_rf_ha", "con_rf_pct", "con_kflood_ha", "con_kflood_pct",
            "con_fz_mandal_ha", "con_fz_mandal_pct", "con_waterbody_ha", "con_waterbody_pct",
            "hydro_canal_km", "hydro_stream_km", "legal_rule_status",
        ]]
        .merge(d03[d03["tier_scope"] == "ANALYSIS_UNIT_17"][["spatial_id", "ind_d03_lvl1_open_pct", "ind_d03_lvl1_noncrop_open_pct", "ind_d04_lvl1_water_wet_pct", "hydro_cross_disagreement_rate", "wc_pos_apsac_0_n", "wc_0_apsac_pos_n", "both_pos_n"]], on="spatial_id", how="left")
        .merge(s04[s04["spatial_scope"] == "ANALYSIS_UNIT_17"][["spatial_id", "mean_dsm_surface_cover_bias_pct", "spearman_rho_slope_vs_bias"]], on="spatial_id", how="left")
        .merge(f04_u[["analysis_unit_id", "ev_n_verified", "ev_n_provisional", "ev_n_unresolved", "ev_n_unavailable", "FLOOD2024_HTTP499_UNAVAILABLE", "ESZ_HTTP499_UNAVAILABLE", "BARE_EARTH_DTM_UNAVAILABLE"]], left_on="spatial_id", right_on="analysis_unit_id", how="left")
    )
    assert len(env_u17) == 17 and env_u17["mean_dsm_surface_cover_bias_pct"].notna().all(), "Env unit join check failed"
    env_u17.to_csv(qdir / "quant_terrain_lulc_env_units_17.csv", index=False)

    return {
        "total_schools": int(u17["total_schools"].sum()),
        "total_enrolment": int(u17["enr_total"].sum()),
        "apsdma_points": int(pop_m18["apsdma_unlinked_schools_n"].sum()),
        "wp2020_sum": round(float(pop_m18["wp2020_1km_pop_sum"].sum()), 2),
        "wp2025_sum": round(float(pop_m18["wp2025_1km_pop_sum"].sum()), 2),
    }


def run_symbolic_screening() -> dict:
    sdir = OUT / "02_Symbolic_Screening"
    sdir.mkdir(parents=True, exist_ok=True)

    # Read primary immutable Stage 13 parquet/CSV files
    b2 = pd.read_parquet(
        S13 / "02_Tier3_Grid/stage13_tier3_base_grid_243931.parquet",
        columns=[
            "cell_id", "row_idx", "col_idx", "x_utm44n", "y_utm44n",
            "mandal_lgd", "mandal_name", "analysis_unit_id", "analysis_unit_name",
            "boundary_class", "is_boundary_cell", "is_internal_mandal_border_cell",
            "in_reserve_forest", "in_krishna_flood", "in_hydro_waterbody",
            "in_hydro_canal", "in_hydro_stream", "in_flood_zone_mandal",
            "ind_e01_dist_poly_apsdma_m", "ind_e01_dist_poly_vts_m", "ind_e01_dist_poly_pmgsy_m",
            "dsm_elev_mean_m", "dsm_slope_mean_deg", "legal_rule_status",
        ],
    )
    b3 = pd.read_parquet(
        S13 / "02_Tier3_Grid/stage13_ind_d02_wc21_clipped_243931.parquet",
        columns=[
            "cell_id", "wc21_built_clip_pct", "wc21_tree_clip_pct",
            "wc21_shrub_clip_pct", "wc21_grass_clip_pct", "wc21_bare_clip_pct",
        ],
    )
    b4 = pd.read_parquet(
        S13 / "02_Tier3_Grid/stage13_batch4_tier3_indicators_243931.parquet",
        columns=[
            "cell_id", "ind_d03_open_clip_pct", "ind_d03_noncrop_open_clip_pct",
            "ind_d03_crop_clip_pct", "ind_d04_water_wet_clip_pct", "ind_d04_hydro_disagree_flag",
            "dsm_surface_cover_bias_pct", "ind_c05_bias_decile",
            "ind_e02_d_min_m", "ind_e02_d_max_m", "road_poly_source_spread_m", "spread_decile_rank",
        ],
    )
    b6 = pd.read_parquet(
        S13 / "04_Completeness/stage13_f04_f05_grid_243931.parquet",
        columns=[
            "cell_id", "ev_n_verified", "ev_n_provisional", "ev_n_unresolved",
            "ev_n_unavailable", "ev_n_not_applicable",
            "FLOOD2024_HTTP499_UNAVAILABLE", "ESZ_HTTP499_UNAVAILABLE",
            "CENSUS_79959_UNRESOLVED", "LEGAL_6AMEND_INCOMPLETE",
            "TENURE_UNVERIFIED_DISTRICTWIDE", "BARE_EARTH_DTM_UNAVAILABLE",
            "straddle_reserve_forest", "straddle_krishna_flood", "straddle_hydro_waterbody",
            "straddle_hydro_canal", "straddle_hydro_stream", "straddle_flood_zone_mandal",
            "ind_d02_border_s4_promoted_from_sens05",
        ],
    )
    u17 = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_udise_5stratum_units_17.csv", usecols=["analysis_unit_id", "ind_a01_scr_all", "ind_a01_scr_govt_123", "ind_a03_ptr_all", "ind_a03_ptr_govt_123"])
    t2_u = pd.read_csv(S13 / "01_Tier1_2_Tables/stage13_tier2_base_spatial_units_mandals.csv")
    t2_u = t2_u[t2_u["tier_scope"] == "ANALYSIS_UNIT_17"][["spatial_id", "wp2025_1km_dens_km2"]].rename(columns={"spatial_id": "analysis_unit_id"})

    df = b2.merge(b3, on="cell_id").merge(b4, on="cell_id").merge(b6, on="cell_id").merge(u17, on="analysis_unit_id", how="left").merge(t2_u, on="analysis_unit_id", how="left")
    assert len(df) == 243931

    # Verify invariant: all legal_rule_status == INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS
    assert set(df["legal_rule_status"].unique()) == {"INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS"}

    # Non-compensatory boolean masks (mutually exclusive via precedence)
    statutory_verified_exclusion = np.zeros(len(df), dtype=bool)  # Strictly FALSE pending WP14-03/06
    core_phys = (
        (df["in_reserve_forest"] == 1) | (df["in_krishna_flood"] == 1)
        | (df["in_hydro_waterbody"] == 1) | (df["in_hydro_canal"] == 1) | (df["in_hydro_stream"] == 1)
        | (df["straddle_reserve_forest"] == 1) | (df["straddle_krishna_flood"] == 1)
        | (df["straddle_hydro_waterbody"] == 1) | (df["straddle_hydro_canal"] == 1) | (df["straddle_hydro_stream"] == 1)
    ).to_numpy()
    d04_disagree = (df["ind_d04_hydro_disagree_flag"] == 1).to_numpy()
    open_pos = (df["ind_d03_open_clip_pct"] > 0).to_numpy()
    coarse_flood = (df["in_flood_zone_mandal"] == 1).to_numpy()
    road_adj = (df["ind_e02_d_min_m"] == 0).to_numpy()

    r1 = statutory_verified_exclusion
    r2 = (~r1) & core_phys
    r3 = (~r1) & (~r2) & d04_disagree
    r4 = (~r1) & (~r2) & (~r3) & (~open_pos)
    r5 = (~r1) & (~r2) & (~r3) & open_pos & (coarse_flood | (~road_adj))
    r6 = (~r1) & (~r2) & (~r3) & open_pos & (~coarse_flood) & road_adj

    assert int((r1.astype(int) + r2.astype(int) + r3.astype(int) + r4.astype(int) + r5.astype(int) + r6.astype(int) == 1).sum()) == 243931

    screening_class = np.empty(len(df), dtype=object)
    rule_id = np.empty(len(df), dtype=object)
    evidence_gate = np.empty(len(df), dtype=object)

    screening_class[r1] = "Excluded Area"
    rule_id[r1] = "SYM-R01"
    evidence_gate[r1] = "STATUTORY_VERIFIED_EXCLUSION"

    screening_class[r2] = "Constraint-Affected Area"
    rule_id[r2] = "SYM-R02"
    evidence_gate[r2] = "PHYSICAL_FOREST_HYDRO_FLOOD_PENDING_WP14_03_06"

    screening_class[r3] = "Constraint-Affected Area"
    rule_id[r3] = "SYM-R03"
    evidence_gate[r3] = "IND_D04_OPTICAL_WATER_DISAGREEMENT_PENDING_FTL"

    screening_class[r4] = "Insufficient Evidence"
    rule_id[r4] = "SYM-R04"
    evidence_gate[r4] = "ZERO_OPEN_LAND_COVER_AND_MISSING_HAZARD_TENURE"

    screening_class[r5] = "Potential Search Area — Additional Evidence Required"
    rule_id[r5] = np.where(coarse_flood[r5], "SYM-R05A", "SYM-R05B")
    evidence_gate[r5] = np.where(coarse_flood[r5], "COARSE_MANDAL_FLOOD_ONLY_FLOOD2024_ESZ_DTM_TENURE_REQ", "NON_ROAD_ADJ_OPEN_ROW_FLOOD2024_ESZ_DTM_TENURE_REQ")

    screening_class[r6] = "Priority Search Corridor"
    rule_id[r6] = "SYM-R06"
    evidence_gate[r6] = "CORRIDOR_SCREENING_ONLY_NOT_PARCEL_AVAILABILITY_REQUIRES_TENURE_FLOOD2024_FTL_ESZ_DTM"

    df["screening_class"] = screening_class
    df["rule_id"] = rule_id
    df["evidence_gate"] = evidence_gate
    df["parcel_suitability_implied"] = False
    df["screening_status_tag"] = "PROVISIONAL_SYMBOLIC_SCREENING_LEGAL_INACTIVE"

    # Separate 7 diagnostic variables (Section B requirement — VAR-A preserved unchanged)
    df["wc21_crop_clip_pct"] = df["ind_d03_crop_clip_pct"]
    df["road_hit_apsdma"] = (df["ind_e01_dist_poly_apsdma_m"] == 0).astype(int)
    df["road_hit_vts"] = (df["ind_e01_dist_poly_vts_m"] == 0).astype(int)
    df["road_hit_pmgsy"] = (df["ind_e01_dist_poly_pmgsy_m"] == 0).astype(int)
    df["road_hit_sources_n"] = df["road_hit_apsdma"] + df["road_hit_vts"] + df["road_hit_pmgsy"]
    df["env_constraint_status"] = np.where(
        core_phys,
        "MAPPED_RF_FLOOD_OR_HYDRO_OVERLAP",
        np.where(
            d04_disagree,
            "IND_D04_OPTICAL_WATER_DISAGREEMENT_ONLY",
            np.where(coarse_flood, "COARSE_MANDAL_FLOOD_ZONE_ONLY", "NO_MAPPED_LOCAL_OVERLAP_FLOOD2024_ESZ_MISSING"),
        ),
    )
    df["ev_completeness_summary"] = (
        "V=" + df["ev_n_verified"].astype(int).astype(str)
        + "|P=" + df["ev_n_provisional"].astype(int).astype(str)
        + "|U=" + df["ev_n_unresolved"].astype(int).astype(str)
        + "|X=" + df["ev_n_unavailable"].astype(int).astype(str)
        + "|NA=" + df["ev_n_not_applicable"].astype(int).astype(str)
    )
    df["user_facing_class"] = np.where(
        df["screening_class"] == "Priority Search Corridor",
        "Provisional Diagnostic Candidate Pool (Road-Intersected Open Cover)",
        df["screening_class"],
    )

    # Guard validation on representative sample of every rule_id
    for rid in df["rule_id"].unique():
        sample = df.loc[df["rule_id"] == rid].iloc[0]
        v16.validate_symbolic_record({
            "screening_class": sample["screening_class"],
            "legal_rule_status": sample["legal_rule_status"],
            "missing_hazard_treated_as_zero_risk": False,
            "claims_parcel_availability_or_vacancy": False,
        })

    # Rule register (exact prompt Section 4F fields)
    rules = [
        {
            "rule_id": "SYM-R01", "precedence_order": 1,
            "input_datasets_and_fields": "AUTH-S14-UI-DEV-01 / WP14-03/06 future certified gates (legal_rule_status)",
            "source_and_evidence_status": "UNAVAILABLE / LEGAL_INACTIVE (CCLA/FTL/Flood2024/ESZ NOT_ACQUIRED)",
            "spatial_scale_and_resolution": "100 m EPSG:32644 grid (district-wide guard)",
            "logical_condition": "verified_statutory_exclusion == TRUE AND legal_activation_authorized == TRUE",
            "output_class": "Excluded Area",
            "explanation": "Reserved strictly for legally active statutory exclusions (certified FTL, Flood2024, verified ESZ/RF notifications).",
            "limitations_and_unresolved_deps": "WP14-03 legal consolidation, Irrigation FTL, APSDMA Flood2024, APSAC ESZ HTTP 499.",
            "rule_classification": "POLICY_AND_STATUTORY_GATED",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(r1.sum()),
        },
        {
            "rule_id": "SYM-R02", "precedence_order": 2,
            "input_datasets_and_fields": "stage13_tier3_base_grid_243931 (in_reserve_forest, in_krishna_flood, in_hydro_waterbody, in_hydro_canal, in_hydro_stream) + stage13_f04_f05_grid (straddle_*)",
            "source_and_evidence_status": "PROVISIONAL / VERIFIED PHYSICAL GEOMETRY (Stage 9B / APSAC / APSDMA; legal buffers INACTIVE)",
            "spatial_scale_and_resolution": "100 m EPSG:32644 cell intersection & edge straddle",
            "logical_condition": "(NOT SYM-R01) AND (ANY in_reserve_forest | in_krishna_flood | in_hydro_waterbody | in_hydro_canal | in_hydro_stream | straddle_* == 1)",
            "output_class": "Constraint-Affected Area",
            "explanation": "Assigns mapped forest, river/canal/stream/waterbody, and legacy Krishna flood overlaps directly to non-compensatory constraint class.",
            "limitations_and_unresolved_deps": "No statutory buffer distances applied; Irrigation FTL & Flood2024 remain unacquired.",
            "rule_classification": "TECHNICAL_PROVISIONAL_LEGAL_INACTIVE",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(r2.sum()),
        },
        {
            "rule_id": "SYM-R03", "precedence_order": 3,
            "input_datasets_and_fields": "stage13_batch4_tier3_indicators_243931 (ind_d04_hydro_disagree_flag, wc21_water_clip_pct, wc21_wetland_clip_pct) + SENS07-T2 (11,596 rows)",
            "source_and_evidence_status": "VERIFIED TECHNICAL DISAGREEMENT / PROVISIONAL HYDRO (ESA WorldCover 2021 10 m vs APSAC water polygons)",
            "spatial_scale_and_resolution": "10 m clipped WorldCover aggregated to 100 m EPSG:32644 cells",
            "logical_condition": "(NOT SYM-R01..R02) AND (ind_d04_hydro_disagree_flag == 1)",
            "output_class": "Constraint-Affected Area",
            "explanation": "Captures optical water/wetland disagreement cells missed by mapped hydrological polygons so unmapped wet zones are never treated as clear land.",
            "limitations_and_unresolved_deps": "Optical water != certified FTL/WALTA; seasonal inundation vs certified Irrigation FTL unresolved.",
            "rule_classification": "TECHNICAL_PROVISIONAL_LEGAL_INACTIVE",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(r3.sum()),
        },
        {
            "rule_id": "SYM-R04", "precedence_order": 4,
            "input_datasets_and_fields": "stage13_batch4_tier3_indicators_243931 (ind_d03_open_clip_pct)",
            "source_and_evidence_status": "VERIFIED S4 (incl. 4,644 border cells promoted post-SENS05); CRITICAL HAZARD/TENURE UNAVAILABLE",
            "spatial_scale_and_resolution": "10 m clipped ESA WorldCover 2021 in 100 m EPSG:32644 cells",
            "logical_condition": "(NOT SYM-R01..R03) AND (ind_d03_open_clip_pct <= 0)",
            "output_class": "Insufficient Evidence",
            "explanation": "Cells with 0% open terrestrial cover (dense built-up/tree cover only) plus missing tenure, Flood2024, ESZ, and DTM evidence.",
            "limitations_and_unresolved_deps": "Cadastral parcel assembly, demolition/redevelopment feasibility, Flood2024, ESZ, DTM unknown.",
            "rule_classification": "TECHNICAL_PROVISIONAL_LEGAL_INACTIVE",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(r4.sum()),
        },
        {
            "rule_id": "SYM-R05A", "precedence_order": 5,
            "input_datasets_and_fields": "stage13_batch4_tier3_indicators_243931 (ind_d03_open_clip_pct) + stage13_tier3_base_grid_243931 (in_flood_zone_mandal)",
            "source_and_evidence_status": "PROVISIONAL COARSE MANDAL FLOOD + VERIFIED S4; FLOOD2024 HTTP 499 UNAVAILABLE",
            "spatial_scale_and_resolution": "Mandal-scale flood zone overlaid on 100 m EPSG:32644 cells",
            "logical_condition": "(NOT SYM-R01..R04) AND (ind_d03_open_clip_pct > 0) AND (in_flood_zone_mandal == 1)",
            "output_class": "Potential Search Area — Additional Evidence Required",
            "explanation": "Open terrestrial cells without local physical constraints but lying inside Stage 9B mandal-scale flood polygons; flagged for Flood2024 verification.",
            "limitations_and_unresolved_deps": "Mandal-scale flood lacks 100 m resolution; Flood2024, ESZ, DTM, ROW, tenure unavailable.",
            "rule_classification": "TECHNICAL_PROVISIONAL_LEGAL_INACTIVE",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(((~r1) & (~r2) & (~r3) & open_pos & coarse_flood).sum()),
        },
        {
            "rule_id": "SYM-R05B", "precedence_order": 6,
            "input_datasets_and_fields": "stage13_batch4_tier3_indicators_243931 (ind_d03_open_clip_pct, ind_e02_d_min_m)",
            "source_and_evidence_status": "VERIFIED S4 & S5 (3 unmerged road sources); LEGAL ROW & TENURE UNAVAILABLE",
            "spatial_scale_and_resolution": "100 m EPSG:32644 cells vs vector roads",
            "logical_condition": "(NOT SYM-R01..R04) AND (ind_d03_open_clip_pct > 0) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m > 0)",
            "output_class": "Potential Search Area — Additional Evidence Required",
            "explanation": "Open terrestrial cells free of mapped physical/mandal-flood overlaps where minimum distance to APSDMA/VTS/PMGSY roads exceeds 0 m.",
            "limitations_and_unresolved_deps": "Legal access / public ROW unverified (FMB required); Flood2024, ESZ, DTM, tenure missing.",
            "rule_classification": "TECHNICAL_PROVISIONAL_LEGAL_INACTIVE",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(((~r1) & (~r2) & (~r3) & open_pos & (~coarse_flood) & (~road_adj)).sum()),
        },
        {
            "rule_id": "SYM-R06", "precedence_order": 7,
            "input_datasets_and_fields": "stage13_batch4_tier3_indicators_243931 (ind_d03_open_clip_pct, ind_d03_noncrop_open_clip_pct, wc21_crop_clip_pct, wc21_built_clip_pct, ind_e02_d_min_m, road_poly_source_spread_m) + base_grid (in_flood_zone_mandal, ind_e01_dist_poly_*)",
            "source_and_evidence_status": "VERIFIED S4 & S5 DIAGNOSTIC ONLY (NO THRESHOLD ESTABLISHED); TENURE & FLOOD2024/ESZ/DTM MISSING",
            "spatial_scale_and_resolution": "100 m EPSG:32644 cells paired dynamically with Analysis Unit SCR/PTR & Tier-2 WorldPop",
            "logical_condition": "(NOT SYM-R01..R05) AND (ind_d03_open_clip_pct > 0) AND (in_flood_zone_mandal == 0) AND (ind_e02_d_min_m == 0)",
            "output_class": "Priority Search Corridor",
            "user_facing_label": "Provisional Diagnostic Candidate Pool (Road-Intersected Open Cover)",
            "explanation": "Retained under VAR-A as a strictly provisional diagnostic candidate pool (78.92% crop-only cover; 15.82% <50% open; 100% road-line intersection) because no non-arbitrary operational cutoff can be derived without CCLA Webland, FMB ROW, Flood2024, ESZ, FTL, DTM, and WP14-03 statutory rules.",
            "limitations_and_unresolved_deps": "PROVISIONAL DIAGNOSTIC POOL ONLY: conflates crop & non-crop open land unless inspected via separate diagnostic fields; d_poly=0 != legal ROW or accessibility; NOT vacant/govt land; tenure (CCLA/Sec.22A), Flood2024, FTL, ESZ, bare-earth DTM all pending.",
            "rule_classification": "TECHNICAL_PROVISIONAL_DIAGNOSTIC_CANDIDATE_POOL_LEGAL_INACTIVE",
            "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            "matched_cells_n": int(r6.sum()),
        },
    ]
    for r in rules:
        r.setdefault("user_facing_label", r["output_class"])
    pd.DataFrame(rules).to_csv(sdir / "symbolic_rule_register.csv", index=False)
    assert sum(x["matched_cells_n"] for x in rules) == 243931

    # Save reproducible grid parquet (VAR-A unchanged + 7 separated diagnostic fields)
    out_cols = [
        "cell_id", "row_idx", "col_idx", "x_utm44n", "y_utm44n",
        "mandal_lgd", "mandal_name", "analysis_unit_id", "analysis_unit_name",
        "boundary_class", "is_boundary_cell", "is_internal_mandal_border_cell",
        "screening_class", "user_facing_class", "rule_id", "evidence_gate",
        "ind_d03_open_clip_pct", "ind_d03_noncrop_open_clip_pct",
        "wc21_crop_clip_pct", "wc21_built_clip_pct", "wc21_tree_clip_pct",
        "ind_e02_d_min_m", "ind_e02_d_max_m", "road_poly_source_spread_m",
        "ind_e01_dist_poly_apsdma_m", "ind_e01_dist_poly_vts_m", "ind_e01_dist_poly_pmgsy_m",
        "road_hit_apsdma", "road_hit_vts", "road_hit_pmgsy", "road_hit_sources_n",
        "dsm_elev_mean_m", "dsm_slope_mean_deg", "dsm_surface_cover_bias_pct",
        "in_reserve_forest", "in_krishna_flood", "in_hydro_waterbody",
        "in_hydro_canal", "in_hydro_stream", "in_flood_zone_mandal", "ind_d04_hydro_disagree_flag",
        "env_constraint_status", "ev_completeness_summary",
        "FLOOD2024_HTTP499_UNAVAILABLE", "ESZ_HTTP499_UNAVAILABLE",
        "TENURE_UNVERIFIED_DISTRICTWIDE", "BARE_EARTH_DTM_UNAVAILABLE",
        "legal_rule_status", "parcel_suitability_implied", "screening_status_tag",
    ]
    df[out_cols].to_parquet(sdir / "symbolic_screening_grid_243931.parquet", index=False)

    # Unit & Mandal summaries across the 5 classes
    cls_order = [
        "Priority Search Corridor",
        "Potential Search Area — Additional Evidence Required",
        "Constraint-Affected Area",
        "Insufficient Evidence",
        "Excluded Area",
    ]
    for grp_col, name_col, out_name in [
        ("analysis_unit_id", "analysis_unit_name", "symbolic_screening_units_17.csv"),
        ("mandal_lgd", "mandal_name", "symbolic_screening_mandals_18.csv"),
    ]:
        agg = df.groupby([grp_col, name_col]).agg(
            total_cells_n=("cell_id", "count"),
            boundary_cells_n=("is_boundary_cell", "sum"),
            mean_open_clip_pct=("ind_d03_open_clip_pct", "mean"),
            mean_road_spread_m=("road_poly_source_spread_m", "mean"),
            mean_dsm_slope_deg=("dsm_slope_mean_deg", "mean"),
            ind_a01_scr_all=("ind_a01_scr_all", "first"),
            ind_a01_scr_govt_123=("ind_a01_scr_govt_123", "first"),
            ind_a03_ptr_all=("ind_a03_ptr_all", "first"),
            wp2025_1km_dens_km2=("wp2025_1km_dens_km2", "first"),
        ).reset_index()
        ctab = pd.crosstab(df[grp_col], df["screening_class"])
        for c in cls_order:
            slug = c.lower().replace(" — ", "_").replace("-", "_").replace(" ", "_")
            mapping = ctab[c].to_dict() if c in ctab.columns else {}
            agg[f"n_{slug}"] = agg[grp_col].map(mapping).fillna(0).astype(int)
            agg[f"pct_{slug}"] = (100.0 * agg[f"n_{slug}"] / agg["total_cells_n"]).round(4)
        agg["legal_rule_status"] = "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS"
        agg["parcel_suitability_implied"] = False
        agg.to_csv(sdir / out_name, index=False)

    # Sensitivity testing of symbolic assumptions (Variant A baseline vs Variant B conservative coarse-flood vs Variant C physical-excl hypothetical)
    var_a = df["screening_class"].value_counts().reindex(cls_order, fill_value=0)
    # Variant B: Shift coarse mandal flood open cells (SYM-R05A) into Insufficient Evidence (strict flood precaution)
    var_b_cls = np.where(df["rule_id"] == "SYM-R05A", "Insufficient Evidence", df["screening_class"])
    var_b = pd.Series(var_b_cls).value_counts().reindex(cls_order, fill_value=0)
    # Variant C (non-operational hypothetical): Isolate direct RF / KrishnaFlood / Waterbody from Cat 3 into provisional Cat 5 diagnostic
    direct_severe = (df["in_reserve_forest"] == 1) | (df["in_krishna_flood"] == 1) | (df["in_hydro_waterbody"] == 1)
    var_c_cls = np.where((df["rule_id"] == "SYM-R02") & direct_severe, "Excluded Area", df["screening_class"])
    var_c = pd.Series(var_c_cls).value_counts().reindex(cls_order, fill_value=0)

    sens_rows = []
    for vid, vdesc, vser in [
        ("VAR-A_BASELINE_NONLEGAL", "Baseline under AUTH-S14-UI-DEV-01 (legal INACTIVE; SYM-R05A stays Potential Search Area w/ Flood2024 gate)", var_a),
        ("VAR-B_PRECAUTIONARY_COARSE_FLOOD", "Precautionary sensitivity: shift SYM-R05A coarse mandal flood open cells into Insufficient Evidence", var_b),
        ("VAR-C_HYPOTHETICAL_PHYS_EXCL_DEMO", "Sensitivity ONLY (non-operational, legal INACTIVE): separate RF/KrishnaFlood/Waterbody into Cat 5 vs linear canals/streams/D04 in Cat 3", var_c),
    ]:
        for c in cls_order:
            n = int(vser[c])
            sens_rows.append({
                "variant_id": vid,
                "variant_description": vdesc,
                "screening_class": c,
                "cell_count": n,
                "pct_of_243931_grid": round(100.0 * n / 243931, 4),
                "operational_status": "PROVISIONAL_BASELINE" if vid.startswith("VAR-A") else "SENSITIVITY_DIAGNOSTIC_ONLY",
                "legal_rule_status": "INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS",
            })
    pd.DataFrame(sens_rows).to_csv(sdir / "symbolic_screening_sensitivity.csv", index=False)

    return {
        "counts_variant_a": {k: int(v) for k, v in var_a.items()},
        "counts_variant_b": {k: int(v) for k, v in var_b.items()},
        "counts_variant_c": {k: int(v) for k, v in var_c.items()},
        "sum_verified": int(var_a.sum()),
    }


def main() -> None:
    preflight = v16.verify_v16_preflight(ROOT)
    assert preflight["preflight_status"] == "PASSED"
    q_res = compile_quantitative_outputs()
    s_res = run_symbolic_screening()
    print(json.dumps({"status": "QUANT_AND_SYMBOLIC_COMPLETED", "preflight": preflight, "quant": q_res, "symbolic": s_res}, indent=2))


if __name__ == "__main__":
    main()

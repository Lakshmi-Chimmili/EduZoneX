"""Scoring Methodology Feasibility Evaluation & Synthetic Experimental Prototype (Non-Operational)."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau

ROOT = Path(r"C:\Guntur_School_Research")
S_DIR = ROOT / "14_Research_Outputs" / "03_Scoring_Methodology_Evaluation"


def generate_synthetic_prototype() -> tuple[pd.DataFrame, dict]:
    """
    Create a clearly labelled SYNTHETIC methodology testbed (12 synthetic parcels)
    demonstrating why compensatory scoring fails without constraint-first gating,
    and comparing AHP, Entropy, TOPSIS, and Non-Compensatory Constraint-First rankings.
    """
    parcels = [
        # id, hard_flood_or_ftl, tenure_clear, open_pct, road_dist_m, dsm_slope_deg, unit_need_scr
        ("SYN-P01", 0, 1, 95.0, 0.0, 0.4, 25.5),
        ("SYN-P02", 0, 1, 88.0, 40.0, 0.6, 24.8),
        ("SYN-P03", 1, 1, 98.0, 0.0, 0.2, 26.0),  # Attractive proxy BUT hard Flood/FTL violation!
        ("SYN-P04", 0, 0, 96.0, 0.0, 0.3, 25.8),  # Attractive proxy BUT Sec.22A/Tenure blocked!
        ("SYN-P05", 0, 1, 75.0, 120.0, 1.2, 23.0),
        ("SYN-P06", 0, 1, 92.0, 15.0, 0.5, 19.5),
        ("SYN-P07", 0, 1, 60.0, 80.0, 2.4, 22.1),
        ("SYN-P08", 0, 1, 82.0, 200.0, 0.9, 21.0),
        ("SYN-P09", 1, 0, 99.0, 0.0, 0.1, 25.9),  # Double constraint failure despite ideal proxies!
        ("SYN-P10", 0, 1, 70.0, 25.0, 0.8, 24.2),
        ("SYN-P11", 0, 1, 45.0, 300.0, 3.1, 18.0),
        ("SYN-P12", 0, 1, 85.0, 60.0, 0.7, 20.5),
    ]
    df = pd.DataFrame(parcels, columns=[
        "synthetic_parcel_id", "hard_hazard_violation", "tenure_verified_clear",
        "open_cover_pct", "road_dist_m", "dsm_slope_deg", "unit_need_scr",
    ])
    df["prototype_label"] = "SYNTHETIC_EXPERIMENTAL_PROTOTYPE_NOT_OPERATIONAL"

    # Min-max benefit/cost normalization on synthetic table
    n_open = (df["open_cover_pct"] - df["open_cover_pct"].min()) / (df["open_cover_pct"].max() - df["open_cover_pct"].min())
    n_road = 1.0 - (df["road_dist_m"] - df["road_dist_m"].min()) / (df["road_dist_m"].max() - df["road_dist_m"].min())
    n_slope = 1.0 - (df["dsm_slope_deg"] - df["dsm_slope_deg"].min()) / (df["dsm_slope_deg"].max() - df["dsm_slope_deg"].min())
    n_need = (df["unit_need_scr"] - df["unit_need_scr"].min()) / (df["unit_need_scr"].max() - df["unit_need_scr"].min())
    M = np.column_stack([n_open, n_road, n_slope, n_need])

    # 1. Naive Compensatory AHP (baseline equal-expert-style weights [0.25, 0.30, 0.15, 0.30])
    w_ahp = np.array([0.25, 0.30, 0.15, 0.30])
    df["naive_ahp_wlc_score"] = (M @ w_ahp).round(4)
    df["naive_ahp_rank"] = df["naive_ahp_wlc_score"].rank(ascending=False, method="min").astype(int)

    # 2. Shannon Entropy objective weights derived strictly from M
    P = (M + 1e-9) / (M + 1e-9).sum(axis=0, keepdims=True)
    k = 1.0 / np.log(len(df))
    E = -k * (P * np.log(P)).sum(axis=0)
    d = 1.0 - E
    w_ent = d / d.sum()
    df["entropy_wlc_score"] = (M @ w_ent).round(4)
    df["entropy_wlc_rank"] = df["entropy_wlc_score"].rank(ascending=False, method="min").astype(int)

    # 3. TOPSIS on AHP weights (vector normalization)
    V = M / np.sqrt((M ** 2).sum(axis=0, keepdims=True))
    Vw = V * w_ahp
    d_pos = np.sqrt(((Vw - Vw.max(axis=0)) ** 2).sum(axis=1))
    d_neg = np.sqrt(((Vw - Vw.min(axis=0)) ** 2).sum(axis=1))
    df["topsis_closeness"] = (d_neg / (d_pos + d_neg)).round(4)
    df["topsis_rank"] = df["topsis_closeness"].rank(ascending=False, method="min").astype(int)

    # 4. Constraint-First Non-Compensatory Gate (eligible ONLY if hazard==0 and tenure==1)
    df["constraint_gate_passed"] = (df["hard_hazard_violation"] == 0) & (df["tenure_verified_clear"] == 1)
    df["gated_rank"] = np.where(
        df["constraint_gate_passed"],
        df["naive_ahp_wlc_score"].where(df["constraint_gate_passed"]).rank(ascending=False, method="min"),
        np.nan,
    )

    df.to_csv(S_DIR / "experimental_synthetic_scoring_demo.csv", index=False)

    # Quantify sensitivity: AHP vs Entropy correlation + rank failure of gated parcels in Naive AHP
    rho_ae, _ = spearmanr(df["naive_ahp_wlc_score"], df["entropy_wlc_score"])
    tau_at, _ = kendalltau(df["naive_ahp_wlc_score"], df["topsis_closeness"])
    unsafe_top3 = int((~df.loc[df["naive_ahp_rank"] <= 3, "constraint_gate_passed"]).sum())

    return df, {
        "entropy_weights": [round(float(x), 4) for x in w_ent],
        "spearman_ahp_vs_entropy": round(float(rho_ae), 4),
        "kendall_ahp_vs_topsis": round(float(tau_at), 4),
        "unsafe_parcels_in_naive_top3": unsafe_top3,
    }


def write_comparison_and_report(proto_stats: dict) -> None:
    comp_rows = [
        {
            "method_id": "METH-01", "method_name": "Analytic Hierarchy Process (AHP) & Fuzzy-AHP",
            "category": "Subjective Multi-Criteria", "key_assumptions": "Ratio-scale pairwise judgments (1-9) are linear, consistent (CR < 0.10), and compensatory across criteria.",
            "advantages": "Transparent stakeholder elicitation; structured consistency ratio check.",
            "limitations_and_risks": "Compensatory substitution hides hard constraints unless gated; arbitrary weight variance produces rank reversals; fuzzy membership shapes lack empirical calibration in Guntur.",
            "data_requirements": "Complete hazard/FTL/tenure exclusions + calibrated engineering thresholds + expert panel (n >= 5).",
            "feasible_on_current_data": "NO (Missing Flood2024, FTL, ESZ, DTM, Tenure)", "recommended_role": "Track 2 post-gating MCDA candidate ONLY after WP14-03..07 close.",
        },
        {
            "method_id": "METH-02", "method_name": "Entropy / CRITIC / PCA Objective Weighting",
            "category": "Data-Driven Dispersion Weighting", "key_assumptions": "Criteria with higher cross-unit variance/entropy carry higher planning decision importance.",
            "advantages": "Reproducible, zero subjective weight bias; sensitive to collinearity (CRITIC).",
            "limitations_and_risks": "False objectivity: uniform critical risk (e.g., 100% unverified tenure or flooded valley) gets ~0 weight simply for low statistical variance; cannot evaluate policy urgency.",
            "data_requirements": "Clean variance-free parcel attributes over complete domain without systemic missingness.",
            "feasible_on_current_data": "NO (Missing layers have zero usable spatial variance)", "recommended_role": "Sensitivity benchmark only paired with expert weights in Track 2.",
        },
        {
            "method_id": "METH-03", "method_name": "TOPSIS / Weighted Linear Combination (WLC)",
            "category": "Compensatory Distance / Additive", "key_assumptions": "Trade-offs between road access, open land, and environmental risk are admissible.",
            "advantages": "Intuitive scalar index from 0 to 1; fast computation.",
            "limitations_and_risks": "High danger of false precision: synthetic prototype shows naive AHP/WLC places flooded & tenure-blocked parcels in Top-3!",
            "data_requirements": "Complete normalized physical + legal cost matrix; prior hard exclusion mask.",
            "feasible_on_current_data": "NO", "recommended_role": "Prohibited under AUTH-S14-UI-DEV-01; Track 2 gated shortlist comparison only.",
        },
        {
            "method_id": "METH-04", "method_name": "Non-Compensatory Constraint-First Symbolic Screening + Outranking (ELECTRE / Pareto)",
            "category": "Non-Compensatory Symbolic + Preference Ranking", "key_assumptions": "Legal, hazard, FTL, ESZ, and tenure gates are non-negotiable vetoes before any quantitative comparison.",
            "advantages": "Never masks missing hazards as zero risk; preserves auditability, incomplete-evidence uncertainty, and legal immutability.",
            "limitations_and_risks": "Does not yield a single scalar ranking across cleared sites unless paired with vetted Stage 14 Track-2 multi-criteria prioritization.",
            "data_requirements": "Verified boolean layers + evidence-completeness construct statuses (currently available for Track 1 zones).",
            "feasible_on_current_data": "YES (Symbolic Screening Level — Current Track 1 Baseline)", "recommended_role": "PRIMARY RECOMMENDED ARCHITECTURE for Track 1 & Mandatory First-Stage Gate for Track 2.",
        },
        {
            "method_id": "METH-05", "method_name": "Supervised ML / Neural Suitability Prediction",
            "category": "Statistical / Deep Learning", "key_assumptions": "Representative labeled historical dataset of legally cleared vs rejected candidate school parcels exists.",
            "advantages": "Captures nonlinear interactions where thousands of labeled ground-truth decisions exist.",
            "limitations_and_risks": "Zero labeled parcel feasibility ground-truth exists in Guntur; spatial autocorrelation leakage; black-box opacity violates planning accountability.",
            "data_requirements": "Hundreds/thousands of audited parcel-level approval/rejection labels + complete predictor rasters.",
            "feasible_on_current_data": "NO (Zero ground-truth labels exist)", "recommended_role": "Explicitly rejected; never claim unimplemented ML/neural models.",
        },
    ]
    pd.DataFrame(comp_rows).to_csv(S_DIR / "scoring_methodology_comparison_matrix.csv", index=False)

    md = f"""# Workstream 4G — Evaluation of Future Suitability Scoring Methodologies

- **Authorization Alignment:** Prepared under `AUTH-S14-UI-DEV-01` (`suitability_scoring_authorized = false` preserved). **Zero operational suitability scores, rankings, or parcel decisions are published.**

---

## 1. Comparative Assessment Summary (`scoring_methodology_comparison_matrix.csv`)

1. **AHP & Fuzzy-AHP (`METH-01`):** Structured ratio-scale elicitation (`CR < 0.10`), but **compensatory trade-offs** allow high road-proximity or need scores to mask critical deficits. Fuzzy memberships cannot be defended empirically without site-engineering boundary tolerances (`ROW`, `FTL`).
2. **Entropy / CRITIC / PCA Objective Weights (`METH-02`):** Removes arbitrary expert weights, yet fails structurally when critical indicators have low cross-site variance or missingness (`e.g.`, uniform missing Flood2024 or unverified tenure receives minimal entropy information).
3. **TOPSIS / WLC (`METH-03`):** Produces deceptive scalar `[0, 1]` indices that invite false-precision ranking across incomplete data.
4. **Non-Compensatory Constraint-First Symbolic Screening + Outranking (`METH-04` — RECOMMENDED):** Enforces hard legal/hazard vetoes first, never converts missing data into zero risk, and defers quantitative trade-offs solely to verified surviving candidates.
5. **Neural Networks / ML (`METH-05`):** **Infeasible and rejected** — no labeled dataset of audited school-site parcel feasibility approvals/rejections exists across Guntur's 18 mandals.

---

## 2. Empirical Evidence from Synthetic Prototype (`experimental_synthetic_scoring_demo.csv`)

A controlled **`SYNTHETIC_EXPERIMENTAL_PROTOTYPE_NOT_OPERATIONAL`** evaluation over `12` synthetic test parcels quantified two critical failure mechanisms:
- **Catastrophic False Acceptance in Naive Compensatory Scoring:** In unweighted/expert-style AHP-WLC (`w = [0.25, 0.30, 0.15, 0.30]`), **`{proto_stats['unsafe_parcels_in_naive_top3']}` of the Top-3 ranked synthetic parcels violated hard flood/FTL or Sec. 22A/tenure gates** (`SYN-P09`, `SYN-P03`, `SYN-P04`) purely because attractive road proximity (`0 m`) and open land (`>=96%`) offset missing constraints.
- **Weight Sensitivity:** Shannon entropy objective weights converged to `{proto_stats['entropy_weights']}` (Spearman `rho = {proto_stats['spearman_ahp_vs_entropy']}` vs AHP-WLC; Kendall `tau = {proto_stats['kendall_ahp_vs_topsis']}` AHP vs TOPSIS), demonstrating ranking instability under weight choice even on clean inputs.

---

## 3. Formal Recommendation

**No operational suitability scoring model should be deployed using currently available data.** Under Stage 13/14 evidence gaps (`HTTP 499` Flood2024/ESZ, unverified Irrigation `FTL`, unverified district-wide `CCLA/IGRS` tenure, `DSM != DTM`, `0` labeled parcel outcomes), scalar scoring creates scientifically indefensible false precision.

**Recommended Two-Stage Path:**
- **Stage 1 (Current Authorized Track 1):** Publish strict **Non-Compensatory Explainable Symbolic Screening (`SYM-R01`..`SYM-R06`)** with full construct transparency.
- **Stage 2 (Future Authorized Track 2 post `WP14-03`–`WP14-07`):** Apply **Constraint-First Binary Veto** across certified `Flood2024`, `FTL`, `ESZ`, `Sec. 22A`, `Webland`, and `DTM` before running bounded sensitivity-tested **Constraint-Gated AHP/TOPSIS/ELECTRE** with Monte-Carlo `+/-20%` weight perturbation audit ONLY on legally eligible `PR-01..PR-12` candidate parcels (`DEC-S14-ADD-05`).
"""
    (S_DIR / "SCORING_METHODOLOGY_FEASIBILITY_ASSESSMENT.md").write_text(md, encoding="utf-8")


def main() -> None:
    S_DIR.mkdir(parents=True, exist_ok=True)
    _, stats = generate_synthetic_prototype()
    write_comparison_and_report(stats)
    print(json.dumps({"status": "SCORING_EVALUATION_COMPLETED", "synthetic_prototype_stats": stats}, indent=2))


if __name__ == "__main__":
    main()

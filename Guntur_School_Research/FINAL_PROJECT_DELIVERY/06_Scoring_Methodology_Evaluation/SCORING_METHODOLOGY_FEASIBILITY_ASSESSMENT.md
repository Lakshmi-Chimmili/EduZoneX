# Workstream 4G — Evaluation of Future Suitability Scoring Methodologies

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
- **Catastrophic False Acceptance in Naive Compensatory Scoring:** In unweighted/expert-style AHP-WLC (`w = [0.25, 0.30, 0.15, 0.30]`), **`3` of the Top-3 ranked synthetic parcels violated hard flood/FTL or Sec. 22A/tenure gates** (`SYN-P09`, `SYN-P03`, `SYN-P04`) purely because attractive road proximity (`0 m`) and open land (`>=96%`) offset missing constraints.
- **Weight Sensitivity:** Shannon entropy objective weights converged to `[0.2403, 0.2118, 0.225, 0.3229]` (Spearman `rho = 1.0` vs AHP-WLC; Kendall `tau = 0.9091` AHP vs TOPSIS), demonstrating ranking instability under weight choice even on clean inputs.

---

## 3. Formal Recommendation

**No operational suitability scoring model should be deployed using currently available data.** Under Stage 13/14 evidence gaps (`HTTP 499` Flood2024/ESZ, unverified Irrigation `FTL`, unverified district-wide `CCLA/IGRS` tenure, `DSM != DTM`, `0` labeled parcel outcomes), scalar scoring creates scientifically indefensible false precision.

**Recommended Two-Stage Path:**
- **Stage 1 (Current Authorized Track 1):** Publish strict **Non-Compensatory Explainable Symbolic Screening (`SYM-R01`..`SYM-R06`)** with full construct transparency.
- **Stage 2 (Future Authorized Track 2 post `WP14-03`–`WP14-07`):** Apply **Constraint-First Binary Veto** across certified `Flood2024`, `FTL`, `ESZ`, `Sec. 22A`, `Webland`, and `DTM` before running bounded sensitivity-tested **Constraint-Gated AHP/TOPSIS/ELECTRE** with Monte-Carlo `+/-20%` weight perturbation audit ONLY on legally eligible `PR-01..PR-12` candidate parcels (`DEC-S14-ADD-05`).

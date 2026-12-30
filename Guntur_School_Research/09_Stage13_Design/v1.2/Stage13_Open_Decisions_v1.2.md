# Stage 13 Design `v1.2` — Approved Decisions, Audit Closure & Pre-Stage-14 Gate

**Date:** 2026-12-10  
**Status:** Incorporates all `D13-01`–`D13-07` policy authorizations AND closes all five independent supervisor audit findings (`AUD13-01`–`AUD13-05`). Computation remains paused (`DO NOT EXECUTE`) pending explicit supervisor start-execution authorization.

---

## 1. Supervisor Decisions (`D13-01`–`D13-07`) & Audit Closure (`AUD13-01`–`AUD13-05`)

| ID | Authorized Mandate | Exact Verification in Stage 13 Design `v1.2` |
|---|---|---|
| **`D13-01` + `AUD13-01`** | **5 Clean UDISE+ Management Strata & Zero Residual `v1` Text** | Clean `{1,2,3}`, `{4}`, `{5}`, `{90,92}`, `{98}` + `rural_urban` locked to Stage 7 CSV; legacy Stage 12B pooled public metrics strictly prohibited; stale `udise_pub_*`, `udise_scr_calc`, `IND-A02`, `IND-F03`, and pre-split `IND-A08`/`A11` fragments purged across Catalogue and Lineage. |
| **`D13-02` + `AUD13-02`** | **Uniform Locked WorldCover & Regime C Schema** | Clipped columns locked uniformly to `wc21_<cls>_clip_pct`, `wc21_clip_px_n`, `wc21_clip_method` across `IND-D02`, `D03`, `D04`, `SENS-05`, and `SRC-L04`; `IND-D04` linked to `ESA_WorldCover_2021_10m_Guntur_UTM44N.tif` + `ref_district_boundary_18` + `IND-D02`; `IND-E05` Regime C linked to `feat_lgd_mandals_18` & `ref_lgd_mandals_18`. |
| **`D13-03` + `AUD13-05`** | **DSM-Only Terrain & Single Primary Labels** | Stage 12B v2 DSM/Slope carry single `Evidence_Class = VERIFIED` with full DSM-not-DTM caveat in `Expected_Limitations`; `IND-C05` continuous bivariate diagnostics (`0` cutoffs). |
| **`D13-04` + `AUD13-05`** | **Retain `17` Units, `GNT_EW`, `1 km` WorldPop & Attendance Framing** | Strict Tier-2 isolation (`0` `100 m` downscaling); `IND-B05` rejected; `IND-B03` & `IND-A12` strictly describe concentrated institutional attendance (NOT resident demand or NER). |
| **`D13-05`** | **Legal Rules Remain `INACTIVE`** | `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` across 100% of entities; zero invented setback widths. |
| **`D13-06`** | **Opt A: Retain `HTTP 499` Flood & ESZ Blind Spots** | `FLOOD2024_HTTP499_UNAVAILABLE = True` & `ESZ_HTTP499_UNAVAILABLE = True` locked permanently in `IND-F04` (`ev_s8_crit_unavail_status`) & `IND-F05`. |
| **`D13-07` + `AUD13-03`** | **Strictly Zero Invented Cutoffs (`IND-E02` Closed)** | Purged all fixed thresholds including `(> 700 m P90)` from `IND-E02`, `IND-C05`, `IND-D02`, and `IND-F05`; zero weights, MCDA, fuzzy, neural, DST, or corridor scores. |
| **`AUD13-04` + `AUD13-05`** | **Separated Conditional Metrics & Locked `F04` Schema** | `IND-A09` (`N=1,818` vs `n=1,678`) and `IND-A10d` (`N=1,818` vs `n=108`) enforce separate persisted columns with `NOT_APPLICABLE` rows (`n=140`, `n=1,710`); `IND-F04` locks `ev_s1_udise_core_status`..`ev_s8_crit_unavail_status` & `ev_n_verified`..`ev_n_not_applicable` consistently across Methodology, Catalogue, and Framework. |

---

## 2. External Data Blockers Remaining Prior to Any Future Legal / Screening Activation (Stage 14 Gate)

While **Stage 13 descriptive indicator computation** is methodologically and schema-wise ready upon supervisor execution authorization, the following external data dependencies remain **`UNRESOLVED` / `UNAVAILABLE`** and **block any future legal exclusion, flood clearance, or parcel-availability claim in Stage 14**:
1. **Six Missing APBR 2017–2026 Amendments & Jurisdictional Maps:** `G.O.Ms.No. 401 (2017)`, `180 (2020)`, `175 (2022)`, `145 (2023)`, `7 (2025)`, `20 (2025)`, image-verified `G.O.4`/`273` tables, certified Irrigation FTL maps (`tanks_with_data` `9/18` mandals only), Forest Dept gazetted RF boundaries, and APCRDA vs rural Gram Panchayat boundary polygon.
2. **Blocked `HTTP 499` Services:** `APSAC/PROTECTED` (Wildlife/ESZ) and `APSDMA/Flood` + `APSDMA2025` (Sept-2024 Flood).
3. **Unreconciled Census 2011 (`79,959` Diff):** Official DCHB/PCA tables needed to resolve village (`2,280,250`) vs mandal (`2,200,291`) discrepancy and `Guntur East` `109,216 / 11 HH` artifact.
4. **Absent District CCLA Cadastre / Tenure (`16/18` Mandals Missing):** Verified survey-number ownership/vacancy/encumbrance required before any site feasibility becomes land-availability assessment (`IND-F03` removed from Stage 13).
5. **Unlinked UDISE+ (`1,818`) vs APSDMA (`1,790`) School Records & Missing Bare-Earth DTM / Network Graph.**

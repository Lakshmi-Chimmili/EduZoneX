# Stage 13 Design `v1.1` — Approved Decisions & Remaining External Pre-Stage-14 Blockers

**Date:** 2026-12-10  
**Status:** Supervisor authorization received on `D13-01` through `D13-07`; Stage 13 Design `v1.1` incorporates all mandated revisions. Computation remains paused (`DO NOT EXECUTE`) pending explicit supervisor start-execution authorization.

---

## 1. Supervisor Decisions Recorded (`D13-01` to `D13-07`)

| Decision ID | Authorized Choice | Exact Implementation in Stage 13 Design `v1.1` |
|---|---|---|
| **`D13-01`** | **APPROVED — 5 Clean UDISE+ Management Strata** | `IND-A01`, `A03`, `A04`–`A12` compute strictly from `Guntur_School_Master_2024_25.csv` across `{1,2,3}`, `{4}`, `{5}`, `{90,92}`, `{98}` + `rural_urban` (`1/2`). Stage 12B v2 pooled `udise_pub_*` explicitly **prohibited**. `IND-A02` rejected/removed. |
| **`D13-02`** | **APPROVED — District-Clipped WorldCover (`4,644` Border Cells)** | Locked `IND-D02` output schema (`wc21_<cls>_clip_pct`, `wc21_clip_px_n`, `wc21_clip_method`) inside `ref_district_boundary_18` and bound `IND-D03`/`D04` border cells to `IND-D02`. |
| **`D13-03`** | **APPROVED — DSM-Only Terrain + Continuous Surface-Artifact Diagnostics** | Retains Stage 12B v2 DSM/Slope with DSM-not-DTM caveat and continuous bivariate `IND-C05` (`0` cutoffs). |
| **`D13-04`** | **APPROVED — Retain `17` Units, `GNT_EW` Combined, `1 km` WorldPop** | Strict Tier 2 isolation (`0` downscaling of `1 km` WorldPop to `100 m`; `0` arbitrary `GNT_EW` splits; `IND-B05` rejected/removed; `IND-B03` narrowed to attendance concentration diagnostic). |
| **`D13-05`** | **APPROVED — Legal Rules Remain `INACTIVE`** | `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` across 100% of entities; zero invented setback widths. |
| **`D13-06`** | **OPT A APPROVED — Retain `HTTP 499` Flood & ESZ Blind Spots** | `FLOOD2024_HTTP499_UNAVAILABLE = True` & `ESZ_HTTP499_UNAVAILABLE = True` locked permanently in `IND-F04` (`S8`) & `IND-F05`; zero false flood-free claims. |
| **`D13-07`** | **STRICTLY APPROVED — Zero Invented Cutoffs or Thresholds** | Purged all cutoffs/binary thresholds from `IND-C05`, `IND-D02`, and `IND-F05`; zero weights, MCDA, fuzzy, neural, DST, or corridor scores. |

---

## 2. External Data Blockers Remaining Prior to Any Future Legal / Screening Activation (Stage 14 Gate)

While **Stage 13 descriptive indicator computation** can now proceed cleanly once authorized (with zero guesses/cutoffs), the following external data dependencies remain **`UNRESOLVED` / `UNAVAILABLE`** and **block any future legal exclusion, flood clearance, or parcel-availability claim in Stage 14**:
1. **Six Missing APBR 2017–2026 Amendments & Jurisdictional Maps:** `G.O.Ms.No. 401 (2017)`, `180 (2020)`, `175 (2022)`, `145 (2023)`, `7 (2025)`, `20 (2025)`, image-verified `G.O.4`/`273` tables, certified Irrigation FTL maps (`tanks_with_data` `9/18` mandals only), Forest Dept gazetted RF boundaries, and APCRDA vs rural Gram Panchayat boundary polygon.
2. **Blocked `HTTP 499` Services:** `APSAC/PROTECTED` (Wildlife/ESZ) and `APSDMA/Flood` + `APSDMA2025` (Sept-2024 Flood).
3. **Unreconciled Census 2011 (`79,959` Diff):** Official DCHB/PCA tables needed to resolve village (`2,280,250`) vs mandal (`2,200,291`) discrepancy and `Guntur East` `109,216 / 11 HH` artifact.
4. **Absent District CCLA Cadastre / Tenure (`16/18` Mandals Missing):** Verified survey-number ownership/vacancy/encumbrance required before any site feasibility becomes land-availability assessment (`IND-F03` removed from Stage 13).
5. **Unlinked UDISE+ (`1,818`) vs APSDMA (`1,790`) School Records & Missing Bare-Earth DTM / Network Graph.**

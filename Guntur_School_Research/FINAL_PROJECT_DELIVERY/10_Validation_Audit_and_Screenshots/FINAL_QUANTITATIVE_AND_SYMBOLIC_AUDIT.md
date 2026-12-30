# Final Quantitative & Symbolic Audit Report — Stage 14 Track 1

- **Audit Timestamp (UTC):** `2026-12-12`
- **Verification Script:** [run_final_quant_sym_sens_audit.py](file:///C:/Guntur_School_Research/14_Research_Outputs/05_Validation_and_Audit/run_final_quant_sym_sens_audit.py)

---

## 1. Quantitative Reconstruction (Raw Stage 13 -> `14_Research_Outputs/` & Web GIS)
| Metric Domain | Source Input | Verified Observed Value | Parity Status |
|---|---|---|---|
| **UDISE+ 2024–25 Institutions & Enrolment** | `stage13_udise_5stratum_schools.csv` | **`1,818` schools**, **`385,004` learners** (`ALL_STRATA`) | `100% EXACT` |
| **SCR & PTR Disaggregation (`IND-A01`/`A03`)** | Clean 5-stratum schools CSV | `ALL`: SCR `24.2476` / PTR `27.6444`; `Govt {1,2,3}` (`982` sch, `85,015` enr): SCR **`19.7205`** / PTR **`17.8716`**; `Pvt {5}` (`730` sch, `283,626` enr): SCR **`26.0998`** / PTR **`33.1998`** | `100% EXACT` |
| **APSDMA Unlinked Points & WorldPop 1 km** | `stage13_tier2_base_spatial_units_mandals.csv` | **`1,790`** unlinked school points; WorldPop `2020 = 1,863,176.9` -> `2025 = 1,909,023.6` (`+2.46%`); Census `+79,959` quarantined | `100% EXACT` |
| **Exact Study Area Denominators (`EPSG:32644`)** | `stage13_tier2_base_spatial_units_mandals.csv` (`17` units) | Clipped footprint **`2,416.0564 km²`** -> Excl. `112.90 km²` water **`2,303.1609 km²`** -> Excl. `10.29 km²` Reserve Forest **`2,292.8703 km²`** | `100% EXACT` |
| **Unmerged Road Networks (`SENS-06`)** | Tier-2 summary + Stage 9B | `APSDMA = 3,248.793 km`, `VTS = 6,880.367 km`, `PMGSY = 2,854.267 km` (`sources_merged = False`) | `100% EXACT` |

## 2. Stage 13 Empirical Sensitivity Locks (`SENS-01`–`SENS-07`)
All 13 committed Stage 13 sensitivity deliverables verified with exact row counts:
- `SENS-01`: `54` unit/district pooling rows + `6` Spearman rank summaries (`rho = 0.8676` SCR, `0.8431` PTR).
- `SENS-02`: `180` dual-denominator & sparsity rows (`A09` handrail `+21.50 pp` shift vs ramp; `BPL=1`, `Minority=390`, `CWSN=868`).
- `SENS-03`: `35` interval rows + `6` rank-correlation summaries (`rho = 0.9363`–`0.9804`, `CMP_06 = 0.8284`).
- `SENS-04`: `120` DSM bivariate rows + `9` mask comparison rows + `18` unit Spearman rows (`ALL_TOUCHED=True` adds `7,852` px / `+7.07 km²`; `155,762` zero-bias cells in decile `0`).
- `SENS-05`: `48` border-shift rows + `6` district border-impact summaries (`239,287` interior + `4,409` pixel-centre + `235` vector-fallback cells).
- `SENS-06`: `144` road density & distance regime rows (max regime median delta `3.93 m`, mean spread `262.69 m`).
- `SENS-07`: `252` constraint/flood toggle rows + `11,596` `IND-D04` disagreement cells (`100%` centroid miss rate on canals/streams; `+378.96%` flood toggle delta).

## 3. Symbolic Grid Audit (`243,931` Cells & `SYM-R06` Alternatives)
- Raw 4-Parquet join reproduced **`0` discrepancies** across all **`243,931` cells**: `37,183` (`SYM-R06`) / `146,501` (`SYM-R05A/B`) / `50,576` (`SYM-R02/R03`) / `9,671` (`SYM-R04`) / `0` (`SYM-R01`), with 100% `ev_n_*` invariant sum `== 8`.
- `SYM-R06` alternative comparison (`ALT-0`–`ALT-7`) reconciled 1:1 between [symbolic_r06_alternative_comparison.csv](file:///C:/Guntur_School_Research/14_Research_Outputs/02_Symbolic_Screening/symbolic_r06_alternative_comparison.csv) and `dashboard_payload.json`.

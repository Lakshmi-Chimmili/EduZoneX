# Project Completion Progress Tracking Dashboard Specification

- **Purpose:** Defines live KPIs, milestone progress tracking, blocker visibility, and audit-readiness telemetry for driving `GUNTUR-PROJECT-ACCELERATED-COMPLETION-01` from Turn 1 through Track 1 + Track 2 closure.

---

## 1. Program-Level Progress Gauges

| Tracker Widget | Denominator / Baseline Source | Current Observed Count (Turn 1) | Visual Rule |
|---|---|---|---|
| **Stages 1–13 Baseline Completeness** | `Stage13_Execution_SHA256_Manifest.csv` (`37/37`) + `batch_7_DONE.json` | **`100%` (`33/33` scientific files; `43` indicators; `7` SENS studies)** | Immutable green badge (`ACCEPT BATCH 7`). |
| **Stage 14 Evidence Consolidation** | `S14_Updated_Consolidated_Evidence_Register.csv` (`47` items) | `18` Verified (tech-only), `11` Provisional, `3` Unresolved, `3` Quarantined, `12` Not Acquired | Stacked 5-color bar; **never** merge technical verification into legal validity. |
| **Completion Task Register (`TSK-001`..`019`)** | `PROJECT_COMPLETION_TASK_REGISTER.csv` (`19` tasks) | `6` `COMPLETED`, `1` `READY_TO_EXECUTE`, `1` `IN_PROGRESS`, `3` `WAITING_FOR_HUMAN_APPROVAL`, `6` `BLOCKED_BY_DEPENDENCY`, `1` `WAITING_FOR_EXTERNAL_EVIDENCE`, `1` `RESTRICTED` | Segmented progress tracker + Track 1 vs Track 2 filter. |
| **Authorization Gates (`AUTH-BLK-01`..`07`)** | `PROJECT_AUTHORIZATION_BLOCKER_REGISTER.csv` (`7` locks) | `1` UI auth amendment proposed (`FALSE` live), `1` symbolic rule proposed, `5` research/legal/parcel locks enforced | Red/Amber gate chips linking directly to exact sign-off required. |
| **UI Module Readiness (Post-UI-Auth)** | `6` Workstream C modules (`Dashboard`, `Map`, `School-Need`, `Screening`, `Evidence`, `Reports`) | `0/6` coded (`Specification & Data Inventory Complete`; awaiting `AUTH-S14-UI-DEV-01`) | Checklist per module + API + CSV/PDF export test pass status. |
| **IEEE Manuscript Readiness** | `15` Sections (`Abstract`..`References`) | `15/15` structured & source-mapped (`PROJECT_IEEE_PAPER_BLUEPRINT.md`) | Tracks `Blueprint -> Stage 1-13 Drafted -> Track-1 Numbers Locked -> Internal QA Pass`. |

---

## 2. Live Risk & Blocker Alert Cards (Zero Silent Failures)

The completion dashboard surfaces four permanent alert monitors:
1. **Restricted Data External SLA Monitor (`REQ-S14-01..06`):** Tracks days since dispatch vs agency responses (`CCLA`, `CSS&LR`, `APSDMA`, `Irrigation`, `Forest/APSAC`, `MAO/DEO`, `SoI/NRSC`) for Track 2 parcel upgrades without halting Track 1.
2. **Governance Boundary Guard (`v1.5_Stage14_Phase1_Guards`):** Displays last run timestamp of `verify_phase1_preflight()`, `8/8` unit tests, and `48` active manifest checks (`0` mismatches).
3. **Zero-Invented-Claim Compliance Check:** Binary checks ensuring zero `opt_ulb_govt_lands_unverified` availability claims, zero forced UDISE–APSDMA links, zero Census 2011 demand figures, zero unimplemented ML/neural claims, and zero `missing = 0 risk` map styling.

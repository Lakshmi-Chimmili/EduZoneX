# Separate UI Development Authorization Amendment Proposal (`AUTH-S14-UI-DEV-01`)

- **Proposal Status:** **`PROPOSED_PENDING_USER_APPROVAL`** *(Zero authorization flags modified on disk; `ui_application_development_authorized` remains `false` in `AUTH-S14-ACT-A-01.json` until explicit approval is recorded)*
- **Target Scope:** Bounded Amendment unlocking **Workstream C (Web GIS Application)** and **Workstream D (Dataset Integration)** strictly for **validated screening-zone exploration, evidence diagnostics, and reporting**.

---

## 1. Existing Authorization Locks Inspected

In existing governance artifacts ([AUTH-S14-ACT-A-01.json](file:///C:/Guntur_School_Research/12_Stage14_Execution/v1/03_QA_Reports/Activity_A_Authorization_01/AUTH-S14-ACT-A-01.json), [S14_Activity_A_Authority_Boundary_Register.csv](file:///C:/Guntur_School_Research/12_Stage14_Execution/v1/03_QA_Reports/Activity_A_Formal_Closure_Decision_01/S14_Activity_A_Authority_Boundary_Register.csv) row `AUTH-BND-10`, and `HUM-DEC-14`), **`ui_application_development_authorized = false`** was grouped alongside `suitability_scoring_authorized = false` under `WP14-09` closure.

## 2. Rationale for Narrow Decoupling (Zero Harm to Scientific Locks)

Because Stage 13 (`Batches 0–7`, verdict **`ACCEPT BATCH 7`**) already produced a complete, audited screening baseline (`1,818` UDISE+ records, `1,790` unlinked APSDMA points, `17` units, `18` mandals, `243,931` cells with 8-construct evidence completeness), building an interactive Web-GIS explorer strictly over **Stage 13 verified outputs and explicit evidence-gap disclosures** does **NOT** require restricted land-tenure access, active statutory rules, parcel generation, or suitability scoring.

## 3. Exact Proposed Scope vs. Permanent Hard Prohibitions (`AUTH-S14-UI-DEV-01_Draft.json`)

| Flag / Control | Current State | Proposed State After User Sign-Off | Enforceable Scope / Guardrail |
|---|---|---|---|
| `ui_application_development_authorized` | `false` | **`true` (Narrowly Scoped)** | Build local Web GIS SPA in isolated `13_WebGIS_App/` over validated Stage 13 + Stage 12B/9B datasets + Track-1 screening outputs. |
| `restricted_access_authorized` | `false` | **`false` (UNCHANGED)** | UI never accesses `CCLA/IGRS/Flood2024/FTL/ESZ/DTM` restricted feeds until separate `HUM-DEC-06` approval. |
| `legal_activation_authorized` | `false` | **`false` (UNCHANGED)** | `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` badge displayed persistently. |
| `parcel_execution_authorized` | `false` | **`false` (UNCHANGED)** | Zero parcel polygons generated; `opt_ulb_govt_lands_unverified` (`IND-F03`) excluded from availability claims. |
| `candidate_parcel_generation_authorized` | `false` | **`false` (UNCHANGED)** | UI explicitly labels all zones as *Screening Zones / Search Corridors — Not Available Land Parcels*. |
| `suitability_scoring_authorized` | `false` | **`false` (UNCHANGED)** | Zero composite suitability scores, weights, or ML/neural rankings displayed or fabricated. |
| `census_demand_use_prohibited` | `true` | **`true` (UNCHANGED)** | Quarantined Census 2011 (`79,959` gap) never used for school demand; Tier-2 WorldPop displayed with `1 km` disclosure. |

### Required UI Safeguards (Verification Mandatory in Workstream E)
1. Explicit evidence badge styling separating `VERIFIED`, `PROVISIONAL`, `UNRESOLVED`, `MISSING / UNAVAILABLE` (`HTTP 499`), and `QUARANTINED / RESTRICTED`.
2. Missing evidence (`Flood2024`, `ESZ`, `FTL`, `tenure`, `DTM`) **never rendered as green / safe / zero-risk**.
3. `1,818` UDISE+ units/mandal statistics kept strictly separate from `1,790` APSDMA verified coordinates (`no forced school matching`).
4. `APSDMA`, `VTS`, and `PMGSY` road layers displayed & toggled independently with explicit `road_poly_source_spread_m` and `dist_poly=0 != legal ROW` caveats.

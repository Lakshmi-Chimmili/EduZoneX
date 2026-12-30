# Stage 14 — Activity A Bounded Authorization Record (`AUTH-S14-ACT-A-01`)

- **Project:** Guntur School-Need and Feasibility Zone Screening
- **Authorization ID:** `AUTH-S14-ACT-A-01`
- **Approval Source:** Explicit user instruction in ChatGPT on **`2026-12-11`** approving **`DEC-S14-AUT-A`** (Activity A only)
- **Generated (UTC):** `2026-12-11T17:07:21.560460+00:00`
- **Baseline Preserved Unmodified:** `AUTH-S14-P1_Final.json`, `AUTH-S14-INC02_Final.json`, and all prior decision/audit/Stage 13 records

---

## 1. Explicitly Authorized Scope

- **Approved Activity:** **Activity A ONLY** — Bounded official public archive and interactive retrieval across **14 approved public targets** (`S14_Activity_A_Target_Register.csv`):
  1. APBR `G.O.Ms.No.401` (`INC02-GO-401`)
  2. APBR `G.O.Ms.No.180` (`INC02-GO-180`)
  3. APBR `G.O.Ms.No.175` (`INC02-GO-175`)
  4. APBR `G.O.Ms.No.145` (`INC02-GO-145`)
  5. APBR `G.O.Ms.No.7` (`INC02-GO-7`)
  6. `G.O.Ms.No.120` Extraordinary Gazette publication verification (`INC02-GO-120-GAZETTE-CHECK`)
  7. AP Revenue `G.O.Ms.No.186` (`INC02-REORG-186-GO`)
  8. AP Revenue `G.O.Ms.No.187` (`INC02-REORG-187-GO`)
  9. AP Revenue `G.O.Ms.No.188` (`INC02-REORG-188-GO`)
  10. AP Extraordinary Gazette `485` (`INC02-REORG-GAZ-485`)
  11. AP Extraordinary Gazette `486` (`INC02-REORG-GAZ-486`)
  12. AP Extraordinary Gazette `487` (`INC02-REORG-GAZ-487`)
  13. Current LGD administrative hierarchy (`INC02-LGD-2026-HIERARCHY`)
  14. Official administrative village–mandal crosswalk evidence (`ADMIN-VILLAGE-MANDAL-XWALK`)

---

## 2. Authorization Booleans & Strict Exclusions

| Control Flag | Status |
|---|---|
| `activity_a_execution_authorized` | **`TRUE`** *(14 public archive/interactive targets ONLY)* |
| `institutional_requests_authorized` (`REQ-S14-01`..`06`) | **`FALSE`** — **NOT AUTHORIZED** |
| `restricted_access_authorized` | **`FALSE`** — **NOT AUTHORIZED** |
| `legal_transcription_authorized` (`G.O.4`/`273`) | **`FALSE`** — **NOT AUTHORIZED** |
| `legal_activation_authorized` | **`FALSE`** — **NOT AUTHORIZED** |
| `parcel_execution_authorized` | **`FALSE`** — **NOT AUTHORIZED** |
| `candidate_parcel_generation_authorized` | **`FALSE`** — **NOT AUTHORIZED** |
| `suitability_scoring_authorized` | **`FALSE`** — **NOT AUTHORIZED** |
| `ui_application_development_authorized` | **`FALSE`** — **NOT AUTHORIZED** |
| `WP14-03` .. `WP14-09` | **PROHIBITED** |

---

## 3. Isolated Storage & Retrieval Rules

- **Raw Intake:** `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Activity_A_01/` (originals + separate receipt sidecars)
- **Validation & Reports:** `12_Stage14_Execution/v1/02_Validated_Sources/Activity_A_01/`
- **Hard Guardrails:** Official/authoritative government sources only; zero TLS/CAPTCHA/access-control bypass; STOP and request user participation if user-operated CAPTCHA or login/interactive barrier blocks retrieval; keep `G.O.186/187/188` separate from `Gazette 485/486/487`; failed searches logged as `NOT_ACQUIRED` (never interpreted as nonexistence); partial files deleted immediately.

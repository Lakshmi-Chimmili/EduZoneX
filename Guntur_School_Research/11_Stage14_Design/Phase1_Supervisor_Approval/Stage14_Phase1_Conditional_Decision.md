# Stage 14 — Phase 1 Conditional Supervisor Decision Record

- **Decision Record ID:** `DEC-S14-P1-COND-01`
- **Generated (UTC):** `2026-12-11T15:06:27.130903+00:00`
- **Supervisor Decision:** **`APPROVE_WITH_CONDITIONS — BOUNDED_PHASE1_AUTHORIZATION_PREPARATION`**
- **Draft Authorization Artifact:** `AUTH-S14-P1_Draft.json` (`status = DRAFT_AWAITING_FINAL_APPROVAL`)
- **Execution Status:** **`execution_authorized = false`** — Phase 1 scope approved **in principle only**; **NO dataset retrieval or execution authorized yet.**
- **Immutable Baselines Preserved:** Stage 13 (`37/37` Master Manifest, `38/38` `batch_7_DONE.json`), Stage 14 Initial Readiness Review (`8/8` + manifest), and the 8 prior Phase 1 Approval deliverables (`7/7` + manifest `b8e1e93b...`).

---

## 1. Conditional Approval & Scope Boundary

The supervisor approves the proposed governance scope of **`WP14-01` (External Evidence Acquisition)** and **`WP14-02` (Source Validation)** **in principle**, subject to formal binding incorporation of four mandatory amendments (`AMD-S14-P1-01` through `AMD-S14-P1-04` in [Stage14_Phase1_Amendment_Register.csv](file:///C:/Guntur_School_Research/11_Stage14_Design/Phase1_Supervisor_Approval/Stage14_Phase1_Amendment_Register.csv)) before final approval of `AUTH-S14-P1`.

### Permitted Only After Final Explicit Approval of `AUTH-S14-P1`
1. Official public-source retrieval (`G.O.Ms.No.20`, `G.O.Ms.No.120 dt. 13.07.2025` from `dtcp.ap.gov.in`, public MoEFCC ESZ gazettes, public `COP-DEM` auxiliary masks, public ORGI Census 2011 PCA/DCHB tables).
2. Logging formal institutional requisitions without claiming or implying agency release permission.
3. Controlled raw evidence intake into a separately versioned Phase 1 execution workspace (`12_Stage14_Execution/`).
4. Technical source validation (`WP14-02`), including dual-reviewer visual transcription + independent adjudication for scanned `G.O.4` & `G.O.273` tables.
5. Provenance sidecars, append-only ingestion/validation ledgers, and SHA-256 verification.
6. Evidence-gap status updates isolated inside the separately versioned Phase 1 execution workspace (leaving frozen Stage 13 & Stage 14 design packages unchanged).

### Explicitly Not Authorized (Under Both Draft and Bounded Phase 1)
- `WP14-03` through `WP14-09`.
- Legal-rule activation or statutory setback enforcement (`legal_rule_status` stays `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`).
- Candidate parcel generation or parcel-level suitability/buildability analysis.
- Suitability scores, MCDA weights, ranks, percentiles, or arbitrary thresholds.
- Restricted portal access bypassing, credential guessing, or unauthorized account access (`restricted_access_authorized = false`).
- Modification of any Stage 13 deliverable or any frozen Stage 14 design/approval package.

---

## 2. Four Mandatory Supervisor Amendments (`AMD-S14-P1-01..04`)

1. **`AMD-S14-P1-01` — COP-DEM Auxiliary Evidence Scope Lock:**
   - Preserve exact original product identity, version, spatial resolution (`30 m` / `1 arcsec`), source metadata, and intended interpretation (`HEM`, `WBM`, `EDM`, `FLM` auxiliary masks of Copernicus DEM GLO-30).
   - Explicitly prohibit treating `HEM`, `WBM`, `EDM`, or `FLM` as substitutes for certified local terrain (`DTM` / DGPS), flood (`APSDMA Flood2024`), or hydrological (`FTL` / WALTA) evidence.
   - Record any unsupported or unavailable auxiliary/terrain products as explicit evidence gaps.
2. **`AMD-S14-P1-02` — Vertical Reference Non-Assumption Correction:**
   - **Corrects prior wording in `WP14_02_Source_Validation_Protocol.md` and `Stage14_Phase1_Acceptance_Criteria.csv` (`AC14-P1-04`):** **Do NOT assume `EPSG:3855` establishes an MSL elevation reference.**
   - `WP14-02` must explicitly verify the actual source vertical datum, geoid model (e.g., `EGM2008` vs `EGM96` vs local Indian MSL/benchmark datum), vertical transformation history, vertical units, and metadata headers directly from official dataset documentation.
   - Where any vertical reference parameter cannot be verified from source metadata, retain status **`UNRESOLVED`**. Never silently apply or invert vertical elevation transforms.
3. **`AMD-S14-P1-03` — Restricted Institutional Access Separation:**
   - Maintain strict operational and ledger separation between **public official-source retrieval** and **restricted institutional requisitions**.
   - Never bypass authentication (`HTTP 499` / token gates), use guessed credentials, scrape restricted portals, or access unauthorized accounts.
   - All restricted datasets remain locked as **`HOLD_PENDING_OFFICIAL_RELEASE`** (`restricted_access_authorized = false` until formal institutional release & receipt are verified and documented).
4. **`AMD-S14-P1-04` — Evidence Disposition Semantics Clarification:**
   - **`ACCEPTED_FOR_DOWNSTREAM_WP`** signifies **technical intake/metadata acceptance strictly for the explicitly named downstream work package only** (e.g., `WP14-03` legal archive check or `WP14-06` hazard overlay check).
   - Acceptance **never** establishes legal validity, land ownership, physical vacancy, alienation transferability, or parcel suitability.
   - Preserve `PROVISIONAL_WITH_CAVEATS`, `QUARANTINED`, and `REJECTED` disposition states intact across all Phase 1 ledgers.

---

## 3. Next Gate for Final Phase 1 Execution Authorization

Before execution of `WP14-01` or `WP14-02` can begin:
1. Supervisor confirms final sign-off on [AUTH-S14-P1_Draft.json](file:///C:/Guntur_School_Research/11_Stage14_Design/Phase1_Supervisor_Approval/AUTH-S14-P1_Draft.json) incorporating `AMD-S14-P1-01..04`.
2. Supervisor resolves open operational gates `DEC-S14-P1-01..06` (including staged public vs `HOLD_PENDING_RELEASE` track handling and Reviewer A / B / 3rd Adjudicator assignments).
3. Isolated `v1.5` runtime guards enforce all `AUTH-S14-P1` booleans fail-closed.

**Current Status: `DRAFT_AWAITING_FINAL_APPROVAL` — Do NOT retrieve datasets or begin Phase 1 execution.**

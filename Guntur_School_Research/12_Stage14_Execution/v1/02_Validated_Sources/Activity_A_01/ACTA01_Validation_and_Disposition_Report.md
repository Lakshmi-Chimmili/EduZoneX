# Stage 14 — Activity A Validation & Disposition Report (`AUTH-S14-ACT-A-01`)

- **Authorization ID:** `AUTH-S14-ACT-A-01` (`DEC-S14-AUT-A`, 14 bounded public targets ONLY)
- **Validation Timestamp (UTC):** `2026-12-11T17:34:02.270213+00:00`
- **Intake Directory:** `12_Stage14_Execution/v1/01_Raw_Intake/PUBLIC/Activity_A_01/` (`18` raw source artifacts + `18` `.receipt.json` sidecars = `36` files)
- **Authorization Posture Preserved:** `institutional_requests_authorized = false`, `restricted_access_authorized = false`, `legal_transcription_authorized = false`, `legal_activation_authorized = false`, `parcel_execution_authorized = false`, `WP14-03..WP14-09` = **PROHIBITED**.

---

## 1. Major Breakthroughs & Substantive Verification Findings

1. **All Five Missing AP Building Rules 2017 Amendments (`G.O.401`, `G.O.180`, `G.O.175`, `G.O.145`, `G.O.7`) Acquired Officially:**
   - Retrieved from BOTH the official **AP Government Orders Issue Register (`goir.ap.gov.in`)** and the official **DTCP `/gos/` index (`dtcp.ap.gov.in/gos/`)**. *(Earlier Increment 02 had probed legacy `/gos_circular.html` 404 rather than `/gos/` and had not stepped through GOIR's ASP.NET `DDLDeptname` postback without CAPTCHA.)*
   - **`G.O.Ms.No.401` (`15-11-2017`, `9` pp, `158,036` B, `18,106` chars)**, **`G.O.Ms.No.180` (`01-10-2020`, `8` pp, `114,696` B, `14,911` chars)**, and **`G.O.Ms.No.7` (`20-01-2025`, `4` pp, `78,543` B, `6,800` chars)** are **bit-for-bit identical** across official GOIR and DTCP (`sha256: e5b8d844...`, `8ea71754...`, `a3a3b3f0...`).
   - **`G.O.Ms.No.175` (`10-11-2022`)** & **`G.O.Ms.No.145` (`23-11-2023`)** were acquired from both portals as scanned image-only PDFs (`0` text chars -> **`PROVISIONAL_WITH_CAVEATS`**). Primary GOIR scan page 1 of `G.O.145` confirms the true order date **`23.11.2023`** (correcting a `23-12-2023` clerical typo in DTCP's HTML table).
   - **No Legal Activation:** All APBR orders retain `legal_rule_status = INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` until separately authorized `WP14-03`.
2. **All Three April 2022 Primary Reorganization Government Orders (`G.O.186`, `G.O.187`, `G.O.188`) Acquired & Visually Audited:**
   - Official signed GOIR scans (`3` crisp pages each, Revenue Lands-IV Dept., `02-04-2022`, Form-II effective **`04-04-2022`**) provide primary statutory Schedule-I tables partitioning undivided Guntur District (`57` pre-split mandals / `58` post-split after Guntur Urban -> East & West):
     - **`G.O.Ms.No.186`** (`1,425,152` B, `sha256: 516e0b36...`): **Reconstituted Guntur District (`18` mandals)** — `1. Guntur` Division (`10`: Tadikonda, Thulluru, Phirangipuram, Medikonduru, Guntur East, Guntur West, Prathipadu, Vatticherukuru, Pedanandipadu, Pedakakani) + `2. Tenali` Division (`8`: Mangalagiri, Tadepalli from old Guntur Div + Tenali, Kollipara, Ponnur, Chebrolu, Duggirala, Kakumanu from old Tenali Div).
     - **`G.O.Ms.No.187`** (`1,445,201` B, `sha256: 5c40ebfa...`): **Bapatla District (`25` mandals)** — `1. Bapatla (New)` Division (`12` mandals transferred from Tenali Div, erstwhile Guntur: Vemuru, Kolluru, Tsunduru, Bhattiprolu, Amarthalur, Repalle, Nizampatnam, Nagaram, Cherukupalli, Bapatla, Pittalavanipalem, Karlapalem) + `2. Chirala (New)` (`13` from Ongole Div, Prakasam).
     - **`G.O.Ms.No.188`** (`1,476,669` B, `sha256: 01743bb5...`): **Palnadu District (`28` mandals)** — `1. Gurajala` (`10`), `2. Sattenapalli` (`9`), `3. Narasaraopet` (`9`), all `28` from erstwhile Guntur.
   - **Strict Identifier Separation Maintained:** None of the three signed G.O.s print an AP Extraordinary Gazette Issue number (`485`, `486`, `487`) — each G.O. *directs* the Commissioner of Printing to publish the appended notification in an Extraordinary Gazette. Therefore, `G.O.186/187/188` and `Gazettes 485/486/487` remain strictly separate primary vs. Gazette instruments!
3. **`G.O.120` GOIR Copy & Gazette Status (`INC02-GO-120-GAZETTE-CHECK`):**
   - Acquired the official signed GOIR PDF (`126,881` B, `11` pp, `23,223` chars, signed `S.SURESH KUMAR, PRINCIPAL SECRETARY TO GOVERNMENT`, `sha256: 118864f0...`), confirming executive issuance (`13-07-2025`) alongside DTCP's web copy (`28c5f988...`).
   - However, official AP e-Gazette publication verification on `https://apegazette.cgg.gov.in/` hit interactive **CAPTCHA (`has_captcha = True`)** and stopped without bypass. Consequently, **`G.O.Ms.No.20` (`INC01-LEG-01`) remains `TECHNICALLY_VERIFIED — LEGAL_STATUS_REQUIRES_CONFIRMATION`**.
4. **Targets Blocked by CAPTCHA / Expired TLS (Stopped Cleanly Without Bypass):**
   - **`Gazettes 485, 486, 487` (`apegazette.cgg.gov.in`):** `NOT_ACQUIRED` (`USER_INTERACTIVE_CAPTCHA_REQUIRED`).
   - **`INC02-LGD-2026-HIERARCHY` (`lgdirectory.gov.in`):** `NOT_ACQUIRED` (`BLOCKED_BY_CAPTCHA`).
   - **`ADMIN-VILLAGE-MANDAL-XWALK`:** **`PROVISIONAL_WITH_CAVEATS`** — full `58`-mandal 2022 partition (`G.O.186/187/188`), **Bapatla District Hand Book (`295` pp, `9,681,164` B)**, and **Bapatla & Palnadu Collectorate village/mandal schedules** are acquired, while Guntur District's `18`-mandal official village list was blocked by expired TLS on `guntur.ap.gov.in` (`CERTIFICATE_VERIFY_FAILED`) and CAPTCHA on `lgdirectory.gov.in`. Final crosswalk synthesis remains deferred to `WP14-04`.

# Stage 14 — Public Increment 02 Source Validation Report (`WP14-02`)

- **Authorization:** `AUTH-S14-INC02` (`STAGE14-INC02-PROP-02`)
- **Validation Timestamp (UTC):** `2026-12-11T16:11:17.262099+00:00`
- **Execution Mode:** Public-only bounded acquisition and validation (`restricted_access_authorized = false`)
- **Downstream Work Packages (`WP14-03` .. `WP14-09`):** **PROHIBITED / NOT AUTHORIZED**
- **Legal Rule Status:** `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS`

---

## 1. Executive Validation Summary (20 Tracked Target / Sub-Target Records)

| Track | Acquired & Verified | Outcome Breakdown | Mandatory Governance Disposition |
|---|---:|---|---|
| **Track A — ORGI Census (`INC02-CEN-01`, `03`)** | 1 / 2 | `INC02-CEN-01` (`28,526,480` B) verified; `INC02-CEN-03` truncated at `85.7%` (`NOT_ACQUIRED`) | `QUARANTINED` (`DEMAND_USE_PROHIBITED = True`) |
| **Track B — LGD Hierarchy (`INC02-LGD-2026`)** | 0 / 1 | Halted cleanly on portal CAPTCHA gate (`BLOCKED_BY_CAPTCHA`) | `NOT_ACQUIRED` (no bypass) |
| **Track C — Public ESZ Gazettes (`INC02-ESZ-GAZETTE`)** | 2 / 2 | Krishna WLS `S.O. 2632(E)` & NSTR `S.O. 4373(E)` acquired from `moef.gov.in`; Uppalapadu absent | `VERIFIED` text ONLY — **non-substitute for GIS**; `WP14-06` **NOT authorized** (`PENDING_SEPARATE_AUTHORIZATION`) |
| **Track D — 11 Individual GOs (`8` APBR + `3` Reorg)** | 3 / 11 | `INC02-GO-120` verified (`11` pp.); `INC02-GO-4` & `INC02-GO-273` bit-identical to Stage 12A scans; `5` APBR + `3` Reorg `NOT_ACQUIRED` | `GO-120`: `ACCEPTED_FOR_DOWNSTREAM_WP` (`WP14-03` `PENDING_SEPARATE_AUTHORIZATION`); `GO-4/273`: `PROVISIONAL_WITH_CAVEATS` (no transcription) |
| **Restricted Hold (`INC02-ESZ-RF-GIS`, `FLD-2024`, `FTL-IRR`, `DTM-CERT`)** | 0 / 4 | Untouched (`NOT_ACCESSED_RESTRICTED_HOLD`) | `HOLD_PENDING_OFFICIAL_RELEASE` / `RESTRICTED_HOLD` |

**CRITICAL DISTINCTION:** Technical validation under `WP14-02` (`ACCEPTED_FOR_DOWNSTREAM_WP` or `PROVISIONAL_WITH_CAVEATS`) **never authorizes downstream execution**. Both `WP14-03` and `WP14-06` remain **strictly NOT authorized**, with `downstream_execution_eligibility = PENDING_SEPARATE_AUTHORIZATION`.

---

## 2. Track A — ORGI Census Validation & HTTP 206 Defect Findings

1. **`INC02-CEN-01` (`DH_2011_2817_PART_A_DCHB_GUNTUR.pdf`) — `QUARANTINED`:**
   - **HTTP 206 Server Defect Observed:** Although `censusindia.gov.in` advertises `Accept-Ranges: bytes`, byte-range requests (`bytes=0-1048575`) returned an erroneous off-by-one `Content-Length: 1048575` against `Content-Range: bytes 0-1048575/28526480` and dropped the TCP socket (`curl exit 56 Recv failure`) at ~767–793 KB.
   - **HTTP 200 Verified Transfer:** A clean bounded full `HTTP 200` stream transferred the exact expected **`28,526,480 / 28,526,480` bytes** in `162.92s` (`170.99 KB/s`), `sha256 = b85b663d732da8d29ed44920f852f0c3728866500c38ea41e9f0ad9eeda4c7ca`.
   - **Content Check:** `pypdf` confirmed **`1,014`** readable pages (`Census of India 2011 — Andhra Pradesh — Series-29 Part XII-A — District Census Handbook: Guntur Village and Town Directory`, Directorate of Census Operations AP).
   - **Governance Lock:** Retained `QUARANTINED` (`DEMAND_USE_PROHIBITED = True`). Covers pre-2022 undivided Guntur only; Stage 13's 18-mandal dataset is untouched and the `79,959` population discrepancy remains `UNRESOLVED`.
2. **`INC02-CEN-03` (`DH_2011_DCHB_Village_Release_2800.xlsx`) — `NOT_ACQUIRED`:**
   - Encountered the same `HTTP 206` off-by-one bug and subsequently suffered an `HTTP 200` server-side EOF truncation at **`46,066,122 / 53,742,618` bytes** (`85.7%`, `326.62s`, `137.73 KB/s`).
   - Per PROP-02 strict completeness rules, the truncated file was deleted immediately and retries halted at the approved limit.

---

## 3. Track B — Official LGD Portal (`INC02-LGD-2026`)

- Live HTTPS probes to `https://lgdirectory.gov.in/`, `downloadDirectory.do?OWASP_CSRFTOKEN=`, and `districtWiseDetailReport.do` all returned `HTTP 200` gated by an interactive **CAPTCHA** form.
- Execution stopped immediately per strict anti-CAPTCHA safeguards (`BLOCKED_BY_CAPTCHA` / `NOT_ACQUIRED`). No CAPTCHA solving, OCR, or session circumvention was attempted.
- Even when acquired later, LGD reflects current hierarchy only and **cannot establish** the legal effective date or transfer history of the April 2022 trifurcation.

---

## 4. Track C — Public MoEFCC ESZ Gazette Notifications (`INC02-ESZ-GAZETTE`)

- `https://moef.gov.in/eco-sensitive-zone-esz` (`/esz-notifications`) yielded two official final AP ESZ Gazette PDFs tied to pre-2022 Guntur District references:
  1. **`INC02-ESZ-GAZETTE-01`:** `S.O. 2632(E)` dated `05.08.2020` (*Krishna Wildlife Sanctuary ESZ*, `38` pages, `87,020` extracted text characters, `2,296,869` B, `sha256: 04cb6dc6...`) — cites `Guntur District` on pp. `22, 29, 31`.
  2. **`INC02-ESZ-GAZETTE-02`:** `S.O. 4373(E)` dated `18.10.2021` (*Nagarjunasagar-Srisailam Tiger Reserve ESZ*, `41` pages, `114,488` extracted text characters, `4,792,626` B, `sha256: 36a4f1d4...`) — cites `Guntur District` on pp. `23, 24, 32, 39` (alongside Kurnool and Prakasam).
- **Mandatory Substantive Caveats:**
  - **Uppalapadu Bird Sanctuary** (within present-day Guntur urban/peri-urban hinterland) is **not listed** in MoEFCC's public `/esz-notifications` table.
  - Both notifications refer to **pre-2022 undivided Guntur** (e.g., coastal/western corridors later split across Bapatla/Palnadu districts).
  - **Strict Non-Substitute Rule:** Gazette PDFs provide statutory text ONLY and **do NOT substitute** for authoritative `INC02-ESZ-RF-GIS` spatial boundaries (`RESTRICTED_HOLD`). Spatial ESZ clearance remains blocked; downstream `WP14-06` remains **`PENDING_SEPARATE_AUTHORIZATION`**.

---

## 5. Track D — Official Government Order Checks (11 Individual Records)

1. **`INC02-GO-120` (`G.O.Ms.No.120` dt. `13-07-2025`) — `VERIFIED` (`PENDING_SEPARATE_AUTHORIZATION`):**
   - Located live at `https://dtcp.ap.gov.in/admin/upload_files/latest_updates/Jul2025/14Jul2025/gAtmX5dl.pdf` (`414,890` B, `11` searchable pages, `sha256: 28c5f988...`), resolving why Increment 01's legacy `gos_circular/` URL returned `404`.
   - Supersedes `G.O.Ms.No.20` (dt. `04.02.2025`) by inserting Chapter XIV Rule 181 (*Self Certification Scheme (SCS) – 2025*) and Annexures 9–11 into APBR 2017.
   - **Documented Applicability Scope (pp. 3–5, Sections 1.4, 3.1–3.2):** Applies **only** to non-high-rise residential buildings (up to `4,000` sq.mt plot area) and APPCB White Category industries (up to `500` sq.mt plot area) — **institutional/school buildings are NOT eligible** under SCS-2025.
   - **Preamble Provenance Note (p. 1):** Formally lists exact official issue dates for cited predecessors (`G.O.401`: `15.11.2017`, `G.O.180`: `01.10.2020`, `G.O.175`: `10.11.2022`, `G.O.145`: `23.11.2023`, `G.O.4`: `09.01.2025`, `G.O.7`: `20.01.2025`, `G.O.20`: `04.02.2025`), though their primary operative texts remain missing.
   - **Authorization Guard:** Technical validation complete; legal rules remain `INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS` and `WP14-03` stays `PENDING_SEPARATE_AUTHORIZATION`.
2. **`INC02-GO-4` & `INC02-GO-273` (Digital-Native Editions Inquiry) — `PROVISIONAL` (`PENDING_SEPARATE_AUTHORIZATION`):**
   - Official DTCP links (`Jan2025/20Jan2025/sBhuOlw2.pdf` and `Dec2025/21Dec2025/GGtecgmO.pdf`) downloaded cleanly (`1,062,382` B and `4,065,924` B) and proved **bit-for-bit identical** (`sha256: 54a0ebe4...` and `ad9bfac9...`) to the Stage 12A local scans (`15` and `17` image-only pages, `0` embedded text chars).
   - **Zero table transcription performed**; dual-reviewer visual transcription and adjudication remain deferred pending separate `WP14-03` authorization.
3. **Eight Bounded Non-Acquired Orders (`NOT_ACQUIRED`):**
   - `INC02-GO-401`, `180`, `175`, `145`, `7`: Absent from `dtcp.ap.gov.in` homepage and `/announcement/index.php`; `gos_circular.html` returns `HTTP 404`; `goir.ap.gov.in` returns a dynamic JS UI (`50,166` B, `0` static PDF links).
   - `INC02-REORG-186`, `187`, `188` (`02.04.2022`, AP Gazettes `485/486/487`): `guntur.ap.gov.in` failed HTTPS TLS verification (`CERTIFICATE_VERIFY_FAILED`, expired certificate; bypass prohibited); `goir.ap.gov.in` yielded `0` static PDFs; third-party mirrors strictly excluded.

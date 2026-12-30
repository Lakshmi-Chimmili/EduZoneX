# Stage 14 — Public Increment 02 Method Deviation Record (`CEN01_METHOD_DEVIATION`)

- **Audit ID:** `AUD-S14-INC02-01`
- **Audit Finding Code:** `AUDIT_FINDING: CEN01_METHOD_DEVIATION` (`AUD-INC02-F01`, Severity: `MODERATE`)
- **Affected Target:** `INC02-CEN-01` (`DH_2011_2817_PART_A_DCHB_GUNTUR.pdf`)
- **Affected Criterion:** `STAGE14-INC02-PROP-02` / [Stage14_Inc02_Acceptance_Criteria.csv](file:///C:/Guntur_School_Research/11_Stage14_Design/Public_Increment_02_Proposal/Stage14_Inc02_Acceptance_Criteria.csv) — Criterion `INC02-AC-02`
- **Audit Date (UTC):** `2026-12-11T16:25:52.274710+00:00`

---

## 1. Nature of the Method Deviation

`INC02-AC-02` requires ORGI Census acquisitions (`INC02-CEN-01` & `INC02-CEN-03`) to verify:
1. Official `censusindia.gov.in` URL;
2. **`HTTP 206 Partial Content` Range response**, exact **`Content-Range` bounds/totals**, and **resume chunk integrity**;
3. Exact final file size (`28,526,480` B for `INC02-CEN-01`), final SHA-256 parity, original identity preservation, and mandatory `QUARANTINED` retention (`DEMAND_USE_PROHIBITED = True`).

**Observed Execution Deviation:**
- Existing execution logs (`INC02_Census_HTTP_Validation_Log.csv` rows `CEN-LOG-01`, `CEN-LOG-03`, and scratch `inc02_census_chunk_log.csv`) record that although `censusindia.gov.in` advertises `Accept-Ranges: bytes`, byte-range `HTTP 206` requests (`bytes=0-1048575`) returned an off-by-one server `Content-Length: 1048575` against `Content-Range: bytes 0-1048575/28526480` and dropped TCP sockets around `767,800` B (`INC02-CEN-01`) / `777,853` B (`INC02-CEN-03`).
- Consequently, execution discarded the failed range attempt and retrieved `INC02-CEN-01` via a **fresh full-stream `HTTP 200 GET`** (`28,526,480 / 28,526,480` B in `162.92s` at `170.99 KB/s`).
- Because `INC02_Source_Validation_Report.md` and `INC02_Completion_Report.md` reported the `HTTP 200` substitution factually without emitting a formal deviation record against `INC02-AC-02`, the audit classifies this explicitly as `CEN01_METHOD_DEVIATION`.

---

## 2. Eight-Point Independent Audit Verification

| Check | Requirement | Audit Verification Basis | Observed Result |
|---:|---|---|---|
| 1 | Original HTTP `206` attempts failed as reported | Existing execution logs (`CEN-LOG-01`, `CEN-LOG-03`, `inc02_census_chunk_log.csv`) | **Confirmed from existing logs** (`Short chunk 767800 != 1048576` & `777853 != 1048576`; off-by-one `Content-Length: 1048575`; not re-probed live under read-only audit) |
| 2 | Subsequent `HTTP 200` response was a complete, fresh full-file transfer | Receipt JSON + `INC02_Census_HTTP_Validation_Log.csv` (`CEN-LOG-02`) + binary PDF inspection | **Verified**: Receipt records `HTTP 200`, `162.92s`; PDF on disk contains exact `1` `%PDF-1.6` header signature and `28,526,480` B |
| 3 | Exact `Content-Length` header on `HTTP 200` response | Receipt JSON (`expected_bytes_header: 28526480`) + `CEN-LOG-02` | **Verified** (`28,526,480`) |
| 4 | Received file size is exactly `28,526,480` bytes | Direct filesystem measurement | **Verified on disk** (`28,526,480` B) |
| 5 | SHA-256 matches raw intake manifest and receipt | Independent `hashlib.sha256` computation | **Verified on disk** (`b85b663d732da8d29ed44920f852f0c3728866500c38ea41e9f0ad9eeda4c7ca`) |
| 6 | File opens and PDF structure is readable | Independent `pypdf.PdfReader` traversal | **Verified on disk** (`1,014` pages, `%%EOF` tail intact, `944` searchable pages / `70` non-text pages, `1,571,443` extracted chars) |
| 7 | No partial file appended to or incorporated into final file | Direct binary + `_tmp` directory inspection | **Verified on disk** (`%PDF-` count = `1`, size matches `Content-Length` to the byte, `_tmp` contains `0` files) |
| 8 | Original HTTP `206` failure and HTTP `200` transfer retained in validation log | Direct review of Increment 02 deliverables | **Verified** in `INC02_Census_HTTP_Validation_Log.csv`, `INC02_Acquisition_Register.csv`, `INC02-ISS-01`, and `INC02_Source_Validation_Report.md` |

---

## 3. Criterion & Governance Disposition

- **`INC02-AC-02` (HTTP `206` Range & `Content-Range` Sub-Criterion):** **`NOT PASSED / METHOD_DEVIATION`** (do NOT mark the HTTP `206` acceptance criterion as passed; do NOT silently alter PROP-02).
- **Technical Artifact Integrity (`INC02_CEN_01`):** **100% Bit-Verified & Preserved Unchanged** (`28,526,480` B, `1,014` pages).
- **Mandatory Governance Lock:** **`QUARANTINED`** (`DEMAND_USE_PROHIBITED = True`; covers undivided 2011 Guntur only; `79,959` discrepancy remains `UNRESOLVED`).
- **Recommended Supervisor Action (`DEC-S14-INC02-DEV-01`):** Issue a controlled supervisor decision accepting `INC02_CEN_01` *by documented HTTP 200 fallback exception* (`ACCEPTED_WITH_DEVIATION`) into reference-reconciliation custody (remaining `QUARANTINED`), while leaving PROP-02 criterion `INC02-AC-02` unamended in the frozen design archive and retaining `INC02-CEN-03` as `NOT_ACQUIRED`.

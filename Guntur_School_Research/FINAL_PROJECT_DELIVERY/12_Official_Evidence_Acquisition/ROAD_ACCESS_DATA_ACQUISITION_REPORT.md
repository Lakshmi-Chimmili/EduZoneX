# Road Access, Legal Right-of-Way & Utility Infrastructure Acquisition Report (OEA-INF-01, OEA-INF-02)

- **Scope:** Separating geometric centerline intersections (`d_min = 0 m`) from legally verified public Right-of-Way (`ROW`) widths (`APBR Rule 54 / Table 17 & 18` pending `WP14-03`) and municipal drinking water, power, and sanitation serviceability.

## 1. Existing Stage 13 Baseline vs Missing Legal Evidence

1. **Unmerged Centerlines (`OEA-INF-01` — `REQUEST_DRAFT_READY`, `PROVISIONAL_OFFICIAL`):**
   - Local workspace holds **three unmerged road layers**: APSDMA, APSAC Village Transport System (VTS), and OMMAS/PMGSY.
   - Across `243,931` cells, these three centerlines show **`262.69 m`** mean inter-source nearest-distance spread (`road_poly_source_spread_m`).
   - All `37,183` baseline `SYM-R06 VAR-A` cells (`100%`) satisfy `d_min = 0 m` on at least one centerline (`8,802` intersect all three), which proves **pixel geometry overlap only** — NOT legal public access, paved width compliance, or non-encroachment on carriageways/footpaths.
2. **Missing Utility Serviceability (`OEA-INF-02` — `REQUEST_DRAFT_READY`, `UNAVAILABLE`):**
   - `0%` municipal/rural utility network data is currently verified for electricity feeder proximity (`APCPDCL`), safe drinking water (`RWS&S / GMC`), or stormwater/sewer drainage.

## 2. Official Acquisition Plan (`DEPT-01`, `DEPT-03`, `DEPT-12`)

- **Legal ROW Widths (*Donka* / Cart-Track / R&B / PR Classification):** Included in [LTR_01_AP_Survey_Settlements_Land_Records.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_01_AP_Survey_Settlements_Land_Records.md) (FMB *Donka* widths) and [LTR_12_Planning_APCRDA_DTCP_Utilities_SoI.md](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/INSTITUTIONAL_DATA_REQUEST_LETTERS/LTR_12_Planning_APCRDA_DTCP_Utilities_SoI.md) (Master Plan road hierarchy & R&B/PR ROW + `APCPDCL / RWS&S / GMC` utility feasibility confirmations).
- **Methodological Guard:** Existing centerlines remain strictly unmerged inside WebGIS (`server.py` serves three independent GeoJSON overlays and reports three independent distances in `/api/cell`).

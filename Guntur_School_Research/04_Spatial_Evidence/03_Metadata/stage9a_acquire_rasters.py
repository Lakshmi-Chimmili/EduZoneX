"""
Stage 9A - Raster Spatial Data Acquisition Script (Strictly Read-Only on Sources & Stage 7 Data)
Streams verified open-access GeoTIFFs and regional GHSL ZIP tiles into
04_Spatial_Evidence/01_Raw_Downloads/rasters/ without altering downloaded originals.
"""
import hashlib
import json
import ssl
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence")
RAW_RAS_DIR = BASE_DIR / "01_Raw_Downloads" / "rasters"
META_DIR = BASE_DIR / "03_Metadata"
RAW_RAS_DIR.mkdir(parents=True, exist_ok=True)
META_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

RASTER_TARGETS = [
    {
        "id": "R1_esa_worldcover_2021_10m_N15E078",
        "category": "E. Land-Use and Land-Cover",
        "org": "European Space Agency (ESA) / VITO",
        "url": "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N15E078_Map.tif",
        "filename": "ESA_WorldCover_10m_2021_v200_N15E078_Map.tif",
        "vintage": "2021 (v200)",
        "licence": "CC BY 4.0",
    },
    {
        "id": "R4_worldpop_ind_2020_1km",
        "category": "C. Population and Settlement (Modelled)",
        "org": "WorldPop (University of Southampton)",
        "url": "https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/2020/IND/ind_ppp_2020_1km_Aggregated.tif",
        "filename": "ind_ppp_2020_1km_Aggregated.tif",
        "vintage": "2020",
        "licence": "CC BY 4.0",
    },
    {
        "id": "R5_worldpop_ind_2025_1km_R2025A",
        "category": "C. Population and Settlement (Modelled)",
        "org": "WorldPop (University of Southampton, Global2 R2025A)",
        "url": "https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/IND/v1/1km_ua/constrained/ind_pop_2025_CN_1km_R2025A_UA_v1.tif",
        "filename": "ind_pop_2025_CN_1km_R2025A_UA_v1.tif",
        "vintage": "2025 (R2025A constrained)",
        "licence": "CC BY 4.0",
    },
    {
        "id": "R2_ghsl_pop_e2025_100m_R7_C26",
        "category": "C. Population and Settlement (Modelled)",
        "org": "European Commission JRC (GHSL R2023A)",
        "url": "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2025_GLOBE_R2023A_54009_100/V1-0/tiles/GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R7_C26.zip",
        "filename": "GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R7_C26.zip",
        "vintage": "Epoch 2025 (R2023A)",
        "licence": "EC Open Data Reuse (CC BY 4.0)",
    },
    {
        "id": "R3_ghsl_pop_e2025_100m_R8_C26",
        "category": "C. Population and Settlement (Modelled)",
        "org": "European Commission JRC (GHSL R2023A)",
        "url": "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2025_GLOBE_R2023A_54009_100/V1-0/tiles/GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R8_C26.zip",
        "filename": "GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R8_C26.zip",
        "vintage": "Epoch 2025 (R2023A)",
        "licence": "EC Open Data Reuse (CC BY 4.0)",
    },
]

log = {
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "rasters": [],
    "deferred_or_documented": [
        {
            "id": "R_DEFERRED_worldpop_2020_100m_full_india",
            "url": "https://data.worldpop.org/GIS/Population/Global_2000_2020/2020/IND/ind_ppp_2020.tif",
            "size_bytes": 1844139160,
            "reason": "Full India 100m GeoTIFF is 1.84 GB and server returned 'Range downloading not supported' during /vsicurl/ partial-window test. Acquired 1km WorldPop 2020 & 2025 plus full 100m GHSL E2025 regional tiles instead.",
        }
    ],
}

for tgt in RASTER_TARGETS:
    out_file = RAW_RAS_DIR / tgt["filename"]
    tmp_file = RAW_RAS_DIR / (tgt["filename"] + ".part")
    if tmp_file.exists():
        tmp_file.unlink()
    # Check expected Content-Length via HEAD before deciding whether existing file is complete
    expected_head = None
    try:
        hreq = urllib.request.Request(tgt["url"], method="HEAD", headers={"User-Agent": "GunturSchoolResearchStage9A/1.0"})
        with urllib.request.urlopen(hreq, context=CTX, timeout=25) as hr:
            if hr.headers.get("Content-Length"):
                expected_head = int(hr.headers.get("Content-Length"))
    except Exception:
        pass
    if out_file.exists() and (expected_head is None or out_file.stat().st_size == expected_head):
        data_hash = hashlib.sha256()
        with open(out_file, "rb") as f:
            for blk in iter(lambda: f.read(1024 * 1024), b""):
                data_hash.update(blk)
        rec = {
            **tgt,
            "status": "OK",
            "expected_bytes": expected_head or out_file.stat().st_size,
            "size_bytes": out_file.stat().st_size,
            "sha256": data_hash.hexdigest(),
            "download_utc": datetime.fromtimestamp(out_file.stat().st_mtime, tz=timezone.utc).isoformat(),
            "elapsed_s": 0.0,
        }
        log["rasters"].append(rec)
        print(f"VERIFIED existing {out_file.name}: {rec['size_bytes']:,} bytes", flush=True)
        continue
    if out_file.exists() and expected_head and out_file.stat().st_size != expected_head:
        print(f"RE-DOWNLOADING incomplete {out_file.name}: {out_file.stat().st_size} != {expected_head}", flush=True)
        out_file.unlink()

    t0 = time.time()
    print(f"STARTING {tgt['filename']}...", flush=True)
    last_err = None
    done_ok = False
    for attempt in range(1, 3):
        try:
            req = urllib.request.Request(tgt["url"], headers={"User-Agent": "GunturSchoolResearchStage9A/1.0"})
            h = hashlib.sha256()
            total = 0
            with urllib.request.urlopen(req, context=CTX, timeout=45) as r, open(tmp_file, "wb") as f:
                expected = r.headers.get("Content-Length") or expected_head
                while True:
                    chunk = r.read(256 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)
                    h.update(chunk)
                    total += len(chunk)
            if expected and total != int(expected):
                raise RuntimeError(f"Truncated stream on attempt {attempt}: got {total} of {expected} bytes")
            tmp_file.replace(out_file)
            rec = {
                **tgt,
                "status": "OK",
                "expected_bytes": int(expected) if expected else None,
                "size_bytes": total,
                "sha256": h.hexdigest(),
                "download_utc": datetime.now(timezone.utc).isoformat(),
                "elapsed_s": round(time.time() - t0, 2),
            }
            log["rasters"].append(rec)
            print(f"OK {tgt['filename']}: {total:,} bytes ({rec['elapsed_s']}s)", flush=True)
            done_ok = True
            break
        except Exception as e:
            last_err = e
            if tmp_file.exists():
                tmp_file.unlink()
            print(f"  Attempt {attempt} failed for {tgt['filename']}: {e}", flush=True)
            time.sleep(2)
    if not done_ok:
        rec = {**tgt, "status": "ERROR", "error": str(last_err), "download_utc": datetime.now(timezone.utc).isoformat()}
        log["rasters"].append(rec)
        print(f"ERR {tgt['filename']}: {last_err}", flush=True)

log["finished_utc"] = datetime.now(timezone.utc).isoformat()
(META_DIR / "stage9a_raster_acquisition_log.json").write_text(
    json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("DONE raster acquisition.")

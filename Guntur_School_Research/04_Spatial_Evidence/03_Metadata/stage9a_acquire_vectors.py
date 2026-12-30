"""
Stage 9A - Vector Spatial Data Acquisition Script (Strictly Read-Only on Source Portals & Stage 7 Data)
Downloads priority vector datasets into 04_Spatial_Evidence/01_Raw_Downloads/vectors/
using objectIds batching so ArcGIS 10.61 and 10.91 services never miss or truncate rows.
"""
import hashlib
import json
import ssl
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence")
RAW_VEC_DIR = BASE_DIR / "01_Raw_Downloads" / "vectors"
RAW_WMS_DIR = BASE_DIR / "01_Raw_Downloads" / "wms"
META_DIR = BASE_DIR / "03_Metadata"
RAW_VEC_DIR.mkdir(parents=True, exist_ok=True)
RAW_WMS_DIR.mkdir(parents=True, exist_ok=True)
META_DIR.mkdir(parents=True, exist_ok=True)

# Stage 7 Guntur District dissolved boundary WGS84 bbox [80.12133, 15.98086, 80.80393, 16.59101]
GUNTUR_BBOX_4326 = "80.12133,15.98086,80.80393,16.59101"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def http_get(url: str, data: bytes | None = None, timeout: int = 60):
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "GunturSchoolResearchStage9A/1.0", "Accept": "*/*"},
    )
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as resp:
        return resp.status, dict(resp.headers), resp.read()


def http_json(url: str, post_params: dict | None = None, timeout: int = 60) -> dict:
    data = urllib.parse.urlencode(post_params).encode("utf-8") if post_params else None
    _, _, raw = http_get(url, data=data, timeout=timeout)
    return json.loads(raw.decode("utf-8", errors="replace"))


VECTOR_TARGETS = [
    # Cat A: School Locations
    {
        "id": "A_apsdma_schools_lgd506",
        "category": "A. School Locations",
        "org": "APSDMA",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Education/FeatureServer/4",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 500,
    },
    # Extra check: points inside Guntur bbox to see if any Guntur school lacks district_lgd=506
    {
        "id": "A_apsdma_schools_bbox_all",
        "category": "A. School Locations (BBox Coverage Check)",
        "org": "APSDMA",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Education/FeatureServer/4",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 500,
    },
    # Cat B: Roads
    {
        "id": "B_apsdma_road_network_lgd506",
        "category": "B. Road Network",
        "org": "APSDMA",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Transport/FeatureServer/17",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 500,
    },
    {
        "id": "B_apsac_vts_ap_road_bbox",
        "category": "B. Road Network",
        "org": "APSAC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/TRANSPORT/vts_ap_road/MapServer/0",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 500,
    },
    {
        "id": "B_apsac_pmgsy_road_drrp_bbox",
        "category": "B. Road Network",
        "org": "APSAC / PMGSY",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/project_pmgsy/project_pmgsy_layers/MapServer/0",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 500,
    },
    # Cat C: Population & Settlement
    {
        "id": "C_apsdma_pop_mandal_lgd506",
        "category": "C. Population & Settlement",
        "org": "APSDMA / Census 2011",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Demographics/FeatureServer/7",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 50,
    },
    {
        "id": "C_apsdma_pop_village_lgd506",
        "category": "C. Population & Settlement",
        "org": "APSDMA / Census 2011",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Demographics/FeatureServer/8",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 100,
    },
    # Cat D: Environmental Constraints
    {
        "id": "D_apsac_hydro_river_bbox",
        "category": "D. Environmental Constraints",
        "org": "APSAC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/HYDROLOGY/hydrology_final_ap/MapServer/6",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 10,
    },
    {
        "id": "D_apsac_hydro_canals_bbox",
        "category": "D. Environmental Constraints",
        "org": "APSAC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/HYDROLOGY/hydrology_final_ap/MapServer/8",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 50,
    },
    {
        "id": "D_apsac_hydro_stream_bbox",
        "category": "D. Environmental Constraints",
        "org": "APSAC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/HYDROLOGY/hydrology_final_ap/MapServer/12",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 500,
    },
    {
        "id": "D_apsac_hydro_tanks_data_bbox",
        "category": "D. Environmental Constraints",
        "org": "APSAC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/HYDROLOGY/hydrology_final_ap/MapServer/14",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 200,
    },
    {
        "id": "D_apsac_hydro_tanks_nodata_bbox",
        "category": "D. Environmental Constraints",
        "org": "APSAC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/HYDROLOGY/hydrology_final_ap/MapServer/15",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 500,
    },
    {
        "id": "D_apsdma_reserve_forest_lgd506",
        "category": "D. Environmental Constraints",
        "org": "APSDMA / AP Forest Dept",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Landuse/FeatureServer/11",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 50,
    },
    {
        "id": "D_apsdma_krishna_flood_lgd506",
        "category": "D. Environmental Constraints",
        "org": "APSDMA",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Hazard/FeatureServer/18",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 100,
    },
    {
        "id": "D_apsdma_flood_zones_lgd506",
        "category": "D. Environmental Constraints",
        "org": "APSDMA",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Hazard/FeatureServer/12",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 50,
    },
    # Cat E: LULC
    {
        "id": "E_apsac_sis_dp_lulc_10k_bbox",
        "category": "E. Land-Use and Land-Cover",
        "org": "APSAC / NRSC",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/LANDUSE/ap_sis_dp_lulc_10k/MapServer/0",
        "where": "1=1",
        "use_bbox": True,
        "out_sr": "4326",
        "batch_size": 500,
    },
    {
        "id": "E_apsdma_lulc_2015_16_lgd506",
        "category": "E. Land-Use and Land-Cover",
        "org": "APSDMA / NRSC",
        "service_url": "https://apsdmagis.ap.gov.in/gisserver/rest/services/Hosted/NP_Landuse/FeatureServer/8",
        "where": "district_lgd=506",
        "use_bbox": False,
        "out_sr": "4326",
        "batch_size": 500,
    },
    # Cat F: Government Land Polygons (Guntur & Pedakakani ULB only)
    {
        "id": "F_apsac_guntur_ulb_govt_lands",
        "category": "F. Government-Land Polygons",
        "org": "APSAC / MAUD",
        "service_url": "https://apsac.ap.gov.in/gisserver/rest/services/MAUD_ULB/Vector_Data1/MapServer/3",
        "where": "1=1",
        "use_bbox": False,
        "out_sr": "32644",
        "batch_size": 500,
    },
]

TOKEN_GATED_TESTS = [
    ("APSDMA_Flood_Folder", "https://apsdmagis.ap.gov.in/gisserver/rest/services/Flood?f=json"),
    ("APSDMA_APSDMA2025_Folder", "https://apsdmagis.ap.gov.in/gisserver/rest/services/APSDMA2025?f=json"),
    ("APSAC_PROTECTED_Folder", "https://apsac.ap.gov.in/gisserver/rest/services/PROTECTED?f=json"),
]

acquisition_log = {
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "vectors": [],
    "token_gated_checks": [],
    "wms_checks": [],
}

for tgt in VECTOR_TARGETS:
    tid = tgt["id"]
    out_file = RAW_VEC_DIR / f"{tid}.esrijson"
    meta_file = RAW_VEC_DIR / f"{tid}.meta.json"
    if out_file.exists():
        print(f"SKIP existing {out_file.name}")
        continue

    t0 = time.time()
    surl = tgt["service_url"]
    try:
        layer_meta = http_json(surl + "?f=json")
        query_url = surl + "/query"
        base_params = {"where": tgt["where"], "f": "json"}
        if tgt["use_bbox"]:
            base_params.update({
                "geometry": GUNTUR_BBOX_4326,
                "geometryType": "esriGeometryEnvelope",
                "inSR": "4326",
                "spatialRel": "esriSpatialRelIntersects",
            })

        id_res = http_json(query_url, post_params={**base_params, "returnIdsOnly": "true"})
        obj_ids = sorted(id_res.get("objectIds") or [])
        id_field = id_res.get("objectIdFieldName", "objectid")

        all_features = []
        template_hdr = None
        bs = tgt["batch_size"]
        for i in range(0, len(obj_ids), bs):
            chunk = obj_ids[i : i + bs]
            q_params = {
                "objectIds": ",".join(str(x) for x in chunk),
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": tgt["out_sr"],
                "f": "json",
            }
            res = http_json(query_url, post_params=q_params, timeout=90)
            if "error" in res:
                raise RuntimeError(f"ArcGIS error in chunk {i}: {res['error']}")
            if template_hdr is None:
                template_hdr = {k: v for k, v in res.items() if k != "features"}
            feats = res.get("features") or []
            all_features.extend(feats)

        payload = dict(template_hdr or {})
        payload["features"] = all_features
        raw_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        out_file.write_bytes(raw_bytes)
        sha256 = hashlib.sha256(raw_bytes).hexdigest()

        rec = {
            "id": tid,
            "category": tgt["category"],
            "org": tgt["org"],
            "service_url": surl,
            "layer_name": layer_meta.get("name"),
            "where": tgt["where"],
            "use_bbox": tgt["use_bbox"],
            "out_sr": tgt["out_sr"],
            "id_count_reported": len(obj_ids),
            "features_downloaded": len(all_features),
            "filename": out_file.name,
            "size_bytes": len(raw_bytes),
            "sha256": sha256,
            "download_utc": datetime.now(timezone.utc).isoformat(),
            "elapsed_s": round(time.time() - t0, 2),
            "status": "OK",
        }
        meta_file.write_text(json.dumps({"acquisition": rec, "layer_metadata": layer_meta}, indent=2, ensure_ascii=False), encoding="utf-8")
        acquisition_log["vectors"].append(rec)
        print(f"OK {tid}: {len(all_features)}/{len(obj_ids)} features, {len(raw_bytes):,} bytes ({rec['elapsed_s']}s)")
    except Exception as e:
        rec = {
            "id": tid,
            "category": tgt["category"],
            "service_url": surl,
            "status": "ERROR",
            "error": str(e),
            "download_utc": datetime.now(timezone.utc).isoformat(),
        }
        acquisition_log["vectors"].append(rec)
        print(f"ERR {tid}: {e}")

# Token-gated checks (strictly no bypass)
for name, url in TOKEN_GATED_TESTS:
    try:
        res = http_json(url)
        acquisition_log["token_gated_checks"].append({"name": name, "url": url, "response": res})
        print(f"AUTH_CHECK {name}: {res}")
    except Exception as e:
        acquisition_log["token_gated_checks"].append({"name": name, "url": url, "error": str(e)})

# Bhuvan WMS sample imagery check & metadata archive
wms_tests = [
    ("bhuvan_cadastral_guntur_sample.png", "https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=cadastral_guntur&STYLES=&SRS=EPSG:4326&BBOX=80.40,16.25,80.50,16.35&WIDTH=512&HEIGHT=512&FORMAT=image/png"),
]
for fn, u in wms_tests:
    p = RAW_WMS_DIR / fn
    if not p.exists():
        try:
            st, hdrs, body = http_get(u, timeout=30)
            p.write_bytes(body)
            acquisition_log["wms_checks"].append({
                "filename": fn,
                "url": u,
                "status": st,
                "content_type": hdrs.get("Content-Type"),
                "size_bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "is_png": body[:8] == b"\x89PNG\r\n\x1a\n",
            })
            print(f"WMS OK {fn}: {len(body)} bytes")
        except Exception as e:
            acquisition_log["wms_checks"].append({"filename": fn, "url": u, "error": str(e)})

acquisition_log["finished_utc"] = datetime.now(timezone.utc).isoformat()
(META_DIR / "stage9a_vector_acquisition_log.json").write_text(
    json.dumps(acquisition_log, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("DONE vector acquisition.")

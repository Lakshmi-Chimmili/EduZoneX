"""
Stage 10 - Step 1: Audit LULC 418,454.5057 ha feature-area sum, overlaps, clipping,
Census fields requiring DCHB/PCA verification, and local DEM availability.
Strictly READ-ONLY against Stage 7, Stage 9A, and Stage 9B v2 files.
"""
import json
from pathlib import Path
import geopandas as gpd
import pandas as pd

BASE_10 = Path(r"C:\Guntur_School_Research\06_Stage10_Features\v1")
for sub in ["01_Feature_GPKG", "02_Feature_Tables", "03_Scripts_and_Metadata", "04_Reports"]:
    (BASE_10 / sub).mkdir(parents=True, exist_ok=True)

GPKG_9B = Path(r"C:\Guntur_School_Research\05_Stage9B_Prepared\v2\01_Repaired_Constraints_GPKG\Guntur_Stage9B_Prepared.gpkg")
dist_18 = gpd.read_file(GPKG_9B, layer="ref_district_boundary_18")
dist_geom = dist_18.geometry.union_all()
dist_area_ha = float(dist_geom.area / 10000.0)

# 1. Audit LULC 10K (lulc_apsac_sisdp_10k_repaired) & LULC 50K (lulc_apsdma_50k_2015_16_repaired)
out = {"district_dissolved_area_ha": round(dist_area_ha, 4), "lulc_audits": {}}

for lyr, cls_col in [("lulc_apsac_sisdp_10k_repaired", "dscr1"), ("lulc_apsdma_50k_2015_16_repaired", "level1_nam")]:
    gdf = gpd.read_file(GPKG_9B, layer=lyr)
    unclipped_sum_ha = float(gdf.geometry.area.sum() / 10000.0)
    unclipped_union_ha = float(gdf.geometry.union_all().area / 10000.0)

    # Check exact geometry/attribute duplicates
    dup_geom = int(gdf.geometry.apply(lambda g: g.wkb).duplicated().sum())
    dup_oid = int(gdf["objectid"].duplicated().sum()) if "objectid" in gdf.columns else 0
    attr_cols = [c for c in gdf.columns if c not in ("geometry", "stage9b_geom_repaired")]
    dup_attr_no_oid = int(gdf[[c for c in attr_cols if c != "objectid"]].duplicated().sum())

    # Clip to Guntur 18-mandal dissolved boundary
    clipped = gpd.clip(gdf, dist_18)
    clipped_sum_ha = float(clipped.geometry.area.sum() / 10000.0)
    clipped_union_ha = float(clipped.geometry.union_all().area / 10000.0)
    overlap_excess_ha = clipped_sum_ha - clipped_union_ha

    # Check pairwise overlaps inside clipped (> 1 m2)
    sidx = clipped.sindex
    geoms = clipped.geometry.tolist()
    ov_count = 0
    for i, g in enumerate(geoms):
        for j in sidx.intersection(g.bounds):
            if j <= i:
                continue
            inter_a = g.intersection(geoms[j]).area
            if inter_a > 1.0:
                ov_count += 1

    # Area by class (unclipped vs clipped to Guntur)
    clipped["clip_ha"] = clipped.geometry.area / 10000.0
    gdf["unclip_ha"] = gdf.geometry.area / 10000.0
    cls_unclip = gdf.groupby(cls_col, dropna=False)["unclip_ha"].sum().round(4).to_dict()
    cls_clip = clipped.groupby(cls_col, dropna=False)["clip_ha"].sum().round(4).to_dict()

    # Boundary spillover: features extending beyond Guntur boundary
    outside_ha = unclipped_sum_ha - clipped_sum_ha
    spillover_feats = int((~gdf.geometry.within(dist_geom)).sum())

    out["lulc_audits"][lyr] = {
        "feature_count_intersecting": len(gdf),
        "feature_count_after_clip": len(clipped),
        "features_extending_outside_boundary": spillover_feats,
        "unclipped_feature_area_sum_ha": round(unclipped_sum_ha, 4),
        "unclipped_dissolved_union_ha": round(unclipped_union_ha, 4),
        "outside_boundary_spillover_ha": round(outside_ha, 4),
        "clipped_to_guntur_feature_area_sum_ha": round(clipped_sum_ha, 4),
        "clipped_to_guntur_dissolved_union_ha": round(clipped_union_ha, 4),
        "clipped_coverage_pct_of_district": round(100.0 * clipped_union_ha / dist_area_ha, 4),
        "uncovered_gap_ha": round(dist_area_ha - clipped_union_ha, 4),
        "internal_overlap_excess_ha": round(overlap_excess_ha, 4),
        "pairwise_overlap_gt_1m2_count": ov_count,
        "duplicate_geom_count": dup_geom,
        "duplicate_objectid_count": dup_oid,
        "duplicate_thematic_attr_count": dup_attr_no_oid,
        "area_by_class_unclipped_ha": cls_unclip,
        "area_by_class_clipped_ha": cls_clip,
    }

# 2. Check for any DEM files across C:\Guntur_School_Research
dem_hits = []
for p in Path(r"C:\Guntur_School_Research").rglob("*"):
    if p.is_file() and any(k in p.name.lower() for k in ("dem", "srtm", "elev", "slope", "aster", "alos", "cartosat")):
        dem_hits.append(str(p))
out["local_dem_files_found"] = dem_hits

# 3. Inspect Census mandal & village fields requiring DCHB/PCA comparison
pop_m = gpd.read_file(GPKG_9B, layer="pop_census2011_mandal_flagged")
pop_v = gpd.read_file(GPKG_9B, layer="pop_census2011_village_repaired")
out["census_mandal_fields"] = [c for c in pop_m.columns if c != "geometry"]
out["census_village_fields"] = [c for c in pop_v.columns if c != "geometry"]
out["census_flagged_mandals"] = pop_m[pop_m["census_mandal_anomaly_flag"] != "NONE"][["mandal", "mandalcode2011_legacy", "lgd_code_mandal_legacy", "total_number_household", "total_population", "census_mandal_anomaly_flag"]].to_dict(orient="records")
out["census_flagged_villages_count"] = int((pop_v["census_row_anomaly_flag"] != "NONE").sum())
out["census_flagged_villages_breakdown"] = pop_v["census_row_anomaly_flag"].value_counts().to_dict()

audit_path = BASE_10 / "03_Scripts_and_Metadata" / "stage10_prelim_audit.json"
audit_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("WROTE", audit_path)
for k, v in out["lulc_audits"].items():
    print(k, "-> unclipped:", v["unclipped_feature_area_sum_ha"], "| clipped_sum:", v["clipped_to_guntur_feature_area_sum_ha"], "| clipped_union:", v["clipped_to_guntur_dissolved_union_ha"], "| overlap_excess:", v["internal_overlap_excess_ha"], "| ov_pairs:", v["pairwise_overlap_gt_1m2_count"], "| cov_pct:", v["clipped_coverage_pct_of_district"])
print("DEM files:", dem_hits)

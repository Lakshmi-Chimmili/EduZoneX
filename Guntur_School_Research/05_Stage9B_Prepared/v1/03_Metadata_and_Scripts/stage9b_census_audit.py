"""
Stage 9B - Step 1: Forensic Audit of Census 2011 Mandal vs Village Population Discrepancy
Strictly READ-ONLY against Stage 7 & Stage 9A files.
"""
import json
from pathlib import Path
import geopandas as gpd
import pandas as pd

BASE_9B = Path(r"C:\Guntur_School_Research\05_Stage9B_Prepared\v1")
for sub in ["01_Repaired_Constraints_GPKG", "02_Rasters_Audit", "03_Metadata_and_Scripts", "04_Reports"]:
    (BASE_9B / sub).mkdir(parents=True, exist_ok=True)

VAL_GPKG = Path(r"C:\Guntur_School_Research\04_Spatial_Evidence\02_Validated_Data\Guntur_Spatial_Evidence_Validated.gpkg")
STAGE7_GPKG = Path(r"C:\Guntur_School_Research\02_Processed_Data\v2_verified\Guntur_School_Analysis.gpkg")

mandals_18 = gpd.read_file(STAGE7_GPKG, layer="lgd_mandals_18")
pop_m = gpd.read_file(VAL_GPKG, layer="C_apsdma_pop_mandal_lgd506")
pop_v = gpd.read_file(VAL_GPKG, layer="C_apsdma_pop_village_lgd506")

# Clean invalid geom ONLY in memory for topological area/overlap checks
pop_v_clean = pop_v.copy()
pop_v_clean["geom_fixed"] = pop_v_clean.geometry.apply(lambda g: g.buffer(0) if not g.is_valid else g)

out = {
    "mandal_count": len(pop_m),
    "mandal_total_pop": int(pop_m["total_population"].sum()),
    "mandal_males_sum": int(pop_m["males"].sum()),
    "mandal_females_sum": int(pop_m["females"].sum()),
    "mandal_hh_sum": int(pop_m["total_number_household"].sum()),
    "mandal_source_table": pop_m["source_table"].value_counts(dropna=False).to_dict(),
    "village_count": len(pop_v),
    "village_total_pop": int(pop_v["tot_p"].sum()),
    "village_males_sum": int(pop_v["tot_m"].sum()),
    "village_females_sum": int(pop_v["tot_f"].sum()),
    "village_hh_sum": int(pop_v["no_hh"].sum()),
    "village_source_table": pop_v["source_table"].value_counts(dropna=False).to_dict(),
    "village_level_counts": pop_v["level"].value_counts(dropna=False).to_dict(),
    "village_tru_counts": pop_v["tru"].value_counts(dropna=False).to_dict(),
    "village_zero_pop_count": int((pop_v["tot_p"] == 0).sum()),
    "village_null_pop_count": int(pop_v["tot_p"].isna().sum()),
    "village_dup_town_villa": int(pop_v[pop_v["town_villa"] > 0]["town_villa"].duplicated().sum()),
    "village_dup_dmv_code": int(pop_v["dmv_code"].duplicated().sum()),
}

# Check mandal-level list (all 18 rows)
m_rows = pop_m[["mandal", "mandalcode", "mandalcode2011_legacy", "lgd_code_mandal_legacy", "revenue_division", "total_number_household", "total_population", "males", "females"]].copy()
m_rows["area_km2_utm"] = (pop_m.geometry.area / 1e6).round(3)

# Check centroid spatial join of villages to Stage 7 18 mandals + mandal polygons
v_cent = pop_v_clean.set_geometry("geom_fixed").copy()
v_cent["cent"] = v_cent.geometry.representative_point()
v_sj = gpd.sjoin(v_cent.set_geometry("cent"), mandals_18[["mandal_lgd", "mandal_name", "geometry"]], how="left", predicate="within")

v_by_spatial_mandal = v_sj.groupby(v_sj["mandal_name"].fillna("OUTSIDE_18"), dropna=False).agg(
    vill_count=("tot_p", "count"),
    vill_pop_sum=("tot_p", "sum"),
    vill_hh_sum=("no_hh", "sum"),
    vill_area_km2=("geom_fixed", lambda s: round(float(gpd.GeoSeries(s, crs="EPSG:32644").area.sum() / 1e6), 3)),
).reset_index()

v_by_dmname = pop_v.groupby("dmname", dropna=False).agg(
    vill_count=("tot_p", "count"),
    vill_pop_sum=("tot_p", "sum"),
    tru_types=("tru", lambda s: ",".join(sorted(set(str(x).strip() or "BLANK" for x in s)))),
).reset_index()

# Check polygon self-overlaps among the 229 village polygons (>1000 m2 overlap)
sidx = pop_v_clean.set_geometry("geom_fixed").sindex
ov_pairs = []
geoms = pop_v_clean["geom_fixed"].tolist()
for i, g in enumerate(geoms):
    for j in sidx.intersection(g.bounds):
        if j <= i:
            continue
        inter = g.intersection(geoms[j])
        if inter.area > 1000.0:  # > 0.1 ha
            ov_pairs.append({
                "i_idx": i, "i_name": pop_v.iloc[i]["dvname"], "i_dmname": pop_v.iloc[i]["dmname"], "i_pop": int(pop_v.iloc[i]["tot_p"]), "i_level": pop_v.iloc[i]["level"],
                "j_idx": j, "j_name": pop_v.iloc[j]["dvname"], "j_dmname": pop_v.iloc[j]["dmname"], "j_pop": int(pop_v.iloc[j]["tot_p"]), "j_level": pop_v.iloc[j]["level"],
                "overlap_ha": round(inter.area / 10000.0, 2),
            })

# Check total area of dissolved village polygons vs dissolved Stage 7 18 mandals & APSDMA 18 mandals
v_dissolved_km2 = round(float(gpd.GeoSeries(pop_v_clean["geom_fixed"], crs="EPSG:32644").union_all().area / 1e6), 3)
v_sum_area_km2 = round(float(gpd.GeoSeries(pop_v_clean["geom_fixed"], crs="EPSG:32644").area.sum() / 1e6), 3)
m_dissolved_km2 = round(float(pop_m.geometry.union_all().area / 1e6), 3)
s7_dissolved_km2 = round(float(mandals_18.geometry.union_all().area / 1e6), 3)

# Check village records outside Stage 7 18 mandals or with anomalous attributes (pop=0, blank level, duplicated town_villa, wards)
anom = pop_v[
    (pop_v["tot_p"] == 0) |
    (pop_v["level"].astype(str).str.strip() == "") |
    (pop_v["tru"].astype(str).str.strip() == "") |
    (pop_v["town_villa"].duplicated(keep=False) & (pop_v["town_villa"] > 0)) |
    (pop_v["dmv_code"].duplicated(keep=False))
][["objectid", "dname", "dmname", "dvname", "dmv_code", "town_villa", "ward", "level", "name", "tru", "no_hh", "tot_p", "tot_m", "tot_f"]].copy()
anom["spatial_mandal"] = v_sj.loc[anom.index, "mandal_name"].fillna("OUTSIDE_18").values
anom["area_km2"] = (pop_v_clean.loc[anom.index, "geom_fixed"].area / 1e6).round(3).values

# Also list all Urban rows in village dataset
urban_v = pop_v[pop_v["tru"].astype(str).str.strip() == "Urban"][["objectid", "dmname", "dvname", "dmv_code", "town_villa", "ward", "level", "name", "no_hh", "tot_p"]].copy()
urban_v["spatial_mandal"] = v_sj.loc[urban_v.index, "mandal_name"].fillna("OUTSIDE_18").values

# Side-by-side mandal comparison (normalizing APSDMA Guntur East / Guntur West vs dmname / spatial join)
# Check mandal names in pop_m vs mandals_18
comp_rows = []
for _, mr in m_rows.iterrows():
    mname = mr["mandal"]
    sp_match = v_by_spatial_mandal[v_by_spatial_mandal["mandal_name"] == mname]
    sp_pop = int(sp_match["vill_pop_sum"].iloc[0]) if len(sp_match) else 0
    sp_cnt = int(sp_match["vill_count"].iloc[0]) if len(sp_match) else 0
    comp_rows.append({
        "mandal": mname,
        "mandalcode2011": mr["mandalcode2011_legacy"],
        "mandal_lgd": mr["lgd_code_mandal_legacy"],
        "mandal_pop": int(mr["total_population"]),
        "mandal_hh": int(mr["total_number_household"]),
        "mandal_area_km2": float(mr["area_km2_utm"]),
        "spatial_village_count": sp_cnt,
        "spatial_village_pop_sum": sp_pop,
        "diff_vill_minus_mandal": sp_pop - int(mr["total_population"]),
    })

out.update({
    "areas_km2": {
        "stage7_18mandals_dissolved": s7_dissolved_km2,
        "apsdma_pop_mandal_dissolved": m_dissolved_km2,
        "apsdma_pop_village_sum_individual": v_sum_area_km2,
        "apsdma_pop_village_dissolved": v_dissolved_km2,
        "overlap_excess_area_km2": round(v_sum_area_km2 - v_dissolved_km2, 3),
    },
    "mandal_comparison": comp_rows,
    "village_by_dmname": v_by_dmname.to_dict(orient="records"),
    "village_overlap_pairs_gt_0.1ha": ov_pairs,
    "anomalous_village_rows": anom.to_dict(orient="records"),
    "urban_village_rows": urban_v.to_dict(orient="records"),
})

out_file = BASE_9B / "03_Metadata_and_Scripts" / "stage9b_census_audit.json"
out_file.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("WROTE", out_file)
print("Mandal sum:", out["mandal_total_pop"], "| Village sum:", out["village_total_pop"], "| Diff:", out["village_total_pop"] - out["mandal_total_pop"])
print("Areas:", out["areas_km2"])
print("Overlap pairs >0.1 ha:", len(ov_pairs))
print("Anomalous rows:", len(anom), "| Urban rows:", len(urban_v))

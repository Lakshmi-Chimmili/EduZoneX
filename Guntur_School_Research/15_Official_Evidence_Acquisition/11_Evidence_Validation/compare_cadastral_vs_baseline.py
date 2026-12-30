"""Post-Receipt Official Cadastral & Village Boundary Comparator against the Track-1 229-Village Analytical Baseline (Read-Only)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import geopandas as gpd
import pyproj

ROOT = Path(r"C:\Guntur_School_Research")
BASELINE_GPKG = ROOT / "05_Stage9B_Prepared/v2/01_Repaired_Constraints_GPKG/Guntur_Stage9B_Prepared.gpkg"
BASELINE_VILLAGE_LAYER = "pop_census2011_village_repaired"
BASELINE_UTM_KM2 = 2416.0565
BASELINE_GEOD_KM2 = 2417.7844
RIVER_LANKA_PATTERN = re.compile(r"(?:lanka|river|krishna|island|bed|canal|channel|drain|vanka|vagu|nadi)", re.I)


def compare_official_vs_229_baseline(
    official_gdf: gpd.GeoDataFrame,
    baseline_gdf: gpd.GeoDataFrame | None = None,
    name_col: str | None = None,
    class_col: str | None = None,
    mandal_col: str | None = None,
) -> dict[str, Any]:
    """Compare received official village/cadastral polygons against the immutable 229-village analytical boundary.

    Reports additions, omissions, internal overlaps, potential river/lanka tracts, and separate UTM vs WGS 84 geodesic
    area differences without altering Track-1 geometry or inferring ownership/availability/feasibility.
    """
    if baseline_gdf is None:
        baseline_gdf = gpd.read_file(BASELINE_GPKG, layer=BASELINE_VILLAGE_LAYER)

    base_32644 = baseline_gdf.to_crs("EPSG:32644") if str(baseline_gdf.crs) != "EPSG:32644" else baseline_gdf
    off_32644 = official_gdf.to_crs("EPSG:32644") if str(official_gdf.crs) != "EPSG:32644" else official_gdf
    off_4326 = official_gdf.to_crs("EPSG:4326") if str(official_gdf.crs) != "EPSG:4326" else official_gdf
    base_4326 = baseline_gdf.to_crs("EPSG:4326") if str(baseline_gdf.crs) != "EPSG:4326" else baseline_gdf

    geod = pyproj.Geod(ellps="WGS84")

    # 1. Internal overlaps within the received official dataset
    ov_pairs = 0
    ov_m2 = 0.0
    sidx = off_32644.sindex
    for i, geom in enumerate(off_32644.geometry):
        if geom is None or geom.is_empty or not geom.is_valid:
            continue
        for j in sidx.intersection(geom.bounds):
            if j <= i:
                continue
            other = off_32644.geometry.iloc[j]
            if other is None or other.is_empty or not other.is_valid:
                continue
            inter = geom.intersection(other)
            if inter.area > 0.01:
                ov_pairs += 1
                ov_m2 += float(inter.area)

    # 2. River / Lanka / Water-tract identification from name or classification attributes
    river_lanka_mask = off_32644.index.to_series().map(lambda _: False)
    for col in [c for c in (name_col, class_col) if c and c in off_32644.columns]:
        river_lanka_mask = river_lanka_mask | off_32644[col].astype(str).str.contains(RIVER_LANKA_PATTERN, na=False)
    river_lanka_rows = int(river_lanka_mask.sum())
    river_lanka_utm_km2 = round(float(off_32644.loc[river_lanka_mask, :].geometry.area.sum()) / 1e6, 4)

    # 3. Union comparisons (additions & omissions relative to immutable 229-village boundary)
    u_base_32644 = base_32644.geometry.union_all() if hasattr(base_32644.geometry, "union_all") else base_32644.geometry.unary_union
    u_off_32644 = off_32644.geometry.make_valid().union_all() if hasattr(off_32644.geometry, "union_all") else off_32644.geometry.make_valid().unary_union

    additions_geom = u_off_32644.difference(u_base_32644)
    omissions_geom = u_base_32644.difference(u_off_32644)

    additions_km2 = round(float(additions_geom.area) / 1e6, 4)
    omissions_km2 = round(float(omissions_geom.area) / 1e6, 4)

    # Geodesic union & sum areas
    off_geod_sum_km2 = round(sum(abs(geod.geometry_area_perimeter(g)[0]) for g in off_4326.geometry if g and not g.is_empty) / 1e6, 4)
    off_utm_sum_km2 = round(float(off_32644.geometry.area.sum()) / 1e6, 4)
    off_utm_union_km2 = round(float(u_off_32644.area) / 1e6, 4)

    u_off_4326 = gpd.GeoSeries([u_off_32644], crs="EPSG:32644").to_crs("EPSG:4326").iloc[0]
    off_geod_union_km2 = round(abs(geod.geometry_area_perimeter(u_off_4326)[0]) / 1e6, 4)

    base_utm_union_km2 = round(float(u_base_32644.area) / 1e6, 4)
    u_base_4326 = base_4326.geometry.union_all() if hasattr(base_4326.geometry, "union_all") else base_4326.geometry.unary_union
    base_geod_union_km2 = round(abs(geod.geometry_area_perimeter(u_base_4326)[0]) / 1e6, 4)

    # 4. Separate per-mandal breakdown if mandal_col supplied
    by_mandal: list[dict[str, Any]] = []
    if mandal_col and mandal_col in off_32644.columns:
        for m_val, grp in off_32644.groupby(mandal_col):
            grp_4326 = off_4326.loc[grp.index]
            m_utm = round(float(grp.geometry.area.sum()) / 1e6, 4)
            m_geod = round(sum(abs(geod.geometry_area_perimeter(g)[0]) for g in grp_4326.geometry if g and not g.is_empty) / 1e6, 4)
            by_mandal.append({"mandal": str(m_val), "features_n": int(len(grp)), "utm44n_km2": m_utm, "wgs84_geod_km2": m_geod})

    return {
        "baseline_229_feature_count": int(len(base_32644)),
        "baseline_229_utm44n_union_km2": base_utm_union_km2,
        "baseline_229_wgs84_geod_union_km2": base_geod_union_km2,
        "official_feature_count": int(len(off_32644)),
        "official_utm44n_sum_km2": off_utm_sum_km2,
        "official_utm44n_union_km2": off_utm_union_km2,
        "official_wgs84_geod_sum_km2": off_geod_sum_km2,
        "official_wgs84_geod_union_km2": off_geod_union_km2,
        "additions_outside_229_utm44n_km2": additions_km2,
        "omissions_inside_229_utm44n_km2": omissions_km2,
        "official_internal_overlap_pairs": ov_pairs,
        "official_internal_overlap_km2": round(ov_m2 / 1e6, 6),
        "river_lanka_tagged_features_n": river_lanka_rows,
        "river_lanka_tagged_utm44n_km2": river_lanka_utm_km2,
        "area_diff_vs_baseline_utm44n_km2": round(off_utm_union_km2 - base_utm_union_km2, 4),
        "area_diff_vs_baseline_geod_km2": round(off_geod_union_km2 - base_geod_union_km2, 4),
        "area_diff_vs_2447_profile_geod_km2": round(off_geod_union_km2 - 2447.0, 4),
        "area_diff_vs_2443_summary_geod_km2": round(off_geod_union_km2 - 2443.0, 4),
        "by_mandal_summary": by_mandal,
        "legal_and_ownership_inference": "NONE_PROHIBITED",
    }

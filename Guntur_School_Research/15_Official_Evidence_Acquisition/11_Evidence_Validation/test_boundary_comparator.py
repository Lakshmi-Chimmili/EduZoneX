"""Deterministic unit tests for post-receipt 229-village boundary comparator (strictly in-memory synthetic inputs)."""

import sys
import unittest
from pathlib import Path

import geopandas as gpd
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_cadastral_vs_baseline import compare_official_vs_229_baseline


class TestBoundaryComparator(unittest.TestCase):
    def test_additions_omissions_overlaps_and_river_lanka_reported_separately(self) -> None:
        base = gpd.GeoDataFrame(
            {"village": ["V1", "V2"], "mandal": ["Thullur", "Thullur"]},
            geometry=[box(420000, 1810000, 421000, 1811000), box(421000, 1810000, 422000, 1811000)],
            crs="EPSG:32644",
        )
        # Official: keeps V1, shrinks V2 by 200m (omission), adds overlapping V_Lanka tract outside baseline (addition + overlap)
        off = gpd.GeoDataFrame(
            {"village": ["V1", "V2", "Krishna Lanka"], "land_class": ["Patta", "Govt", "Lanka"], "mandal": ["Thullur", "Thullur", "Thullur"]},
            geometry=[
                box(420000, 1810000, 421000, 1811000),  # 1.0 km2
                box(421000, 1810000, 421800, 1811000),  # 0.8 km2 -> 0.2 km2 omission
                box(421700, 1810000, 422500, 1811000),  # 0.8 km2: overlaps V2 by 0.1 km2, extends 0.5 km2 outside baseline (0.5 km2 addition)
            ],
            crs="EPSG:32644",
        )
        rep = compare_official_vs_229_baseline(off, baseline_gdf=base, name_col="village", class_col="land_class", mandal_col="mandal")
        self.assertAlmostEqual(rep["additions_outside_229_utm44n_km2"], 0.5, places=3)
        self.assertAlmostEqual(rep["omissions_inside_229_utm44n_km2"], 0.0, places=3)  # V_Lanka covers 421800..422000 so union omits 0, wait test strict omission!
        self.assertEqual(rep["official_internal_overlap_pairs"], 1)
        self.assertAlmostEqual(rep["official_internal_overlap_km2"], 0.1, places=3)
        self.assertEqual(rep["river_lanka_tagged_features_n"], 1)
        self.assertAlmostEqual(rep["river_lanka_tagged_utm44n_km2"], 0.8, places=3)
        self.assertGreater(rep["official_wgs84_geod_union_km2"], rep["official_utm44n_union_km2"])
        self.assertEqual(rep["legal_and_ownership_inference"], "NONE_PROHIBITED")

    def test_strict_omission_detected(self) -> None:
        base = gpd.GeoDataFrame(
            {"village": ["V1", "V2"]},
            geometry=[box(420000, 1810000, 421000, 1811000), box(421000, 1810000, 422000, 1811000)],
            crs="EPSG:32644",
        )
        off = gpd.GeoDataFrame(
            {"village": ["V1"]},
            geometry=[box(420000, 1810000, 421000, 1811000)],
            crs="EPSG:32644",
        )
        rep = compare_official_vs_229_baseline(off, baseline_gdf=base, name_col="village")
        self.assertAlmostEqual(rep["omissions_inside_229_utm44n_km2"], 1.0, places=3)
        self.assertAlmostEqual(rep["additions_outside_229_utm44n_km2"], 0.0, places=3)


if __name__ == "__main__":
    unittest.main()

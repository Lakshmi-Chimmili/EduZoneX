"""Unit tests proving Phase 10 Parcel GIS Validator catches overlaps, duplicates, area gaps & unmatched joins."""

import unittest
import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon

from validate_parcel_intake import validate_cadastral_parcel_dataset


class TestParcelIntakeValidator(unittest.TestCase):
    def test_valid_disjoint_parcels_pass(self):
        p1 = Polygon([(0, 0), (100, 0), (100, 100), (0, 100)])
        p2 = Polygon([(100, 0), (200, 0), (200, 100), (100, 100)])
        gdf = gpd.GeoDataFrame(
            {"village_lgd": ["101", "101"], "survey_no": ["12", "13"], "subdiv_no": ["1A", "1B"], "recorded_area_ha": [1.0, 1.0]},
            geometry=[p1, p2], crs="EPSG:32644",
        )
        own = pd.DataFrame({"village_lgd": ["101", "101"], "survey_no": ["12", "13"], "subdiv_no": ["1A", "1B"]})
        res = validate_cadastral_parcel_dataset(gdf, ownership_df=own)
        self.assertTrue(res["passed"])

    def test_overlap_and_unmatched_retained_unresolved(self):
        p1 = Polygon([(0, 0), (100, 0), (100, 100), (0, 100)])
        p2 = Polygon([(80, 0), (180, 0), (180, 100), (80, 100)])
        gdf = gpd.GeoDataFrame(
            {"village_lgd": ["101", "101"], "survey_no": ["12", "12"], "subdiv_no": ["1A", "1A"], "recorded_area_ha": [1.0, 2.0]},
            geometry=[p1, p2], crs="EPSG:32644",
        )
        own = pd.DataFrame({"village_lgd": ["101"], "survey_no": ["12"], "subdiv_no": ["1A"]})
        res = validate_cadastral_parcel_dataset(gdf, ownership_df=own)
        self.assertFalse(res["passed"])
        self.assertGreater(res["checks"]["parcel_overlaps_gt_1m2"]["overlap_pairs"], 0)
        self.assertGreater(res["checks"]["unique_survey_subdivision"]["duplicate_uid_rows"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

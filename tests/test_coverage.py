import sys
from pathlib import Path

import geopandas as gpd
import pytest
from pyproj import Geod
from shapely.geometry import Point

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import osm
from utils.coverage import coverage_zone, flag_covered

GEOD = Geod(ellps="WGS84")


def frame(*points):
    return gpd.GeoDataFrame(geometry=[Point(p) for p in points], crs="EPSG:4326")


@pytest.mark.parametrize("lon,lat", [(77.0, 8.5), (85.33, 23.34), (77.5, 34.0)])
def test_ten_km_means_ten_km_on_the_ground(lon, lat):
    zone, crs = coverage_zone(frame((lon, lat)), 10)
    inside = GEOD.fwd(lon, lat, 90, 9_900)[:2]
    outside = GEOD.fwd(lon, lat, 90, 10_100)[:2]
    villages = flag_covered(frame(inside, outside), zone, crs)
    assert villages["covered"].tolist() == [True, False]


def test_road_filter_builds_a_valid_overpass_query(monkeypatch):
    sent = []
    monkeypatch.setattr(osm, "overpass", lambda q: sent.append(q) or {"elements": []})
    osm.lines_by_key((1, 2, 3, 4), "highway", '["highway"~"primary|trunk"]')
    assert 'way["highway"]["highway"~"primary|trunk"](1,2,3,4);' in sent[0]

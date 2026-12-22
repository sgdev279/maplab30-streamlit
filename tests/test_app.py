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


class Reply:
    def __init__(self, body=None, status=200):
        self.body, self.status = body, status

    def raise_for_status(self):
        if self.status >= 400:
            raise osm.requests.HTTPError(str(self.status))

    def json(self):
        if self.body is None:
            raise osm.requests.exceptions.JSONDecodeError("not JSON", "", 0)
        return self.body


@pytest.mark.parametrize("bad", [
    Reply(status=502),
    Reply(body=None),
    Reply(body={"elements": [], "remark": "runtime error: Query timed out"}),
])
def test_uses_the_next_server_when_one_fails(monkeypatch, bad):
    monkeypatch.setattr(osm, "OVERPASS_SERVERS", ["first", "second"])
    good = {"elements": [{"type": "node"}]}
    replies = iter([bad, Reply(good)])
    monkeypatch.setattr(osm.requests, "post", lambda *a, **k: next(replies))
    assert osm.overpass("q") == good
    assert osm.OVERPASS_SERVERS == ["second", "first"]


def test_reports_when_every_server_fails(monkeypatch):
    monkeypatch.setattr(osm.requests, "post", lambda *a, **k: Reply(status=502))
    with pytest.raises(osm.requests.RequestException, match="No map data server answered"):
        osm.overpass("q")


def test_every_searched_tag_has_a_category():
    from utils.services import CATEGORIES, classify

    for name, category in CATEGORIES.items():
        for key, value in category["tags"]:
            assert classify({key: value, "name": "x"}) == name
    assert classify({"shop": "shoes"}) == "Other"


@pytest.mark.parametrize("value,color", [
    ("30", "#1a9850"), ("50 km/h", "#66bd63"), ("100", "#d73027"), ("unknown", "#757575"),
])
def test_speed_colors(value, color):
    from utils.mapview import speed_color

    assert speed_color(value) == color

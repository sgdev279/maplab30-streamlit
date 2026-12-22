import requests
import geopandas as gpd
from shapely.geometry import LineString

# Public servers are often busy. Each query tries the next one on failure, and
# the last server that worked goes first next time.
OVERPASS_SERVERS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.openstreetmap.fr/api/interpreter",
]
UA = {"User-Agent": "MapLab30/1.0 (+https://github.com/sgdev279/maplab30-streamlit)"}


def overpass(query: str):
    """Run a query on the first server that returns a complete answer."""
    problems = []
    for url in list(OVERPASS_SERVERS):
        try:
            r = requests.post(url, data={"data": query}, headers=UA, timeout=(5, 35))
            r.raise_for_status()
            result = r.json()
        except requests.RequestException as exc:
            problems.append(f"{url}: {exc}")
            continue
        # A timed-out query still returns 200, with the reason in "remark".
        if "error" in result.get("remark", ""):
            problems.append(f"{url}: {result['remark']}")
            continue
        OVERPASS_SERVERS.remove(url)
        OVERPASS_SERVERS.insert(0, url)
        return result
    raise requests.RequestException("No map data server answered. " + " | ".join(problems))


def _elements_to_gdf(elements, key_hint=None):
    recs = []
    for el in elements:
        if "lon" in el and "lat" in el:
            lon, lat = el["lon"], el["lat"]
        elif "center" in el:
            lon, lat = el["center"]["lon"], el["center"]["lat"]
        else:
            continue
        recs.append({
            "name": el.get("tags", {}).get("name", ""),
            "key": key_hint or "",
            "type": el.get("type", ""),
            "lon": lon,
            "lat": lat,
            "tags": el.get("tags", {})
        })
    if not recs:
        return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
    return gpd.GeoDataFrame(
        recs,
        geometry=gpd.points_from_xy([r["lon"] for r in recs], [r["lat"] for r in recs]),
        crs="EPSG:4326",
    )

def pois_by_keyvalue(bbox, key, values_regex):
    """Get points for a given OSM key and regex of values within bbox."""
    s, w, n, e = bbox
    q = f"""
    [out:json][timeout:25];
    (
      node["{key}"~"{values_regex}"]({s},{w},{n},{e});
      way["{key}"~"{values_regex}"]({s},{w},{n},{e});
      relation["{key}"~"{values_regex}"]({s},{w},{n},{e});
    );
    out center tags;
    """
    js = overpass(q)
    return _elements_to_gdf(js.get("elements", []), key_hint=key)

def pois_by_selectors(bbox, selectors):
    """Get points for a set of raw Overpass tag selectors."""
    if not selectors:
        return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
    s, w, n, e = bbox
    body_lines = []
    for sel in selectors:
        body_lines.extend([
            f"  node{sel}({s},{w},{n},{e});",
            f"  way{sel}({s},{w},{n},{e});",
            f"  relation{sel}({s},{w},{n},{e});",
        ])
    body = "\n".join(body_lines)
    q = f"""
    [out:json][timeout:30];
    (
{body}
    );
    out center tags;
    """
    js = overpass(q)
    return _elements_to_gdf(js.get("elements", []))

def lines_by_key(bbox, key, extra_filter=""):
    """Get line features by key within bbox; optional extra filter clause."""
    s, w, n, e = bbox
    q = f"""
    [out:json][timeout:25];
    way["{key}"]{extra_filter}({s},{w},{n},{e});
    out tags geom;
    """
    js = overpass(q)
    recs = []
    for el in js.get("elements", []):
        if "geometry" not in el:
            continue
        coords = [(p["lon"], p["lat"]) for p in el["geometry"]]
        recs.append({
            "id": el.get("id"),
            "name": el.get("tags", {}).get("name", ""),
            "tags": el.get("tags", {}),
            "geometry": LineString(coords)
        })
    if not recs:
        return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
    return gpd.GeoDataFrame(recs, crs="EPSG:4326")

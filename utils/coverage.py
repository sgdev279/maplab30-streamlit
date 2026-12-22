"""Straight-line coverage of villages around facilities, measured in metres."""
import geopandas as gpd


def coverage_zone(facilities: gpd.GeoDataFrame, buffer_km: float):
    """Return (dissolved buffer, CRS) in the UTM zone of the facilities.

    Web Mercator (EPSG:3857) stretches distance away from the equator: a
    "10 km" buffer there reaches only about 9.2 km on the ground at 23° N.
    """
    crs = facilities.estimate_utm_crs()
    return facilities.to_crs(crs).buffer(buffer_km * 1000).union_all(), crs


def flag_covered(villages: gpd.GeoDataFrame, zone, crs) -> gpd.GeoDataFrame:
    """Return a copy of villages with a boolean `covered` column."""
    out = villages.copy()
    out["covered"] = out.to_crs(crs).within(zone)
    return out

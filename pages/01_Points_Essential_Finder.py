import geopandas as gpd
import streamlit as st
from requests import RequestException

from utils.aoi import nominatim_bbox
from utils.mapview import add_points, base_map, show
from utils.osm import pois_by_keyvalue

st.set_page_config(page_title="Essential services finder", layout="wide")
st.title("Essential services finder")

with st.sidebar, st.form("controls"):
    area = st.text_input("Area", "Ranchi, India")
    kind = st.selectbox("Service", ["hospital", "pharmacy", "atm", "bank", "school", "fuel"])
    limit = st.slider("Show the nearest", 10, 500, 100, 10)
    submitted = st.form_submit_button("Find", type="primary")

if not submitted:
    st.info("Choose an area and a service in the sidebar, then select **Find**.")
    st.stop()

try:
    bbox = nominatim_bbox(area)
    found = pois_by_keyvalue(bbox, "amenity", f"^{kind}$")
except (ValueError, RequestException) as exc:
    st.error(f"Could not get map data. {exc}")
    st.stop()

if found.empty:
    st.warning("OpenStreetMap has none of these here. Try a wider area.")
    st.stop()

south, west, north, east = bbox
centre = gpd.GeoSeries.from_xy([(west + east) / 2], [(south + north) / 2], crs=4326)
crs = centre.estimate_utm_crs()
found["km_from_centre"] = (found.to_crs(crs).distance(centre.to_crs(crs).iloc[0]) / 1000).round(2)
nearest = found.sort_values("km_from_centre").head(limit)

st.write(f"Showing {len(nearest):,} of {len(found):,}, nearest to the centre of the area first.")
m = base_map(bbox)
add_points(m, nearest, kind.title(), "#c62828", ["name", "km_from_centre"])
show(m)
st.dataframe(nearest[["name", "km_from_centre", "lat", "lon"]], hide_index=True)
st.download_button(
    "Download (GeoJSON)", nearest.to_json(), f"{kind}.geojson", "application/geo+json", on_click="ignore"
)
st.caption("Map data © OpenStreetMap contributors.")

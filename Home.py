import folium
import geopandas as gpd
import streamlit as st
from folium.plugins import HeatMap
from requests import RequestException

from utils.aoi import nominatim_bbox
from utils.coverage import coverage_zone, flag_covered
from utils.mapview import BASEMAPS, add_points, base_map, show
from utils.osm import pois_by_keyvalue, pois_by_selectors
from utils.services import ALL_SELECTORS, CATEGORIES, classify

st.set_page_config(page_title="Agricultural Service Explorer", page_icon="🌾", layout="wide")


@st.cache_data(show_spinner=False, ttl=3600)
def fetch(area: str):
    bbox = nominatim_bbox(area)
    services = pois_by_selectors(bbox, ALL_SELECTORS)
    if not services.empty:
        services["category"] = services["tags"].apply(classify)
    return bbox, services, pois_by_keyvalue(bbox, "place", "^(village|hamlet)$")


st.title("Agricultural Service Explorer")
st.write("Maps farm services from OpenStreetMap and finds villages outside a chosen distance of them.")

with st.sidebar, st.form("controls"):
    area = st.text_input("District, city or block", "Pune district, Maharashtra")
    buffer_km = st.slider("Distance to a service (km)", 1, 25, 10)
    basemap = st.selectbox("Basemap", list(BASEMAPS))
    heatmap = st.toggle("Show density", value=False)
    submitted = st.form_submit_button("Update map", type="primary")

if not submitted:
    st.info("Choose a place in the sidebar, then select **Update map**.")
    st.stop()

try:
    with st.spinner("Getting live data from OpenStreetMap..."):
        bbox, services, villages = fetch(area)
except (ValueError, RequestException) as exc:
    st.error(f"Could not get map data. {exc}")
    st.stop()

if services.empty:
    st.warning("OpenStreetMap has no farm services here. Try a whole district.")
    st.stop()

zone, crs = coverage_zone(services, buffer_km)
villages = flag_covered(villages, zone, crs)
outside = villages[~villages["covered"]]

cols = st.columns(3)
cols[0].metric("Services mapped", f"{len(services):,}")
cols[1].metric("Villages mapped", f"{len(villages):,}")
cols[2].metric(
    f"Villages beyond {buffer_km} km",
    f"{len(outside):,} ({len(outside) / len(villages):.0%})" if len(villages) else "No data",
)

m = base_map(bbox, basemap)
folium.GeoJson(
    gpd.GeoSeries([zone], crs=crs).to_crs(4326).to_json(),
    name=f"Within {buffer_km} km",
    style_function=lambda _: {"color": "#1565c0", "weight": 1, "fillOpacity": 0.08},
).add_to(m)
add_points(m, villages[villages["covered"]], "Villages within reach", "#9e9e9e", ["name"], radius=2)
add_points(m, outside, "Villages beyond reach", "#c62828", ["name"], radius=3)
for category, cfg in CATEGORIES.items():
    add_points(m, services[services["category"] == category], category, cfg["color"], ["name", "category"])
if heatmap:
    HeatMap(services[["lat", "lon"]].values.tolist(), name="Density").add_to(m)
show(m)

st.markdown(
    " ".join(
        f"<span style='color:{color}'>●</span> {label} &nbsp;"
        for label, color in [
            *((name, c["color"]) for name, c in CATEGORIES.items()),
            ("Village within reach", "#9e9e9e"),
            ("Village beyond reach", "#c62828"),
        ]
    ),
    unsafe_allow_html=True,
)

st.subheader("Services by type")
st.bar_chart(services["category"].value_counts())

slug = "_".join(area.replace(",", " ").split()).lower()
left, right = st.columns(2)
left.download_button(
    "Download services (GeoJSON)", services.to_json(), f"services_{slug}.geojson",
    "application/geo+json", on_click="ignore",
)
right.download_button(
    "Download villages (GeoJSON)", villages.to_json(), f"villages_{slug}.geojson",
    "application/geo+json", on_click="ignore",
)
st.caption(
    "Distances are straight lines measured in the local UTM zone. OpenStreetMap is incomplete, so a "
    "gap can mean a missing record. Map data © OpenStreetMap contributors."
)

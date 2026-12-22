import folium
import streamlit as st
from requests import RequestException

from utils.aoi import nominatim_bbox
from utils.mapview import SPEEDS, UNKNOWN_SPEED, base_map, show, speed_color
from utils.osm import lines_by_key

MAIN_ROADS = '["highway"~"^(motorway|trunk|primary|secondary|tertiary)$"]'

st.set_page_config(page_title="Speed limit atlas", layout="wide")
st.title("Speed limit atlas")

with st.sidebar, st.form("controls"):
    area = st.text_input("City", "Chandigarh, India")
    main_only = st.checkbox("Main roads only", value=True, help="All streets can be slow in a large city.")
    submitted = st.form_submit_button("Draw roads", type="primary")

if not submitted:
    st.info("Choose a city in the sidebar, then select **Draw roads**.")
    st.stop()

try:
    with st.spinner("Getting live data from OpenStreetMap..."):
        bbox = nominatim_bbox(area)
        roads = lines_by_key(bbox, "highway", MAIN_ROADS if main_only else "")
except (ValueError, RequestException) as exc:
    st.error(f"Could not get map data. {exc}")
    st.stop()

if roads.empty:
    st.warning("No roads found here.")
    st.stop()

roads["maxspeed"] = roads["tags"].apply(lambda t: t.get("maxspeed", "unknown"))
roads["color"] = roads["maxspeed"].apply(speed_color)
known = (roads["maxspeed"] != "unknown").mean()
cols = st.columns(2)
cols[0].metric("Road segments", f"{len(roads):,}")
cols[1].metric("With a speed limit recorded", f"{known:.0%}")

m = base_map(bbox)
folium.GeoJson(
    roads[["name", "maxspeed", "color", "geometry"]].to_json(),
    name="Roads",
    style_function=lambda f: {"color": f["properties"]["color"], "weight": 3},
    tooltip=folium.GeoJsonTooltip(fields=["name", "maxspeed"]),
).add_to(m)
show(m)

legend = [(f"up to {limit}", color) for limit, color in SPEEDS]
legend += [("over 90", "#d73027"), ("not recorded", UNKNOWN_SPEED)]
st.markdown(
    "km/h: " + " ".join(f"<span style='color:{c}'>●</span> {label} &nbsp;" for label, c in legend),
    unsafe_allow_html=True,
)
st.download_button(
    "Download (GeoJSON)", roads.drop(columns="color").to_json(), "roads.geojson",
    "application/geo+json", on_click="ignore",
)
st.caption("Map data © OpenStreetMap contributors.")

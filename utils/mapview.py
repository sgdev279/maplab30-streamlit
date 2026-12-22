"""Small Folium helpers shared by the pages."""
import folium
import geopandas as gpd
import streamlit.components.v1 as components

ESRI = "https://services.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
BASEMAPS = {
    "Light grey": ESRI.format("Canvas/World_Light_Gray_Base"),
    "Topographic": ESRI.format("World_Topo_Map"),
    "Imagery": ESRI.format("World_Imagery"),
}
UNKNOWN_SPEED = "#757575"
SPEEDS = ((30, "#1a9850"), (50, "#66bd63"), (70, "#e0b000"), (90, "#f46d43"))


def base_map(bbox, basemap="Light grey") -> folium.Map:
    south, west, north, east = bbox
    m = folium.Map(tiles=None, prefer_canvas=True)
    folium.TileLayer(BASEMAPS[basemap], attr="Tiles © Esri", name=basemap).add_to(m)
    m.fit_bounds([[south, west], [north, east]])
    return m


def add_points(m, gdf: gpd.GeoDataFrame, name, color, fields, radius=5):
    """Draw points as one layer, which stays fast with thousands of villages."""
    if gdf.empty:
        return
    folium.GeoJson(
        gdf[[*fields, "geometry"]].to_json(),
        name=name,
        marker=folium.CircleMarker(
            radius=radius, color=color, weight=1, fill=True, fill_color=color, fill_opacity=0.8
        ),
        tooltip=folium.GeoJsonTooltip(fields=list(fields)),
    ).add_to(m)


def speed_color(value) -> str:
    digits = "".join(ch for ch in str(value) if ch.isdigit())
    if not digits:
        return UNKNOWN_SPEED
    return next((color for limit, color in SPEEDS if int(digits) <= limit), "#d73027")


def show(m: folium.Map, height=600):
    folium.LayerControl().add_to(m)
    components.html(m.get_root().render(), height=height)

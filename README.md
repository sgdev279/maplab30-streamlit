# Agricultural Service Explorer

[![Tests](https://github.com/sgdev279/maplab30-streamlit/actions/workflows/tests.yml/badge.svg)](https://github.com/sgdev279/maplab30-streamlit/actions/workflows/tests.yml)

A Streamlit app that maps farm services in an Indian district from OpenStreetMap, then shows which villages lie outside a chosen distance of them. Made for the #30DayMapChallenge.

## What it does

- Finds a district, city or block by name and pulls farm services from OpenStreetMap: farm supply shops, dairies, nurseries, produce shops and markets, and vets.
- Flags each village as inside or outside a 1 to 25 km buffer and reports the share covered.
- Draws services, villages, density and coverage on Esri basemaps.
- Exports the results as GeoJSON.

Two smaller pages cover an essential-services finder and a street map coloured by speed limit.

## Run it

```bash
pip install -r requirements.txt
streamlit run Home.py
```

No API keys are needed. The app calls the public Nominatim and Overpass services. If one Overpass server is busy, it tries another.

Start with the default, Pune district. On 22 December 2026 it returned 505 services and 2,018 villages, with 71% of the villages more than 10 km from a mapped service. These numbers change as OpenStreetMap is edited.

## How coverage is measured

Buffers are built in the local UTM zone. An earlier version used Web Mercator, where a "10 km" buffer reaches only about 9.2 km on the ground at 23° N. The tests check 10 km against geodesic distance at three latitudes in India.

```bash
pip install -r requirements-dev.txt
pytest
```

## Limits

- Results are only as complete as OpenStreetMap. A gap on the map can mean a missing record, not a missing service. Cold stores, soil labs and Krishi Vigyan Kendras are left out because searches of two districts, Pune and Ranchi, found none mapped.
- Distance is a straight line, not travel by road.
- The search area is the bounding box of the place, so it can include parts of neighbouring districts.

## Built with

Python, Streamlit, GeoPandas, Folium, Overpass API, Nominatim

Map data © OpenStreetMap contributors. Basemaps © Esri. Code is under the MIT License.

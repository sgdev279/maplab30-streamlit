# Agricultural Service Explorer

A Streamlit app that maps farm services in an Indian district from OpenStreetMap, then shows which villages lie outside a chosen distance of them. Made for the #30DayMapChallenge.

## What it does

- Finds a district, city or block by name and pulls farm services from OpenStreetMap: Krishi Vigyan Kendras, input dealers, seed centres, soil labs, cold stores, machinery hire, dairies and cooperatives.
- Flags each village as inside or outside a 1 to 25 km buffer and reports the share covered.
- Draws services, villages, density and coverage on ArcGIS basemaps.
- Exports the results as GeoJSON and CSV.

Two smaller pages cover an essential-services finder and a street map coloured by speed limit.

## Run it

```bash
pip install -r requirements.txt
streamlit run Home.py
```

No API keys are needed. The app calls the public Nominatim and Overpass services, which are sometimes busy.

## How coverage is measured

Buffers are built in the local UTM zone. An earlier version used Web Mercator, where a "10 km" buffer reaches only about 9.2 km on the ground at 23° N. The tests check 10 km against geodesic distance at three latitudes in India.

```bash
pip install -r requirements-dev.txt
pytest
```

## Limits

- Results are only as complete as OpenStreetMap. A gap on the map can mean a missing record, not a missing service.
- Distance is a straight line, not travel by road.
- The search area is the bounding box of the place, so it can include parts of neighbouring districts.

## Built with

Python, Streamlit, GeoPandas, leafmap, Overpass API, Nominatim

Map data © OpenStreetMap contributors. Basemaps © Esri. Code is under the MIT License.

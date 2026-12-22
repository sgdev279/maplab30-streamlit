"""Farm service categories, using tags that mappers in India really use."""

CATEGORIES = {
    "Farm supply shop": {
        "color": "#ef6c00",
        "selectors": ('["shop"~"^(agrarian|agriculture)$"]',),
        "tags": {("shop", "agrarian"), ("shop", "agriculture")},
    },
    "Dairy": {
        "color": "#0097a7",
        "selectors": ('["shop"="dairy"]',),
        "tags": {("shop", "dairy")},
    },
    "Nursery or garden centre": {
        "color": "#558b2f",
        "selectors": ('["shop"="garden_centre"]', '["landuse"="plant_nursery"]'),
        "tags": {("shop", "garden_centre"), ("landuse", "plant_nursery")},
    },
    "Farm produce or market": {
        "color": "#c2185b",
        "selectors": ('["shop"="farm"]', '["amenity"="marketplace"]'),
        "tags": {("shop", "farm"), ("amenity", "marketplace")},
    },
    "Vet": {
        "color": "#5e35b1",
        "selectors": ('["amenity"="veterinary"]',),
        "tags": {("amenity", "veterinary")},
    },
}

ALL_SELECTORS = tuple(s for c in CATEGORIES.values() for s in c["selectors"])


def classify(tags: dict) -> str:
    pairs = set(tags.items())
    return next((name for name, c in CATEGORIES.items() if c["tags"] & pairs), "Other")


import json
from collections import Counter

file_path = "data/raw/mumbai_osm.geojson"

with open(file_path, encoding="utf-8") as f:
    data = json.load(f)

tag_counts = Counter()
sample_features = []

for feature in data["features"]:
    properties = feature.get("properties", {})
    tags = properties.get("tags", properties)

    for key in ["highway", "waterway", "amenity"]:
        if key in tags:
            tag_counts[(key, str(tags[key]))] += 1

    if (
        tags.get("amenity") in [
            "hospital", "clinic", "fire_station"
        ]
        and len(sample_features) < 10
    ):
        sample_features.append({
            "name": tags.get("name"),
            "amenity": tags.get("amenity"),
            "geometry": feature.get("geometry", {}).get("type")
        })

print("\n--- OSM TAG DISTRIBUTION ---")

for (key, value), count in tag_counts.most_common(30):
    print(f"{key}: {value} = {count}")

print("\n--- SAMPLE FACILITIES ---")

for item in sample_features:
    print(item)

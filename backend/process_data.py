
import json
from pathlib import Path

# Input and output locations
input_file = Path("data/raw/mumbai_osm.geojson")
output_dir = Path("data/processed")

output_dir.mkdir(parents=True, exist_ok=True)

# Load original dataset
with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

features = data.get("features", [])

# Separate geographical features
roads = []
waterways = []
emergency_facilities = []
schools = []

for feature in features:
    properties = feature.get("properties", {})
    tags = properties.get("tags", properties)

    if not feature.get("geometry"):
        continue

    if "highway" in tags:
        roads.append(feature)

    if "waterway" in tags:
        waterways.append(feature)

    amenity = tags.get("amenity")

    if amenity in ["hospital", "clinic", "fire_station"]:
        emergency_facilities.append(feature)

    if amenity in ["school", "prep_school"]:
        schools.append(feature)


# Save each dataset separately
datasets = {
    "roads.geojson": roads,
    "waterways.geojson": waterways,
    "emergency_facilities.geojson": emergency_facilities,
    "schools.geojson": schools
}

for filename, items in datasets.items():

    output_data = {
        "type": "FeatureCollection",
        "features": items
    }

    output_path = output_dir / filename

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f)

    print(f"{filename}: {len(items)} features saved")


print("\nGeographical data processing completed!")

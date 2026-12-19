
import geopandas as gpd

file_path = "data/processed/waterways.geojson"

waterways = gpd.read_file(file_path)

print("Total water features:", len(waterways))
print("\nCRS:", waterways.crs)

print("\nGeometry types:")
print(waterways.geometry.geom_type.value_counts())

print("\nAvailable columns:")
print(waterways.columns.tolist())

print("\nFirst 10 water features:")
print(waterways.head(10).to_string())

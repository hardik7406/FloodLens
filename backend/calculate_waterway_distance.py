
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt
from pathlib import Path

# File paths
BASE_DIR = Path(__file__).resolve().parent
WATERWAYS_FILE = BASE_DIR / "data" / "processed" / "waterways.geojson"
DEM_FILE = BASE_DIR / "data" / "processed" / "mumbai_dem_utm.tif"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "mumbai_waterway_distance.tif"

print("Loading waterway data...")

# Read waterway geometries
waterways = gpd.read_file(WATERWAYS_FILE)

# Ensure the source CRS is available
if waterways.crs is None:
    waterways = waterways.set_crs("EPSG:4326")

# Reproject water features into the DEM's metric CRS
print("Reprojecting water features...")
waterways = waterways.to_crs("EPSG:32643")

# Remove empty or invalid geometries
waterways = waterways[
    waterways.geometry.notna()
    & ~waterways.geometry.is_empty
    & waterways.geometry.is_valid
]

print("Valid water features:", len(waterways))

# Open projected DEM
print("Reading DEM grid...")

with rasterio.open(DEM_FILE) as dem:
    profile = dem.profile.copy()
    transform = dem.transform
    width = dem.width
    height = dem.height
    crs = dem.crs
    elevation = dem.read(1)
    nodata = dem.nodata

    # Valid DEM pixels
    if nodata is not None:
        valid_dem = elevation != nodata
    else:
        valid_dem = np.isfinite(elevation)

    # Pixel dimensions in metres
    pixel_width = abs(transform.a)
    pixel_height = abs(transform.e)

print("DEM dimensions:", width, "x", height)
print("Pixel size:", pixel_width, "x", pixel_height, "metres")

# Rasterize water features onto the exact DEM grid
print("Rasterizing water features...")

water_shapes = [
    (geometry, 1)
    for geometry in waterways.geometry
]

water_mask = rasterize(
    water_shapes,
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype="uint8",
    all_touched=True
)

water_mask = water_mask.astype(bool)

water_pixels = np.count_nonzero(water_mask)

print("Water pixels:", water_pixels)

if water_pixels == 0:
    raise ValueError(
        "No water features overlap the DEM extent. "
        "Check the CRS and geographic coverage."
    )

# Calculate Euclidean distance from nearest water pixel
print("Calculating distance to nearest mapped water feature...")

distance = distance_transform_edt(
    ~water_mask,
    sampling=(pixel_height, pixel_width)
)

# Exclude pixels outside valid DEM coverage
distance[~valid_dem] = -9999

# Save distance raster
profile.update(
    dtype="float32",
    count=1,
    nodata=-9999.0,
    compress="lzw"
)

with rasterio.open(OUTPUT_FILE, "w", **profile) as dst:
    dst.write(distance.astype("float32"), 1)

# Summary statistics
valid_distances = distance[valid_dem]

print("\nWaterway distance calculation complete!")
print("Output:", OUTPUT_FILE)

print("\nDistance statistics (metres):")
print("Minimum:", np.min(valid_distances))
print("Maximum:", np.max(valid_distances))
print("Mean:", np.mean(valid_distances))
print("Median:", np.median(valid_distances))

for threshold in [100, 250, 500, 1000]:
    count = np.count_nonzero(
        valid_distances <= threshold
    )
    percentage = count / len(valid_distances) * 100

    print(
        f"Within {threshold}m: "
        f"{count} pixels ({percentage:.2f}%)"
    )

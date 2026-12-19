
import rasterio
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "mumbai_dem_utm.tif"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "mumbai_slope_utm_corrected.tif"
)

print("Loading projected DEM...")

with rasterio.open(INPUT_FILE) as src:
    elevation = src.read(1).astype("float32")
    profile = src.profile.copy()

    transform = src.transform
    nodata = src.nodata

    pixel_width = abs(transform.a)
    pixel_height = abs(transform.e)

# Identify valid elevation pixels
valid = np.isfinite(elevation)

if nodata is not None:
    if np.isnan(nodata):
        valid &= np.isfinite(elevation)
    else:
        valid &= elevation != nodata

print("Valid elevation pixels:", np.count_nonzero(valid))

# Prepare output arrays
height, width = elevation.shape

slope = np.full(
    (height, width),
    -9999,
    dtype="float32"
)

# Calculate slope only where all four neighbours are valid
center = valid[1:-1, 1:-1]

left = valid[1:-1, :-2]
right = valid[1:-1, 2:]

top = valid[:-2, 1:-1]
bottom = valid[2:, 1:-1]

safe_pixels = (
    center & left & right & top & bottom
)

# Central differences
dz_dx = (
    elevation[1:-1, 2:]
    - elevation[1:-1, :-2]
) / (2 * pixel_width)

dz_dy = (
    elevation[2:, 1:-1]
    - elevation[:-2, 1:-1]
) / (2 * pixel_height)

# Calculate slope in degrees
gradient = np.sqrt(
    dz_dx ** 2 + dz_dy ** 2
)

slope_values = np.degrees(
    np.arctan(gradient)
)

# Store only safe calculations
slope_inner = slope[1:-1, 1:-1]
slope_inner[safe_pixels] = slope_values[safe_pixels]

# Save corrected slope raster
profile.update(
    dtype="float32",
    count=1,
    nodata=-9999.0,
    compress="lzw"
)

with rasterio.open(OUTPUT_FILE, "w", **profile) as dst:
    dst.write(slope, 1)

# Statistics
valid_slope = slope != -9999
values = slope[valid_slope]

print("\nCorrected slope calculation complete!")
print("Output:", OUTPUT_FILE)

print("\nSlope statistics (degrees):")
print("Valid pixels:", len(values))
print("Minimum:", np.min(values))
print("Maximum:", np.max(values))
print("Mean:", np.mean(values))
print("Median:", np.median(values))

print("\nSlope categories:")
print("Flat (<2°):", np.count_nonzero(values < 2))
print("Gentle (2-5°):", np.count_nonzero((values >= 2) & (values < 5)))
print("Moderate (5-15°):", np.count_nonzero((values >= 5) & (values < 15)))
print("Steep (>=15°):", np.count_nonzero(values >= 15))

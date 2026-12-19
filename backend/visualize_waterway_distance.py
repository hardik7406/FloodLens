
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "mumbai_waterway_distance.tif"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "mumbai_waterway_distance.png"
)

print("Loading waterway distance raster...")

with rasterio.open(INPUT_FILE) as src:
    distance = src.read(1).astype("float32")
    bounds = src.bounds
    nodata = src.nodata

# Mask NoData pixels
distance = np.ma.masked_equal(distance, nodata)

print("Creating visualization...")

plt.figure(figsize=(12, 8))

image = plt.imshow(
    distance,
    cmap="RdYlBu_r",
    vmin=0,
    vmax=1500,
    extent=[
        bounds.left,
        bounds.right,
        bounds.bottom,
        bounds.top
    ],
    origin="upper"
)

plt.colorbar(
    image,
    label="Distance to nearest mapped water feature (metres)"
)

plt.title("Mumbai - Waterway Proximity Map")
plt.xlabel("Easting (metres)")
plt.ylabel("Northing (metres)")

plt.tight_layout()

plt.savefig(OUTPUT_FILE, dpi=200)

print("Saved visualization:", OUTPUT_FILE)

plt.show()

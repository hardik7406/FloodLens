
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "mumbai_slope_utm_corrected.tif"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "mumbai_slope_corrected.png"
)

with rasterio.open(INPUT_FILE) as src:
    slope = src.read(1)
    bounds = src.bounds
    nodata = src.nodata

slope = np.ma.masked_equal(slope, nodata)

plt.figure(figsize=(12, 8))

image = plt.imshow(
    slope,
    cmap="terrain",
    vmin=0,
    vmax=30,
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
    label="Slope (degrees)"
)

plt.title("Mumbai - Corrected Terrain Slope Map")
plt.xlabel("Easting (metres)")
plt.ylabel("Northing (metres)")

plt.tight_layout()

plt.savefig(OUTPUT_FILE, dpi=200)
plt.show()

print("Saved:", OUTPUT_FILE)
